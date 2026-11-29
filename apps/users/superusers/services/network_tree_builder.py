from apps.users.superusers.selectors.portal_selectors import SuperuserPortalSelector
from apps.users.superusers.services.network_tree_service import _serialize_user_node
from apps.users.superusers.services.role_request_service import get_user_current_role


def _build_superuser_tree(current_user):
    executives = [p for p in SuperuserPortalSelector.get_executives_ordered() if get_user_current_role(p.user) == "executive"]
    all_sellers = [p for p in SuperuserPortalSelector.get_sellers_with_exec() if get_user_current_role(p.user) == "seller"]
    all_merchants = [p for p in SuperuserPortalSelector.get_merchants_with_exec() if get_user_current_role(p.user) == "merchant"]
    all_members = [p for p in SuperuserPortalSelector.get_active_members_with_seller() if get_user_current_role(p.user) == "member"]

    exec_children = {ep.id: [] for ep in executives}
    seller_children = {sp.id: [] for sp in all_sellers}
    unassigned_members = []

    for mp in all_members:
        node = _serialize_user_node(mp.user, "member", f"Tier: {mp.get_membership_tier_display()}")
        if mp.assigned_seller_id and mp.assigned_seller_id in seller_children:
            seller_children[mp.assigned_seller_id].append(node)
        else:
            unassigned_members.append(node)

    unassigned_sellers = []
    for sp in all_sellers:
        node = _serialize_user_node(sp.user, "seller", f"Store: {sp.store_name or 'N/A'}", children=seller_children.get(sp.id, []))
        if sp.assigned_executive_id and sp.assigned_executive_id in exec_children:
            exec_children[sp.assigned_executive_id].append(node)
        else:
            unassigned_sellers.append(node)

    unassigned_merchants = []
    for mrp in all_merchants:
        node = _serialize_user_node(mrp.user, "merchant", f"Business: {mrp.business_name or 'N/A'}")
        if mrp.assigned_executive_id and mrp.assigned_executive_id in exec_children:
            exec_children[mrp.assigned_executive_id].append(node)
        else:
            unassigned_merchants.append(node)

    exec_nodes = [
        _serialize_user_node(
            ep.user, "executive",
            f"Departments: {', '.join(getattr(ep, 'assigned_activities', []) or []) or 'No activities'}",
            children=exec_children.get(ep.id, []),
        )
        for ep in executives
    ]
    root_children = exec_nodes + unassigned_sellers + unassigned_merchants + unassigned_members
    return [_serialize_user_node(current_user, "superuser", "Platform Owner", children=root_children)], None


def _build_executive_tree(current_user):
    owner = SuperuserPortalSelector.get_platform_owner()
    upward = _serialize_user_node(owner, "superuser", "Platform Owner") if owner else None
    exec_profile = SuperuserPortalSelector.get_executive_profile(current_user)
    sellers = SuperuserPortalSelector.get_exec_assigned_sellers(exec_profile) if exec_profile else []
    merchants = SuperuserPortalSelector.get_exec_assigned_merchants(exec_profile) if exec_profile else []

    seller_nodes = []
    for sp in sellers:
        members = [_serialize_user_node(mp.user, "member", f"Tier: {mp.get_membership_tier_display()}") for mp in SuperuserPortalSelector.get_seller_assigned_members(sp)]
        seller_nodes.append(_serialize_user_node(sp.user, "seller", f"Store: {sp.store_name or 'N/A'}", children=members))

    merchant_nodes = [_serialize_user_node(mrp.user, "merchant", f"Business: {mrp.business_name or 'N/A'}") for mrp in merchants]
    activities = ", ".join(getattr(exec_profile, "assigned_activities", []) or []) or "No activities"
    roots = [_serialize_user_node(current_user, "executive", f"Departments: {activities}", children=seller_nodes + merchant_nodes)]
    return roots, upward


def build_network_tree_data(current_user, current_role: str):
    if current_role == "superuser" or current_user.is_superuser:
        return _build_superuser_tree(current_user)
    if current_role == "executive":
        return _build_executive_tree(current_user)
    if current_role == "seller":
        sp = SuperuserPortalSelector.get_seller_profile_with_exec(current_user)
        upward = _serialize_user_node(sp.assigned_executive.user, "executive", "Assigned Executive") if sp and sp.assigned_executive else None
        members = [_serialize_user_node(mp.user, "member", f"Tier: {mp.get_membership_tier_display()}") for mp in SuperuserPortalSelector.get_seller_assigned_members(sp)] if sp else []
        roots = [_serialize_user_node(current_user, "seller", f"Store: {getattr(sp, 'store_name', '') or 'N/A'}", children=members)]
        return roots, upward
    if current_role == "merchant":
        mrp = SuperuserPortalSelector.get_merchant_profile_with_exec(current_user)
        upward = _serialize_user_node(mrp.assigned_executive.user, "executive", "Assigned Executive") if mrp and mrp.assigned_executive else None
        return [], upward
    if current_role == "member":
        mp = SuperuserPortalSelector.get_member_profile_with_seller(current_user)
        upward = _serialize_user_node(mp.assigned_seller.user, "seller", "Assigned Seller") if mp and mp.assigned_seller else None
        return [], upward
    return [], None
