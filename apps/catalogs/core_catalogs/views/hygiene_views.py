"""Superuser-only views for Google Contacts-style Catalogue Merge & GS1 Auto-Fix Queue."""
import json

from django.contrib.auth.decorators import user_passes_test
from django.http import JsonResponse
from django.shortcuts import render

from apps.catalogs.core_catalogs.services.catalogue_hygiene_service import (
    apply_gs1_reclassify,
    find_gs1_candidates,
    find_merge_suggestions,
    merge_catalogue_as_variant,
)


def _is_superuser(user):
    return bool(user and user.is_authenticated and user.is_superuser)


@user_passes_test(_is_superuser)
def hygiene_queue_view(request):
    suggestions = find_merge_suggestions()
    gs1_data = find_gs1_candidates()
    return render(request, "catalogs/hygiene_queue.html", {
        "suggestions": suggestions,
        "misplaced_gs1": gs1_data["misplaced"],
        "invalid_gs1": gs1_data["invalid_gtin"],
    })


@user_passes_test(_is_superuser)
def hygiene_merge_api(request):
    if request.method != "POST":
        return JsonResponse({"ok": False, "error": "POST required"}, status=405)
    try:
        payload = json.loads(request.body.decode("utf-8") or "{}")
    except Exception:
        return JsonResponse({"ok": False, "error": "Invalid JSON"}, status=400)
    parent_id = payload.get("parent_id")
    child_id = payload.get("child_id")
    if not parent_id or not child_id:
        return JsonResponse({"ok": False, "error": "parent_id and child_id are required."}, status=400)
    res = merge_catalogue_as_variant(parent_id, child_id)
    code = res.pop("status", 200)
    return JsonResponse(res, status=code)


@user_passes_test(_is_superuser)
def hygiene_fix_gs1_api(request):
    if request.method != "POST":
        return JsonResponse({"ok": False, "error": "POST required"}, status=405)
    try:
        payload = json.loads(request.body.decode("utf-8") or "{}")
    except Exception:
        return JsonResponse({"ok": False, "error": "Invalid JSON"}, status=400)
    cat_id = payload.get("catalogue_id")
    if not cat_id:
        return JsonResponse({"ok": False, "error": "catalogue_id is required."}, status=400)
    res = apply_gs1_reclassify(cat_id)
    code = res.pop("status", 200)
    return JsonResponse(res, status=code)
