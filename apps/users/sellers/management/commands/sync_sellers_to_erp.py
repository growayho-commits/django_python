from django.core.management.base import BaseCommand
from apps.catalogs.core_catalogs.models.core_catalog_models import CoreCatalogProfile
from apps.common.brovex_erp_bridge import BrovexErpBridge
from apps.users.sellers.models.seller_profile import SellerProfile


class Command(BaseCommand):
    help = "Sync all existing SellerProfile and Seller CoreCatalogProfile records to erp.brovex.in"

    def handle(self, *args, **options):
        bridge = BrovexErpBridge()
        ok_count = 0
        cat_count = 0
        seller_ids = []
        for sp in SellerProfile.objects.select_related("user").all().order_by("user_id"):
            seller_ids.append(sp.user_id)
            email = (sp.user.email or sp.user.username or "") if sp.user_id else ""
            try:
                res = bridge.provision_erp_company(
                    name=sp.store_name or f"Store-{sp.user_id}",
                    code=f"BRX{sp.user_id:05d}",
                    industry_mode="wholesale_distribution",
                    gstin=sp.gstin or "",
                    brovex_org_id=str(sp.user_id),
                    owner_email=email,
                    is_trader=True,
                )
                if res.get("ok"):
                    ok_count += 1
            except Exception as exc:
                self.stderr.write(f"Seller {sp.user_id} failed: {exc}")

        for cat in CoreCatalogProfile.objects.filter(owner_id__in=seller_ids).order_by("id"):
            qty = 0
            try:
                inv = getattr(cat, "inventory", None)
                if inv:
                    qty = float(getattr(inv, "stock_quantity", 0) or 0)
            except Exception:
                pass
            try:
                res = bridge.push_payload({
                    "type": "catalogue_item",
                    "action": "upsert",
                    "brovex_org_id": str(cat.owner_id),
                    "brovex_catalog_id": str(cat.id),
                    "sku": cat.sku or f"CAT-{cat.id}",
                    "name": cat.name[:100],
                    "unit_price": float(cat.base_price or 0),
                    "gst_pct": float(cat.gst_percentage or 0),
                    "hsn_code": cat.hsn_sac_code or "",
                    "qty": qty,
                })
                if res.get("ok"):
                    cat_count += 1
            except Exception as exc:
                self.stderr.write(f"Catalog {cat.id} failed: {exc}")

        self.stdout.write(self.style.SUCCESS(f"Synced {ok_count} sellers and {cat_count} catalogues to ERP"))
