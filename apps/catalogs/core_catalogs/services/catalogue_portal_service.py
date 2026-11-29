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


class CataloguePortalService:
    @staticmethod
    def assign_catalogue_owner_and_channel(catalogue, request_user, selected_owner_id: str, can_commission: bool):
        if can_commission and selected_owner_id:
            try:
                sel_user = get_user_model().objects.get(pk=selected_owner_id)
                catalogue.owner = sel_user
                sel_role = (get_user_current_role(sel_user) or "").lower()
                if sel_role == "merchant":
                    catalogue.trade_channel = "b2b"
                elif sel_role == "seller":
                    catalogue.trade_channel = "b2c"
                return
            except Exception:
                pass
        catalogue.owner = request_user

    @staticmethod
    def save_inline_catalogue_extras(catalogue, request_user, files, media_urls_text, spec_groups, spec_keys, spec_values, initial_stock):
        try:
            order_idx = 0
            for fobj in files:
                saved_rel = default_storage.save(f"catalogues/media/{uuid.uuid4().hex[:8]}_{fobj.name}", fobj)
                CatalogMediaProfile.objects.create(
                    catalogue=catalogue,
                    media_type="image",
                    media_url=default_storage.url(saved_rel),
                    alt_text=catalogue.name,
                    is_primary=(order_idx == 0),
                    display_order=order_idx,
                )
                order_idx += 1
            for line in (media_urls_text or "").replace(",", "\n").splitlines():
                u_str = line.strip()
                if u_str:
                    CatalogMediaProfile.objects.create(
                        catalogue=catalogue,
                        media_type="image",
                        media_url=u_str,
                        alt_text=catalogue.name,
                        is_primary=(order_idx == 0),
                        display_order=order_idx,
                    )
                    order_idx += 1
        except Exception:
            pass

        try:
            for idx, (g, k, v) in enumerate(zip(spec_groups, spec_keys, spec_values)):
                if k.strip() and v.strip():
                    SpecificationProfile.objects.create(
                        catalogue=catalogue,
                        spec_group=g.strip() or "General",
                        spec_key=k.strip(),
                        spec_value=v.strip(),
                        display_order=idx,
                    )
        except Exception:
            pass

        try:
            qty = max(0, int(initial_stock or 0))
            InventoryProfile.objects.get_or_create(
                catalogue=catalogue,
                defaults={
                    "sku": catalogue.sku or f"SKU-{catalogue.pk}",
                    "owner": catalogue.owner or request_user,
                    "stock_quantity": qty,
                    "is_in_stock": qty > 0,
                },
            )
        except Exception:
            pass

    @staticmethod
    def get_or_create_inventory(catalogue, fallback_owner):
        inv, _ = InventoryProfile.objects.get_or_create(
            catalogue=catalogue,
            defaults={"sku": catalogue.sku, "owner": catalogue.owner or fallback_owner},
        )
        return inv

    @staticmethod
    def add_variant(catalogue, variant_name, variant_sku, price_adjustment, variant_stock):
        return CatalogVariantProfile.objects.create(
            catalogue=catalogue,
            variant_name=variant_name,
            sku=variant_sku,
            price_adjustment=price_adjustment or 0,
            stock_quantity=max(0, int(variant_stock or 0)),
            is_active=True,
        )

    @staticmethod
    def delete_variant(catalogue, item_id):
        CatalogVariantProfile.objects.filter(pk=item_id, catalogue=catalogue).delete()

    @staticmethod
    def add_media(catalogue, media_type, media_url, alt_text, is_primary, display_order):
        if is_primary:
            CatalogMediaProfile.objects.filter(catalogue=catalogue, is_primary=True).update(is_primary=False)
        return CatalogMediaProfile.objects.create(
            catalogue=catalogue,
            media_type=media_type,
            media_url=media_url,
            alt_text=alt_text or catalogue.name,
            is_primary=is_primary,
            display_order=int(display_order or 0),
        )

    @staticmethod
    def delete_media(catalogue, item_id):
        CatalogMediaProfile.objects.filter(pk=item_id, catalogue=catalogue).delete()

    @staticmethod
    def add_specification(catalogue, spec_group, spec_key, spec_value, display_order):
        return SpecificationProfile.objects.create(
            catalogue=catalogue,
            spec_group=spec_group or "General",
            spec_key=spec_key,
            spec_value=spec_value,
            display_order=int(display_order or 0),
        )

    @staticmethod
    def delete_specification(catalogue, item_id):
        SpecificationProfile.objects.filter(pk=item_id, catalogue=catalogue).delete()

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
