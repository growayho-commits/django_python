"""Canonical Logistics/DC domain proxy models (zero-downtime, same PostgreSQL db_table)."""
from apps.finances.taxes.models.erp_models import (
    ERPDeliveryChallan as _ERPDeliveryChallan,
)


class ERPDeliveryChallan(_ERPDeliveryChallan):
    class Meta:
        proxy = True
        app_label = "shipments"
