"""Canonical Manufacturing domain proxy models (zero-downtime, same PostgreSQL db_table)."""
from apps.finances.taxes.models.erp_models import ERPBOMItem as _ERPBOMItem


class ERPBOMItem(_ERPBOMItem):
    class Meta:
        proxy = True
        app_label = "manufacturing"
