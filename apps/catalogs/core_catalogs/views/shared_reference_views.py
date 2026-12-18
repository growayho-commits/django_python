"""Thin JSON API views for Brovex Shared Reference Library & 1-Click Clone."""
import json

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse

from apps.catalogs.core_catalogs.services.shared_reference_service import (
    clone_shared_reference,
    search_shared_references,
)


@login_required
def shared_reference_search_api(request):
    query = request.GET.get("q", "").strip()
    try:
        limit = max(1, min(40, int(request.GET.get("limit", 25))))
    except ValueError:
        limit = 25
    items = search_shared_references(query=query, user=request.user, limit=limit)
    return JsonResponse({"ok": True, "count": len(items), "results": items})


@login_required
def shared_reference_clone_api(request):
    if request.method != "POST":
        return JsonResponse({"ok": False, "error": "POST required"}, status=405)
    try:
        payload = json.loads(request.body.decode("utf-8") or "{}")
    except Exception:
        return JsonResponse({"ok": False, "error": "Invalid JSON"}, status=400)

    ref_id = payload.get("ref_id")
    if not ref_id:
        return JsonResponse({"ok": False, "error": "ref_id is required."}, status=400)

    result = clone_shared_reference(
        ref_id=ref_id,
        user=request.user,
        selling_price=payload.get("selling_price", "0.00"),
        mrp_price=payload.get("mrp_price"),
        listing_mode=payload.get("listing_mode", "both"),
    )
    status_code = result.pop("status", 200)
    return JsonResponse(result, status=status_code)
