from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import render
from apps.manufacturing.permissions import can_access_manufacturing


@login_required
def manufacturing_workspace_view(request):
    if not can_access_manufacturing(request.user):
        raise PermissionDenied("Manufacturing access required.")
    return render(request, "manufacturing/manufacturing_workspace.html", {})
