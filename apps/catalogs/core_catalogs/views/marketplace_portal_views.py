import uuid
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.files.storage import default_storage
from django.db import IntegrityError
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from apps.catalogs.bundles_kits.models.bundle_kit_profile import BundleKitProfile
from apps.catalogs.categories.models.category_profile import CategoryProfile
from apps.catalogs.core_catalogs.forms.core_catalog_forms import CoreCatalogForm
from apps.catalogs.core_catalogs.models.core_catalog_models import CoreCatalogProfile
from apps.catalogs.core_catalogs.selectors.catalogue_portal_selectors import CataloguePortalSelector
from apps.catalogs.core_catalogs.selectors.core_catalog_selectors import CoreCatalogSelector
from apps.catalogs.core_catalogs.services.ai_catalogue_analyzer import analyze_catalogue_input
from apps.catalogs.core_catalogs.services.catalogue_portal_service import CataloguePortalService
from apps.catalogs.core_catalogs.services.delivery_coverage_service import CatalogueDeliveryCoverageService
from apps.catalogs.core_catalogs.services.india_locations import INDIA_STATE_DISTRICTS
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

    assigned_owner_ids = set()
    if current_role == "member":
        mp = getattr(request.user, "member_profile", None)
        if mp and getattr(mp, "assigned_seller", None) and mp.assigned_seller.user_id:
            assigned_owner_ids.add(mp.assigned_seller.user_id)
    elif current_role == "executive":
        assigned_owner_ids.update(CataloguePortalSelector.get_executive_assigned_seller_ids(request.user))

    wishlisted_ids = CataloguePortalSelector.get_user_wishlisted_ids(request.user)
    has_loc = any([pincode, taluk, district, state])
    tier1_assigned, tier2_local, tier3_explore = [], [], []

    for cat in all_matching_qs.order_by("-id"):
        supplier_role = get_user_current_role(cat.owner).title() if cat.owner else "Platform"
        is_assigned = cat.owner_id in assigned_owner_ids
        is_local = True if not has_loc else CatalogueDeliveryCoverageService.is_deliverable_to(cat, pincode=pincode, taluk=taluk, district=district, state=state)
        mrp = float(cat.mrp_price or 0)
        pricing = CataloguePricingCalculatorService.calculate_price_breakdown(cat, quantity=cat.min_order_quantity or 1)
        final_p = float(pricing.get("final_total") or 0)
        discount_pct = int(round(((mrp - final_p) / mrp) * 100)) if mrp > final_p > 0 else 0
        avg_r, rev_cnt = CataloguePortalSelector.get_catalogue_review_stats(cat)
        card = {
            "catalogue": cat, "supplier_role": supplier_role, "is_assigned": is_assigned, "is_local": is_local,
            "is_wishlisted": cat.id in wishlisted_ids, "pricing": pricing, "discount_pct": discount_pct,
            "avg_rating": avg_r, "review_count": rev_cnt,
        }
        if is_assigned and is_local:
            tier1_assigned.append(card)
        elif is_local:
            tier2_local.append(card)
        else:
            tier3_explore.append(card)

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
        "filters": {"channel": trade_channel, "category": category_id, "q": search_query, "pincode": pincode or "", "taluk": taluk or "", "district": district or "", "state": state or ""},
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
