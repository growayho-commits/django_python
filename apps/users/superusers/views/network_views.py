from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.urls import reverse

from apps.users.superusers.selectors.portal_selectors import SuperuserPortalSelector
from apps.users.superusers.services.network_tree_builder import build_network_tree_data
from apps.users.superusers.services.network_tree_service import _ensure_user_referral_code, _serialize_user_node
from apps.users.superusers.services.role_request_service import get_user_current_role


@login_required
def network_tree_view(request):
    """Centralized Role-Based Org-Chart Tree & Referral Network view."""
    current_user = request.user
    current_role = (get_user_current_role(current_user) or "member").lower()
    tree_roots, upward_user = build_network_tree_data(current_user, current_role)
    referred_users = [_serialize_user_node(u) for u in SuperuserPortalSelector.get_referred_users(current_user)]
    referral_code = _ensure_user_referral_code(current_user)
    referral_link = (
        request.build_absolute_uri(f"{reverse('common:register')}?ref={referral_code}")
        if referral_code else ""
    )
    return render(request, "superusers/network_tree.html", {
        "current_role": current_role,
        "upward_user": upward_user,
        "tree_roots": tree_roots,
        "referred_users": referred_users,
        "referral_code": referral_code,
        "referral_link": referral_link,
    })
