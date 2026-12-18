import json
import os
import urllib.error
import urllib.request
from pathlib import Path

from django.apps import apps
from django.db.models import Q


GS1_PREFIXES = [
    ("890", "India"),
    ("868", "Turkey"),
    ("869", "Turkey"),
    ("880", "South Korea"),
    ("885", "Thailand"),
    ("888", "Singapore"),
    ("893", "Vietnam"),
    ("899", "Indonesia"),
    ("930", "Australia"),
    ("955", "Malaysia"),
]


def _detect_gs1_country(code: str) -> str:
    if len(code) == 12:
        return "USA / Canada (UPC-A)"
    p3 = code[:3]
    for prefix, country in GS1_PREFIXES:
        if p3 == prefix:
            return country
    try:
        n3 = int(p3)
        if 0 <= n3 <= 19 or 30 <= n3 <= 39 or 60 <= n3 <= 139:
            return "USA / Canada"
        if 300 <= n3 <= 379:
            return "France"
        if 400 <= n3 <= 440:
            return "Germany"
        if 450 <= n3 <= 459 or 490 <= n3 <= 499:
            return "Japan"
        if 500 <= n3 <= 509:
            return "United Kingdom"
        if 690 <= n3 <= 699:
            return "China"
        if 800 <= n3 <= 839:
            return "Italy"
    except ValueError:
        pass
    return "Global GS1"


def validate_gs1_gtin(raw_code: str) -> dict:
    code = (raw_code or "").strip()
    if not code or not code.isdigit() or len(code) not in (8, 12, 13, 14):
        return {
            "is_gs1": False,
            "barcode_kind": "INTERNAL_CUSTOM",
            "format": "CUSTOM_ALPHANUM" if code else "EMPTY",
            "country": "",
            "reason": "Non-GS1 length or alphanumeric internal SKU",
        }
    digits = [int(ch) for ch in code]
    check_digit = digits[-1]
    body = digits[:-1]
    total = 0
    for idx, d in enumerate(reversed(body)):
        total += d * (3 if idx % 2 == 0 else 1)
    expected = (10 - (total % 10)) % 10
    if expected != check_digit:
        return {
            "is_gs1": False,
            "barcode_kind": "INTERNAL_CUSTOM",
            "format": f"INVALID_MOD10_{len(code)}",
            "country": "",
            "reason": f"Check digit mismatch (expected {expected}, got {check_digit})",
        }
    fmt_map = {8: "EAN-8", 12: "UPC-A", 13: "EAN-13", 14: "GTIN-14"}
    return {
        "is_gs1": True,
        "barcode_kind": "GS1_GTIN",
        "format": fmt_map.get(len(code), "GTIN"),
        "country": _detect_gs1_country(code),
        "reason": "Valid GS1 Mod-10 check digit",
    }


def _fetch_json(url: str, timeout: float = 4.0):
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "BrovexERP-BarcodeLookup/1.0 (https://brovex.in)"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status == 200:
                return json.loads(resp.read().decode("utf-8", errors="ignore"))
    except Exception:
        return None
    return None


def _get_gemini_key() -> str:
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if key:
        return key
    env_p = Path(".env")
    if env_p.exists():
        for line in env_p.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.startswith("GEMINI_API_KEY="):
                return line.split("=", 1)[1].strip().strip(" \"'")
    return ""


