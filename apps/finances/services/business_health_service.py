from decimal import Decimal
from django.apps import apps
from django.db.models import Sum
from django.db.models.functions import Coalesce

EXCLUDED_STATUSES = ("CANCELLED", "VOID", "ARCHIVED", "CONVERTED")
NON_REVENUE_SALES_TYPES = ("ESTIMATE", "QUOTE", "QUOTATION", "PROFORMA", "SALES_ORDER")
NON_COST_PURCHASE_TYPES = ("PO", "PURCHASE_ORDER")


def _sum_grand_total(model_name, user, exclude_doc_types=()):
    Model = apps.get_model("taxes", model_name)
    qs = Model.objects.filter(owner=user).exclude(status__in=EXCLUDED_STATUSES)
    if exclude_doc_types:
        qs = qs.exclude(doc_type__in=exclude_doc_types)
    agg = qs.aggregate(total=Coalesce(Sum("grand_total"), Decimal("0.00")))
    return (agg["total"] or Decimal("0.00")), qs.count()


def build_business_health_cards(user):
    pos_total, pos_cnt = _sum_grand_total("ERPPOSBill", user)
    sales_total, sales_cnt = _sum_grand_total("ERPSalesDocument", user, exclude_doc_types=NON_REVENUE_SALES_TYPES)
    cost_total, cost_cnt = _sum_grand_total("ERPPurchaseDocument", user, exclude_doc_types=NON_COST_PURCHASE_TYPES)

    total_sales = pos_total + sales_total
    net_profit = total_sales - cost_total
    if cost_total > 0:
        pct = min(int((total_sales / cost_total) * 100), 999)
    else:
        pct = 100 if total_sales > 0 else 0
    gap = cost_total - total_sales if total_sales < cost_total else Decimal("0.00")

    return {
        "total_sales": round(float(total_sales), 2),
        "total_costs": round(float(cost_total), 2),
        "net_profit": round(float(net_profit), 2),
        "breakeven_pct": pct,
        "breakeven_gap": round(float(gap), 2),
        "is_profitable": net_profit >= 0,
        "sales_count": pos_cnt + sales_cnt,
        "cost_count": cost_cnt,
    }
