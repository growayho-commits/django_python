from datetime import date
from decimal import Decimal

from django.apps import apps as django_apps
from django.db import transaction
from django.db.models import Sum

from apps.catalogs.core_catalogs.services.delivery_coverage_service import get_seller_tax_summary
from apps.users.sellers.models.seller_addons import ManufacturingBOM, POSBill, ProductionBatch


class BOMGSTService:
    @staticmethod
    @transaction.atomic
    def record_production_batch(seller, bom_id, batch_code, produced_qty, expiry_date=None, notes=""):
        bom = ManufacturingBOM.objects.select_related("finished_catalogue").get(pk=bom_id, seller=seller)
        qty = max(1, int(produced_qty or 1))
        code = (batch_code or "").strip() or f"BATCH-{date.today().strftime('%Y%m%d')}-{ProductionBatch.objects.count() + 1:03d}"
        batch = ProductionBatch.objects.create(
            seller=seller,
            bom=bom,
            batch_code=code,
            produced_qty=qty,
            expiry_date=expiry_date or None,
            notes=notes or "",
        )
        InventoryProfile = next((m for m in django_apps.get_models() if m.__name__ == "InventoryProfile"), None)
        if InventoryProfile and bom.finished_catalogue_id:
            inv = InventoryProfile.objects.filter(catalogue_id=bom.finished_catalogue_id).first()
            if inv:
                inv.stock_quantity += qty
                inv.is_in_stock = inv.stock_quantity > 0
                inv.save(update_fields=["stock_quantity", "is_in_stock", "updated_at"])
        return batch

    @staticmethod
    def build_gst_summary(seller):
        bills = POSBill.objects.filter(seller=seller)
        gst_bills = bills.filter(tax_amount__gt=0)
        non_gst_bills = bills.filter(tax_amount=0)

        taxable_total = (gst_bills.aggregate(s=Sum("subtotal"))["s"] or Decimal("0.00")) - (gst_bills.aggregate(s=Sum("discount_amount"))["s"] or Decimal("0.00"))
        taxable_total = max(Decimal("0.00"), taxable_total)
        output_gst = gst_bills.aggregate(s=Sum("tax_amount"))["s"] or Decimal("0.00")
        half_gst = (output_gst / Decimal("2")).quantize(Decimal("0.01"))
        non_gst_total = non_gst_bills.aggregate(s=Sum("total_amount"))["s"] or Decimal("0.00")
        annual_turnover = bills.aggregate(s=Sum("total_amount"))["s"] or Decimal("0.00")
        threshold = Decimal("4000000.00")
        pct = min(100, int((annual_turnover / threshold) * 100)) if threshold > 0 else 0

        gstr1_payload = {
            "gstin": getattr(getattr(seller, "seller_profile", None), "gstin", None) or "UNREGISTERED",
            "fp": date.today().strftime("%m%Y"),
            "b2cs": [
                {
                    "txval": float(taxable_total),
                    "camt": float(half_gst),
                    "samt": float(half_gst),
                    "non_gst_supply": float(non_gst_total),
                }
            ],
            "invoices": [
                {
                    "inum": b.bill_number,
                    "idt": b.created_at.strftime("%d-%m-%Y"),
                    "val": float(b.total_amount),
                    "txamt": float(b.tax_amount),
                    "type": b.invoice_type,
                }
                for b in bills[:100]
            ],
        }
        return {
            "tax_info": get_seller_tax_summary(seller),
            "taxable_total": taxable_total,
            "output_gst": output_gst,
            "cgst": half_gst,
            "sgst": half_gst,
            "non_gst_total": non_gst_total,
            "annual_turnover": annual_turnover,
            "threshold_pct": pct,
            "near_threshold": annual_turnover >= Decimal("3500000.00"),
            "gstr1_payload": gstr1_payload,
        }
