"""Auto B2B Mirror: One user's Sales Invoice <-> Counterparty's Draft Vendor Bill,
and One user's Purchase PO <-> Counterparty's Draft Sales Order.
Strictly scoped to ERPParty.linked_user (two distinct Brovex accounts).
"""
import logging
import threading
from datetime import date
from django.apps import apps

logger = logging.getLogger(__name__)
_state = threading.local()


def _copy_matching_fields(src, target_cls, overrides):
    src_names = {f.name for f in src._meta.fields}
    dst_names = {f.name for f in target_cls._meta.fields}
    kw = {}
    for fn in (
        "subtotal", "tax_total", "gst_total", "grand_total",
        "balance", "balance_due", "place_of_supply",
        "items_json", "line_items", "items",
    ):
        if fn in src_names and fn in dst_names:
            kw[fn] = getattr(src, fn)
    if "doc_date" in dst_names:
        kw["doc_date"] = getattr(src, "doc_date", None) or date.today()
    kw.update(overrides)
    return {k: v for k, v in kw.items() if k in dst_names}


def _counterparty_user(doc):
    party = getattr(doc, "party", None)
    if not party:
        return None
    linked = getattr(party, "linked_user", None)
    if not linked or linked.id == doc.owner_id:
        return None
    return linked


def mirror_sales_invoice_to_purchase_bill(sales_doc):
    if getattr(_state, "active", False):
        return None
    if getattr(sales_doc, "doc_type", "") != "INVOICE":
        return None
    buyer = _counterparty_user(sales_doc)
    if not buyer:
        return None

    ERPPurchaseDocument = apps.get_model("taxes", "ERPPurchaseDocument")
    mirror_no = f"MIR-BILL-{sales_doc.id}"
    if ERPPurchaseDocument.objects.filter(owner=buyer, doc_number=mirror_no).exists():
        return None

    _state.active = True
    try:
        seller_name = (
            getattr(sales_doc.owner, "get_full_name", lambda: "")()
            or getattr(sales_doc.owner, "username", "")
            or getattr(sales_doc.owner, "email", "Seller")
        )
        kw = _copy_matching_fields(sales_doc, ERPPurchaseDocument, {
            "owner": buyer,
            "doc_type": "BILL",
            "doc_number": mirror_no,
            "party_name": seller_name,
            "status": "DRAFT",
            "notes": f"Auto-mirrored from {sales_doc.doc_number}",
        })
        return ERPPurchaseDocument.objects.create(**kw)
    except Exception:
        logger.exception("B2B mirror sales->purchase failed for sales_doc=%s", sales_doc.id)
        return None
    finally:
        _state.active = False


def mirror_purchase_po_to_sales_order(po_doc):
    if getattr(_state, "active", False):
        return None
    if getattr(po_doc, "doc_type", "") != "PO":
        return None
    vendor = _counterparty_user(po_doc)
    if not vendor:
        return None

    ERPSalesDocument = apps.get_model("taxes", "ERPSalesDocument")
    mirror_no = f"MIR-SO-{po_doc.id}"
    if ERPSalesDocument.objects.filter(owner=vendor, doc_number=mirror_no).exists():
        return None

    _state.active = True
    try:
        buyer_name = (
            getattr(po_doc.owner, "get_full_name", lambda: "")()
            or getattr(po_doc.owner, "username", "")
            or getattr(po_doc.owner, "email", "Buyer")
        )
        kw = _copy_matching_fields(po_doc, ERPSalesDocument, {
            "owner": vendor,
            "doc_type": "SALES_ORDER",
            "doc_number": mirror_no,
            "party_name": buyer_name,
            "status": "DRAFT",
            "notes": f"Auto-mirrored from {po_doc.doc_number}",
        })
        return ERPSalesDocument.objects.create(**kw)
    except Exception:
        logger.exception("B2B mirror po->sales_order failed for po_doc=%s", po_doc.id)
        return None
    finally:
        _state.active = False
