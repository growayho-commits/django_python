from apps.users.superusers.selectors.portal_selectors import SuperuserPortalSelector
from apps.users.superusers.services.network_tree_service import _serialize_user_node
from apps.users.superusers.services.role_request_service import get_user_current_role


def _enrich_node(node, user, profile_id=None, is_unassigned=False, parent_id="", activities=None):
    node["user_id"] = user.id
    node["profile_id"] = profile_id or ""
    node["is_unassigned"] = is_unassigned
    node["assigned_parent_id"] = parent_id or ""
    node["activities"] = ",".join(activities or [])
    return node


def _build_superuser_tree(current_user):
    executives = [p for p in SuperuserPortalSelector.get_executives_ordered() if get_user_current_role(p.user) == "executive"]
    all_sellers = [p for p in SuperuserPortalSelector.get_sellers_with_exec() if get_user_current_role(p.user) == "seller"]
    all_merchants = [p for p in SuperuserPortalSelector.get_merchants_with_exec() if get_user_current_role(p.user) == "merchant"]
    all_members = [p for p in SuperuserPortalSelector.get_active_members_with_seller() if get_user_current_role(p.user) == "member"]

    exec_map = {ep.id: ep for ep in executives}
    seller_map = {sp.id: sp for sp in all_sellers}
    nodes_by_uid = {}
    unassigned_items = []

    root = _enrich_node(_serialize_user_node(current_user, "superuser", "Platform Owner", children=[]), current_user)
    nodes_by_uid[current_user.id] = root

    for ep in executives:
        acts = getattr(ep, "assigned_activities", []) or []
        node = _enrich_node(
            _serialize_user_node(ep.user, "executive", f"Depts: {', '.join(acts) or 'None'}", children=[]),
            ep.user, ep.id, False, current_user.id, acts,
        )
        nodes_by_uid[ep.user.id] = node
        root["children"].append(node)

    for sp in all_sellers:
        has_exec = sp.assigned_executive_id and sp.assigned_executive_id in exec_map
        node = _enrich_node(
            _serialize_user_node(sp.user, "seller", f"Store: {sp.store_name or 'N/A'}", children=[]),
            sp.user, sp.id, not has_exec, sp.assigned_executive_id if has_exec else "",
        )
        nodes_by_uid[sp.user.id] = node
        if has_exec:
            nodes_by_uid[exec_map[sp.assigned_executive_id].user.id]["children"].append(node)
        else:
            unassigned_items.append((sp.user, node))

    for mrp in all_merchants:
        has_exec = mrp.assigned_executive_id and mrp.assigned_executive_id in exec_map
        node = _enrich_node(
            _serialize_user_node(mrp.user, "merchant", f"Business: {mrp.business_name or 'N/A'}", children=[]),
            mrp.user, mrp.id, not has_exec, mrp.assigned_executive_id if has_exec else "",
        )
        nodes_by_uid[mrp.user.id] = node
        if has_exec:
            nodes_by_uid[exec_map[mrp.assigned_executive_id].user.id]["children"].append(node)
        else:
            unassigned_items.append((mrp.user, node))

    for mp in all_members:
        has_seller = mp.assigned_seller_id and mp.assigned_seller_id in seller_map
        node = _enrich_node(
            _serialize_user_node(mp.user, "member", f"Tier: {mp.get_membership_tier_display()}", children=[]),
            mp.user, mp.id, not has_seller, mp.assigned_seller_id if has_seller else "",
        )
        nodes_by_uid[mp.user.id] = node
        if has_seller:
            nodes_by_uid[seller_map[mp.assigned_seller_id].user.id]["children"].append(node)
        else:
            unassigned_items.append((mp.user, node))

    for usr, node in unassigned_items:
        ref_id = getattr(usr, "referred_by_id", None)
        parent = nodes_by_uid.get(ref_id) if ref_id and ref_id != usr.id else None
        (parent or root)["children"].append(node)

    return [root], None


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
