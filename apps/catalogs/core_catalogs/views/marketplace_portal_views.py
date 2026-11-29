from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from apps.catalogs.core_catalogs.models.core_catalog_models import CoreCatalogProfile
from apps.catalogs.core_catalogs.selectors.catalogue_portal_selectors import CataloguePortalSelector
from apps.catalogs.core_catalogs.selectors.core_catalog_selectors import CoreCatalogSelector
from apps.catalogs.core_catalogs.services.marketplace_tier_service import build_marketplace_tiers
from apps.catalogs.core_catalogs.services.pricing_calculator_service import CataloguePricingCalculatorService
from apps.common.location_service import LocationCoverageService
from apps.users.superusers.services.role_request_service import get_user_current_role

from .workspace_portal_views import _can_manage_commissions


@login_required
def catalogue_marketplace_view(request):
    current_role = "superuser" if request.user.is_superuser else (get_user_current_role(request.user) or "member").lower()
    if current_role in ("member", "executive"):
        trade_channel = "b2c"
    else:
        default_channel = "b2b" if current_role == "seller" else "all"
        trade_channel = request.GET.get("channel", default_channel).strip().lower()

    category_id = request.GET.get("category") or None
    search_query = request.GET.get("q", "").strip()
    min_rating = request.GET.get("min_rating") == "4"
    sample_only = request.GET.get("sample") == "1"
    fast_dispatch = request.GET.get("fast") == "1"
    pincode = request.GET.get("pincode", "").strip() or None
    taluk = request.GET.get("taluk", "").strip() or None
    district = request.GET.get("district", "").strip() or None
    state = request.GET.get("state", "").strip() or None

    active_address_label = ""
    if current_role == "member" and not any([pincode, taluk, district, state]):
        addr = CataloguePortalSelector.get_member_default_address(request.user)
        if addr:
            pincode, district, state = addr.pincode or None, addr.city or None, addr.state or None
            active_address_label = f"{addr.city} - {addr.pincode}" if addr.pincode else addr.city

    if not any([pincode, taluk, district, state]):
        cookie_pin = (request.COOKIES.get("hm_pincode") or "").strip()
        if cookie_pin.isdigit() and len(cookie_pin) == 6:
            pincode = cookie_pin
            active_address_label = f"Pincode {cookie_pin}"

    all_matching_qs = CoreCatalogSelector.get_approved_marketplace_catalogues(
        category_id=category_id, search_query=search_query, trade_channel=trade_channel if trade_channel in {"b2b", "b2c"} else None
    )
    if request.user.is_authenticated and not request.user.is_superuser:
        all_matching_qs = all_matching_qs.exclude(owner=request.user)
    if sample_only:
        all_matching_qs = all_matching_qs.filter(sample_available=True)
    if fast_dispatch:
        all_matching_qs = all_matching_qs.filter(lead_time_days__lte=2)

    assigned_owner_ids = set()
    if current_role == "member":
        mp = getattr(request.user, "member_profile", None)
        if mp and getattr(mp, "assigned_seller", None) and mp.assigned_seller.user_id:
            assigned_owner_ids.add(mp.assigned_seller.user_id)
    elif current_role == "executive":
        assigned_owner_ids.update(CataloguePortalSelector.get_executive_assigned_seller_ids(request.user))

    wishlisted_ids = CataloguePortalSelector.get_user_wishlisted_ids(request.user)
    tier1_assigned, tier2_local, tier3_explore = build_marketplace_tiers(
        all_matching_qs, assigned_owner_ids, wishlisted_ids, pincode=pincode, taluk=taluk, district=district, state=state
    )
    if min_rating:
        tier1_assigned = [c for c in tier1_assigned if (c.get("avg_rating") or 5.0) >= 4.0]
        tier2_local = [c for c in tier2_local if (c.get("avg_rating") or 5.0) >= 4.0]
        tier3_explore = [c for c in tier3_explore if (c.get("avg_rating") or 5.0) >= 4.0]
    active_campaigns, active_coupons = CataloguePortalSelector.get_active_campaigns_and_coupons()
    session_cart = request.session.get("hm_cart", {})
    cart_count = sum(item.get("quantity", 0) for item in session_cart.values())

    return render(request, "catalogs/catalogue_marketplace.html", {
        "current_role": current_role,
        "catalogue_cards": tier1_assigned + tier2_local + tier3_explore,
        "tier1_assigned": tier1_assigned,
        "tier2_local": tier2_local,
        "tier3_explore": tier3_explore,
        "categories": CataloguePortalSelector.get_active_categories(50),
        "quick_categories": CataloguePortalSelector.get_quick_categories(12),
        "active_campaigns": active_campaigns,
        "active_coupons": active_coupons,
        "cart_count": cart_count,
        "wishlisted_count": len(wishlisted_ids),
        "active_address_label": active_address_label,
        "filter_open": any([request.GET.get("category"), request.GET.get("pincode"), request.GET.get("taluk"), request.GET.get("district"), request.GET.get("state")]),
        "filters": {"min_rating": min_rating, "sample": sample_only, "fast": fast_dispatch, "channel": trade_channel, "category": category_id, "q": search_query, "pincode": pincode or "", "taluk": taluk or "", "district": district or "", "state": state or ""},
    })


