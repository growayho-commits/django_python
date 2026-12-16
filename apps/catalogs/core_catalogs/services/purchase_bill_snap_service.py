import base64
import json
import os
import re
import urllib.request
from decimal import Decimal
from django.db import transaction
from django.utils import timezone

from apps.catalogs.core_catalogs.models.core_catalog_models import CoreCatalogProfile
from apps.catalogs.inventories.models.inventory_profile import InventoryProfile
from apps.finances.taxes.models.erp_models import ERPPurchaseExpenseBill


def extract_purchase_bill_with_ai(file_bytes=None, mime_type="image/jpeg", filename="", text_hint=""):
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if api_key and (file_bytes or text_hint):
        try:
            prompt = (
                "Extract Indian supplier purchase bill/invoice details into ONLY valid JSON with keys: "
                "vendor_name, vendor_gstin, bill_number, taxable_amount, cgst_amount, sgst_amount, igst_amount, "
                "total_amount, items (list of objects with name, sku_or_barcode, hsn_code, qty, unit_price, gst_percentage). "
                f"Text hint: '{text_hint}'."
            )
            parts = [{"text": prompt}]
            if file_bytes:
                parts.append({"inline_data": {"mime_type": mime_type or "image/jpeg", "data": base64.b64encode(file_bytes).decode("utf-8")}})
            payload = {
                "contents": [{"parts": parts}],
                "generationConfig": {"responseMimeType": "application/json"},
            }
            req = urllib.request.Request(
                f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}",
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=18) as resp:
                body = json.loads(resp.read().decode("utf-8"))
            raw_text = body["candidates"][0]["content"]["parts"][0]["text"]
            parsed = json.loads(raw_text)
            if isinstance(parsed, dict) and parsed.get("items") is not None:
                return parsed
        except Exception:
            pass

    # Deterministic fallback when offline or text-only line hint is provided
    items = []
    for line in (text_hint or "").splitlines():
        line = line.strip()
        if not line:
            continue
        m = re.match(r"^(.+?)\s+x?\s*(\d+)\s+@\s*(\d+(?:\.\d+)?)$", line, re.I)
        if m:
            items.append({
                "name": m.group(1).strip(),
                "sku_or_barcode": "",
                "hsn_code": "",
                "qty": int(m.group(2)),
                "unit_price": float(m.group(3)),
                "gst_percentage": 5.0,
            })
        else:
            items.append({
                "name": line[:120],
                "sku_or_barcode": "",
                "hsn_code": "",
                "qty": 1,
                "unit_price": 100.0,
                "gst_percentage": 5.0,
            })
    taxable = sum(float(i.get("qty", 1)) * float(i.get("unit_price", 0)) for i in items)
    return {
        "vendor_name": "Supplier (From Bill Snap)",
        "vendor_gstin": "",
        "bill_number": f"PB-{timezone.localdate().strftime('%Y%m%d')}",
        "taxable_amount": round(taxable, 2),
        "cgst_amount": 0.0,
        "sgst_amount": 0.0,
        "igst_amount": 0.0,
        "total_amount": round(taxable, 2),
        "items": items,
    }


@transaction.atomic
def create_catalogues_stock_and_bill(user, extracted_data: dict, listing_mode: str = "pos_only") -> dict:
    if listing_mode not in {"pos_only", "both", "website_only"}:
        listing_mode = "pos_only"

    bill = ERPPurchaseExpenseBill.objects.create(
        owner=user,
        vendor_name=(extracted_data.get("vendor_name") or "Supplier")[:160],
        vendor_gstin=(extracted_data.get("vendor_gstin") or "")[:20],
        bill_number=(extracted_data.get("bill_number") or f"PB-{timezone.localdate().strftime('%Y%m%d')}")[:60],
        taxable_amount=Decimal(str(extracted_data.get("taxable_amount") or 0)),
        cgst_amount=Decimal(str(extracted_data.get("cgst_amount") or 0)),
        sgst_amount=Decimal(str(extracted_data.get("sgst_amount") or 0)),
        igst_amount=Decimal(str(extracted_data.get("igst_amount") or 0)),
        total_amount=Decimal(str(extracted_data.get("total_amount") or 0)),
        notes="Auto-created from Purchase Bill Snap",
    )

    created_items, updated_items = [], []
    for idx, row in enumerate(extracted_data.get("items") or [], start=1):
        name = (row.get("name") or "").strip()
        if not name:
            continue
        qty = max(1, int(float(row.get("qty") or 1)))
        unit_price = Decimal(str(row.get("unit_price") or 0))
        gst_pct = Decimal(str(row.get("gst_percentage") or 0))
        code = (row.get("sku_or_barcode") or "").strip()
        hsn = (row.get("hsn_code") or "").strip()

        cat = None
        if code:
            cat = CoreCatalogProfile.objects.filter(owner=user, barcode_gtin=code).first()
        if not cat:
            cat = CoreCatalogProfile.objects.filter(owner=user, name__iexact=name).first()

        if cat:
            updated_items.append(cat.name)
        else:
            cat = CoreCatalogProfile.objects.create(
                owner=user,
                name=name[:180],
                sku=f"PB-{bill.id}-{idx}",
                barcode_gtin=code[:32],
                hsn_code=hsn[:20],
                base_price=unit_price,
                mrp_price=unit_price,
                gst_percentage=gst_pct,
                listing_mode=listing_mode,
                approval_status="approved" if listing_mode == "pos_only" else "draft",
            )
            created_items.append(cat.name)

        inv, _ = InventoryProfile.objects.get_or_create(
            catalogue=cat,
            defaults={"owner": user, "stock_quantity": 0},
        )
        inv.stock_quantity = (inv.stock_quantity or 0) + qty
        inv.save(update_fields=["stock_quantity", "updated_at"])

    return {
        "ok": True,
        "bill_id": bill.id,
        "bill_number": bill.bill_number,
        "created_items": created_items,
        "updated_items": updated_items,
    }
