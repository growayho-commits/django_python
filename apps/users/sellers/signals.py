import os
import sys
import threading
from django.db import transaction
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from apps.users.sellers.models.seller_profile import SellerProfile


def _should_skip(instance):
    if getattr(instance, "_from_erp_bridge", False):
        return True
    if os.environ.get("PYTEST_CURRENT_TEST") or "test" in sys.argv:
        return True
    return False


@receiver(post_save, sender=SellerProfile)
def sync_seller_save_to_erp(sender, instance, **kwargs):
    if _should_skip(instance):
        return

    def _push():
        try:
            from apps.common.brovex_erp_bridge import BrovexErpBridge
            u = getattr(instance, "user", None)
            email = (getattr(u, "email", "") or getattr(u, "username", "") or "") if u else ""
            BrovexErpBridge().provision_erp_company(
                name=instance.store_name or f"Store-{instance.user_id}",
                code=f"BRX{instance.user_id:05d}",
                industry_mode="wholesale_distribution",
                gstin=instance.gstin or "",
                brovex_org_id=str(instance.user_id),
                owner_email=email,
                is_manufacturer=False,
                is_trader=True,
                is_service_provider=False,
            )
        except Exception:
            pass

    transaction.on_commit(lambda: threading.Thread(target=_push, daemon=True).start())


@receiver(post_delete, sender=SellerProfile)
def sync_seller_delete_to_erp(sender, instance, **kwargs):
    if _should_skip(instance):
        return

    def _push_del():
        try:
            from apps.common.brovex_erp_bridge import BrovexErpBridge
            BrovexErpBridge().delete_erp_company(
                brovex_org_id=str(instance.user_id),
                code=f"BRX{instance.user_id:05d}",
            )
        except Exception:
            pass

    threading.Thread(target=_push_del, daemon=True).start()

def _get_catalog_qty(cat):
    try:
        inv = getattr(cat, "inventory", None)
        if inv:
            return float(getattr(inv, "stock_quantity", 0) or 0)
    except Exception:
        pass
    return 0


from apps.catalogs.core_catalogs.models.core_catalog_models import CoreCatalogProfile


@receiver(post_save, sender=CoreCatalogProfile)
def sync_catalog_save_to_erp(sender, instance, **kwargs):
    if _should_skip(instance) or not instance.owner_id:
        return
    if not SellerProfile.objects.filter(user_id=instance.owner_id).exists():
        return

    def _push_cat():
        try:
            from apps.common.brovex_erp_bridge import BrovexErpBridge
            BrovexErpBridge().push_payload({
                "type": "catalogue_item",
                "action": "upsert",
                "brovex_org_id": str(instance.owner_id),
                "brovex_catalog_id": str(instance.id),
                "sku": instance.sku or f"CAT-{instance.id}",
                "name": instance.name[:100],
                "unit_price": float(instance.base_price or 0),
                "gst_pct": float(instance.gst_percentage or 0),
                "hsn_code": instance.hsn_sac_code or "",
                "qty": _get_catalog_qty(instance),
            })
        except Exception:
            pass

    transaction.on_commit(lambda: threading.Thread(target=_push_cat, daemon=True).start())


@receiver(post_delete, sender=CoreCatalogProfile)
def sync_catalog_delete_to_erp(sender, instance, **kwargs):
    if _should_skip(instance) or not instance.owner_id:
        return

    def _push_cat_del():
        try:
            from apps.common.brovex_erp_bridge import BrovexErpBridge
            BrovexErpBridge().push_payload({
                "type": "catalogue_item",
                "action": "delete",
                "brovex_org_id": str(instance.owner_id),
                "brovex_catalog_id": str(instance.id),
                "sku": instance.sku or f"CAT-{instance.id}",
            })
        except Exception:
            pass

    threading.Thread(target=_push_cat_del, daemon=True).start()
