from django.contrib.auth import get_user_model
from django.db.models import Avg
from apps.catalogs.bundles_kits.models.bundle_kit_profile import BundleKitProfile
from apps.catalogs.catalog_wishlist.models.catalog_wishlist_profile import CatalogWishlistProfile
from apps.catalogs.categories.models.category_profile import CategoryProfile
from apps.catalogs.core_catalogs.models.core_catalog_models import CoreCatalogProfile
from apps.catalogs.reviews_ratings.models.review_rating_profile import ReviewRatingProfile
from apps.users.superusers.services.role_request_service import get_user_current_role


class CataloguePortalSelector:
    @staticmethod
    def is_catalogs_executive(user) -> bool:
        if not user or not user.is_authenticated:
            return False
        try:
            from apps.users.executives.models.executive_profile import ExecutiveProfile
            ep = ExecutiveProfile.objects.filter(user=user).first()
            if not ep:
                return False
            dept = (getattr(ep, "department", "") or getattr(ep, "assigned_department", "") or "").lower()
            return "catalog" in dept or getattr(ep, "can_manage_catalogs", False)
        except Exception:
            return False

    @staticmethod
    def get_merchant_and_seller_owners():
        merchant_owners, seller_owners = [], []
        for u in get_user_model().objects.filter(is_active=True).order_by("email"):
            r = (get_user_current_role(u) or "").lower()
            if r == "merchant":
                mp = getattr(u, "merchant_profile", None)
                name = (getattr(mp, "business_name", "") or getattr(mp, "company_name", "") or getattr(mp, "store_name", "")) if mp else ""
                merchant_owners.append({"user_id": u.pk, "label": f"{name} ({u.email})" if name else u.email})
            elif r == "seller":
                sp = getattr(u, "seller_profile", None)
                name = (getattr(sp, "business_name", "") or getattr(sp, "store_name", "") or getattr(sp, "shop_name", "")) if sp else ""
                seller_owners.append({"user_id": u.pk, "label": f"{name} ({u.email})" if name else u.email})
        return merchant_owners, seller_owners

    @staticmethod
    def get_related_records(catalogue, relation_name: str):
        for attr in (relation_name, f"{relation_name}s", f"{relation_name}_set"):
            mgr = getattr(catalogue, attr, None)
            if mgr is not None:
                return list(mgr.all()) if hasattr(mgr, "all") else [mgr]
        return []

    @staticmethod
    def get_all_categories():
        return CategoryProfile.objects.all().order_by("name")

    @staticmethod
    def get_active_categories(limit=50):
        return CategoryProfile.objects.filter(is_active=True).order_by("name")[:limit]

    @staticmethod
    def get_quick_categories(limit=12):
        used = list(CategoryProfile.objects.filter(is_active=True, catalogues__approval_status="approved").distinct().order_by("name")[:8])
        seen = {c.id for c in used}
        extra = []
        for c in CategoryProfile.objects.filter(is_active=True, parent__isnull=True).order_by("name")[:30]:
            if c.id not in seen and len(used) + len(extra) < limit:
                extra.append(c)
                seen.add(c.id)
        return used + extra

    @staticmethod
    def search_active_categories(query: str, limit=35):
        qs = CategoryProfile.objects.filter(is_active=True)
        if query:
            qs = qs.filter(name__icontains=query)
        return [{"id": str(c["id"]), "name": c["name"]} for c in qs.order_by("name").values("id", "name")[:limit]]

    @staticmethod
    def get_bundles_and_catalogues(user, is_admin: bool):
        if is_admin:
            return (
                BundleKitProfile.objects.prefetch_related("catalogues").order_by("-created_at"),
                CoreCatalogProfile.objects.filter(is_active=True).order_by("name"),
            )
        return (
            BundleKitProfile.objects.filter(owner=user).prefetch_related("catalogues").order_by("-created_at"),
            CoreCatalogProfile.objects.filter(owner=user, is_active=True).order_by("name"),
        )

    @staticmethod
    def get_user_wishlist_items(user):
        return CatalogWishlistProfile.objects.filter(user=user, catalogue__isnull=False).select_related("catalogue").order_by("-created_at")

    @staticmethod
    def get_user_wishlisted_ids(user):
        if not user or not user.is_authenticated:
            return set()
        return set(CatalogWishlistProfile.objects.filter(user=user, catalogue__isnull=False).values_list("catalogue_id", flat=True))

    @staticmethod
    def is_wishlisted(user, catalogue):
        if not user or not user.is_authenticated:
            return False
        return CatalogWishlistProfile.objects.filter(user=user, catalogue=catalogue).exists()

    @staticmethod
    def get_member_default_address(user):
        try:
            from apps.users.superusers.models.address import UserAddress
            return (
                UserAddress.objects.filter(user=user, address_type="SHIPPING", is_default=True).first()
                or UserAddress.objects.filter(user=user, address_type="SHIPPING").order_by("-updated_at", "-id").first()
                or UserAddress.objects.filter(user=user, is_default=True).first()
                or UserAddress.objects.filter(user=user).order_by("-updated_at", "-id").first()
            )
        except Exception:
            return None

    @staticmethod
    def get_executive_assigned_seller_ids(user):
        try:
            from apps.users.sellers.models.seller_profile import SellerProfile
            return set(SellerProfile.objects.filter(assigned_executive=user).values_list("user_id", flat=True))
        except Exception:
            return set()

    @staticmethod
    def get_catalogue_review_stats(catalogue):
        qs = ReviewRatingProfile.objects.filter(catalogue=catalogue, is_approved=True)
        avg = qs.aggregate(avg=Avg("rating_score"))["avg"] or 0
        return round(float(avg), 1), qs.count()

    @staticmethod
    def get_approved_reviews(catalogue):
        return ReviewRatingProfile.objects.filter(catalogue=catalogue, is_approved=True).order_by("-created_at")

    @staticmethod
    def get_active_campaigns_and_coupons():
        campaigns, coupons = [], []
        try:
            from apps.marketing_leads.ads_campaigns.models.campaign_profile import AdsCampaignProfile
            campaigns = list(AdsCampaignProfile.objects.filter(is_active=True).order_by("-id")[:4])
        except Exception:
            pass
        try:
            from apps.marketing_leads.coupons_discounts.models.coupon_profile import CouponDiscountProfile
            coupons = list(CouponDiscountProfile.objects.filter(is_active=True).order_by("-id")[:4])
        except Exception:
            pass
        return campaigns, coupons
