from apps.catalogs.categories.models.category_profile import CategoryProfile
from apps.catalogs.core_catalogs.models.core_catalog_models import CoreCatalogProfile
from apps.catalogs.inventories.models.inventory_profile import InventoryProfile


class SellerPortalSelector:
    @staticmethod
    def get_owner_catalogues(user):
        return CoreCatalogProfile.objects.filter(owner=user)

    @staticmethod
    def get_owner_catalogues_with_category(user):
        return CoreCatalogProfile.objects.filter(owner=user).select_related('category').order_by('-created_at')

    @staticmethod
    def get_owner_catalogues_ordered(user):
        return CoreCatalogProfile.objects.filter(owner=user).order_by('name')

    @staticmethod
    def get_active_categories():
        return CategoryProfile.objects.filter(is_active=True).order_by('name')

    @staticmethod
    def get_owner_inventories(user):
        return InventoryProfile.objects.filter(owner=user)

    @staticmethod
    def get_owner_inventories_detailed(user):
        return InventoryProfile.objects.filter(owner=user).select_related('product').order_by('-updated_at')
