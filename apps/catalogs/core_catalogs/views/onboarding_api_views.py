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



@login_required
@require_POST
def purchase_bill_snap_api(request):
    from apps.catalogs.core_catalogs.services.purchase_bill_snap_service import (
        create_catalogues_stock_and_bill,
        extract_purchase_bill_with_ai,
    )

    if request.POST.get("confirm_create") == "1":
        raw_payload = request.POST.get("extracted_json", "{}")
        try:
            extracted = json.loads(raw_payload)
        except Exception:
            return JsonResponse({"ok": False, "error": "Invalid extracted payload"}, status=400)
        listing_mode = request.POST.get("listing_mode", "pos_only").strip() or "pos_only"
        res = create_catalogues_stock_and_bill(request.user, extracted, listing_mode=listing_mode)
        return JsonResponse(res)

    uploaded = request.FILES.get("bill_file")
    text_hint = request.POST.get("bill_text", "").strip()
    if not uploaded and not text_hint:
        return JsonResponse({"ok": False, "error": "Upload a bill photo/PDF or enter bill items text."}, status=400)

    fbytes = uploaded.read() if uploaded else None
    mime = getattr(uploaded, "content_type", "image/jpeg") if uploaded else "text/plain"
    fname = uploaded.name if uploaded else ""
    preview = extract_purchase_bill_with_ai(file_bytes=fbytes, mime_type=mime, filename=fname, text_hint=text_hint)
    return JsonResponse({"ok": True, "preview": preview})



@login_required
@require_POST
def voice_catalogue_entry_api(request):
    from apps.catalogs.core_catalogs.services.voice_catalogue_service import (
        create_pos_item_from_voice,
        parse_voice_catalogue_command,
    )

    cmd = (request.POST.get("command_text") or "").strip()
    if not cmd:
        try:
            body = json.loads(request.body.decode("utf-8") or "{}")
            cmd = (body.get("command_text") or "").strip()
            auto_create = str(body.get("auto_create", "0")) == "1"
        except Exception:
            auto_create = False
    else:
        auto_create = request.POST.get("auto_create") == "1"

    if not cmd:
        return JsonResponse({"ok": False, "error": "Voice or text command is required."}, status=400)

    parsed = parse_voice_catalogue_command(cmd)
    if auto_create:
        if parsed.get("listing_mode") != "pos_only":
            return JsonResponse({
                "ok": False,
                "error": "Online Marketplace items require all mandatory fields & approval. Use Auto-Fill instead.",
                "fields": parsed,
            }, status=400)
        created = create_pos_item_from_voice(request.user, parsed)
        return JsonResponse({**created, "fields": parsed})
    return JsonResponse({"ok": True, "fields": parsed})
