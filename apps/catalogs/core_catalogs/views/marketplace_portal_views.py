from apps.catalogs.core_catalogs.services.delivery_coverage_service import get_seller_tax_summary
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from apps.catalogs.attributes.models.attribute_profile import AttributeProfile
from apps.catalogs.bundles_kits.models.bundle_kit_profile import BundleKitProfile
from apps.catalogs.catalog_statuses.models.catalog_status_profile import CatalogStatusProfile
from apps.catalogs.core_catalogs.models.core_catalog_models import CoreCatalogProfile
from apps.catalogs.core_catalogs.selectors.catalogue_portal_selectors import CataloguePortalSelector
from apps.catalogs.core_catalogs.selectors.core_catalog_selectors import CoreCatalogSelector
from apps.catalogs.core_catalogs.services.marketplace_tier_service import build_marketplace_tiers, build_service_tiers
from apps.catalogs.core_catalogs.services.pricing_calculator_service import CataloguePricingCalculatorService
from apps.catalogs.pricing_extras.models.pricing_extra_profile import PricingExtraProfile
from apps.catalogs.search_filters.models.search_filter_profile import SearchFilterProfile
from apps.common.location_service import LocationCoverageService
from apps.professional_network.selectors.portal_selectors import ServicePortalSelector
from apps.users.superusers.services.role_request_service import get_user_current_role

from .workspace_portal_views import _can_manage_commissions


def _supplier_badge(owner):
    if not owner:
        return "Verified Supplier"
    mp = getattr(owner, "merchants_profile", None)
    if mp:
        return mp.get_merchant_type_display()
    sp = getattr(owner, "seller_profile", None)
    if sp:
        return sp.get_seller_type_display()
    return get_user_current_role(owner).title()


