from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from .workspace_portal_views import catalogue_workspace_view


@login_required
def catalogue_form_view(request, pk=None):
    """Dedicated Full-Page Catalogue Form view (mirrors party_form_view)."""
    if request.method == "POST":
        return catalogue_workspace_view(request)
    return render(
        request,
        "catalogs/catalogue_form.html",
        {
            "page_title": "Edit Catalogue" if pk else "New Catalogue Item",
            "active_nav": "catalogues",
        },
    )
