import html
import json
import re
import urllib.request
import uuid

from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone

from apps.catalogs.catalog_medias.models.catalog_media_profile import CatalogMediaProfile
from apps.catalogs.core_catalogs.models.core_catalog_models import CoreCatalogProfile
from apps.catalogs.core_catalogs.services.ai_catalogue_analyzer import analyze_catalogue_input
from apps.catalogs.core_catalogs.services.workspace_extras_service import CatalogueWorkspaceService
from apps.catalogs.inventories.models.inventory_profile import InventoryProfile
from apps.catalogs.specifications.models.specification_profile import SpecificationProfile
from apps.catalogs.variants.models.variant_profile import CatalogVariantProfile


def fetch_external_catalogue_data(source_url: str) -> dict:
    """Fetch title, description, image, and price from an external webpage or JSON feed."""
    req = urllib.request.Request(source_url, headers={"User-Agent": "Mozilla/5.0 HybridMarketplaceSync/1.0"})
    with urllib.request.urlopen(req, timeout=12) as resp:
        raw = resp.read().decode("utf-8", errors="ignore")

    title, desc, image_url, price = "", "", "", None
    if raw.lstrip().startswith("{"):
        data = json.loads(raw)
        title = str(data.get("name") or data.get("title") or "")
        desc = str(data.get("description") or "")
        image_url = str(data.get("image") or data.get("image_url") or "")
        price = data.get("price") or data.get("base_price")
    else:
        def _meta(prop):
            m = re.search(rf'<meta[^>]+(?:property|name)=["\']{prop}["\'][^>]+content=["\']([^"\']+)["\']', raw, re.I)
            return html.unescape(m.group(1).strip()) if m else ""

        title = _meta("og:title") or _meta("twitter:title")
        if not title:
            tm = re.search(r"<title[^>]*>(.*?)</title>", raw, re.I | re.S)
            title = html.unescape(tm.group(1).strip()) if tm else ""
        desc = _meta("og:description") or _meta("description")
        image_url = _meta("og:image")
        pm = re.search(r'(?:price|amount)["\']?\s*[:=]\s*["\']?(\d+(?:\.\d{1,2})?)', raw, re.I)
        if pm:
            price = float(pm.group(1))

    ai_fill = analyze_catalogue_input(hint_name=title or source_url)
    if desc:
        ai_fill["description"] = desc[:600]
    ai_fill["external_source_url"] = source_url
    ai_fill["image_url"] = image_url
    ai_fill["price"] = price
    return ai_fill


def sync_catalogue_from_external_url(catalogue: CoreCatalogProfile) -> bool:
    """Re-sync an existing catalogue linked to external_source_url."""
    if not catalogue.external_source_url:
        return False
    data = fetch_external_catalogue_data(catalogue.external_source_url)
    changed = False
    if data.get("price"):
        catalogue.base_price = data["price"]
        changed = True
    if data.get("description"):
        catalogue.description = data["description"]
        changed = True
    catalogue.last_synced_at = timezone.now()
    catalogue.save(update_fields=["base_price", "description", "last_synced_at"] if changed else ["last_synced_at"])
    return True


