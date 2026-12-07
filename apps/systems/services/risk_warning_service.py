from datetime import timedelta
from decimal import Decimal
from django.apps import apps as django_apps
from django.db.models import F, Sum
from django.utils import timezone
from apps.users.sellers.models.seller_addons import POSBill
from apps.users.sellers.models.seller_profile import SellerProfile
def scan_risk_warnings(user=None) -> list[dict]:
    alerts = []
    for sp in SellerProfile.objects.filter(tax_mode="unregistered_enrolment").select_related("user")[:100]:
        tot = POSBill.objects.filter(seller=sp.user).aggregate(s=Sum("total_amount"))["s"] or Decimal("0")
        if tot >= Decimal("3500000"):
            alerts.append({"level": "critical", "category": "GST Threshold", "message": f"{sp.store_name}: Turnover Rs.{tot} reached >= Rs.35L. Register GSTIN before Rs.40L!"})
    Inv = next((m for m in django_apps.get_models() if m.__name__ == "InventoryProfile"), None)
    if Inv:
        low_qs = Inv.objects.filter(stock_quantity__lte=F("low_stock_threshold")).select_related("catalogue")
        if user and not user.is_superuser: low_qs = low_qs.filter(catalogue__owner=user)
        for inv in low_qs[:10]:
            alerts.append({"level": "warning", "category": "Low Stock", "message": f"{inv.catalogue.name} stock is {inv.stock_quantity} (threshold {inv.low_stock_threshold})."})
    Ord = next((m for m in django_apps.get_models() if m.__name__ == "OrderProfile"), None)
    if Ord:
        cutoff = timezone.now() - timedelta(hours=48)
        for o in Ord.objects.filter(status__in=["pending", "confirmed"], created_at__lt=cutoff)[:10]:
            alerts.append({"level": "warning", "category": "SLA Delay", "message": f"Order {o.order_number} awaiting dispatch > 48 hours."})
    return alerts
