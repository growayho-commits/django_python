import json

from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt

from apps.systems.integrations.models.integration_profile import IntegrationProfile
from apps.systems.selectors.systems_portal_selectors import SystemsPortalSelector
from apps.systems.services.stock_sync_service import update_stock_from_webhook
from apps.systems.services.systems_portal_service import SystemsPortalService


def external_catalogue_feed_view(request):
    """Public/Partner JSON feed of approved Catalogues & Services for External Website sync."""
    api_key = (request.headers.get("X-API-Key") or request.GET.get("api_key") or "").strip()
    if api_key and not IntegrationProfile.objects.filter(api_key=api_key, is_active=True).exists():
        return JsonResponse({"error": "Invalid or inactive partner API key"}, status=401)
    cat_qs, svc_qs = SystemsPortalSelector.get_external_feed_items()
    catalogues = [
        {
            "id": c.id, "name": c.name, "sku": c.sku,
            "trade_channel": c.trade_channel, "base_price": str(c.base_price),
            "delivery_scope": c.delivery_scope,
        }
        for c in cat_qs
    ]
    services = [
        {
            "id": s.id, "skill_title": s.skill_title,
            "starting_fee": str(s.starting_fee), "delivery_scope": s.delivery_scope,
            "is_verified": s.is_verified,
        }
        for s in svc_qs
    ]
    return JsonResponse({"status": "ok", "catalogues": catalogues, "services": services})


@csrf_exempt
def external_enquiry_webhook_view(request):
    """Receive Two-Way External Website enquiries into CustomerLeadProfile."""
    if request.method != "POST":
        return JsonResponse({"error": "POST method required"}, status=405)

    try:
        payload = json.loads(request.body.decode("utf-8")) if request.content_type == "application/json" else request.POST
    except Exception:
        payload = request.POST

    full_name = (payload.get("full_name") or "External Visitor").strip()
    email = (payload.get("email") or "").strip()
    phone = (payload.get("phone_number") or "").strip()
    notes = (payload.get("notes") or "").strip()
    if not email:
        return JsonResponse({"error": "email is required"}, status=400)

    lead = SystemsPortalService.create_external_lead(full_name, email, phone, notes, request.META.get("REMOTE_ADDR"))
    return JsonResponse({"status": "received", "lead_id": lead.id}, status=201)


def pwa_manifest_view(request):
    """Mobile PWA Manifest JSON (Single Brovex Brand)."""
    return JsonResponse({
        "name": "Brovex",
        "short_name": "Brovex",
        "description": "Brovex Marketplace, Orders, POS & Business ERP",
        "start_url": "/",
        "scope": "/",
        "display": "standalone",
        "background_color": "#0f172a",
        "theme_color": "#f59e0b",
        "icons": [
            {"src": "/static/pwa/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any maskable"},
            {"src": "/static/pwa/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"},
        ],
    })


def pwa_install_page_view(request):
    """Shareable /app/ install page for Brovex Super App."""
    from django.shortcuts import render
    return render(request, "pwa_install.html")


def pwa_service_worker_view(request):
    """Minimal PWA Service Worker."""
    from pathlib import Path
    from django.conf import settings
    sw_file = Path(settings.BASE_DIR) / "static" / "pwa" / "brovex_sw.js"
    js = sw_file.read_text(encoding="utf-8") if sw_file.exists() else "self.addEventListener('install', () => self.skipWaiting());"
    resp = HttpResponse(js, content_type="application/javascript")
    resp["Service-Worker-Allowed"] = "/"
    return resp


@csrf_exempt
def external_stock_sync_webhook_view(request):
    """Receive Real-Time Stock updates from Vendor Websites ({sku, stock_quantity})."""
    if request.method != "POST":
        return JsonResponse({"error": "POST method required"}, status=405)
    try:
        payload = json.loads(request.body.decode("utf-8")) if request.content_type == "application/json" else request.POST
    except Exception:
        payload = request.POST

    sku = (payload.get("sku") or "").strip()
    raw_qty = payload.get("stock_quantity")
    api_key = (request.headers.get("X-API-Key") or payload.get("api_key") or "").strip()
    if not sku or raw_qty is None:
        return JsonResponse({"error": "sku and stock_quantity are required"}, status=400)
    try:
        res = update_stock_from_webhook(sku, int(raw_qty), api_key=api_key)
        return JsonResponse({"status": "synced", **res})
    except PermissionError as exc:
        return JsonResponse({"error": str(exc)}, status=401)
    except LookupError as exc:
        return JsonResponse({"error": str(exc)}, status=404)