def _enrich_cards(cards):
    from decimal import Decimal, ROUND_HALF_UP
    for c in cards:
        cat = c.get("catalogue")
        if cat:
            c["supplier_badge"] = _supplier_badge(cat.owner)
            moq = max(1, int(cat.min_order_quantity or 1))
            c["moq_qty"] = moq
            pricing = c.get("pricing") or {}
            raw_total = pricing.get("final_total")
            if raw_total is not None:
                try:
                    total_dec = Decimal(str(raw_total))
                    unit_dec = (total_dec / Decimal(moq)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                except Exception:
                    total_dec = Decimal("0.00")
                    unit_dec = Decimal(str(cat.base_price or "0.00"))
            else:
                unit_dec = Decimal(str(cat.base_price or "0.00"))
                total_dec = (unit_dec * Decimal(moq)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            c["unit_price"] = unit_dec
            c["moq_total"] = total_dec.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            mrp_dec = Decimal(str(cat.mrp_price or "0.00"))
            if mrp_dec > 0 and mrp_dec > unit_dec:
                c["show_mrp"] = True
                c["discount_pct"] = int(((mrp_dec - unit_dec) / mrp_dec) * 100)
            else:
                c["show_mrp"] = False
                c["discount_pct"] = 0
    return cards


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
    sort_by = request.GET.get("sort", "tier").strip().lower()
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

    srv_qs = ServicePortalSelector.search_approved_profiles(search_query)
    if request.user.is_authenticated and not request.user.is_superuser:
        srv_qs = srv_qs.exclude(user=request.user)
    srv_t1, srv_t2, srv_t3 = build_service_tiers(srv_qs, assigned_owner_ids, pincode=pincode, district=district)
    wishlisted_ids = CataloguePortalSelector.get_user_wishlisted_ids(request.user)
    tier1_assigned, tier2_local, tier3_explore = build_marketplace_tiers(
        all_matching_qs, assigned_owner_ids, wishlisted_ids, pincode=pincode, taluk=taluk, district=district, state=state
    )
    if min_rating:
        tier1_assigned = [c for c in tier1_assigned if (c.get("avg_rating") or 5.0) >= 4.0]
        tier2_local = [c for c in tier2_local if (c.get("avg_rating") or 5.0) >= 4.0]
        tier3_explore = [c for c in tier3_explore if (c.get("avg_rating") or 5.0) >= 4.0]

    for grp in (tier1_assigned, tier2_local, tier3_explore):
        _enrich_cards(grp)
        if sort_by == "price_low":
            grp.sort(key=lambda x: float(x["catalogue"].base_price or 0))
        elif sort_by == "price_high":
            grp.sort(key=lambda x: float(x["catalogue"].base_price or 0), reverse=True)
        elif sort_by == "rating":
            grp.sort(key=lambda x: float(x.get("avg_rating") or 0), reverse=True)

    active_campaigns, active_coupons = CataloguePortalSelector.get_active_campaigns_and_coupons()
    bundles = list(BundleKitProfile.objects.filter(is_active=True).prefetch_related("catalogues").order_by("-id")[:4])
    search_filters = list(SearchFilterProfile.objects.filter(is_active=True).order_by("id")[:8])
    catalog_statuses = list(CatalogStatusProfile.objects.all().order_by("id")[:6])
    session_cart = request.session.get("hm_cart", {})
    cart_count = sum(item.get("quantity", 0) for item in session_cart.values())

    return render(request, "catalogs/catalogue_marketplace.html", {
        "current_role": current_role,
        "catalogue_cards": tier1_assigned + tier2_local + tier3_explore,
        "tier1_assigned": tier1_assigned,
        "tier2_local": tier2_local,
        "tier3_explore": tier3_explore,
        "service_tier1": srv_t1,
        "service_tier2": srv_t2,
        "service_tier3": srv_t3,
        "service_cards": srv_t1 + srv_t2 + srv_t3,
        "categories": CataloguePortalSelector.get_active_categories(50),
        "quick_categories": CataloguePortalSelector.get_quick_categories(12),
        "active_campaigns": active_campaigns,
        "active_coupons": active_coupons,
        "bundles": bundles,
        "search_filters": search_filters,
        "catalog_statuses": catalog_statuses,
        "cart_count": cart_count,
        "wishlisted_count": len(wishlisted_ids),
        "active_address_label": active_address_label,
        "filter_open": any([request.GET.get("category"), request.GET.get("pincode"), request.GET.get("taluk"), request.GET.get("district"), request.GET.get("state")]),
        "filters": {"min_rating": min_rating, "sample": sample_only, "fast": fast_dispatch, "sort": sort_by, "channel": trade_channel, "category": category_id, "q": search_query, "pincode": pincode or "", "taluk": taluk or "", "district": district or "", "state": state or ""},
    })


def _normalize_key_features(raw):
    import json, re
    if not raw:
        return []
    if isinstance(raw, (list, tuple)):
        return [str(x).strip() for x in raw if str(x).strip()]
    s = str(raw).strip()
    if s.startswith("["):
        try:
            arr = json.loads(s)
            if isinstance(arr, list):
                return [str(x).strip() for x in arr if str(x).strip()]
        except Exception:
            pass
    parts = [p.strip(" •-*\t") for p in re.split(r"[\r\n]+|\s*[•|]\s*", s) if p.strip(" •-*\t")]
    return parts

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
    _, active_coupons = CataloguePortalSelector.get_active_campaigns_and_coupons()
    pricing_extra = PricingExtraProfile.objects.filter(catalogue=catalogue, is_active=True).first()
    bundles = list(BundleKitProfile.objects.filter(catalogues=catalogue, is_active=True).prefetch_related("catalogues")[:4])
    attributes = list(AttributeProfile.objects.filter(category=catalogue.category)[:10]) if catalogue.category_id else []

    from django.db.models import Q
    authorized_services = list(
        ServicePortalSelector.get_approved_profiles().filter(
            Q(is_brand_authorized=True) | Q(service_category__name__icontains="Authorized Service")
        )[:3]
    ) if catalogue.requires_installation_service else []
    tax_summary = get_seller_tax_summary(catalogue.owner)
    return render(request, "catalogs/catalogue_detail.html", {
        "authorized_services": authorized_services,
        "tax_summary": tax_summary,
        "catalogue": catalogue,
        "supplier_role": _supplier_badge(catalogue.owner),
        "selected_qty": selected_qty,
        "breakdown": CataloguePricingCalculatorService.calculate_price_breakdown(catalogue, quantity=selected_qty),
        "tiers": list(catalogue.pricing_tiers.all().order_by("min_quantity")),
        "pricing_extra": pricing_extra,
        "bundles": bundles,
        "attributes": attributes,
        "active_coupons": active_coupons,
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


@login_required
def marketplace_autocomplete_api(request):
    q = (request.GET.get("q") or "").strip()
    pincode = (request.GET.get("pincode") or "").strip() or None
    if len(q) < 2:
        return JsonResponse({"suggestions": []})
    assigned = set()
    mp = getattr(request.user, "member_profile", None)
    if mp and getattr(mp, "assigned_seller", None) and mp.assigned_seller.user_id:
        assigned.add(mp.assigned_seller.user_id)
    cat_qs = CoreCatalogSelector.get_approved_marketplace_catalogues(search_query=q)[:10]
    c1, c2, c3 = build_marketplace_tiers(cat_qs, assigned, set(), pincode=pincode)
    s1, s2, s3 = build_service_tiers(ServicePortalSelector.search_approved_profiles(q)[:10], assigned, pincode=pincode)
    out = []
    for t, grp in ((1, c1), (2, c2), (3, c3)):
        for c in grp[:3]:
            o = c["catalogue"]
            out.append({"kind": "Catalogue", "id": o.id, "title": o.name, "sub": o.brand_name or "Catalogue", "tier": t, "url": f"/api/v1/catalogs/core_catalogs/marketplace/{o.id}/"})
    for t, grp in ((1, s1), (2, s2), (3, s3)):
        for c in grp[:3]:
            o = c["service"]
            out.append({"kind": "Service", "title": o.skill_title, "sub": o.service_category.name if o.service_category else "Service", "tier": t, "url": f"/api/v1/professional_network/portal/provider/{o.id}/"})
    out.sort(key=lambda x: x["tier"])
    return JsonResponse({"suggestions": out[:8]})
