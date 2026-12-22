"""Canonical shared-domain proxy models (zero-downtime, same PostgreSQL db_table)."""
from apps.finances.taxes.models.document_sender_models import (
    DocumentEmailTemplate as _DocumentEmailTemplate,
    DocumentShareLog as _DocumentShareLog,
    SenderEmailProfile as _SenderEmailProfile,
)
from apps.finances.taxes.models.erp_models import (
    ERPDocumentVault as _ERPDocumentVault,
    ERPWorkflowRule as _ERPWorkflowRule,
)


class SenderEmailProfile(_SenderEmailProfile):
    class Meta:
        proxy = True
        app_label = "common"


class DocumentEmailTemplate(_DocumentEmailTemplate):
    class Meta:
        proxy = True
        app_label = "common"


class DocumentShareLog(_DocumentShareLog):
    class Meta:
        proxy = True
        app_label = "common"


class ERPDocumentVault(_ERPDocumentVault):
    class Meta:
        proxy = True
        app_label = "common"


class ERPWorkflowRule(_ERPWorkflowRule):
    class Meta:
        proxy = True
        app_label = "common"
