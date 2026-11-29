import uuid
from django.contrib.auth import get_user_model
from django.core.files.storage import default_storage
from django.utils.text import slugify
from apps.catalogs.bundles_kits.models.bundle_kit_profile import BundleKitProfile
from apps.catalogs.catalog_medias.models.catalog_media_profile import CatalogMediaProfile
from apps.catalogs.catalog_wishlist.models.catalog_wishlist_profile import CatalogWishlistProfile
from apps.catalogs.categories.models.category_profile import CategoryProfile
from apps.catalogs.core_catalogs.models.core_catalog_models import CoreCatalogProfile
from apps.catalogs.inventories.models.inventory_profile import InventoryProfile
from apps.catalogs.pricing_extras.models.pricing_extra_profile import PricingExtraProfile
from apps.catalogs.pricing_tiers.models.pricing_tier_profile import PricingTierProfile
from apps.catalogs.reviews_ratings.models.review_rating_profile import ReviewRatingProfile
from apps.catalogs.specifications.models.specification_profile import SpecificationProfile
from apps.catalogs.variants.models.variant_profile import CatalogVariantProfile
from apps.users.superusers.services.role_request_service import get_user_current_role

class CatalogueBuyerService:
    @staticmethod
    def create_unique_category(name, description):
        base_slug = slugify(name) or f"cat-{uuid.uuid4().hex[:6]}"
        unique_slug = base_slug
        counter = 1
        while CategoryProfile.objects.filter(slug=unique_slug).exists():
            unique_slug = f"{base_slug}-{counter}"
            counter += 1
        return CategoryProfile.objects.create(name=name, slug=unique_slug, description=description, is_active=True)

    @staticmethod
    def create_bundle(owner, bundle_name, bundle_sku, bundle_price, description, catalogue_ids):
        bundle = BundleKitProfile.objects.create(
            owner=owner,
            bundle_name=bundle_name,
            bundle_sku=bundle_sku,
            bundle_price=bundle_price or 0,
            description=description,
            is_active=True,
        )
        if catalogue_ids:
            bundle.catalogues.set(CoreCatalogProfile.objects.filter(id__in=catalogue_ids))
        return bundle

    @staticmethod
    def get_or_create_pricing_extra(catalogue):
        cfg, _ = PricingExtraProfile.objects.get_or_create(catalogue=catalogue)
        return cfg

    @staticmethod
    def create_pricing_tier(catalogue, tier_name, min_qty, max_qty, adjustment_type, tier_value):
        return PricingTierProfile.objects.create(
            catalogue=catalogue,
            tier_name=tier_name or "Bulk Tier",
            min_quantity=int(min_qty or 1),
            max_quantity=int(max_qty) if max_qty else None,
            adjustment_type=adjustment_type or "fixed_price",
            tier_value=tier_value or 0,
        )

    @staticmethod
    def toggle_wishlist(user, catalogue) -> bool:
        existing = CatalogWishlistProfile.objects.filter(user=user, catalogue=catalogue).first()
        if existing:
            existing.delete()
            return False
        CatalogWishlistProfile.objects.create(
            user=user,
            catalogue=catalogue,
            user_identifier=user.email,
            product_sku=catalogue.sku,
        )
        return True

    @staticmethod
    def submit_review(user, catalogue, score: int, comment: str):
        reviewer_name = user.get_full_name() or user.email
        return ReviewRatingProfile.objects.create(
            catalogue=catalogue,
            reviewer=user,
            product_sku=catalogue.sku,
            reviewer_name=reviewer_name,
            rating_score=max(1, min(5, int(score))),
            comment=comment,
            is_approved=True,
        )

    @staticmethod
    def add_to_session_cart(request, catalogue, raw_qty, variant_label=""):
        min_qty = catalogue.min_order_quantity or 1
        try:
            qty = max(min_qty, int(raw_qty or min_qty))
        except ValueError:
            qty = min_qty
        cart_key = f"{catalogue.id}:{variant_label}" if variant_label else str(catalogue.id)
        cart = request.session.get("hm_cart", {})
        current_qty = cart.get(cart_key, {}).get("quantity", 0)
        cart[cart_key] = {
            "catalogue_id": catalogue.id,
            "catalogue_name": catalogue.name,
            "sku": catalogue.sku,
            "variant_label": variant_label,
            "quantity": current_qty + qty,
        }
        request.session["hm_cart"] = cart
        request.session.modified = True
        return qty
