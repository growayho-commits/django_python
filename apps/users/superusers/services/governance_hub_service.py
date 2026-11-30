from django.contrib import messages
from django.shortcuts import get_object_or_404

from apps.users.executives.models import ExecutiveProfile
from apps.users.members.models import MemberProfile
from apps.users.merchants.models import MerchantProfile
from apps.users.sellers.models import SellerProfile
from apps.users.superusers.constants import EXECUTIVE_DEPARTMENTS
from apps.users.superusers.models import RoleUpgradeRequest
from apps.users.superusers.selectors.portal_selectors import SuperuserPortalSelector
from apps.users.superusers.services.role_request_service import RoleUpgradeRequestService, get_user_current_role


def _dept_choices():
    return list(EXECUTIVE_DEPARTMENTS.items()) if isinstance(EXECUTIVE_DEPARTMENTS, dict) else list(EXECUTIVE_DEPARTMENTS)


def handle_governance_post(request) -> str:
    action = request.POST.get("action")
    if action == "moderate_role":
        req_id = request.POST.get("request_id")
        role_action = request.POST.get("role_action")
        remarks = request.POST.get("admin_remarks", "").strip()
        attachment = request.FILES.get("attachment")
        if req_id and role_action in {"approve", "reject", "reconsider"}:
            RoleUpgradeRequestService.update_status_and_notify(
                req_id, role_action, remarks, reviewed_by=request.user, attachment=attachment
            )
            messages.success(request, f"Role request updated ({role_action}).")
        return "roles"

    if action == "send_role_message":
        req = get_object_or_404(RoleUpgradeRequest, pk=request.POST.get("request_id"))
        msg_text = request.POST.get("message", "").strip()
        attachment = request.FILES.get("attachment")
        if msg_text or attachment:
            RoleUpgradeRequestService.add_thread_message(req, request.user, msg_text, attachment)
            if request.POST.get("mark_reconsider") == "1" and req.status == "pending":
                req.status = "reconsidered"
                req.save(update_fields=["status", "updated_at"])
            messages.success(request, "Message sent in clarification thread.")
        return "roles"

    valid_depts = {k for k, _ in _dept_choices()}
    if action == "assign_executive_activities":
        ep = get_object_or_404(ExecutiveProfile, pk=request.POST.get("executive_id"))
        ep.assigned_activities = [k for k in request.POST.getlist("activities") if k in valid_depts]
        ep.save(update_fields=["assigned_activities"])
        messages.success(request, f"Updated departments for {ep.user.email}.")
    elif action == "assign_seller_executive":
        sp = get_object_or_404(SellerProfile, pk=request.POST.get("seller_id"))
        sp.assigned_executive_id = request.POST.get("executive_id") or None
        sp.save(update_fields=["assigned_executive"])
        messages.success(request, f"Updated executive for seller {sp.user.email}.")
    elif action == "assign_merchant_executive":
        mp = get_object_or_404(MerchantProfile, pk=request.POST.get("merchant_id"))
        mp.assigned_executive_id = request.POST.get("executive_id") or None
        mp.save(update_fields=["assigned_executive"])
        messages.success(request, f"Updated executive for merchant {mp.user.email}.")
    elif action == "assign_member_seller":
        mem = get_object_or_404(MemberProfile, pk=request.POST.get("member_id"))
        mem.assigned_seller_id = request.POST.get("seller_id") or None
        mem.save(update_fields=["assigned_seller"])
        messages.success(request, f"Updated seller for member {mem.user.email}.")
    elif action == "bulk_assign_executive":
        exec_id = request.POST.get("executive_id")
        seller_ids = request.POST.getlist("seller_ids")
        merchant_ids = request.POST.getlist("merchant_ids")
        if exec_id:
            if seller_ids:
                SellerProfile.objects.filter(pk__in=seller_ids).update(assigned_executive_id=exec_id)
            if merchant_ids:
                MerchantProfile.objects.filter(pk__in=merchant_ids).update(assigned_executive_id=exec_id)
            messages.success(request, "Assigned selected partners to executive.")
    elif action == "bulk_assign_seller":
        seller_id = request.POST.get("seller_id")
        member_ids = request.POST.getlist("member_ids")
        if seller_id and member_ids:
            MemberProfile.objects.filter(pk__in=member_ids).update(assigned_seller_id=seller_id)
            messages.success(request, "Assigned selected members to seller.")
    return "tree"


def get_governance_hub_context(request) -> dict:
    current_status = request.GET.get("status", "pending")
    qs = SuperuserPortalSelector.get_all_role_requests(current_status).prefetch_related("messages__sender")
    role_requests = []
    for req in qs:
        req.current_role_display = get_user_current_role(req.user)
        role_requests.append(req)

    executives = [p for p in SuperuserPortalSelector.get_executives_ordered() if get_user_current_role(p.user) == "executive"]
    sellers = [p for p in SuperuserPortalSelector.get_sellers_with_exec() if get_user_current_role(p.user) == "seller"]
    merchants = [p for p in SuperuserPortalSelector.get_merchants_with_exec() if get_user_current_role(p.user) == "merchant"]
    members = [p for p in SuperuserPortalSelector.get_active_members_with_seller() if get_user_current_role(p.user) == "member"]

    unassigned_count = (
        sum(1 for s in sellers if not s.assigned_executive_id)
        + sum(1 for m in merchants if not m.assigned_executive_id)
        + sum(1 for mb in members if not mb.assigned_seller_id)
    )

    return {
        "current_status": current_status,
        "role_requests": role_requests,
        "pending_roles_count": SuperuserPortalSelector.get_all_role_requests("pending").count(),
        "reconsidered_roles_count": SuperuserPortalSelector.get_all_role_requests("reconsidered").count(),
        "unassigned_count": unassigned_count,
        "department_choices": _dept_choices(),
        "executives": executives,
        "sellers": sellers,
        "merchants": merchants,
        "members": members,
    }
