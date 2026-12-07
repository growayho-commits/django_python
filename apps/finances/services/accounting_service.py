from datetime import date
from decimal import Decimal
import uuid
from django.apps import apps as django_apps
from django.db.models import F, Sum
from apps.finances.taxes.models.accounting_models import JournalEntry
from apps.users.sellers.models.seller_addons import POSBill, SellerLedgerEntry, SellerPurchaseOrder
class AccountingService:
    @staticmethod
    def create_voucher(owner, entry_date, debit_head, credit_head, amount, gst_amount=0, is_itc_eligible=False, narration=""):
        amt = Decimal(str(amount or "0")).quantize(Decimal("0.01"))
        gst = Decimal(str(gst_amount or "0")).quantize(Decimal("0.01"))
        if amt <= 0 or debit_head == credit_head:
            raise ValueError("Enter a positive amount and distinct Debit/Credit heads.")
        vno = f"JV-{date.today().strftime('%Y%m%d')}-{uuid.uuid4().hex[:5].upper()}"
        return JournalEntry.objects.create(owner=owner, entry_date=entry_date or date.today(), voucher_no=vno, debit_head=debit_head, credit_head=credit_head, amount=amt, gst_amount=gst, is_itc_eligible=bool(is_itc_eligible), narration=narration[:255])
    @staticmethod
    def get_accounting_dashboard(user, role, target_seller_id=None):
        if role == "merchant":
            return {"provision_only": True, "message": "Merchant Double-Entry ERP Hook Ready (External ERP Sync Supported)."}
        owner_filter = {} if (role == "superuser" and not target_seller_id) else {"owner_id": target_seller_id or user.id}
        seller_filter = {} if (role == "superuser" and not target_seller_id) else {"seller_id": target_seller_id or user.id}
        heads = {k: {"label": v, "debit": Decimal("0.00"), "credit": Decimal("0.00")} for k, v in JournalEntry.ACCOUNT_HEADS}
        def add(d_head, c_head, val):
            v = Decimal(str(val or "0"))
            if v > 0:
                heads[d_head]["debit"] += v; heads[c_head]["credit"] += v
        pos_qs = POSBill.objects.filter(**seller_filter)
        for b in pos_qs:
            net_sale = max(Decimal("0.00"), b.total_amount - b.tax_amount)
            recv_head = "cash" if b.payment_mode == "cash" else ("bank_upi" if b.payment_mode in {"upi", "card"} else "receivable")
            if b.paid_amount > 0: add(recv_head, "sales", min(b.paid_amount, net_sale))
            if b.balance_due > 0: add("receivable", "sales", b.balance_due)
            if b.tax_amount > 0: add(recv_head, "output_gst", b.tax_amount)
        for le in SellerLedgerEntry.objects.filter(**seller_filter):
            if le.entry_type == "expense": add("expense", "cash" if le.payment_mode == "cash" else "bank_upi", le.amount)
            elif le.entry_type == "khata_received": add("cash" if le.payment_mode == "cash" else "bank_upi", "receivable", le.amount)
        for po in SellerPurchaseOrder.objects.filter(**seller_filter):
            add("inventory", "payable" if po.status == "ordered" else "bank_upi", po.total_cost)
        vouchers = JournalEntry.objects.filter(**owner_filter).select_related("owner")[:100]
        eligible_itc = Decimal("0.00")
        for j in JournalEntry.objects.filter(**owner_filter):
            add(j.debit_head, j.credit_head, j.amount)
            if j.is_itc_eligible and j.gst_amount > 0: eligible_itc += j.gst_amount
            if j.debit_head == "input_itc": eligible_itc += j.amount
        Inv = next((m for m in django_apps.get_models() if m.__name__ == "InventoryProfile"), None)
        closing_stock = Decimal("0.00")
        if Inv:
            iqs = Inv.objects.all() if (role == "superuser" and not target_seller_id) else Inv.objects.filter(catalogue__owner_id=target_seller_id or user.id)
            closing_stock = iqs.aggregate(v=Sum(F("stock_quantity") * F("catalogue__base_price")))["v"] or Decimal("0.00")
        sales_rev = heads["sales"]["credit"] - heads["sales"]["debit"]
        purchases = heads["inventory"]["debit"] - heads["inventory"]["credit"]
        expenses = heads["expense"]["debit"] - heads["expense"]["credit"]
        net_profit = (sales_rev + closing_stock) - (purchases + expenses)
        out_gst = max(Decimal("0.00"), heads["output_gst"]["credit"] - heads["output_gst"]["debit"])
        net_gst_payable = max(Decimal("0.00"), out_gst - eligible_itc)
        trial = [{"key": k, "label": d["label"], "debit": d["debit"], "credit": d["credit"], "net": d["debit"] - d["credit"]} for k, d in heads.items()]
        assets = max(Decimal("0.00"), heads["cash"]["debit"] - heads["cash"]["credit"]) + max(Decimal("0.00"), heads["bank_upi"]["debit"] - heads["bank_upi"]["credit"]) + max(Decimal("0.00"), heads["receivable"]["debit"] - heads["receivable"]["credit"]) + closing_stock + eligible_itc
        liab_eq = max(Decimal("0.00"), heads["payable"]["credit"] - heads["payable"]["debit"]) + out_gst + max(Decimal("0.00"), heads["capital"]["credit"] - heads["capital"]["debit"]) + net_profit
        return {"provision_only": False, "trial": trial, "vouchers": vouchers, "sales_rev": sales_rev, "purchases": purchases, "expenses": expenses, "closing_stock": closing_stock, "net_profit": net_profit, "out_gst": out_gst, "eligible_itc": eligible_itc, "net_gst_payable": net_gst_payable, "itc_carryforward": max(Decimal("0.00"), eligible_itc - out_gst), "assets_total": assets, "liab_eq_total": liab_eq, "heads": heads}
