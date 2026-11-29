from apps.professional_network.selectors.portal_selectors import ServicePortalSelector
from apps.professional_network.services.portal_services import ServicePortalService
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Q
from django.shortcuts import get_object_or_404, redirect, render

from apps.common.location_service import LocationCoverageService
from apps.marketing_leads.push_notifications.models.notification_profile import PushNotificationProfile
from apps.professional_network.enquiries.models.enquiry import SkillEnquiry
from apps.professional_network.profiles.models.availability import ProviderAvailability
from apps.professional_network.profiles.models.skill_profile import ProfessionalProfile, SERVICE_SCOPE_CHOICES
from apps.professional_network.ratings.models.review import SkillRating
from apps.professional_network.service_categries.models.service_categries_model import ServiceCategory
from apps.users.executives.models import ExecutiveProfile
from apps.users.superusers.services.role_request_service import get_user_current_role


def _can_approve_services(user) -> bool:
    if user.is_superuser:
        return True
    if get_user_current_role(user) == "executive":
        return ServicePortalSelector.is_network_executive(user)
    return False


@login_required
def service_directory_view(request):
    """IndiaMART-style Service-Only Marketplace filtered by category, verified badge, and 7 scopes + online."""
    search_query = request.GET.get("q", "").strip()
    category_id = request.GET.get("category") or None
    verified_only = request.GET.get("verified") == "1"
    pincode = request.GET.get("pincode", "").strip() or None
    taluk = request.GET.get("taluk", "").strip() or None
    district = request.GET.get("district", "").strip() or None
    state = request.GET.get("state", "").strip() or None
    online_only = request.GET.get("online") == "1"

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
        avail = getattr(prof, "availability", None)
        provider_cards.append({
            "profile": prof,
            "avg_stars": round(avg_stars, 1),
            "rating_count": rating_count,
            "availability": avail,
        })

    categories = ServicePortalSelector.get_active_service_categories()
    return render(request, "professional_network/service_directory.html", {
        "provider_cards": provider_cards,
        "categories": categories,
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


@login_required
def service_provider_detail_view(request, pk):
    """Service Provider detail page with Enquiry submission, Star Ratings, and Location Check."""
    prof = ServicePortalSelector.get_profile_detail(pk)
    can_approve = _can_approve_services(request.user)
    if prof.approval_status != "approved" and prof.user_id != request.user.id and not can_approve:
        messages.error(request, "This service profile is awaiting approval.")
        return redirect("professional_network:service_directory")

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "send_enquiry":
            msg = request.POST.get("message", "").strip()
            if msg:
                ServicePortalService.send_enquiry(request.user, prof, msg, request.POST.get("booking_date") or None, request.POST.get("booking_slot", "").strip())
                messages.success(request, "Your service enquiry has been sent!")

        elif action == "buyer_enquiry_action":
            ServicePortalService.update_buyer_enquiry_status(request.user, request.POST.get("enquiry_id"), request.POST.get("new_status"))
            messages.success(request, "Enquiry / Booking status updated.")

        elif action == "submit_rating":
            enquiry_id = request.POST.get("enquiry_id")
            stars = max(1, min(5, int(request.POST.get("stars") or 5)))
            feedback = request.POST.get("feedback", "").strip()
            if ServicePortalService.submit_rating(request.user, prof, enquiry_id, stars, feedback):
                messages.success(request, f"Thank you! {stars}-star rating submitted.")
            else:
                messages.error(request, "Send an enquiry first (or rating already submitted for this enquiry).")

        return redirect("professional_network:service_provider_detail", pk=prof.pk)

    ratings = prof.received_ratings.select_related("customer").order_by("-created_at")
    avg_stars = ratings.aggregate(avg=Avg("stars"))["avg"] or 0
    unrated_enquiries = ServicePortalSelector.get_unrated_enquiries(request.user, prof)

    return render(request, "professional_network/service_provider_detail.html", {
        "prof": prof,
        "ratings": ratings,
        "avg_stars": round(avg_stars, 1),
        "rating_count": ratings.count(),
        "unrated_enquiries": unrated_enquiries,
        "my_enquiries": ServicePortalSelector.get_buyer_enquiries_for_provider(request.user, prof),
    })


@login_required
def service_workspace_view(request):
    """
    Open to ALL users to register as a Service Provider (pending Superuser/Executive approval),
    manage Availability & Enquiries, and for Superuser/Executive to approve/verify providers.
    """
    can_approve = _can_approve_services(request.user)

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "create_service":
            skill_title = request.POST.get("skill_title", "").strip()
            category_id = request.POST.get("service_category_id") or None
            hsn_code = request.POST.get("hsn_service_code", "").strip()
            description = request.POST.get("description", "").strip()
            exp_years = max(0, int(request.POST.get("experience_years") or 0))
            starting_fee = request.POST.get("starting_fee") or 0
            city = request.POST.get("city", "").strip()
            pincode = request.POST.get("pincode", "").strip()
            scope = request.POST.get("delivery_scope", "district")
            raw_locs = request.POST.get("delivery_locations_text", "")
            locs = [loc.strip() for loc in raw_locs.split(",") if loc.strip()]

            if skill_title and description:
                prof = ServicePortalService.create_service_profile(
                    request.user, category_id, skill_title, hsn_code, description,
                    exp_years, starting_fee, city, pincode, scope, locs, request.user.is_superuser
                )
                messages.success(request, f"Service '{prof.skill_title}' submitted ({prof.get_approval_status_display()}).")

        elif action == "reply_enquiry":
            ServicePortalService.reply_to_enquiry(
                request.user,
                request.POST.get("enquiry_id"),
                request.POST.get("quoted_price") or None,
                request.POST.get("provider_reply", "").strip(),
                request.POST.get("booking_status", "quoted"),
            )
            messages.success(request, "Quote / Slot reply sent to buyer.")

        elif action == "update_availability":
            prof = ServicePortalSelector.get_profile_detail(request.POST.get("profile_id"))
            ServicePortalService.toggle_availability(
                request.user, prof.pk, bool(request.POST.get("is_available")),
                bool(request.POST.get("is_on_leave")), request.POST.get("working_hours", "9:00 AM - 6:00 PM").strip()
            )
            messages.success(request, f"Availability updated for '{prof.skill_title}'.")

        elif action == "moderate_provider" and can_approve:
            new_status = request.POST.get("approval_status")
            if new_status in {"approved", "rejected", "pending"}:
                prof = ServicePortalService.moderate_service(request.POST.get("profile_id"), new_status)
                messages.success(request, f"Service '{prof.skill_title}' marked {new_status}.")

        elif action == "toggle_verified" and can_approve:
            prof = get_object_or_404(ProfessionalProfile, pk=request.POST.get("profile_id"))
            prof.is_verified = not prof.is_verified
            prof.save(update_fields=["is_verified"])
            messages.info(request, f"Verified badge updated for '{prof.skill_title}'.")

        return redirect("professional_network:service_workspace")

    my_services, received_enquiries, all_services = ServicePortalSelector.get_workspace_data(request.user, can_approve)

    return render(request, "professional_network/service_workspace.html", {
        "can_approve": can_approve,
        "my_services": my_services,
        "received_enquiries": received_enquiries,
        "all_services": all_services,
        "categories": ServicePortalSelector.get_active_service_categories(),
        "geo_scopes": SERVICE_SCOPE_CHOICES,
    })