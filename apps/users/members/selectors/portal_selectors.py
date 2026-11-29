from apps.catalogs.catalog_wishlist.models.catalog_wishlist_profile import CatalogWishlistProfile
from apps.catalogs.categories.models.category_profile import CategoryProfile
from apps.catalogs.core_catalogs.models.core_catalog_models import CoreCatalogProfile
from apps.users.superusers.models.role_upgrade_request import RoleUpgradeRequest


class MemberPortalSelector:
    @staticmethod
    def get_active_catalogues():
        return CoreCatalogProfile.objects.filter(is_active=True)

    @staticmethod
    def get_active_categories():
        return CategoryProfile.objects.filter(is_active=True).order_by('name')

    @staticmethod
    def get_wishlisted_items(email):
        return CatalogWishlistProfile.objects.filter(user_identifier=email)

    @staticmethod
    def get_my_role_requests(user):
        return RoleUpgradeRequest.objects.filter(user=user).order_by('-created_at')
