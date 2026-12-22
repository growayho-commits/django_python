"""Canonical Users/Parties domain proxy models (zero-downtime, same PostgreSQL db_table)."""
from apps.finances.taxes.models.document_sender_models import (
    CustomerContactPerson as _CustomerContactPerson,
)
from apps.finances.taxes.models.erp_models import ERPParty as _ERPParty


class ERPParty(_ERPParty):
    class Meta:
        proxy = True
        app_label = "superusers"


class CustomerContactPerson(_CustomerContactPerson):
    class Meta:
        proxy = True
        app_label = "superusers"
