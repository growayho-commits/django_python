from apps.users.superusers.selectors.portal_selectors import SuperuserPortalSelector
from apps.users.superusers.services.portal_services import SuperuserPortalService
import uuid

from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.urls import reverse

from apps.users.executives.models import ExecutiveProfile
from apps.users.members.models import MemberProfile
from apps.users.merchants.models import MerchantProfile
from apps.users.sellers.models import SellerProfile
from apps.users.superusers.services.role_request_service import get_user_current_role

CoreUser = get_user_model()

def _ensure_user_referral_code(user):
    """Auto-generate a unique HM... referral code for legacy users if missing."""
    if not user or not hasattr(user, "referral_code"):
        return ""
    existing_code = (getattr(user, "referral_code", "") or "").strip()
    if existing_code:
        return existing_code

    return SuperuserPortalService.generate_unique_referral_code(user)


def _serialize_user_node(user, role_label=None, extra_info="", children=None):
    """Build a dictionary node for the org-chart tree and detail modal."""
    resolved_role = role_label or (get_user_current_role(user) or "member")
    full_name = ""
    ind_profile = getattr(user, "individual_profile", None)
    if ind_profile:
        full_name = f"{getattr(ind_profile, 'first_name', '')} {getattr(ind_profile, 'last_name', '')}".strip()

    ref_code = _ensure_user_referral_code(user) or "N/A"

    return {
        "id": user.id,
        "email": user.email,
        "full_name": full_name or user.email,
        "phone_number": getattr(user, "phone_number", "") or "N/A",
        "role": resolved_role.title(),
        "role_key": resolved_role.lower(),
        "referral_code": ref_code,
        "referred_by": user.referred_by.email if getattr(user, "referred_by", None) else "Direct / None",
        "is_verified": "Verified" if getattr(user, "is_verified", False) else "Pending Verification",
        "date_joined": user.date_joined.strftime("%d %b %Y") if getattr(user, "date_joined", None) else "N/A",
        "extra_info": extra_info,
        "children": children or [],
    }
