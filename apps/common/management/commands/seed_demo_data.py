from datetime import date, timedelta
from decimal import Decimal
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.catalogs.core_catalogs.models import CoreCatalogProfile
from apps.catalogs.inventories.models.inventory_profile import InventoryProfile
from apps.finances.bank_accounts.models.bank_account_profile import BankAccountProfile
from apps.finances.commissions.models.commission_profile import CommissionProfile
from apps.finances.payment_gateways.models.gateway_profile import EscrowTransaction, PaymentGatewayConfig
from apps.finances.payouts.models.payout_profile import PayoutProfile
from django.apps import apps
LoyaltyWallet = next(m for m in apps.get_models() if m.__name__ == 'LoyaltyWallet')
WalletTransaction = next(m for m in apps.get_models() if m.__name__ == 'WalletTransaction')
from apps.finances.taxes.models.tax_profile import InHouseGSTInvoice, TaxProfile
from apps.logistics.logistics_partners.models.partner_profile import LogisticsPartnerProfile
from apps.logistics.returns.models.return_profile import LogisticsReturnProfile
from apps.logistics.shipments.models.shipment_profile import ShipmentProfile
from apps.logistics.warehouse_transfers.models.transfer_profile import WarehouseTransferProfile
from apps.marketing_leads.orders.models.order_profile import OrderProfile


class Command(BaseCommand):
    help = "Populate complete demo data for Inventories, Finances, and Logistics."

    def handle(self, *args, **options):
        User = get_user_model()
        su = User.objects.filter(is_superuser=True).first()

        # 1. Inventories for every Catalogue
        for cat in CoreCatalogProfile.objects.all():
            InventoryProfile.objects.get_or_create(
                catalogue=cat,
                defaults={
                    "owner": cat.owner or su,
                    "sku": cat.sku or f"SKU-{cat.pk}",
                    "stock_quantity": 50,
                    "reserved_quantity": 2,
                    "low_stock_threshold": 10,
                    "warehouse_location": "Coimbatore Main Hub",
                    "is_in_stock": True,
                },
            )

        # 2. Tax Slabs & Payment Gateway Config
        for name, pct in [("GST 5%", "5.00"), ("GST 12%", "12.00"), ("GST 18%", "18.00"), ("GST 28%", "28.00")]:
            TaxProfile.objects.get_or_create(tax_name=name, defaults={"percentage": Decimal(pct), "is_active": True})

        PaymentGatewayConfig.objects.get_or_create(
            name="Razorpay Sandbox (Demo)",
            defaults={"provider": "razorpay", "is_active": True, "is_test_mode": True},
        )

        # 3. Bank Accounts & Loyalty Wallets for key users
        bank_seeds = [
            ("growayho@gmail.com", "Groway Solutions", "401100229988", "SBIN0001234", "State Bank of India"),
            ("merchant@gmail.com", "Apex Industrial Supply", "502000334455", "HDFC0000456", "HDFC Bank"),
            ("seller@gmail.com", "Coimbatore Retail Mart", "603000445566", "ICIC0000789", "ICICI Bank"),
            ("executive@gmail.com", "Regional Lead Ops", "704000556677", "AXIS0000321", "Axis Bank"),
        ]
        for email, holder, acc, ifsc, bank in bank_seeds:
            u = User.objects.filter(email=email).first()
            if u:
                BankAccountProfile.objects.get_or_create(
                    user=u, account_number=acc,
                    defaults={"account_holder_name": holder, "ifsc_code": ifsc, "bank_name": bank, "is_primary": True},
                )
                w, created = LoyaltyWallet.objects.get_or_create(user=u, defaults={"loyalty_points": 250, "cash_balance": Decimal("500.00")})
                if created:
                    WalletTransaction.objects.create(
                        wallet=w, tx_type="credit", points_delta=250, cash_delta=Decimal("500.00"),
                        reference_note="Welcome Demo Seed Balance",
                    )

        # 4. Sample Payouts
        for email, ref, amt, st in [
            ("merchant@gmail.com", "PAYOUT-DEMO-101", "12500.00", "completed"),
            ("seller@gmail.com", "PAYOUT-DEMO-102", "4800.00", "pending"),
        ]:
            u = User.objects.filter(email=email).first()
            if u:
                PayoutProfile.objects.get_or_create(
                    transaction_reference=ref,
                    defaults={"vendor": u, "amount": Decimal(amt), "status": st, "processed_at": timezone.now() if st == "completed" else None},
                )

        # 5. Logistics Partners, Transfers, Shipments & Returns
        partners = []
        for pname in ["Delhivery [Demo]", "BlueDart [Demo]", "Xpressbees [Demo]"]:
            p, _ = LogisticsPartnerProfile.objects.get_or_create(partner_name=pname, defaults={"is_active": True})
            partners.append(p)

        for ref, src, dst, st in [
            ("TRF-DEMO-101", "Coimbatore Main Hub", "Chennai Depot", "in_transit"),
            ("TRF-DEMO-102", "Coimbatore Main Hub", "Bengaluru Hub", "received"),
        ]:
            WarehouseTransferProfile.objects.get_or_create(
                transfer_reference=ref,
                defaults={"source_warehouse": src, "destination_warehouse": dst, "status": st},
            )

        for idx, ord_obj in enumerate(OrderProfile.objects.all(), start=1):
            shp, _ = ShipmentProfile.objects.get_or_create(
                order_id=ord_obj.order_number,
                defaults={
                    "partner": partners[idx % len(partners)],
                    "tracking_number": f"AWB-DEMO-00{idx}",
                    "status": "delivered" if ord_obj.status == "delivered" else "in_transit",
                    "shipped_at": timezone.now(),
                    "delivered_at": timezone.now() if ord_obj.status == "delivered" else None,
                },
            )
            if idx == 1:
                LogisticsReturnProfile.objects.get_or_create(
                    return_request_id="RET-DEMO-101",
                    defaults={"shipment": shp, "status": "pickup_scheduled", "pickup_date": date.today() + timedelta(days=2)},
                )
            EscrowTransaction.objects.get_or_create(
                order=ord_obj,
                defaults={
                    "buyer": ord_obj.user,
                    "amount": ord_obj.total_amount,
                    "gateway_name": "Razorpay Sandbox (Demo)",
                    "gateway_reference": f"pay_demo_SEED{ord_obj.pk}",
                    "escrow_status": "released" if ord_obj.status == "delivered" else "held",
                },
            )
            InHouseGSTInvoice.objects.get_or_create(
                order=ord_obj,
                invoice_type="seller_to_buyer",
                defaults={
                    "invoice_number": f"INV-DEMO-00{ord_obj.pk}",
                    "seller": su,
                    "buyer": ord_obj.user,
                    "seller_gstin": "33AABCG1234F1Z5",
                    "place_of_supply": "Tamil Nadu",
                    "taxable_amount": ord_obj.total_amount,
                    "cgst_amount": (ord_obj.total_amount * Decimal("0.09")).quantize(Decimal("0.01")),
                    "sgst_amount": (ord_obj.total_amount * Decimal("0.09")).quantize(Decimal("0.01")),
                    "total_gst": (ord_obj.total_amount * Decimal("0.18")).quantize(Decimal("0.01")),
                    "grand_total": (ord_obj.total_amount * Decimal("1.18")).quantize(Decimal("0.01")),
                },
            )

        self.stdout.write(self.style.SUCCESS("Complete demo data seeded successfully!"))
