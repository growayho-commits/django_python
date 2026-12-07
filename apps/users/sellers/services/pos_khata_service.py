from datetime import date
from decimal import Decimal

from django.apps import apps as django_apps
from django.db import transaction
from django.db.models import Sum

from apps.catalogs.core_catalogs.models.core_catalog_models import CoreCatalogProfile
from apps.catalogs.core_catalogs.services.delivery_coverage_service import get_seller_tax_summary
from apps.users.sellers.models.seller_addons import POSBill, POSBillItem, SellerLedgerEntry


class POSKhataService:
    @staticmethod
    @transaction.atomic
    def create_pos_bill(seller, customer_name, customer_phone, payment_mode, items_data, discount_amount=0, paid_amount=None, member_user_id=None, apply_upi_discount=False):
        tax_info = get_seller_tax_summary(seller)
        subtotal = Decimal("0.00")
        prepared_items = []
        InventoryProfile = next((m for m in django_apps.get_models() if m.__name__ == "InventoryProfile"), None)

        if member_user_id and (not customer_name or not customer_phone):
            MemberProfile = next((m for m in django_apps.get_models() if m.__name__ == "MemberProfile"), None)
            if MemberProfile:
                mp = MemberProfile.objects.filter(user_id=member_user_id).select_related("user").first()
                if mp and mp.user:
                    if not customer_name:
                        customer_name = mp.user.get_full_name().strip() or mp.user.email or mp.user.username
                    if not customer_phone:
                        customer_phone = getattr(mp.user, "phone_number", "") or ""

        if member_user_id and (not customer_name or not customer_phone):
            MP = next((m for m in django_apps.get_models() if m.__name__ == "MemberProfile"), None)
            mp = MP.objects.filter(user_id=member_user_id).select_related("user").first() if MP else None
            if mp and mp.user:
                customer_name = customer_name or mp.user.get_full_name().strip() or mp.user.email
                customer_phone = customer_phone or getattr(mp.user, "phone_number", "") or ""
        for row in items_data:
            qty = max(1, int(row.get("quantity") or 1))
            cat = None
            name = (row.get("item_name") or "").strip()
            price = Decimal(str(row.get("unit_price") or "0"))
            gst_pct = Decimal(str(row.get("gst_pct") or "0"))
            gst_pct = Decimal(str(row.get("gst_pct") or "0"))
            cat_id = row.get("catalogue_id")
            if cat_id:
                cat = CoreCatalogProfile.objects.filter(pk=cat_id, owner=seller).first()
                if cat:
                    name = cat.name
                    if price <= 0:
                        price = Decimal(str(cat.base_price or 0))
                    gst_pct = Decimal(str(cat.gst_percentage or 0))
                    gst_pct = Decimal(str(cat.gst_percentage or 0))
            if not name:
                continue
            line_total = (price * qty).quantize(Decimal("0.01"))
            subtotal += line_total
            prepared_items.append((cat, name, qty, price, line_total, gst_pct))

        if not prepared_items:
            raise ValueError("Please add at least one item to generate a POS bill.")

        disc = Decimal(str(discount_amount or "0"))
        if payment_mode == "upi" and apply_upi_discount and subtotal > 0:
            disc += (subtotal * Decimal("0.01")).quantize(Decimal("0.01"))

        tax_amt = Decimal("0.00")
        if tax_info["is_gst_registered"] and subtotal > disc:
            discount_ratio = (subtotal - disc) / subtotal
            for _, _, _, _, line_total, gst_pct in prepared_items:
                taxable_line = line_total * discount_ratio
                tax_amt += (taxable_line * (gst_pct / Decimal("100"))).quantize(Decimal("0.01"))
        total = max(Decimal("0.00"), (subtotal - disc + tax_amt).quantize(Decimal("0.01")))

        if payment_mode == "credit_khata":
            paid = Decimal(str(paid_amount or "0"))
        else:
            paid = Decimal(str(paid_amount)) if paid_amount not in (None, "") else total
        balance_due = max(Decimal("0.00"), (total - paid).quantize(Decimal("0.01")))

        seq = POSBill.objects.count() + 1
        bill_no = f"POS-{date.today().strftime('%Y%m%d')}-{seq:04d}"
        bill = POSBill.objects.create(
            seller=seller,
            bill_number=bill_no,
            customer_name=customer_name or "Walk-in Customer",
            customer_phone=customer_phone or "",
            payment_mode=payment_mode or "cash",
            invoice_type=tax_info["invoice_label"],
            subtotal=subtotal,
            tax_amount=tax_amt,
            discount_amount=disc,
            total_amount=total,
            paid_amount=paid,
            balance_due=balance_due,
        )

        for cat, name, qty, price, line_total, _gst_pct in prepared_items:
            POSBillItem.objects.create(bill=bill, catalogue=cat, item_name=name, quantity=qty, unit_price=price, line_total=line_total)
            if cat and InventoryProfile:
                inv = InventoryProfile.objects.filter(catalogue=cat).first()
                if inv:
                    inv.stock_quantity = max(0, inv.stock_quantity - qty)
                    inv.is_in_stock = inv.stock_quantity > 0
                    inv.save(update_fields=["stock_quantity", "is_in_stock", "updated_at"])

        if paid > 0:
            SellerLedgerEntry.objects.create(
                seller=seller,
                entry_type="sale_income",
                party_name=bill.customer_name,
                party_phone=bill.customer_phone,
                amount=paid,
                payment_mode=bill.payment_mode,
                note=f"POS Bill {bill.bill_number}",
                pos_bill=bill,
            )
        if balance_due > 0:
            SellerLedgerEntry.objects.create(
                seller=seller,
                entry_type="khata_given",
                party_name=bill.customer_name,
                party_phone=bill.customer_phone,
                amount=balance_due,
                payment_mode="credit_khata",
                note=f"Credit on {bill.bill_number}",
                pos_bill=bill,
            )
        return bill

    @staticmethod
    def get_dashboard_summary(seller):
        today = date.today()
        today_sales = POSBill.objects.filter(seller=seller, created_at__date=today).aggregate(s=Sum("total_amount"))["s"] or Decimal("0.00")
        total_income = SellerLedgerEntry.objects.filter(seller=seller, entry_type__in=["sale_income", "khata_received"]).aggregate(s=Sum("amount"))["s"] or Decimal("0.00")
        total_expense = SellerLedgerEntry.objects.filter(seller=seller, entry_type="expense").aggregate(s=Sum("amount"))["s"] or Decimal("0.00")
        khata_given = SellerLedgerEntry.objects.filter(seller=seller, entry_type="khata_given").aggregate(s=Sum("amount"))["s"] or Decimal("0.00")
        khata_received = SellerLedgerEntry.objects.filter(seller=seller, entry_type="khata_received").aggregate(s=Sum("amount"))["s"] or Decimal("0.00")
        return {
            "today_sales": today_sales,
            "total_income": total_income,
            "total_expense": total_expense,
            "net_profit": total_income - total_expense,
            "khata_pending": max(Decimal("0.00"), khata_given - khata_received),
            "tax_info": get_seller_tax_summary(seller),
        }
