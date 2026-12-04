from apps.catalogs.core_catalogs.selectors.catalogue_portal_selectors import CataloguePortalSelector
from apps.catalogs.core_catalogs.services.delivery_coverage_service import CatalogueDeliveryCoverageService
from apps.catalogs.core_catalogs.services.pricing_calculator_service import CataloguePricingCalculatorService
from apps.users.superusers.services.role_request_service import get_user_current_role


def build_marketplace_tiers(all_matching_qs, assigned_owner_ids, wishlisted_ids, pincode=None, taluk=None, district=None, state=None):
    has_loc = any([pincode, taluk, district, state])
    tier1_assigned, tier2_local, tier3_explore = [], [], []

    for cat in all_matching_qs.order_by("-id"):
        supplier_role = get_user_current_role(cat.owner).title() if cat.owner else "Platform"
        is_assigned = cat.owner_id in assigned_owner_ids
        is_local = True if not has_loc else CatalogueDeliveryCoverageService.is_deliverable_to(
            cat, pincode=pincode, taluk=taluk, district=district, state=state
        )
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

    return tier1_assigned, tier2_local, tier3_explore


def build_service_tiers(service_qs, assigned_owner_ids, pincode=None, district=None):
    has_loc = bool(pincode or district)
    t1, t2, t3 = [], [], []
    for srv in service_qs:
        is_assigned = srv.user_id in assigned_owner_ids
        locs = [str(x).strip() for x in (srv.delivery_locations or [])]
        is_local = (not has_loc) or (srv.delivery_scope == "all_india") or (
            pincode and ((srv.pincode or "").strip() == pincode or pincode in locs)
        ) or (district and (srv.city or "").strip().lower() == district.strip().lower())
        card = {"service": srv, "is_assigned": is_assigned, "is_local": is_local}
        if is_assigned and is_local:
            t1.append(card)
        elif is_local:
            t2.append(card)
        else:
            t3.append(card)
    return t1, t2, t3
