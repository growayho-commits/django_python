import json
import urllib.request

from apps.catalogs.inventories.models.inventory_profile import InventoryProfile
from apps.systems.integrations.models.integration_profile import IntegrationProfile


def update_stock_from_webhook(sku: str, stock_quantity: int, api_key: str = "") -> dict:
    """Inbound Real-Time Stock Sync: updates InventoryProfile when vendor sells on their website."""
    if api_key and not IntegrationProfile.objects.filter(api_key=api_key, is_active=True).exists():
        raise PermissionError("Invalid or inactive API key.")

    inv = (
        InventoryProfile.objects.filter(sku__iexact=sku).select_related("catalogue").first()
        or InventoryProfile.objects.filter(catalogue__sku__iexact=sku).select_related("catalogue").first()
    )
    if not inv:
        raise LookupError(f"SKU '{sku}' not found.")

    qty = max(0, int(stock_quantity))
    inv.stock_quantity = qty
    inv.is_in_stock = qty > 0
    inv.save(update_fields=["stock_quantity", "is_in_stock"])
    return {
        "sku": inv.sku,
        "catalogue": inv.catalogue.name if inv.catalogue else "",
        "stock_quantity": inv.stock_quantity,
        "is_in_stock": inv.is_in_stock,
    }


def push_order_to_vendor_webhooks(order) -> int:
    """Outbound Real-Time Order & Remaining-Stock Push to active IntegrationProfile webhooks."""
    integrations = list(
        IntegrationProfile.objects.filter(is_active=True).exclude(webhook_url__isnull=True).exclude(webhook_url="")
    )
    if not integrations:
        return 0

    items_payload = []
    for item in order.items.select_related("catalogue").all():
        cat = item.catalogue
        inv = InventoryProfile.objects.filter(catalogue=cat).first() if cat else None
        items_payload.append({
            "sku": item.product_id,
            "name": cat.name if cat else item.product_id,
            "quantity_ordered": item.quantity,
            "remaining_stock": inv.stock_quantity if inv else None,
        })

    body = json.dumps({
        "event": "order.created",
        "order_number": order.order_number,
        "payment_status": "PAID_TO_PLATFORM_ESCROW",
        "shipping_address": order.shipping_address,
        "items": items_payload,
    }).encode("utf-8")

    sent = 0
    for integ in integrations:
        try:
            headers = {"Content-Type": "application/json"}
            if integ.api_key:
                headers["X-API-Key"] = integ.api_key
            req = urllib.request.Request(integ.webhook_url, data=body, headers=headers, method="POST")
            with urllib.request.urlopen(req, timeout=4):
                sent += 1
        except Exception:
            pass
    return sent
