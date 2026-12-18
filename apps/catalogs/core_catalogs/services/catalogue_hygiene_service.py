"""Superuser Catalogue Hygiene Service (Google Contacts-style Merge & GS1 Auto-Fix).

Follows BROVEX_RULES.md:
- Reuses gs1_barcode.validate_gs1_gtin (Rule #7).
- Zero data loss: merged child is NEVER deleted (is_active=False, mapped_from=parent,
  original metadata stored in CatalogVariantProfile.attributes_json for undo/audit) (Rule #8).
- Strictly preserves genuine GS1 gtin_barcode on each variant (Rule #6).
"""
import re
from collections import defaultdict
from decimal import Decimal

from django.db import transaction

from apps.catalogs.core_catalogs.models import CoreCatalogProfile
from apps.catalogs.core_catalogs.services.gs1_barcode import normalize_gtin, validate_gs1_gtin
from apps.catalogs.variants.models.variant_profile import CatalogVariantProfile

_UNIT_PACK_RE = re.compile(
    r"\b\d+(?:\.\d+)?\s*(?:kg|g|gm|gms|ml|l|ltr|ltrs|pc|pcs|pack|pk|tab|tabs|cap|caps|box|pouches?)\b",
    re.I,
)
_NON_ALNUM_RE = re.compile(r"[^a-z0-9\s]+")


def _base_family_key(cat):
    brand = _NON_ALNUM_RE.sub(" ", (cat.brand_name or "").lower()).strip()
    name = (cat.name or "").lower()
    name = _UNIT_PACK_RE.sub(" ", name)
    name = re.sub(r"\(\s*\d+\s*\)", " ", name)
    name = _NON_ALNUM_RE.sub(" ", name)
    words = [w for w in name.split() if len(w) > 1]
    if len(words) < 2 and not brand:
        return ""
    stem = " ".join(words[:3])
    return f"{brand}::{stem}" if (brand or len(words) >= 2) else ""


def find_merge_suggestions(max_groups=30):
    """Detect related active standalone catalogues (same brand/stem) suitable for merging into variants."""
    cats = (
        CoreCatalogProfile.objects
        .filter(is_active=True)
        .select_related("owner", "category")
        .order_by("id")[:1000]
    )
    groups = defaultdict(list)
    for cat in cats:
        key = _base_family_key(cat)
        if key:
            groups[key].append(cat)

    suggestions = []
    for key, items in groups.items():
        if len(items) < 2:
            continue
        # Prefer Superuser item as parent, otherwise earliest id
        items_sorted = sorted(items, key=lambda c: (0 if c.owner.is_superuser else 1, c.id))
        parent = items_sorted[0]
        children = items_sorted[1:]
        suggestions.append({
            "family_key": key,
            "parent": {
                "id": parent.id,
                "name": parent.name,
                "brand_name": parent.brand_name or "",
                "sku": parent.sku,
                "barcode_gtin": parent.barcode_gtin or "",
                "base_price": str(parent.base_price or "0.00"),
                "is_superuser": bool(parent.owner.is_superuser),
            },
            "children": [
                {
                    "id": ch.id,
                    "name": ch.name,
                    "brand_name": ch.brand_name or "",
                    "sku": ch.sku,
                    "barcode_gtin": ch.barcode_gtin or "",
                    "base_price": str(ch.base_price or "0.00"),
                    "is_superuser": bool(ch.owner.is_superuser),
                }
                for ch in children
            ],
        })
        if len(suggestions) >= max_groups:
            break
    return suggestions


