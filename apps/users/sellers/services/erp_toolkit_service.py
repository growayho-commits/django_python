from datetime import date
from decimal import Decimal

from django.apps import apps as django_apps
from django.db import transaction

from apps.catalogs.core_catalogs.models.core_catalog_models import CoreCatalogProfile
from apps.users.sellers.models.seller_addons import DropshipOrderForward, SellerPurchaseOrder, ServiceJobCard


class ERPToolkitService:
    @staticmethod
    @transaction.atomic
    def create_purchase_order(seller, vendor_name, catalogue_id, item_name, quantity, unit_cost, serials_text="", warranty_months=12, status="received"):
        qty = max(1, int(quantity or 1))
        cost = Decimal(str(unit_cost or "0"))
        cat = CoreCatalogProfile.objects.filter(pk=catalogue_id).first() if catalogue_id else None
        final_name = (item_name or "").strip() or (cat.name if cat else "Purchased Stock")
        serials = [s.strip() for s in (serials_text or "").replace(",", "\n").splitlines() if s.strip()]
        po_no = f"PO-{date.today().strftime('%Y%m%d')}-{SellerPurchaseOrder.objects.count() + 1:04d}"
        po = SellerPurchaseOrder.objects.create(
            seller=seller,
            po_number=po_no,
            vendor_name=vendor_name or "Gronexo Merchant",
            catalogue=cat,
            item_name=final_name,
            quantity=qty,
            unit_cost=cost,
            total_cost=(cost * qty).quantize(Decimal("0.01")),
            serial_numbers=serials,
            warranty_months=max(0, int(warranty_months or 12)),
            status=status or "received",
        )
        if po.status == "received" and cat:
            InventoryProfile = next((m for m in django_apps.get_models() if m.__name__ == "InventoryProfile"), None)
            if InventoryProfile:
                inv = InventoryProfile.objects.filter(catalogue=cat).first()
                if inv:
                    inv.stock_quantity += qty
                    inv.is_in_stock = inv.stock_quantity > 0
                    inv.save(update_fields=["stock_quantity", "is_in_stock", "updated_at"])
        return po

    @staticmethod
    def create_job_card(seller, customer_name, customer_phone, item_or_serial, issue_description, estimated_cost=0, warranty_covered=False, next_amc_date=None):
        job_no = f"JOB-{date.today().strftime('%Y%m%d')}-{ServiceJobCard.objects.count() + 1:04d}"
        return ServiceJobCard.objects.create(
            seller=seller,
            job_number=job_no,
            customer_name=customer_name,
            customer_phone=customer_phone or "",
            item_or_serial=item_or_serial,
            issue_description=issue_description or "",
            estimated_cost=Decimal(str(estimated_cost or "0")),
            warranty_covered=warranty_covered,
            next_amc_date=next_amc_date or None,
        )

    @staticmethod
    def create_dropship_forward(seller, catalogue_id, customer_name, customer_address, quantity=1, seller_margin=0):
        cat = CoreCatalogProfile.objects.filter(pk=catalogue_id).select_related("owner").first() if catalogue_id else None
        ref = f"DS-{date.today().strftime('%Y%m%d')}-{DropshipOrderForward.objects.count() + 1:04d}"
        return DropshipOrderForward.objects.create(
            seller=seller,
            reference_code=ref,
            merchant_user=cat.owner if cat else None,
            catalogue=cat,
            customer_name=customer_name,
            customer_address=customer_address,
            quantity=max(1, int(quantity or 1)),
            seller_margin=Decimal(str(seller_margin or "0")),
        )
