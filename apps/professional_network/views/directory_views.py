from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Q
from django.shortcuts import redirect, render

from apps.common.location_service import LocationCoverageService
from apps.professional_network.models.service_request import ServiceRequest
from apps.professional_network.search_engine.models.search_log import SearchLog
from apps.professional_network.selectors.portal_selectors import ServicePortalSelector
from apps.professional_network.services.portal_services import ServicePortalService
from apps.users.superusers.services.role_request_service import get_user_current_role


def _can_approve_services(user) -> bool:
    if user.is_superuser:
        return True
    if get_user_current_role(user) == "executive":
        return ServicePortalSelector.is_network_executive(user)
    return False


@login_required
def service_directory_view(request):
    """Gronexo Service-Only Marketplace with BuyLeads, SearchLog, Sponsored Ads & 8-level coverage."""
    if request.method == "POST" and request.POST.get("action") == "post_buy_requirement":
        title = (request.POST.get("title") or "").strip()
        desc = (request.POST.get("description") or "").strip()
        pincode = (request.POST.get("pincode") or "").strip()
        urgency = (request.POST.get("urgency") or "Within 1 Week").strip()
        budget_raw = (request.POST.get("budget") or "").strip()
        cat_id = (request.POST.get("category") or "").strip()
        if desc:
            ServiceRequest.objects.create(
                client=request.user,
                category_id=int(cat_id) if cat_id.isdigit() else None,
                title=title or "Service Requirement",
                description=desc,
                pincode=pincode,
                urgency=urgency,
                budget=budget_raw if budget_raw else None,
            )
            messages.success(request, "Buy Requirement posted! Matching verified providers can now send quotes.")
        else:
            messages.error(request, "Please describe your requirement.")
        return redirect("professional_network:service_directory")

    search_query = request.GET.get("q", "").strip()
    category_id = request.GET.get("category") or None
    verified_only = request.GET.get("verified") == "1"
    pincode = request.GET.get("pincode", "").strip() or None
    taluk = request.GET.get("taluk", "").strip() or None
    district = request.GET.get("district", "").strip() or None
    state = request.GET.get("state", "").strip() or None
    online_only = request.GET.get("online") == "1"

    if search_query or pincode:
        try:
            SearchLog.objects.create(
                user=request.user,
                query_text=search_query[:255],
                location_text=(pincode or district or state or "")[:255],
            )
        except Exception:
            pass

    qs = ServicePortalSelector.get_approved_profiles()
    if search_query:
        qs = qs.filter(
            Q(skill_title__icontains=search_query)
            | Q(description__icontains=search_query)
            | Q(city__icontains=search_query)
        )
    if category_id:
        qs = qs.filter(service_category_id=category_id)
    if verified_only:
        qs = qs.filter(is_verified=True)
    if online_only:
        qs = qs.filter(delivery_scope="online")

    has_loc_filter = any([pincode, taluk, district, state])
    provider_cards = []
    for prof in qs.order_by("-is_verified", "-created_at"):
        if has_loc_filter and not LocationCoverageService.is_location_covered(
            scope=prof.delivery_scope,
            locations=prof.delivery_locations,
            pincode=pincode,
            taluk=taluk,
            district=district,
            state=state,
        ):
            continue

        avg_stars = prof.received_ratings.aggregate(avg=Avg("stars"))["avg"] or 0
        rating_count = prof.received_ratings.count()
        provider_cards.append({
            "profile": prof,
            "avg_stars": round(avg_stars, 1),
            "rating_count": rating_count,
            "availability": getattr(prof, "availability", None),
        })

    open_buyleads = list(
        ServiceRequest.objects.filter(status="PENDING")
        .select_related("category", "client")
        .order_by("-created_at")[:8]
    )
    trending_searches = list(
        SearchLog.objects.exclude(query_text="")
        .values_list("query_text", flat=True)
        .distinct()[:6]
    )
    active_campaigns = []
    try:
        from apps.marketing_leads.ads_campaigns.models.campaign_profile import AdsCampaignProfile
        active_campaigns = list(
            AdsCampaignProfile.objects.filter(is_active=True, campaign_type="sponsored_service").order_by("-id")[:2]
        )
    except Exception:
        pass

    return render(request, "professional_network/service_directory.html", {
        "provider_cards": provider_cards,
        "categories": ServicePortalSelector.get_active_service_categories(),
        "open_buyleads": open_buyleads,
        "trending_searches": trending_searches,
        "active_campaigns": active_campaigns,
        "filters": {
            "q": search_query,
            "category": category_id,
            "verified": verified_only,
            "online": online_only,
            "pincode": pincode or "",
            "taluk": taluk or "",
            "district": district or "",
            "state": state or "",
        },
    })


def service_provider_detail_view(request, pk):
    """Service Provider detail page (accessible to Guests & Logged-in Users) with Packages, Ratings & Enquiry."""
    prof = ServicePortalSelector.get_profile_detail(pk)
    from datetime import date
    from django.http import JsonResponse
    if request.GET.get("slots_date"):
        try: d = date.fromisoformat(request.GET.get("slots_date"))
        except Exception: d = date.today()
        return JsonResponse({"slots": ServicePortalService.generate_available_slots(getattr(prof, "availability", None), d)})
    is_auth = request.user.is_authenticated
    can_approve = _can_approve_services(request.user) if is_auth else False
    if prof.approval_status != "approved" and (not is_auth or (prof.user_id != request.user.id and not can_approve)):
        messages.error(request, "This service profile is awaiting approval.")
        return redirect("professional_network:service_directory" if is_auth else "users:guest_services")

    if request.method == "POST":
        if not is_auth:
            return redirect("common:auth_portal")
        action = request.POST.get("action")
        if action == "send_enquiry":
            msg = request.POST.get("message", "").strip()
            if msg:
                ServicePortalService.send_enquiry(
                    request.user, prof, msg,
                    request.POST.get("booking_date") or None,
                    request.POST.get("booking_slot", "").strip(),
                )
                messages.success(request, "Your service enquiry has been sent!")
        elif action == "buyer_enquiry_action":
            ServicePortalService.update_buyer_enquiry_status(
                request.user, request.POST.get("enquiry_id"), request.POST.get("new_status")
            )
            messages.success(request, "Enquiry / Quote status updated.")
        elif action == "submit_rating":
            stars = max(1, min(5, int(request.POST.get("stars") or 5)))
            feedback = request.POST.get("feedback", "").strip()
            if ServicePortalService.submit_rating(request.user, prof, request.POST.get("enquiry_id"), stars, feedback):
                messages.success(request, f"Thank you! {stars}-star rating submitted.")
            else:
                messages.error(request, "Send an enquiry first (or rating already submitted for this enquiry).")
        return redirect("professional_network:service_provider_detail", pk=prof.pk)

    ratings = prof.received_ratings.select_related("customer").order_by("-created_at")
    avg_stars = ratings.aggregate(avg=Avg("stars"))["avg"] or 0
    return render(request, "professional_network/service_provider_detail.html", {
        "prof": prof,
        "available_slots": ServicePortalService.generate_available_slots(getattr(prof, "availability", None), date.today()),
        "today_iso": date.today().isoformat(),
        "ratings": ratings,
        "avg_stars": round(avg_stars, 1),
        "rating_count": ratings.count(),
        "unrated_enquiries": ServicePortalSelector.get_unrated_enquiries(request.user, prof) if is_auth else [],
        "my_enquiries": ServicePortalSelector.get_buyer_enquiries_for_provider(request.user, prof) if is_auth else [],
    })
