"""Brovex Shared Reference Library Service (Zero-Migration, Strict Privacy).

Rules:
- Priority 1: Approved Superuser catalogues with genuine GS1 barcode_gtin.
- Priority 2: Earliest approved Seller catalogues with genuine GS1 barcode_gtin.
- Privacy: NEVER expose another seller's base_price (selling price), sku, or stock.
- Links cloned items back via `mapped_from` for future Buy-Box & Merge tracking.
"""
import uuid
from decimal import Decimal, InvalidOperation

from django.db.models import Q

from apps.catalogs.catalog_medias.models.catalog_media_profile import CatalogMediaProfile
from apps.catalogs.core_catalogs.models import CoreCatalogProfile


def _safe_decimal(val, default="0.00"):
    try:
        d = Decimal(str(val).strip())
        return d if d >= 0 else Decimal(default)
    except (InvalidOperation, ValueError, TypeError):
        return Decimal(default)


def search_shared_references(query, user, limit=25):
    """Search approved GS1 catalogues across Superuser (P1) and Sellers (P2) without leaking prices."""
    q = (query or "").strip()
    qs = (
        CoreCatalogProfile.objects
        .filter(approval_status="approved")
        .exclude(barcode_gtin="")
        .exclude(barcode_gtin__isnull=True)
        .select_related("owner", "category")
        .prefetch_related("media")
    )
    if q:
        qs = qs.filter(
            Q(name__icontains=q)
            | Q(brand_name__icontains=q)
            | Q(barcode_gtin__icontains=q)
            | Q(hsn_sac_code__icontains=q)
        )

    # Deduplicate by barcode_gtin: Superuser wins over Seller, earliest id wins ties
    seen_codes = {}
    for cat in qs.order_by("-owner__is_superuser", "id")[: limit * 4]:
        code_key = (cat.barcode_gtin or "").strip().lower()
        if not code_key or code_key in seen_codes:
            continue
        seen_codes[code_key] = cat
        if len(seen_codes) >= limit:
            break

    own_codes = set()
    if user and getattr(user, "is_authenticated", False):
        own_codes = {
            (c or "").strip().lower()
            for c in CoreCatalogProfile.objects.filter(owner=user)
            .exclude(barcode_gtin="")
            .values_list("barcode_gtin", flat=True)
        }

    results = []
    for code_key, cat in seen_codes.items():
        primary_img = ""
        try:
            media_obj = cat.media.filter(is_primary=True).first() or cat.media.first()
            if media_obj:
                primary_img = media_obj.media_url or ""
        except Exception:
            pass
        results.append({
            "id": cat.id,
            "name": cat.name,
            "brand_name": cat.brand_name or "",
            "barcode_gtin": cat.barcode_gtin,
            "hsn_sac_code": cat.hsn_sac_code or "",
            "gst_percentage": str(cat.gst_percentage or "0.00"),
            "unit": cat.unit or "unit",
            "weight_grams": cat.weight_grams or 0,
            "category_name": cat.category.name if cat.category_id else "",
            "image_url": primary_img,
            "source_tier": "BROVEX_SUPERUSER_MASTER" if cat.owner.is_superuser else "BROVEX_SHARED_STANDARD",
            "already_in_shop": code_key in own_codes,
        })
    return results


def clone_shared_reference(ref_id, user, selling_price, mrp_price=None, listing_mode="both"):
    """Clone safe metadata from a Shared Reference item into user's own shop."""
    ref = (
        CoreCatalogProfile.objects
        .filter(id=ref_id, approval_status="approved")
        .exclude(barcode_gtin="")
        .first()
    )
    if not ref:
        return {"ok": False, "error": "Shared reference item not found.", "status": 404}

    code = (ref.barcode_gtin or "").strip()
    if CoreCatalogProfile.objects.filter(owner=user, barcode_gtin__iexact=code).exists():
        return {"ok": False, "error": "This GS1 barcode is already in your shop.", "status": 409}

    price = _safe_decimal(selling_price, "0.00")
    mrp = _safe_decimal(mrp_price if mrp_price not in (None, "") else price, "0.00")
    mode = listing_mode if listing_mode in {"pos_only", "marketplace", "both"} else "both"

    if mode != "pos_only" and price <= 0:
        return {"ok": False, "error": "Selling price must be greater than 0 for marketplace listing.", "status": 400}

    safe_name = ref.name
    if CoreCatalogProfile.objects.filter(name__iexact=safe_name).exists():
        safe_name = f"{ref.name[:160]} ({user.id}-{code[-4:]})"

    is_super = bool(getattr(user, "is_superuser", False))
    approval = "approved" if (is_super or mode == "pos_only") else "pending"

    cloned = CoreCatalogProfile.objects.create(
        owner=user,
        category=ref.category,
        mapped_from=ref,
        name=safe_name,
        sku=f"BRX-{uuid.uuid4().hex[:8].upper()}",
        barcode_gtin=code,
        brand_name=ref.brand_name,
        description=ref.description,
        key_features=ref.key_features,
        in_box_contents=ref.in_box_contents,
        warranty_summary=ref.warranty_summary,
        return_policy=ref.return_policy,
        country_of_origin=ref.country_of_origin,
        certifications=ref.certifications,
        hsn_sac_code=ref.hsn_sac_code,
        gst_percentage=ref.gst_percentage,
        unit=ref.unit,
        weight_grams=ref.weight_grams,
        length_cm=ref.length_cm,
        width_cm=ref.width_cm,
        height_cm=ref.height_cm,
        is_fragile=ref.is_fragile,
        requires_cold_chain=ref.requires_cold_chain,
        dietary_type=ref.dietary_type,
        shelf_life_days=ref.shelf_life_days,
        is_expiry_tracked=ref.is_expiry_tracked,
        base_price=price,
        mrp_price=mrp,
        min_order_quantity=1,
        delivery_scope="all_india",
        trade_channel="b2c",
        listing_mode=mode,
        approval_status=approval,
        is_active=True,
    )

    try:
        src_media = ref.media.filter(is_primary=True).first() or ref.media.first()
        if src_media and src_media.media_url:
            CatalogMediaProfile.objects.create(
                catalogue=cloned,
                media_url=src_media.media_url,
                alt_text=src_media.alt_text or cloned.name,
                is_primary=True,
            )
    except Exception:
        pass

    return {
        "ok": True,
        "id": cloned.id,
        "name": cloned.name,
        "sku": cloned.sku,
        "barcode_gtin": cloned.barcode_gtin,
        "base_price": str(cloned.base_price),
        "approval_status": cloned.approval_status,
        "message": f"Added '{cloned.name}' to your shop!",
        "status": 201,
    }
