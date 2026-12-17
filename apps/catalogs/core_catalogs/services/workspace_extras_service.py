from pathlib import Path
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

class CatalogueWorkspaceService:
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
            MAX_PHOTOS = 8
            MAX_BYTES = 2 * 1024 * 1024  # 2 MB
            ALLOWED_EXTS = {".jpg", ".jpeg", ".png", ".webp"}
            existing_count = catalogue.media_files.count() if getattr(catalogue, "pk", None) else 0
            order_idx = existing_count
            for fobj in files:
                if order_idx >= MAX_PHOTOS:
                    break
                ext = Path(fobj.name or "").suffix.lower()
                if ext not in ALLOWED_EXTS or (getattr(fobj, "size", 0) or 0) > MAX_BYTES:
                    continue
                upload_obj = fobj
                out_name = f"{uuid.uuid4().hex[:8]}_{Path(fobj.name).stem}.webp"
                try:
                    from io import BytesIO
                    from PIL import Image
                    from django.core.files.base import ContentFile
                    img = Image.open(fobj)
                    if img.mode in ("RGBA", "P"):
                        img = img.convert("RGB")
                    img.thumbnail((1200, 1200), Image.Resampling.LANCZOS)
                    buf = BytesIO()
                    img.save(buf, format="WEBP", quality=80, optimize=True)
                    upload_obj = ContentFile(buf.getvalue(), name=out_name)
                except Exception:
                    out_name = f"{uuid.uuid4().hex[:8]}_{fobj.name}"
                saved_rel = default_storage.save(f"catalogues/media/{out_name}", upload_obj)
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
