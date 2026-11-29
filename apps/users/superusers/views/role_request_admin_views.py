from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from apps.users.superusers.models import RoleUpgradeRequest
from apps.users.superusers.selectors.portal_selectors import SuperuserPortalSelector
from apps.users.superusers.services.role_request_service import RoleUpgradeRequestService, get_user_current_role


@login_required
def manage_roles_view(request):
    """Superuser view to list and manage all role upgrade requests."""
    if not request.user.is_superuser:
        messages.error(request, "Access denied. Superusers only.")
        return redirect("/")

    current_status = request.GET.get("status", "pending")
    role_filter = request.GET.get("role", "all")

    if request.method == "POST":
        req_id = request.POST.get("request_id")
        action = request.POST.get("action")
        remarks = request.POST.get("admin_remarks", "")
        if req_id and action in ["approve", "reject", "reconsider"]:
            RoleUpgradeRequestService.update_status_and_notify(req_id, action, remarks)
            messages.success(request, f"Role request successfully {action}ed.")
            return redirect(f"{request.path}?status={current_status}&role={role_filter}")

    role_requests = []
    for req in SuperuserPortalSelector.get_all_role_requests(current_status):
        current_role = get_user_current_role(req.user)
        req.current_role_display = current_role
        if role_filter == "all" or current_role == role_filter:
            role_requests.append(req)

    return render(request, "superusers/manage_role_requests.html", {
        "role_requests": role_requests,
        "current_status": current_status,
        "role_filter": role_filter,
    })


@login_required
def handle_role_request(request, pk):
    if not request.user.is_superuser:
        return redirect("/")
    role_req = get_object_or_404(RoleUpgradeRequest, pk=pk)
    if request.method == "POST":
        action = request.POST.get("action")
        remarks = request.POST.get("admin_remarks", "")
        if action in ["approve", "reject", "reconsider"]:
            RoleUpgradeRequestService.update_status_and_notify(role_req.id, action, remarks)
            messages.success(request, f"Role request marked as {action}.")
        return redirect("users:manage_roles")
    return render(request, "superusers/role_request_action.html", {"role_req": role_req})


@login_required
def assign_role_view(request):
    if not request.user.is_superuser:
        return redirect("/")
    messages.info(request, "Direct assignment is handled via RoleUpgradeRequest now.")
    return redirect("users:manage_roles")


@login_required
def toggle_role_status_view(request, assignment_id):
    if not request.user.is_superuser:
        return redirect("/")
    messages.info(request, "Role status management updated.")
    return redirect("users:manage_roles")


@login_required
def update_role_requirement(request):
    if not request.user.is_superuser:
        return redirect("/")
    return render(request, "superusers/update_requirement.html")
