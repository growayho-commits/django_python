from django.core.management.base import BaseCommand
from apps.common.brovex_erp_bridge import BrovexErpBridge
from apps.users.sellers.models.seller_profile import SellerProfile


class Command(BaseCommand):
    help = "Sync all existing SellerProfile records from brovex.in to erp.brovex.in"

    def handle(self, *args, **options):
        bridge = BrovexErpBridge()
        ok_count = 0
        fail_count = 0
        for sp in SellerProfile.objects.select_related("user").all().order_by("user_id"):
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
                else:
                    fail_count += 1
            except Exception as exc:
                fail_count += 1
                self.stderr.write(f"Seller {sp.user_id} failed: {exc}")
        self.stdout.write(self.style.SUCCESS(f"Synced {ok_count} sellers to ERP (failed: {fail_count})"))
