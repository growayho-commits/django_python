"""Canonical Purchases domain proxy models (zero-downtime, same PostgreSQL db_table)."""
from apps.finances.taxes.models.erp_models import (
    ERPPurchaseDocument as _ERPPurchaseDocument,
    ERPPurchaseExpenseBill as _ERPPurchaseExpenseBill,
)


class ERPPurchaseDocument(_ERPPurchaseDocument):
    class Meta:
        proxy = True
        app_label = "purchases"


class ERPPurchaseExpenseBill(_ERPPurchaseExpenseBill):
    class Meta:
        proxy = True
        app_label = "purchases"
