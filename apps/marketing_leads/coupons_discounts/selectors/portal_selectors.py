from apps.marketing_leads.coupons_discounts.models.coupon_profile import CouponDiscountProfile


class CouponPortalSelector:
    @staticmethod
    def is_marketing_executive(user) -> bool:
        try:
            from apps.users.executives.models.executive_profile import ExecutiveProfile
            ep = ExecutiveProfile.objects.filter(user=user).first()
            return bool(ep and "market" in (getattr(ep, "department", "") or "").lower())
        except Exception:
            return False

    @staticmethod
    def get_all_coupons():
        return CouponDiscountProfile.objects.all().order_by("-created_at")