def catalogue_detail_view(request, pk):
    catalogue = get_object_or_404(CoreCatalogProfile, pk=pk)
    is_auth = request.user.is_authenticated
    if catalogue.approval_status != "approved" and (not is_auth or (catalogue.owner_id != request.user.id and not _can_manage_commissions(request.user))):
        messages.error(request, "This catalogue is not yet approved for marketplace viewing.")
        return redirect("catalogs:core_catalogs:catalogue_marketplace" if is_auth else "/")

    min_qty = catalogue.min_order_quantity or 1
    try:
        selected_qty = max(min_qty, int(request.GET.get("qty", min_qty) or min_qty))
    except ValueError:
        selected_qty = min_qty

    check_pincode = request.GET.get("check_pincode", "").strip() or None
    check_taluk = request.GET.get("check_taluk", "").strip() or None
    check_district = request.GET.get("check_district", "").strip() or None
    check_state = request.GET.get("check_state", "").strip() or None
    delivery_checked = any([check_pincode, check_taluk, check_district, check_state])
    is_deliverable = LocationCoverageService.is_location_covered(
        scope=catalogue.delivery_scope, locations=catalogue.delivery_locations,
        pincode=check_pincode, taluk=check_taluk, district=check_district, state=check_state,
    ) if delivery_checked else None

    avg_rating, review_count = CataloguePortalSelector.get_catalogue_review_stats(catalogue)
    return render(request, "catalogs/catalogue_detail.html", {
        "catalogue": catalogue,
        "supplier_role": get_user_current_role(catalogue.owner).title() if catalogue.owner else "Platform",
        "selected_qty": selected_qty,
        "breakdown": CataloguePricingCalculatorService.calculate_price_breakdown(catalogue, quantity=selected_qty),
        "tiers": list(catalogue.pricing_tiers.all().order_by("min_quantity")),
        "variants": CataloguePortalSelector.get_related_records(catalogue, "variant"),
        "medias": CataloguePortalSelector.get_related_records(catalogue, "media"),
        "specifications": CataloguePortalSelector.get_related_records(catalogue, "specification"),
        "inventories": CataloguePortalSelector.get_related_records(catalogue, "inventory"),
        "reviews": CataloguePortalSelector.get_approved_reviews(catalogue),
        "avg_rating": avg_rating,
        "review_count": review_count,
        "is_wishlisted": CataloguePortalSelector.is_wishlisted(request.user, catalogue),
        "delivery_checked": delivery_checked,
        "is_deliverable": is_deliverable,
        "check_location": {"pincode": check_pincode or "", "taluk": check_taluk or "", "district": check_district or "", "state": check_state or ""},
    })