def find_gs1_candidates(max_items=50):
    """Find (a) genuine GS1 barcodes accidentally placed in SKU and (b) invalid non-empty GS1 fields."""
    misplaced = []
    invalid_gtin = []
    cats = CoreCatalogProfile.objects.filter(is_active=True).only(
        "id", "name", "brand_name", "sku", "barcode_gtin"
    ).order_by("id")[:2000]

    for cat in cats:
        gtin = (cat.barcode_gtin or "").strip()
        sku = (cat.sku or "").strip()
        if not gtin and sku:
            digits = normalize_gtin(sku)
            if len(digits) in (8, 12, 13, 14):
                ok, norm, label = validate_gs1_gtin(digits)
                if ok:
                    misplaced.append({
                        "id": cat.id,
                        "name": cat.name,
                        "sku": sku,
                        "detected_gtin": norm,
                        "format_label": label,
                    })
        elif gtin:
            ok, norm, msg = validate_gs1_gtin(gtin)
            if not ok:
                invalid_gtin.append({
                    "id": cat.id,
                    "name": cat.name,
                    "barcode_gtin": gtin,
                    "error": msg,
                })
        if len(misplaced) + len(invalid_gtin) >= max_items:
            break
    return {"misplaced": misplaced, "invalid_gtin": invalid_gtin}


def merge_catalogue_as_variant(parent_id, child_id):
    """Safely merge child catalogue into parent as a CatalogVariantProfile (never deletes child)."""
    if int(parent_id) == int(child_id):
        return {"ok": False, "error": "Parent and child cannot be the same item.", "status": 400}

    with transaction.atomic():
        parent = CoreCatalogProfile.objects.select_for_update().filter(id=parent_id).first()
        child = CoreCatalogProfile.objects.select_for_update().filter(id=child_id).first()
        if not parent or not child:
            return {"ok": False, "error": "Parent or child catalogue not found.", "status": 404}
        if not child.is_active:
            return {"ok": False, "error": "Child item is already inactive/merged.", "status": 409}

        var_sku = f"VAR-{child.id}-{parent.id}"
        if CatalogVariantProfile.objects.filter(sku=var_sku).exists():
            var_sku = f"VAR-{child.id}-{parent.id}-M"

        p_price = Decimal(str(parent.base_price or "0.00"))
        c_price = Decimal(str(child.base_price or "0.00"))
        diff = (c_price - p_price).quantize(Decimal("0.01"))

        variant = CatalogVariantProfile.objects.create(
            catalogue=parent,
            variant_name=child.name[:150],
            sku=var_sku[:100],
            gtin_barcode=(child.barcode_gtin or "")[:50],
            attributes_json={
                "merged_from_catalogue_id": child.id,
                "original_name": child.name,
                "original_sku": child.sku,
                "original_barcode": child.barcode_gtin or "",
            },
            b2b_moq=max(1, int(child.min_order_quantity or 1)),
            price_adjustment=diff,
            stock_quantity=0,
            is_active=True,
        )

        # Preserve child safely (no delete!) for Orders/Invoices/GST/Undo integrity
        child.mapped_from = parent
        child.is_active = False
        child.save(update_fields=["mapped_from", "is_active", "updated_at"])

    return {
        "ok": True,
        "variant_id": variant.id,
        "parent_id": parent.id,
        "child_id": child.id,
        "message": f"Merged '{child.name}' into '{parent.name}' as variant ({variant.sku}).",
        "status": 200,
    }


def apply_gs1_reclassify(catalogue_id):
    """Move a verified GS1 Mod-10 barcode detected inside SKU into barcode_gtin (keeps SKU intact)."""
    cat = CoreCatalogProfile.objects.filter(id=catalogue_id).first()
    if not cat:
        return {"ok": False, "error": "Catalogue not found.", "status": 404}
    digits = normalize_gtin(cat.sku or "")
    ok, norm, label = validate_gs1_gtin(digits)
    if not ok:
        return {"ok": False, "error": f"SKU is not a valid GS1 barcode: {label}", "status": 400}
    cat.barcode_gtin = norm
    cat.save(update_fields=["barcode_gtin", "updated_at"])
    return {
        "ok": True,
        "id": cat.id,
        "barcode_gtin": norm,
        "format_label": label,
        "message": f"Classified '{cat.name}' with genuine {label}: {norm}",
        "status": 200,
    }
