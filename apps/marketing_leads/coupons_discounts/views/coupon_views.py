from apps.marketing_leads.coupons_discounts.selectors.portal_selectors import CouponPortalSelector
# apps/marketing_leads/coupons_discounts/views/coupon_views.py

from rest_framework import viewsets, permissions
from ..models.coupon_profile import CouponDiscountProfile
from ..serializers.coupon_serializer import CouponDiscountSerializer

class CouponDiscountViewSet(viewsets.ModelViewSet):
    queryset = CouponPortalSelector.get_all_coupons()
    serializer_class = CouponDiscountSerializer
    permission_classes = [permissions.IsAdminUser]