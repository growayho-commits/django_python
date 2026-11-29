from apps.catalogs.core_catalogs.models.core_catalog_models import CoreCatalogProfile
from apps.catalogs.inventories.models.inventory_profile import InventoryProfile


class SellerPortalService:
    @staticmethod
    def create_catalogue(owner, category_id, name, base_price, unit, description):
        return CoreCatalogProfile.objects.create(
            owner=owner, category_id=category_id, name=name, base_price=base_price, unit=unit, description=description
        )

    @staticmethod
    def upsert_inventory(owner, product_id, sku, stock_quantity, low_stock_threshold, warehouse_location):
        return InventoryProfile.objects.update_or_create(
            sku=sku,
            defaults={
                'owner': owner,
                'product_id': product_id,
                'stock_quantity': stock_quantity,
                'low_stock_threshold': low_stock_threshold,
                'warehouse_location': warehouse_location,
            },
        )
