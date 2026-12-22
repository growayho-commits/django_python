"""Canonical Services/Projects domain proxy models (zero-downtime, same PostgreSQL db_table)."""
from apps.finances.taxes.models.erp_models import (
    ERPProject as _ERPProject,
    ERPTimesheet as _ERPTimesheet,
)


class ERPProject(_ERPProject):
    class Meta:
        proxy = True
        app_label = "professional_network"


class ERPTimesheet(_ERPTimesheet):
    class Meta:
        proxy = True
        app_label = "professional_network"
