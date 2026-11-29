from apps.catalogs.catalog_wishlist.models.catalog_wishlist_profile import CatalogWishlistProfile
from apps.marketing_leads.carts.models.cart_profile import CartItem, CartProfile


class MemberPortalService:
    @staticmethod
    def add_to_cart(user, catalogue, qty: int):
        cart, _ = CartProfile.objects.get_or_create(user=user)
        item, created = CartItem.objects.get_or_create(
            cart=cart,
            product_id=str(catalogue.id),
            defaults={'quantity': qty, 'unit_price': catalogue.base_price},
        )
        if not created:
            item.quantity += qty
            item.unit_price = catalogue.base_price
            item.save()
        return item

    @staticmethod
    def toggle_wishlist(user_email: str, catalogue):
        product_key = f"PROD-{catalogue.id}"
        existing = CatalogWishlistProfile.objects.filter(user_identifier=user_email, product_sku=product_key).first()
        if existing:
            existing.delete()
            return False
        CatalogWishlistProfile.objects.create(user_identifier=user_email, product_sku=product_key, notes=catalogue.name)
        return True
