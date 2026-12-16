import json
import os
import re
import urllib.request
from decimal import Decimal

from apps.catalogs.core_catalogs.models.core_catalog_models import CoreCatalogProfile
from apps.catalogs.inventories.models.inventory_profile import InventoryProfile


def parse_voice_catalogue_command(command_text: str) -> dict:
    text = (command_text or "").strip()
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if api_key and text:
        try:
            prompt = (
                "Parse this Tamil/English/Tanglish product voice command for an Indian retail POS/Marketplace into ONLY valid JSON "
                "with keys: name, brand, base_price (number), mrp_price (number), gst_percentage (number: 0, 5, 12, 18, or 28), "
                "initial_stock (integer), hsn_code (string), listing_mode ('pos_only' unless user says online/website/marketplace -> 'both'). "
                f"Command: {text}"
            )
            payload = {
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"responseMimeType": "application/json"},
            }
            req = urllib.request.Request(
                f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}",
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=12) as resp:
                body = json.loads(resp.read().decode("utf-8"))
            parsed = json.loads(body["candidates"][0]["content"]["parts"][0]["text"])
            if isinstance(parsed, dict) and parsed.get("name"):
                return parsed
        except Exception:
            pass

    # Deterministic regex fallback
    gst_m = re.search(r"gst\s*(\d+(?:\.\d+)?)\s*%?", text, re.I)
    stock_m = re.search(r"(?:stock|qty|quantity)\s*(\d+)", text, re.I)
    price_m = re.search(r"(?:rs\.?|inr|rupees?|price|@)?\s*(\d+(?:\.\d+)?)\s*(?:rs|inr|rupees?)?", text, re.I)
    cleaned = re.sub(r"gst\s*\d+(?:\.\d+)?\s*%?|(?:stock|qty|quantity)\s*\d+|(?:rs\.?|inr|rupees?|price|@)\s*\d+(?:\.\d+)?", "", text, flags=re.I)
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" ,.-") or text[:80]
    price = float(price_m.group(1)) if price_m else 0.0
    mode = "both" if re.search(r"(online|website|marketplace)", text, re.I) else "pos_only"
    return {
        "name": cleaned[:160],
        "brand": "",
        "base_price": price,
        "mrp_price": price,
        "gst_percentage": float(gst_m.group(1)) if gst_m else 5.0,
        "initial_stock": int(stock_m.group(1)) if stock_m else 10,
        "hsn_code": "",
        "listing_mode": mode,
    }


def create_pos_item_from_voice(user, parsed: dict) -> dict:
    name = (parsed.get("name") or "").strip()
    if not name:
        return {"ok": False, "error": "Product name is required."}
    price = Decimal(str(parsed.get("base_price") or 0))
    mrp = Decimal(str(parsed.get("mrp_price") or price))
    gst = Decimal(str(parsed.get("gst_percentage") or 0))
    stock = max(0, int(parsed.get("initial_stock") or 0))
    cat = CoreCatalogProfile.objects.create(
        owner=user,
        name=name[:180],
        brand=(parsed.get("brand") or "")[:100],
        hsn_code=(parsed.get("hsn_code") or "")[:20],
        base_price=price,
        mrp_price=mrp,
        gst_percentage=gst,
        listing_mode="pos_only",
        approval_status="approved",
    )
    InventoryProfile.objects.update_or_create(
        catalogue=cat,
        defaults={"owner": user, "stock_quantity": stock},
    )
    return {"ok": True, "id": cat.id, "name": cat.name, "approval_status": cat.approval_status}
