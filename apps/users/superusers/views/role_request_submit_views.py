import json

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from apps.users.superusers.forms.role_forms import RoleUpgradeRequestForm
from apps.users.superusers.models.role_upgrade_request import SUB_ROLE_OPTIONS
from apps.users.superusers.selectors.portal_selectors import SuperuserPortalSelector
from apps.users.superusers.services.role_request_service import get_user_current_role
from apps.users.superusers.views.superuser_views import get_user_dashboard_url


@login_required
def submit_role_request_view(request):
    """Allows Members, Sellers, Merchants, and Executives to submit a role upgrade request."""
    if request.user.is_superuser:
        return redirect("users:manage_roles")

    user = request.user
    my_requests = SuperuserPortalSelector.get_user_role_requests(user)
    pending_role_names = list(my_requests.filter(status="pending").values_list("requested_role", flat=True))
    current_role = get_user_current_role(user)
    excluded_roles = set(pending_role_names + [current_role])

    if request.method == "POST":
        form = RoleUpgradeRequestForm(request.POST)
        if form.is_valid():
            role_req = form.save(commit=False)
            role_req.sub_roles = request.POST.getlist("sub_roles")
            if role_req.requested_role in excluded_roles:
                messages.error(request, "You already have a pending request or already hold this role.")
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
        current_choices = form.fields["requested_role"].choices
        form.fields["requested_role"].choices = [
            (val, label)
            for val, label in current_choices
            if val.lower() not in [r.lower() for r in excluded_roles]
        ]

    return render(request, "members/submit_role_request.html", {
        "form": form,
        "my_requests": my_requests,
        "current_role": current_role,
        "dashboard_url": get_user_dashboard_url(user),
        "sub_role_options_json": json.dumps(SUB_ROLE_OPTIONS),
    })
