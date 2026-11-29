from datetime import timedelta
from django.utils import timezone
from apps.marketing_leads.coupons_discounts.models.coupon_profile import CouponDiscountProfile


class CouponPortalService:
    @staticmethod
    def create_coupon(code, discount_type, discount_value, min_purchase, days_valid):
        now = timezone.now()
        return CouponDiscountProfile.objects.create(
            code=code,
            discount_type=discount_type,
            discount_value=discount_value,
            min_purchase_amount=min_purchase,
            is_active=True,
            valid_from=now,
            valid_until=now + timedelta(days=days_valid),
        )
