from decimal import Decimal
from django.db import transaction
from django.utils import timezone

from apps.finances.services.erp_gst_service import compute_gst_split, get_or_create_business_profile
from apps.finances.taxes.models.erp_models import (
    ERPItem,
    ERPParty,
    ERPPurchaseDocument,
    ERPSalesDocument,
)


def sync_catalog_to_erp_item(catalogue):
    if not catalogue or not getattr(catalogue, "owner_id", None):
        return None
    from django.apps import apps as django_apps; InventoryProfile = django_apps.get_model('inventories', 'InventoryProfile')

    sku = (catalogue.sku or f"CAT-{catalogue.id}")[:64]
    inv = InventoryProfile.objects.filter(owner_id=catalogue.owner_id, catalogue_id=catalogue.id).first()
    stock_qty = Decimal(str(inv.stock_quantity)) if inv else Decimal("0")

    low_stock = Decimal(str(getattr(inv, "low_stock_threshold", 5) or 5)) if inv else Decimal("5")
    item, _ = ERPItem.objects.update_or_create(
        owner_id=catalogue.owner_id,
        sku=sku,
        defaults={
            "catalogue_ref_id": catalogue.id,
            "name": catalogue.name[:180],
            "hsn_sac": (catalogue.hsn_sac_code or "")[:24],
            "gst_rate": Decimal(str(catalogue.gst_percentage or 0)),
            "mrp": Decimal(str(catalogue.mrp_price or catalogue.base_price or 0)),
            "sale_price": Decimal(str(catalogue.base_price or catalogue.mrp_price or 0)),
            "unit": (catalogue.unit or "PCS")[:24],
            "stock_qty": stock_qty,
            "reorder_level": low_stock,
        },
    )
    return item


def sync_erp_stock_to_marketplace(erp_item):
    if not erp_item or (not erp_item.sku and not erp_item.catalogue_ref_id):
        return 0
    from django.apps import apps as django_apps; InventoryProfile = django_apps.get_model('inventories', 'InventoryProfile')

    qs = InventoryProfile.objects.none()
    if erp_item.catalogue_ref_id and str(erp_item.catalogue_ref_id).strip().isdigit():
        qs = InventoryProfile.objects.filter(owner_id=erp_item.owner_id, catalogue_id=erp_item.catalogue_ref_id)
    if not qs.exists() and erp_item.sku:
        qs = InventoryProfile.objects.filter(owner_id=erp_item.owner_id, sku=erp_item.sku)
    updated = 0
    for inv in qs:
        new_qty = max(int(erp_item.stock_qty), 0)
        if inv.stock_quantity != new_qty:
            inv.stock_quantity = new_qty
            inv.is_in_stock = new_qty > 0
            inv.save(update_fields=["stock_quantity", "is_in_stock", "updated_at"])
            updated += 1
    return updated


