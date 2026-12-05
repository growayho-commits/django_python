import json

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from apps.users.superusers.forms.role_forms import RoleUpgradeRequestForm
from apps.users.superusers.models import RoleUpgradeRequest
from apps.users.superusers.models.role_upgrade_request import SUB_ROLE_OPTIONS, WAY_OF_WORKING_OPTIONS
from apps.users.superusers.selectors.portal_selectors import SuperuserPortalSelector
from apps.users.superusers.services.role_request_service import RoleUpgradeRequestService, get_user_current_role
from apps.users.superusers.views.superuser_views import get_user_dashboard_url


@login_required
def submit_role_request_view(request):
    """Allows users to submit role upgrade requests and exchange clarification messages with attachments."""
    if request.user.is_superuser:
        return redirect("users:network_tree")

    user = request.user
    my_requests = SuperuserPortalSelector.get_user_role_requests(user).prefetch_related("messages__sender")
    active_role_names = list(my_requests.filter(status__in=["pending", "reconsidered"]).values_list("requested_role", flat=True))
    current_role = get_user_current_role(user)
    excluded_roles = set(active_role_names + [current_role])

    if request.method == "POST":
        if request.POST.get("action") == "reply_thread":
            req = get_object_or_404(RoleUpgradeRequest, pk=request.POST.get("request_id"), user=user)
            if req.status in ("pending", "reconsidered"):
                msg_text = request.POST.get("message", "").strip()
                attachment = request.FILES.get("attachment")
                if msg_text or attachment:
                    RoleUpgradeRequestService.add_thread_message(req, user, msg_text, attachment)
                    messages.success(request, "Your clarification reply has been sent.")
                else:
                    messages.error(request, "Please enter a message or attach a file.")
            return redirect("users:submit_role_request")

        form = RoleUpgradeRequestForm(request.POST, request.FILES)
        if form.is_valid():
            role_req = form.save(commit=False)
            role_req.sub_roles = request.POST.getlist("sub_roles")
            role_req.ways_of_working = request.POST.getlist("ways_of_working")
            if role_req.requested_role in excluded_roles:
                messages.error(request, "You already have an active request or already hold this role.")
            else:
                role_req.user = user
                role_req.status = "pending"
                role_req.save()
                messages.success(request, "Your upgrade request has been submitted successfully!")
                return redirect("users:submit_role_request")
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = RoleUpgradeRequestForm()

    if "requested_role" in form.fields:
        form.fields["requested_role"].choices = [
            (val, label)
            for val, label in form.fields["requested_role"].choices
            if val.lower() not in [r.lower() for r in excluded_roles]
        ]

    return render(request, "members/submit_role_request.html", {
        "form": form,
        "my_requests": my_requests,
        "current_role": current_role,
        "dashboard_url": get_user_dashboard_url(user),
        "sub_role_options_json": json.dumps(SUB_ROLE_OPTIONS),
        "way_of_working_options": WAY_OF_WORKING_OPTIONS,
    })
