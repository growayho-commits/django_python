from django.contrib.auth import get_user_model
from apps.catalogs.core_catalogs.models.core_catalog_models import CoreCatalogProfile
from apps.users.executives.models.executive_profile import ExecutiveProfile
from apps.users.members.models.member_profile import MemberProfile
from apps.users.merchants.models.merchants_profile import MerchantProfile
from apps.users.sellers.models.seller_profile import SellerProfile
from apps.users.superusers.models.address import UserAddress
from apps.users.superusers.models.business_profile import BusinessProfile
from apps.users.superusers.models.individual_profile import IndividualProfile
from apps.users.superusers.models.internal_mail import InternalMail
from apps.users.superusers.models.role_upgrade_request import RoleUpgradeRequest
from apps.users.superusers.services.role_request_service import get_user_current_role


class SuperuserPortalSelector:
    @staticmethod
    def get_executives_ordered():
        return ExecutiveProfile.objects.select_related('user').order_by('user__email')

    @staticmethod
    def get_sellers_with_exec():
        return SellerProfile.objects.select_related('user', 'assigned_executive__user').order_by('user__email')

    @staticmethod
    def get_merchants_with_exec():
        return MerchantProfile.objects.select_related('user', 'assigned_executive__user').order_by('user__email')

    @staticmethod
    def get_active_members_with_seller():
        return MemberProfile.objects.select_related('user', 'assigned_seller__user').filter(is_active_member=True).order_by('user__email')

    @staticmethod
    def get_guest_catalogues(q=""):
        qs = CoreCatalogProfile.objects.filter(is_active=True, approval_status='approved', trade_channel__iexact='b2c').order_by('-created_at')
        if not qs.exists():
            qs = CoreCatalogProfile.objects.filter(is_active=True, trade_channel__iexact='b2c').order_by('-created_at')
        if q:
            qs = qs.filter(name__icontains=q)
        return qs

    @staticmethod
    def get_guest_service_listings(limit=6):
        try:
            from apps.professional_network.service_categries.models.service_categries_model import ServiceListing
            return list(ServiceListing.objects.select_related('category').order_by('-created_at')[:limit])
        except Exception:
            return []

    @staticmethod
    def get_guest_providers(limit=6):
        try:
            from apps.professional_network.profiles.models.skill_profile import ProfessionalProfile
            return list(ProfessionalProfile.objects.select_related('availability', 'service_category').order_by('-id')[:limit])
        except Exception:
            return []

    @staticmethod
    def find_user_by_referral_code(code: str):
        User = get_user_model()
        return User.objects.filter(referral_code__iexact=code).first() if code else None

    @staticmethod
    def get_profile_bundle(user):
        ind, _ = IndividualProfile.objects.get_or_create(user=user)
        biz = BusinessProfile.objects.filter(user=user).first()
        addrs = UserAddress.objects.filter(user=user).order_by('-is_default', '-created_at')
        return ind, biz, addrs

    @staticmethod
    def get_inbox_mails(user):
        return InternalMail.objects.filter(recipient=user).order_by('-created_at')

    @staticmethod
    def get_outbox_mails(user):
        return InternalMail.objects.filter(sender=user).order_by('-created_at')

    @staticmethod
    def get_user_by_email(email: str):
        return get_user_model().objects.get(email=email)

    @staticmethod
    def get_platform_owner():
        return get_user_model().objects.filter(is_superuser=True).order_by("id").first()

    @staticmethod
    def get_executive_profile(user):
        return ExecutiveProfile.objects.filter(user=user).first()

    @staticmethod
    def get_exec_assigned_sellers(exec_profile):
        return [p for p in SellerProfile.objects.select_related("user").filter(assigned_executive=exec_profile) if get_user_current_role(p.user) == "seller"]

    @staticmethod
    def get_exec_assigned_merchants(exec_profile):
        return [p for p in MerchantProfile.objects.select_related("user").filter(assigned_executive=exec_profile) if get_user_current_role(p.user) == "merchant"]

    @staticmethod
    def get_seller_assigned_members(seller_profile):
        return [mp for mp in MemberProfile.objects.select_related("user").filter(assigned_seller=seller_profile, is_active_member=True) if get_user_current_role(mp.user) == "member"]

    @staticmethod
    def get_seller_profile_with_exec(user):
        return SellerProfile.objects.select_related("assigned_executive__user").filter(user=user).first()

    @staticmethod
    def get_merchant_profile_with_exec(user):
        return MerchantProfile.objects.select_related("assigned_executive__user").filter(user=user).first()

    @staticmethod
    def get_member_profile_with_seller(user):
        return MemberProfile.objects.select_related("assigned_seller__user").filter(user=user).first()

    @staticmethod
    def get_referred_users(user):
        return get_user_model().objects.filter(referred_by=user).order_by("-date_joined")

    @staticmethod
    def get_user_role_requests(user):
        return RoleUpgradeRequest.objects.filter(user=user).order_by("-created_at")

    @staticmethod
    def get_all_role_requests(status_filter="all"):
        qs = RoleUpgradeRequest.objects.select_related("user").order_by("-created_at")
        if status_filter and status_filter != "all":
            qs = qs.filter(status=status_filter)
        return qs

    @staticmethod
    def get_latest_approved_role_request(user):
        return RoleUpgradeRequest.objects.filter(user=user, status='approved').order_by('-updated_at', '-id').first()