@transaction.atomic
def clone_existing_catalogue(
    source_id,
    request_user,
    selected_owner_id: str,
    can_commission: bool,
    base_price,
    mrp_price,
    stock_qty: int,
    delivery_scope: str,
    delivery_locations: list,
) -> CoreCatalogProfile:
    """Option 3: Map / Clone an approved catalogue so another Seller/Merchant can offer it with their own price & stock."""
    source = get_object_or_404(CoreCatalogProfile, pk=source_id)
    cloned = CoreCatalogProfile(
        category=source.category,
        name=source.name,
        sku=f"MAP-{uuid.uuid4().hex[:7].upper()}",
        brand_name=source.brand_name,
        description=source.description,
        key_features=list(source.key_features or []),
        in_box_contents=source.in_box_contents,
        warranty_summary=source.warranty_summary,
        return_policy=source.return_policy,
        country_of_origin=source.country_of_origin,
        certifications=source.certifications,
        lead_time_days=source.lead_time_days,
        sample_available=source.sample_available,
        search_tags=source.search_tags,
        hsn_sac_code=source.hsn_sac_code,
        gst_percentage=source.gst_percentage,
        unit=source.unit,
        mrp_price=mrp_price or source.mrp_price,
        base_price=base_price or source.base_price,
        min_order_quantity=source.min_order_quantity,
        max_order_quantity=source.max_order_quantity,
        transport_included=source.transport_included,
        delivery_scope=delivery_scope or source.delivery_scope,
        delivery_locations=delivery_locations if delivery_locations else list(source.delivery_locations or []),
        mapped_from=source,
        approval_status="approved" if request_user.is_superuser else "pending",
    )
    CatalogueWorkspaceService.assign_catalogue_owner_and_channel(cloned, request_user, selected_owner_id, can_commission)
    cloned.save()

    for m in source.medias.all():
        CatalogMediaProfile.objects.create(
            catalogue=cloned, media_type=m.media_type, media_url=m.media_url,
            alt_text=m.alt_text, is_primary=m.is_primary, display_order=m.display_order,
        )
    for sp in source.specifications.all():
        SpecificationProfile.objects.create(
            catalogue=cloned, spec_group=sp.spec_group, spec_key=sp.spec_key,
            spec_value=sp.spec_value, display_order=sp.display_order,
        )
    for v in source.variants.all():
        CatalogVariantProfile.objects.create(
            catalogue=cloned, variant_name=v.variant_name,
            sku=f"{cloned.sku}-{v.pk}", price_adjustment=v.price_adjustment,
            stock_quantity=max(0, int(stock_qty or 0)), is_active=True,
        )
    qty = max(0, int(stock_qty or 0))
    InventoryProfile.objects.create(
        catalogue=cloned, sku=cloned.sku, owner=cloned.owner or request_user,
        stock_quantity=qty, is_in_stock=qty > 0,
    )
    return cloned


@transaction.atomic
def bulk_import_from_json_feed(feed_url: str, request_user, selected_owner_id: str = "", can_commission: bool = False) -> int:
    """Inbound Bulk JSON Feed Sync: imports or updates multiple catalogues from a partner JSON feed."""
    req = urllib.request.Request(feed_url, headers={"User-Agent": "Mozilla/5.0 HybridMarketplaceBulkSync/1.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    items = payload if isinstance(payload, list) else (payload.get("catalogues") or payload.get("items") or [])
    count = 0
    for row in items[:25]:
        name = str(row.get("name") or row.get("title") or "").strip()
        if not name:
            continue
        ai = analyze_catalogue_input(hint_name=name)
        cat = CoreCatalogProfile.objects.filter(name=name, owner=request_user).first()
        if cat:
            cat.base_price = row.get("base_price") or row.get("price") or cat.base_price
            cat.last_synced_at = timezone.now()
            cat.save(update_fields=["base_price", "last_synced_at"])
        else:
            cat = CoreCatalogProfile(
                name=name,
                category_id=ai.get("category_id") or None,
                description=str(row.get("description") or ai.get("description") or ""),
                key_features=ai.get("key_features") or [],
                in_box_contents=ai.get("in_box_contents") or "",
                hsn_sac_code=str(row.get("hsn_sac_code") or ai.get("hsn_sac_code") or "9999"),
                gst_percentage=row.get("gst_percentage") or ai.get("gst_percentage") or 18.0,
                base_price=row.get("base_price") or row.get("price") or 499.00,
                mrp_price=row.get("mrp_price") or row.get("base_price") or row.get("price") or 599.00,
                external_source_url=feed_url,
                last_synced_at=timezone.now(),
                approval_status="approved" if request_user.is_superuser else "pending",
            )
            CatalogueWorkspaceService.assign_catalogue_owner_and_channel(cat, request_user, selected_owner_id, can_commission)
            cat.save()
            img_u = str(row.get("image") or row.get("image_url") or "").strip()
            if img_u:
                CatalogMediaProfile.objects.create(catalogue=cat, media_type="image", media_url=img_u, alt_text=name, is_primary=True)
            InventoryProfile.objects.create(catalogue=cat, sku=cat.sku, owner=cat.owner or request_user, stock_quantity=int(row.get("stock") or 20), is_in_stock=True)
        count += 1
    return count
