import uuid
from django.contrib.auth import get_user_model
from apps.users.members.models.member_profile import MemberProfile
from apps.users.sellers.models.seller_profile import SellerProfile
from apps.users.superusers.models.address import UserAddress
from apps.users.superusers.services.role_request_service import get_user_current_role


class SuperuserPortalService:
    @staticmethod
    def get_or_create_member_and_link_referrer(new_user, referrer):
        member_profile, _ = MemberProfile.objects.get_or_create(user=new_user)
        if referrer and referrer.pk != new_user.pk:
            new_user.referred_by = referrer
            new_user.save(update_fields=['referred_by'])
            if get_user_current_role(referrer) == 'seller':
                seller_profile = SellerProfile.objects.filter(user=referrer).first()
                if seller_profile:
                    member_profile.assigned_seller = seller_profile
                    member_profile.save(update_fields=['assigned_seller'])
        return member_profile

    @staticmethod
    def clear_default_addresses(user):
        UserAddress.objects.filter(user=user, is_default=True).update(is_default=False)

    @staticmethod
    def generate_unique_referral_code(user):
        User = get_user_model()
        while True:
            candidate = f"HM{uuid.uuid4().hex[:8].upper()}"
            if not User.objects.filter(referral_code__iexact=candidate).exists():
                user.referral_code = candidate
                user.save(update_fields=["referral_code"])
                return candidate
