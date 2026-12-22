import logging
import threading
from django.apps import apps
from django.db.models.signals import post_save

logger = logging.getLogger(__name__)
_sync_state = threading.local()


def _is_syncing():
    return getattr(_sync_state, "active", False)


def on_catalog_saved(sender, instance, **kwargs):
    if _is_syncing():
        return
    from apps.finances.services.marketplace_erp_sync import sync_catalog_to_erp_item
    _sync_state.active = True
    try:
        sync_catalog_to_erp_item(instance)
    except Exception:
        logger.exception("Marketplace -> ERP catalog sync failed")
    finally:
        _sync_state.active = False


def on_inventory_saved(sender, instance, **kwargs):
    if _is_syncing():
        return
    from apps.finances.services.marketplace_erp_sync import sync_catalog_to_erp_item
    _sync_state.active = True
    try:
        if instance.catalogue_id:
            sync_catalog_to_erp_item(instance.catalogue)
    except Exception:
        logger.exception("Inventory -> ERP catalog sync failed")
    finally:
        _sync_state.active = False


def on_erp_item_saved(sender, instance, update_fields=None, **kwargs):
    if _is_syncing():
        return
    if update_fields is not None and "stock_qty" not in update_fields:
        return
    from apps.finances.services.marketplace_erp_sync import sync_erp_stock_to_marketplace
    _sync_state.active = True
    try:
        sync_erp_stock_to_marketplace(instance)
    except Exception:
        logger.exception("ERP -> Marketplace stock sync failed")
    finally:
        _sync_state.active = False


def on_order_saved(sender, instance, **kwargs):
    from apps.finances.services.marketplace_erp_sync import sync_order_to_erp
    try:
        sync_order_to_erp(instance)
    except Exception:
        logger.exception("Order -> ERP sync failed")


def _connect():
    Cat = apps.get_model("core_catalogs", "CoreCatalogProfile")
    Inv = apps.get_model("inventories", "InventoryProfile")
    Erp = apps.get_model("taxes", "ERPItem")
    Ord = apps.get_model("orders", "OrderProfile")

    post_save.connect(on_catalog_saved, sender=Cat, dispatch_uid="brovex_sync_catalog_to_erp")
    post_save.connect(on_inventory_saved, sender=Inv, dispatch_uid="brovex_sync_inventory_to_erp")
    post_save.connect(on_erp_item_saved, sender=Erp, dispatch_uid="brovex_sync_erp_to_inventory")
    post_save.connect(on_order_saved, sender=Ord, dispatch_uid="brovex_sync_order_to_erp")


_connect()

# === AUTO B2B MIRROR (Sales Invoice <-> Purchase Bill, PO <-> Sales Order) ===
from django.db.models.signals import post_save as _b2b_post_save
from django.dispatch import receiver as _b2b_receiver
from apps.finances.taxes.models.erp_models import (
    ERPPurchaseDocument as _B2B_ERPPurchaseDocument,
    ERPSalesDocument as _B2B_ERPSalesDocument,
)
from apps.common.services.b2b_mirror_service import (
    mirror_purchase_po_to_sales_order as _mirror_po_to_so,
    mirror_sales_invoice_to_purchase_bill as _mirror_inv_to_bill,
)


@_b2b_receiver(_b2b_post_save, sender=_B2B_ERPSalesDocument)
def _on_sales_invoice_mirror(sender, instance, created, **kwargs):
    if created and getattr(instance, "doc_type", "") == "INVOICE":
        _mirror_inv_to_bill(instance)


@_b2b_receiver(_b2b_post_save, sender=_B2B_ERPPurchaseDocument)
def _on_purchase_po_mirror(sender, instance, created, **kwargs):
    if created and getattr(instance, "doc_type", "") == "PO":
        _mirror_po_to_so(instance)
