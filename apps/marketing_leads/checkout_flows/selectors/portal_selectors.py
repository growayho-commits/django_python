from apps.marketing_leads.checkout_flows.models.checkout_profile import CheckoutProfile
from apps.users.superusers.models.address import UserAddress


class CheckoutPortalSelector:
    @staticmethod
    def get_default_address(user):
        return UserAddress.objects.filter(user=user).order_by("-is_default", "-id").first()

    @staticmethod
    def get_all_checkouts():
        return CheckoutProfile.objects.all()
