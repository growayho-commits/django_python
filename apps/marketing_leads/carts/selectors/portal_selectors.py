from django.utils import timezone
from apps.marketing_leads.carts.models.cart_profile import CartItem, CartProfile
from apps.marketing_leads.coupons_discounts.models.coupon_profile import CouponDiscountProfile


class CartPortalSelector:
    @staticmethod
    def find_active_coupon(code: str):
        now = timezone.now()
        return CouponDiscountProfile.objects.filter(
            code__iexact=code, is_active=True, valid_from__lte=now, valid_until__gte=now
        ).first()

    @staticmethod
    def get_or_create_cart(user):
        cart, _ = CartProfile.objects.get_or_create(user=user)
        return cart

    @staticmethod
    def get_cart_qs_for_user(user):
        cart, _ = CartProfile.objects.get_or_create(user=user)
        return CartProfile.objects.filter(pk=cart.pk)

    @staticmethod
    def get_cart_items_for_user(user):
        cart, _ = CartProfile.objects.get_or_create(user=user)
        return CartItem.objects.filter(cart=cart)
