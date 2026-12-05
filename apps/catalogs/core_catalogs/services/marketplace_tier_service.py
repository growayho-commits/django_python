from datetime import date

from apps.catalogs.core_catalogs.selectors.catalogue_portal_selectors import CataloguePortalSelector
from apps.catalogs.core_catalogs.services.delivery_coverage_service import CatalogueDeliveryCoverageService
from apps.catalogs.core_catalogs.services.pricing_calculator_service import CataloguePricingCalculatorService
from apps.users.superusers.models.business_profile import BusinessSchedule
from apps.users.superusers.services.role_request_service import get_user_current_role


def _get_schedule_badge(schedule_obj, is_business=False):
    if not schedule_obj or getattr(schedule_obj, "approval_status", "") != "approved":
        return None
    today = date.today()
    today_str = today.isoformat()
    leave_from = getattr(schedule_obj, "leave_from", None)
    leave_to = getattr(schedule_obj, "leave_to", None)
    in_leave_range = bool(leave_from and leave_to and leave_from <= today <= leave_to)
    if getattr(schedule_obj, "is_on_leave", False) or in_leave_range:
        reason = getattr(schedule_obj, "leave_reason", "") or "Back Soon"
        return {"label": f"On Leave ({reason})", "tone": "rose", "notice": getattr(schedule_obj, "auto_reply_notice", "")}
    holidays = [str(h) for h in (getattr(schedule_obj, "holiday_list", None) or [])]
    if any(today_str in h for h in holidays):
        return {"label": "On Holiday Today", "tone": "amber", "notice": getattr(schedule_obj, "auto_reply_notice", "")}
    if getattr(schedule_obj, "is_emergency_24x7", False):
        return {"label": "24x7 Available", "tone": "emerald", "notice": ""}
    cutoff = getattr(schedule_obj, "dispatch_cutoff_time" if is_business else "cutoff_time", "")
    if cutoff:
        return {"label": f"Cutoff: {cutoff}", "tone": "emerald", "notice": ""}
    hours = getattr(schedule_obj, "working_hours", "")
    if hours:
        return {"label": hours, "tone": "slate", "notice": ""}
    return None


def build_marketplace_tiers(all_matching_qs, assigned_owner_ids, wishlisted_ids, pincode=None, taluk=None, district=None, state=None):
    has_loc = any([pincode, taluk, district, state])
    tier1_assigned, tier2_local, tier3_explore = [], [], []
    owner_ids = list({cat.owner_id for cat in all_matching_qs if cat.owner_id})
    sched_map = {
        s.user_id: s for s in BusinessSchedule.objects.filter(user_id__in=owner_ids, approval_status="approved")
    }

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
            "schedule_badge": _get_schedule_badge(sched_map.get(cat.owner_id), is_business=True),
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
    for srv in service_qs.select_related("availability"):
        is_assigned = srv.user_id in assigned_owner_ids
        locs = [str(x).strip() for x in (srv.delivery_locations or [])]
        is_local = (not has_loc) or (srv.delivery_scope == "all_india") or (
            pincode and ((srv.pincode or "").strip() == pincode or pincode in locs)
        ) or (district and (srv.city or "").strip().lower() == district.strip().lower())
        avail = getattr(srv, "availability", None)
        card = {
            "service": srv, "is_assigned": is_assigned, "is_local": is_local,
            "schedule_badge": _get_schedule_badge(avail, is_business=False),
        }
        if is_assigned and is_local:
            t1.append(card)
        elif is_local:
            t2.append(card)
        else:
            t3.append(card)
    return t1, t2, t3
