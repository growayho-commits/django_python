from django.views.decorators.csrf import csrf_exempt
from apps.systems.views.ai_api_views import (
    ai_auto_rfq_api_view,
    ai_concierge_api_view,
    ai_price_advisor_api_view,
)
from apps.systems.views.command_center_views import _can_access_systems, systems_command_center_view
from apps.systems.views.external_api_views import (
    external_catalogue_feed_view,
    external_enquiry_webhook_view,
    external_stock_sync_webhook_view,
    pwa_manifest_view,
    pwa_service_worker_view,
)

__all__ = [
    "_can_access_systems",
    "systems_command_center_view",
    "external_catalogue_feed_view",
    "external_enquiry_webhook_view",
    "external_stock_sync_webhook_view",
    "pwa_manifest_view",
    "pwa_service_worker_view",
    "ai_concierge_api_view",
    "ai_auto_rfq_api_view",
    "ai_price_advisor_api_view",
]


@csrf_exempt
def erp_seller_sync_api_view(request):
    import json as _json
    import os as _os
    from django.contrib.auth import get_user_model
    from django.http import JsonResponse as _JsonResponse
    from apps.users.sellers.models.seller_profile import SellerProfile

    expected = _os.environ.get("BROVEX_BRIDGE_TOKEN", "brovex-erp-bridge-2026")
    tok = request.headers.get("X-Brovex-Bridge-Token") or request.GET.get("token") or ""
    if not (tok and tok == expected):
        return _JsonResponse({"ok": False, "error": "Unauthorized"}, status=401)
    if request.method != "POST":
        return _JsonResponse({"ok": False, "error": "POST required"}, status=405)

    try:
        data = _json.loads(request.body.decode("utf-8") or "{}")
    except Exception:
        return _JsonResponse({"ok": False, "error": "Invalid JSON"}, status=400)

    action = (data.get("action") or "upsert").strip().lower()
    org_id = str(data.get("brovex_org_id") or "").strip()
    owner_email = (data.get("owner_email") or "").strip().lower()
    gstin = (data.get("gstin") or "").strip().upper()[:15] or None
    name = (data.get("name") or "").strip()[:255]

    seller = None
    if org_id.isdigit():
        seller = SellerProfile.objects.filter(user_id=int(org_id)).first()
    if not seller and gstin:
        seller = SellerProfile.objects.filter(gstin=gstin).first()
    if not seller and owner_email:
        seller = SellerProfile.objects.filter(user__email__iexact=owner_email).first()

    if action == "delete":
        if not seller:
            return _JsonResponse({"ok": True, "action": "delete", "deleted": False})
        seller._from_erp_bridge = True
        sid = seller.id
        seller.delete()
        return _JsonResponse({"ok": True, "action": "delete", "deleted": True, "seller_id": sid})

    if not seller:
        if not owner_email:
            return _JsonResponse({"ok": False, "error": "Seller not found and owner_email missing"}, status=400)
        U = get_user_model()
        u = U.objects.filter(email__iexact=owner_email).first() or U.objects.filter(username__iexact=owner_email).first()
        if not u:
            create_kwargs = {"username": owner_email, "email": owner_email}
            if hasattr(U, "role"):
                create_kwargs["role"] = "seller"
            u = U.objects.create(**create_kwargs)
            u.set_unusable_password()
            u.save()
        seller = SellerProfile(user=u, store_name=name or f"Store-{u.id}", gstin=gstin)
        seller._from_erp_bridge = True
        seller.save()
        return _JsonResponse({"ok": True, "action": "upsert", "created": True, "seller_id": seller.id, "user_id": u.id})

    if name:
        seller.store_name = name
    if gstin is not None:
        seller.gstin = gstin
    seller._from_erp_bridge = True
    seller.save()
    return _JsonResponse({"ok": True, "action": "upsert", "created": False, "seller_id": seller.id, "user_id": seller.user_id})

@csrf_exempt
def erp_catalog_sync_api_view(request):
    import json as _json
    import os as _os
    from decimal import Decimal as _Decimal
    from django.contrib.auth import get_user_model
    from django.http import JsonResponse as _JsonResponse
    from apps.catalogs.core_catalogs.models.core_catalog_models import CoreCatalogProfile

    expected = _os.environ.get("BROVEX_BRIDGE_TOKEN", "brovex-erp-bridge-2026")
    tok = request.headers.get("X-Brovex-Bridge-Token") or request.GET.get("token") or ""
    if not (tok and tok == expected):
        return _JsonResponse({"ok": False, "error": "Unauthorized"}, status=401)
    if request.method != "POST":
        return _JsonResponse({"ok": False, "error": "POST required"}, status=405)

    try:
        data = _json.loads(request.body.decode("utf-8") or "{}")
    except Exception:
        return _JsonResponse({"ok": False, "error": "Invalid JSON"}, status=400)

    action = (data.get("action") or "upsert").strip().lower()
    cat_id = str(data.get("brovex_catalog_id") or "").strip()
    org_id = str(data.get("brovex_org_id") or "").strip()
    sku = (data.get("sku") or "").strip()[:100]
    name = (data.get("name") or "").strip()[:255]

    cat = None
    if cat_id.isdigit():
        cat = CoreCatalogProfile.objects.filter(pk=int(cat_id)).first()
    if not cat and sku:
        cat = CoreCatalogProfile.objects.filter(sku=sku).first()

    if action == "delete":
        if not cat:
            return _JsonResponse({"ok": True, "action": "delete", "deleted": False})
        cat._from_erp_bridge = True
        cid = cat.id
        cat.delete()
        return _JsonResponse({"ok": True, "action": "delete", "deleted": True, "catalog_id": cid})

    if not name:
        return _JsonResponse({"ok": False, "error": "name required"}, status=400)

    owner = None
    if org_id.isdigit():
        owner = get_user_model().objects.filter(pk=int(org_id)).first()

    if not cat:
        cat = CoreCatalogProfile(
            owner=owner,
            name=name,
            sku=sku or None,
            trade_channel="b2c",
            approval_status="approved",
        )
    else:
        cat.name = name
        if sku:
            cat.sku = sku

    if "unit_price" in data:
        cat.base_price = _Decimal(str(data.get("unit_price") or 0))
    if "gst_pct" in data:
        cat.gst_percentage = _Decimal(str(data.get("gst_pct") or 0))
    if "hsn_code" in data:
        cat.hsn_sac_code = (data.get("hsn_code") or "").strip()[:20]

    cat._from_erp_bridge = True
    cat.save()

    if "qty" in data:
        try:
            inv = getattr(cat, "inventory", None)
            if inv:
                inv.stock_quantity = max(0, int(float(data.get("qty") or 0)))
                inv.save(update_fields=["stock_quantity"])
        except Exception:
            pass

    return _JsonResponse({"ok": True, "action": "upsert", "catalog_id": cat.id, "sku": cat.sku})
