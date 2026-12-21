import logging
from django.db.models.signals import post_save
from django.dispatch import receiver

logger = logging.getLogger(__name__)


@receiver(post_save, sender="core_catalogs.CoreCatalogProfile")
def on_catalog_saved(sender, instance, **kwargs):
    from apps.finances.services.marketplace_erp_sync import sync_catalog_to_erp_item
    try:
        sync_catalog_to_erp_item(instance)
    except Exception:
        logger.exception("Marketplace <-> ERP signal sync failed")


@receiver(post_save, sender="inventories.InventoryProfile")
def on_inventory_saved(sender, instance, **kwargs):
    from apps.finances.services.marketplace_erp_sync import sync_catalog_to_erp_item
    try:
        if instance.catalogue_id:
            sync_catalog_to_erp_item(instance.catalogue)
    except Exception:
        logger.exception("Marketplace <-> ERP signal sync failed")


@receiver(post_save, sender="orders.OrderProfile")
def on_order_saved(sender, instance, **kwargs):
    from apps.finances.services.marketplace_erp_sync import sync_order_to_erp
    try:
        sync_order_to_erp(instance)
    except Exception:
        logger.exception("Marketplace <-> ERP signal sync failed")