class BarcodeLookupService:
    @classmethod
    def lookup(cls, raw_code: str, user=None, hint: str = "") -> dict:
        code = (raw_code or "").strip()
        if not code:
            return {"ok": False, "error": "Barcode or SKU is required."}

        CoreCatalogProfile = apps.get_model("core_catalogs", "CoreCatalogProfile")
        gs1_check = validate_gs1_gtin(code)
        cat = None
        match_source = "BROVEX_GLOBAL_CATALOGUE"
        # 1. Exact own-workspace SKU/barcode match (private to owner)
        if user and getattr(user, "is_authenticated", False):
            cat = CoreCatalogProfile.objects.filter(
                owner=user
            ).filter(Q(barcode_gtin__iexact=code) | Q(sku__iexact=code)).select_related("category", "owner").first()
            if cat:
                match_source = "BROVEX_OWN_CATALOGUE"
        # 1b. Exact Variant barcode/SKU match (own workspace first, then approved GS1 Master-cum-Own)
        if not cat:
            try:
                VariantModel = apps.get_model("variants", "CatalogVariantProfile")
                var = None
                var_source = "BROVEX_VARIANT_MATCH"
                if user and getattr(user, "is_authenticated", False):
                    var = VariantModel.objects.filter(
                        catalogue__owner=user, is_active=True
                    ).filter(
                        Q(gtin_barcode__iexact=code) | Q(sku__iexact=code)
                    ).select_related("catalogue", "catalogue__category", "catalogue__owner").first()
                    if var:
                        var_source = "BROVEX_OWN_VARIANT"
                if not var and gs1_check["is_gs1"]:
                    var = VariantModel.objects.filter(
                        gtin_barcode__iexact=code,
                        is_active=True,
                        catalogue__approval_status="approved",
                        catalogue__owner__is_superuser=True,
                    ).select_related("catalogue", "catalogue__category", "catalogue__owner").order_by("id").first()
                    if var:
                        var_source = "BROVEX_SUPERUSER_VARIANT_MASTER"
                    else:
                        var = VariantModel.objects.filter(
                            gtin_barcode__iexact=code,
                            is_active=True,
                            catalogue__approval_status="approved",
                        ).select_related("catalogue", "catalogue__category", "catalogue__owner").order_by("id").first()
                        if var:
                            var_source = "BROVEX_SHARED_VARIANT_STANDARD"
                if var and var.catalogue:
                    vc = var.catalogue
                    is_own_v = bool(
                        user and getattr(user, "is_authenticated", False)
                        and (getattr(user, "is_superuser", False) or vc.owner_id == user.id)
                    )
                    base_p = float(getattr(vc, "base_price", 0) or 0)
                    adj_p = float(getattr(var, "price_adjustment", 0) or 0)
                    v_prod = {
                        "id": vc.id,
                        "variant_id": var.id,
                        "variant_name": var.variant_name,
                        "name": f"{vc.name} — {var.variant_name}",
                        "sku": var.sku if is_own_v else "",
                        "barcode_gtin": var.gtin_barcode or code,
                        "attributes": var.attributes_json or {},
                        "brand": getattr(vc, "brand", "") or getattr(vc, "brand_name", "") or "",
                        "hsn_sac_code": vc.hsn_sac_code or "",
                        "gst_percentage": float(getattr(vc, "gst_percentage", 0) or 0),
                        "mrp": float(getattr(vc, "mrp_price", 0) or getattr(vc, "mrp", 0) or 0),
                        "category_name": vc.category.name if vc.category else "",
                        "description": vc.description or "",
                    }
                    if is_own_v:
                        v_prod["base_price"] = round(base_p + adj_p, 2)
                        v_prod["stock_quantity"] = int(var.stock_quantity or 0)
                    return {
                        "ok": True,
                        "found": True,
                        "source": var_source,
                        "is_variant": True,
                        "barcode_kind": "GS1_GTIN" if gs1_check["is_gs1"] else "INTERNAL_CUSTOM",
                        "gs1_info": gs1_check,
                        "needs_seller_confirmation": not is_own_v,
                        "product": v_prod,
                    }
            except LookupError:
                pass

        # 2. Shared Brovex Master-cum-Own lookup (ONLY genuine barcode_gtin on APPROVED items)
        if not cat and gs1_check["is_gs1"]:
            # Priority 1: Approved Superuser product (Master cum Own)
            cat = CoreCatalogProfile.objects.filter(
                barcode_gtin__iexact=code,
                approval_status="approved",
                owner__is_superuser=True,
            ).select_related("category", "owner").order_by("id").first()
            if cat:
                match_source = "BROVEX_SUPERUSER_MASTER"
            else:
                # Priority 2: Earliest Approved Seller/Merchant product with same GS1 barcode
                cat = CoreCatalogProfile.objects.filter(
                    barcode_gtin__iexact=code,
                    approval_status="approved",
                ).select_related("category", "owner").order_by("id").first()
                if cat:
                    match_source = "BROVEX_SHARED_STANDARD"
        if cat:
            is_owner_or_super = bool(
                user and getattr(user, "is_authenticated", False)
                and (getattr(user, "is_superuser", False) or cat.owner_id == user.id)
            )
            prod = {
                "id": cat.id,
                "name": cat.name,
                "sku": cat.sku if is_owner_or_super else "",
                "barcode_gtin": cat.barcode_gtin or code,
                "brand": getattr(cat, "brand", "") or getattr(cat, "brand_name", "") or "",
                "hsn_sac_code": cat.hsn_sac_code or "",
                "gst_percentage": float(getattr(cat, "gst_percentage", 0) or 0),
                "mrp": float(getattr(cat, "mrp_price", 0) or getattr(cat, "mrp", 0) or 0),
                "category_name": cat.category.name if cat.category else "",
                "description": cat.description or "",
            }
            # Strict privacy: NEVER leak another seller's private Selling Price (base_price)
            if is_owner_or_super:
                prod["base_price"] = float(getattr(cat, "base_price", 0) or 0)
            return {
                "ok": True,
                "found": True,
                "source": match_source,
                "barcode_kind": "GS1_GTIN" if gs1_check["is_gs1"] else "INTERNAL_CUSTOM",
                "gs1_info": gs1_check,
                "needs_seller_confirmation": not is_owner_or_super,
                "product": prod,
            }

        if user and getattr(user, "is_authenticated", False):
            try:
                ERPItem = apps.get_model("taxes", "ERPItem")
                it = ERPItem.objects.filter(owner=user, sku__iexact=code).first()
                if it:
                    return {
                        "ok": True,
                        "found": True,
                        "source": "BROVEX_ERP_ITEM",
                        "barcode_kind": "GS1_GTIN" if validate_gs1_gtin(code)["is_gs1"] else "INTERNAL_CUSTOM",
                        "needs_seller_confirmation": False,
                        "product": {
                            "name": it.name,
                            "sku": it.sku,
                            "barcode_gtin": code,
                            "hsn_sac_code": it.hsn_sac or "",
                            "gst_percentage": float(it.gst_rate or 5),
                            "mrp": float(it.mrp or 0),
                            "base_price": float(it.sale_price or 0),
                            "description": f"ERP Item ({it.unit})",
                        },
                    }
            except LookupError:
                pass

        gs1 = validate_gs1_gtin(code)
        if not gs1["is_gs1"]:
            return {
                "ok": True,
                "found": False,
                "source": "INTERNAL_CUSTOM",
                "barcode_kind": "INTERNAL_CUSTOM",
                "gs1_info": gs1,
                "needs_seller_confirmation": True,
                "product": {"barcode_gtin": code},
                "message": "Internal / Custom store barcode detected. Enter product details manually.",
            }

        off = _fetch_json(f"https://world.openfoodfacts.org/api/v2/product/{code}.json")
        if off and off.get("status") == 1 and off.get("product"):
            p = off["product"]
            name = (p.get("product_name") or p.get("generic_name") or "").strip()
            if name:
                return {
                    "ok": True,
                    "found": True,
                    "source": "OPEN_FOOD_FACTS",
                    "barcode_kind": "GS1_GTIN",
                    "gs1_info": gs1,
                    "needs_seller_confirmation": True,
                    "product": {
                        "name": name[:180],
                        "barcode_gtin": code,
                        "brand": (p.get("brands") or "").split(",")[0].strip()[:80],
                        "weight_quantity": (p.get("quantity") or "").strip(),
                        "category_hint": (p.get("categories") or "").split(",")[0].strip(),
                        "description": (p.get("generic_name") or p.get("ingredients_text") or "")[:300],
                        "image_url": p.get("image_front_small_url") or "",
                    },
                    "message": "Found via Open Food Facts. Confirm MRP, Selling Price, GST % & Stock.",
                }

        opf = _fetch_json(f"https://world.openproductsfacts.org/api/v2/product/{code}.json")
        if opf and opf.get("status") == 1 and opf.get("product"):
            p = opf["product"]
            name = (p.get("product_name") or "").strip()
            if name:
                return {
                    "ok": True,
                    "found": True,
                    "source": "OPEN_PRODUCTS_FACTS",
                    "barcode_kind": "GS1_GTIN",
                    "gs1_info": gs1,
                    "needs_seller_confirmation": True,
                    "product": {
                        "name": name[:180],
                        "barcode_gtin": code,
                        "brand": (p.get("brands") or "").split(",")[0].strip()[:80],
                        "weight_quantity": (p.get("quantity") or "").strip(),
                        "category_hint": (p.get("categories") or "").split(",")[0].strip(),
                        "description": (p.get("generic_name") or "")[:300],
                    },
                    "message": "Found via Open Products Facts. Confirm MRP, Selling Price, GST % & Stock.",
                }

        upc = _fetch_json(f"https://api.upcitemdb.com/prod/trial/lookup?upc={code}")
        if upc and upc.get("items"):
            it = upc["items"][0]
            name = (it.get("title") or "").strip()
            if name:
                return {
                    "ok": True,
                    "found": True,
                    "source": "UPCITEMDB",
                    "barcode_kind": "GS1_GTIN",
                    "gs1_info": gs1,
                    "needs_seller_confirmation": True,
                    "product": {
                        "name": name[:180],
                        "barcode_gtin": code,
                        "brand": (it.get("brand") or "")[:80],
                        "category_hint": (it.get("category") or ""),
                        "description": (it.get("description") or "")[:300],
                    },
                    "message": "Found via UPCitemdb. Confirm MRP, Selling Price, GST % & Stock.",
                }

        api_key = _get_gemini_key()
        if api_key and hint:
            try:
                prompt = (
                    f"Extract structured Indian e-commerce catalogue JSON for GS1 barcode {code} "
                    f"({gs1['country']}) with product hint '{hint}'. Return ONLY JSON with keys: "
                    "name, brand, category_hint, hsn_sac_code, gst_percentage, description."
                )
                payload = json.dumps({
                    "contents": [{"parts": [{"text": prompt}]}],
                    "generationConfig": {"responseMimeType": "application/json"},
                }).encode("utf-8")
                req = urllib.request.Request(
                    f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}",
                    data=payload,
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with urllib.request.urlopen(req, timeout=6) as resp:
                    raw = json.loads(resp.read().decode("utf-8"))
                    txt = raw["candidates"][0]["content"]["parts"][0]["text"]
                    ai_data = json.loads(txt)
                    return {
                        "ok": True,
                        "found": True,
                        "source": "GEMINI_AI_FALLBACK",
                        "barcode_kind": "GS1_GTIN",
                        "gs1_info": gs1,
                        "needs_seller_confirmation": True,
                        "product": {
                            "name": (ai_data.get("name") or hint)[:180],
                            "barcode_gtin": code,
                            "brand": (ai_data.get("brand") or "")[:80],
                            "category_hint": ai_data.get("category_hint") or "",
                            "hsn_sac_code": str(ai_data.get("hsn_sac_code") or ""),
                            "gst_percentage": float(ai_data.get("gst_percentage") or 5),
                            "description": (ai_data.get("description") or "")[:300],
                        },
                        "message": "AI draft generated. Confirm MRP, Selling Price, GST % & Stock.",
                    }
            except Exception:
                pass

        return {
            "ok": True,
            "found": False,
            "source": "GS1_NOT_FOUND",
            "barcode_kind": "GS1_GTIN",
            "gs1_info": gs1,
            "needs_seller_confirmation": True,
            "product": {"barcode_gtin": code},
            "message": f"Valid {gs1['format']} ({gs1['country']}), not in public DB yet. Fill Name, MRP, Price, GST % & Stock to save to Brovex Global Catalogue.",
        }
