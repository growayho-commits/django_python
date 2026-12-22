"""Canonical Catalogs/Inventories domain proxy models (zero-downtime, same PostgreSQL db_table)."""
from apps.finances.taxes.models.erp_models import (
    ERPInventoryAdjustment as _ERPInventoryAdjustment,
    ERPItem as _ERPItem,
    ERPPriceList as _ERPPriceList,
)


class ERPItem(_ERPItem):
    class Meta:
        proxy = True
        app_label = "inventories"


class ERPPriceList(_ERPPriceList):
    class Meta:
        proxy = True
        app_label = "inventories"


class ERPInventoryAdjustment(_ERPInventoryAdjustment):
    class Meta:
        proxy = True
        app_label = "inventories"
