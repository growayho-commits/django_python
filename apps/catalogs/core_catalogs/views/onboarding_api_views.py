import json

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect
from django.views.decorators.http import require_POST

from apps.catalogs.core_catalogs.models.core_catalog_models import CoreCatalogProfile
from apps.catalogs.core_catalogs.services.catalogue_onboarding_service import (
    fetch_external_catalogue_data,
    sync_catalogue_from_external_url,
)
from apps.catalogs.core_catalogs.views.workspace_portal_views import _can_manage_commissions


@login_required
def external_url_import_api(request):
    url = (request.GET.get("url") or "").strip()
    if not url and request.method == "POST":
        try:
            url = (json.loads(request.body.decode("utf-8")).get("url") or "").strip()
        except Exception:
            url = (request.POST.get("url") or "").strip()

    if not url or not url.startswith(("http://", "https://")):
        return JsonResponse({"error": "Valid http/https URL is required."}, status=400)

    try:
        data = fetch_external_catalogue_data(url)
        return JsonResponse({"status": "ok", **data})
    except Exception as exc:
        return JsonResponse({"error": f"Could not fetch URL: {exc}"}, status=400)


@login_required
@require_POST
def sync_external_catalogue_view(request, pk):
    catalogue = get_object_or_404(CoreCatalogProfile, pk=pk)
    if not (_can_manage_commissions(request.user) or catalogue.owner_id == request.user.id):
        messages.error(request, "Permission denied.")
        return redirect("catalogs:core_catalogs:catalogue_workspace")

    try:
        ok = sync_catalogue_from_external_url(catalogue)
        if ok:
            messages.success(request, f"Synced '{catalogue.name}' from external source.")
        else:
            messages.info(request, "No external source URL linked to this catalogue.")
    except Exception as exc:
        messages.error(request, f"Sync failed: {exc}")
    return redirect("catalogs:core_catalogs:catalogue_workspace")
