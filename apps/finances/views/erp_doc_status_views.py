import json
from django.apps import apps
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST

MODEL_MAP = {
    "pos": "ERPPOSBill",
    "sales": "ERPSalesDocument",
    "purchase": "ERPPurchaseDocument",
    "dc": "ERPDeliveryChallan",
}

TARGET_STATUS_MAP = {
    "pos": {"void": "CANCELLED", "archive": "CANCELLED", "default_restore": "POSTED"},
    "sales": {"void": "VOID", "archive": "ARCHIVED", "default_restore": "DRAFT"},
    "purchase": {"void": "VOID", "archive": "ARCHIVED", "default_restore": "DRAFT"},
    "dc": {"void": "VOID", "archive": "ARCHIVED", "default_restore": "OPEN"},
}


@login_required
@require_POST
def erp_doc_status_api(request):
    try:
        payload = json.loads(request.body.decode("utf-8") or "{}")
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({"ok": False, "error": "Invalid JSON"}, status=400)

    doc_type = str(payload.get("doc_type") or "").strip().lower()
    action = str(payload.get("action") or "").strip().lower()
    doc_id = payload.get("doc_id")
    restore_status = str(payload.get("restore_status") or "").strip().upper()

    if doc_type not in MODEL_MAP:
        return JsonResponse({"ok": False, "error": "Unsupported document type"}, status=400)
    if action not in ("void", "archive", "restore"):
        return JsonResponse({"ok": False, "error": "Invalid action"}, status=400)
    if not doc_id:
        return JsonResponse({"ok": False, "error": "Missing doc_id"}, status=400)

    Model = apps.get_model("taxes", MODEL_MAP[doc_type])
    qs = Model.objects.all() if request.user.is_superuser else Model.objects.filter(owner=request.user)
    obj = qs.filter(pk=doc_id).first()
    if not obj:
        return JsonResponse({"ok": False, "error": "Document not found"}, status=404)

    previous_status = str(getattr(obj, "status", "") or "").upper()
    rules = TARGET_STATUS_MAP[doc_type]

    if action == "restore":
        new_status = (restore_status or rules["default_restore"])[: Model._meta.get_field("status").max_length]
        if doc_type == "pos" and new_status not in ("DRAFT", "POSTED", "CANCELLED"):
            new_status = "POSTED"
    else:
        new_status = rules[action]

    obj.status = new_status
    obj.save(update_fields=["status"])

    return JsonResponse({
        "ok": True,
        "doc_type": doc_type,
        "doc_id": obj.pk,
        "previous_status": previous_status,
        "status": new_status,
    })