def sync_order_to_erp(order):
    if not order:
        return []
    items = list(order.items.select_related("catalogue", "catalogue__owner").all()) if hasattr(order, "items") else []
    if not items:
        from django.apps import apps as django_apps; OrderItem = django_apps.get_model('orders', 'OrderItem')
        items = list(OrderItem.objects.filter(order=order).select_related("catalogue", "catalogue__owner"))

    grouped = {}
    for oi in items:
        cat = oi.catalogue
        if not cat or not cat.owner_id:
            continue
        grouped.setdefault(cat.owner_id, []).append(oi)

    created_docs = []
    buyer = getattr(order, "user", None)
    buyer_name = (
        getattr(buyer, "get_full_name", lambda: "")() or getattr(buyer, "username", "") or getattr(buyer, "email", "") or f"Buyer #{order.user_id}"
    )[:180]
    buyer_email = getattr(buyer, "email", "") or ""
    buyer_phone = getattr(buyer, "phone_number", "") or getattr(buyer, "mobile", "") or ""

    for owner_id, owner_items in grouped.items():
        with transaction.atomic():
            party, _ = ERPParty.objects.get_or_create(
                owner_id=owner_id,
                name=buyer_name,
                defaults={
                    "role": "CUSTOMER",
                    "email": buyer_email[:120],
                    "phone": str(buyer_phone)[:32],
                    "billing_address": str(order.billing_address or order.shipping_address or "")[:500],
                },
            )
            profile = get_or_create_business_profile_by_id(owner_id)
            doc_num = f"MKT-{order.order_number}-{owner_id}"[:48]
            subtotal = Decimal("0")
            cgst_tot = Decimal("0")
            sgst_tot = Decimal("0")
            igst_tot = Decimal("0")
            lines = []
            for oi in owner_items:
                line_sub = Decimal(str(oi.subtotal or (oi.unit_price * oi.quantity)))
                gst_rate = Decimal(str(getattr(oi.catalogue, "gst_percentage", 0) or 0))
                split = compute_gst_split(profile, line_sub, gst_rate, is_interstate=False)
                subtotal += line_sub
                cgst_tot += Decimal(str(split.get("cgst", 0)))
                sgst_tot += Decimal(str(split.get("sgst", 0)))
                igst_tot += Decimal(str(split.get("igst", 0)))
                lines.append({
                    "name": oi.catalogue.name,
                    "sku": oi.catalogue.sku or f"CAT-{oi.catalogue_id}",
                    "qty": oi.quantity,
                    "rate": str(oi.unit_price),
                    "gst_rate": str(gst_rate),
                    "amount": str(line_sub),
                })

            total = subtotal + cgst_tot + sgst_tot + igst_tot
            status_map = {"CANCELLED": "VOID", "REFUNDED": "VOID", "DELIVERED": "PAID", "COMPLETED": "PAID"}
            doc_status = status_map.get(str(order.status).upper(), "SENT")
            bal = Decimal("0") if doc_status in ("PAID", "VOID") else total

            doc, _ = ERPSalesDocument.objects.update_or_create(
                owner_id=owner_id,
                doc_number=doc_num,
                defaults={
                    "doc_type": "INVOICE",
                    "party": party,
                    "party_name": party.name,
                    "doc_date": order.created_at.date() if order.created_at else timezone.localdate(),
                    "items_json": lines,
                    "subtotal": subtotal,
                    "cgst_total": cgst_tot,
                    "sgst_total": sgst_tot,
                    "igst_total": igst_tot,
                    "grand_total": total,
                    "amount_paid": total - bal,
                    "status": doc_status,
                    "notes": f"Auto-synced from Marketplace Order #{order.order_number} ({order.payment_method})",
                },
            )
            created_docs.append(doc.id)
    return created_docs


def get_or_create_business_profile_by_id(owner_id):
    from django.contrib.auth import get_user_model
    User = get_user_model()
    u = User.objects.get(id=owner_id)
    return get_or_create_business_profile(u)


def bulk_sync_user_marketplace(user):
    from django.apps import apps as django_apps; CoreCatalogProfile = django_apps.get_model('core_catalogs', 'CoreCatalogProfile')
    from django.apps import apps as django_apps; OrderItem = django_apps.get_model('orders', 'OrderItem')

    cat_count = 0
    for cat in CoreCatalogProfile.objects.filter(owner=user):
        sync_catalog_to_erp_item(cat)
        cat_count += 1

    order_ids = list(
        OrderItem.objects.filter(catalogue__owner=user).values_list("order_id", flat=True).distinct()[:100]
    )
    from django.apps import apps as django_apps; OrderProfile = django_apps.get_model('orders', 'OrderProfile')
    ord_count = 0
    for ord_obj in OrderProfile.objects.filter(id__in=order_ids):
        sync_order_to_erp(ord_obj)
        ord_count += 1
    return {"catalogs_synced": cat_count, "orders_synced": ord_count}
