from datetime import date
from decimal import Decimal
from apps.finances.taxes.models.erp_models import (
    ERPDeliveryChallan,
    ERPItem,
    ERPParty,
    ERPPurchaseDocument,
    ERPSalesDocument,
)


def _d(val):
    try:
        return Decimal(str(val or "0.00"))
    except Exception:
        return Decimal("0.00")


def _last_n_months(n=6):
    today = date.today()
    months = []
    y, m = today.year, today.month
    for _ in range(n):
        months.append((y, m, date(y, m, 1).strftime("%b %y")))
        m -= 1
        if m == 0:
            m = 12
            y -= 1
    months.reverse()
    return months


def _safe_online_orders_summary(user):
    count = 0
    total = Decimal("0.00")
    monthly = {}
    try:
        from django.apps import apps
        Order = apps.get_model("orders", "Order")
        qs = Order.objects.all()
        if not getattr(user, "is_superuser", False):
            field_names = {f.name for f in Order._meta.get_fields()}
            if "seller" in field_names:
                qs = qs.filter(seller=user)
            elif "owner" in field_names:
                qs = qs.filter(owner=user)
            elif "user" in field_names:
                qs = qs.filter(user=user)
        for o in qs.order_by("-id")[:500]:
            count += 1
            amt = _d(
                getattr(o, "total_amount", None)
                or getattr(o, "grand_total", None)
                or getattr(o, "amount", None)
                or 0
            )
            total += amt
            dt = getattr(o, "created_at", None) or getattr(o, "order_date", None)
            if dt:
                key = (dt.year, dt.month)
                monthly[key] = monthly.get(key, Decimal("0.00")) + amt
    except Exception:
        pass
    return count, total, monthly


def _safe_catalog_count(user):
    try:
        from apps.catalogs.core_catalogs.models.core_catalog_models import CoreCatalogProfile
        qs = CoreCatalogProfile.objects.all()
        if not getattr(user, "is_superuser", False):
            field_names = {f.name for f in CoreCatalogProfile._meta.get_fields()}
            if "owner" in field_names:
                qs = qs.filter(owner=user)
            elif "seller" in field_names:
                qs = qs.filter(seller=user)
            elif "user" in field_names:
                qs = qs.filter(user=user)
        return qs.count()
    except Exception:
        return 0


def get_recent_updates():
    return [
        {
            "date": "26 Dec 2026",
            "tag": "v2026.12.26",
            "title": "Any-to-Any Multi-Select Bulk Convert",
            "desc": "Convert multiple DCs to 1 Quote/SO/Invoice or multiple Quotes/SOs to 1 Merged DC / Separate DCs from one sticky action bar.",
        },
        {
            "date": "26 Dec 2026",
            "tag": "v2026.12.26",
            "title": "List-First Sales & DC Sub-Menus",
            "desc": "Separate master.html + search.html pages for Delivery Challan, Quote, Sales Order, Tax Invoice, and Credit Note.",
        },
        {
            "date": "26 Dec 2026",
            "tag": "v2026.12.26",
            "title": "Purpose of DC, Pick From & GST Rule 55",
            "desc": "Auto-fill Party, GSTIN, PoS, and Line Items into DC from any Quote, SO, or Invoice — with Vehicle, Transporter & E-Way Bill fields.",
        },
        {
            "date": "26 Dec 2026",
            "tag": "v2026.12.26",
            "title": "Inline Camera + USB/BT Barcode Scanner",
            "desc": "Scan Barcode/QR directly inside document, serial, SKU, AWB, and product fields across all pages.",
        },
        {
            "date": "26 Dec 2026",
            "tag": "v2026.12.26",
            "title": "Full-Page Service Desk & AMC Renewals",
            "desc": "Multi-row AMC covered machines picker, plan duration auto-end-date, and renewal alerts (7/15/30 days).",
        },
    ]


def _build_setup_steps(user):
    parties = ERPParty.objects.filter(owner=user).count()
    items = ERPItem.objects.filter(owner=user).count() + _safe_catalog_count(user)
    dcs = ERPDeliveryChallan.objects.filter(owner=user).count()
    invoices = ERPSalesDocument.objects.filter(
        owner=user, doc_type__in=("INVOICE", "BILL_OF_SUPPLY", "RETAINER")
    ).count()
    purchases = ERPPurchaseDocument.objects.filter(owner=user).count()
    return [
        {"done": parties > 0, "title": "Add Your First Party (Customer / Vendor)", "desc": "Unified Tally-style master for GST, MSME, TDS & ledger netting.", "url": "/api/v1/finances/portal/parties/new/", "cta": "New Party"},
        {"done": items > 0, "title": "Add First Item or Catalog Product", "desc": "Powers Marketplace, POS, Quotes, DCs & GST Invoices.", "url": "/api/v1/catalogs/core_catalogs/workspace/", "cta": "Catalogs"},
        {"done": dcs > 0, "title": "Create a Delivery Challan (DC)", "desc": "Sample, trial, job work, or approval dispatch (no prices on Print DC).", "url": "/api/v1/finances/portal/sales/new/?type=DC", "cta": "New DC"},
        {"done": invoices > 0, "title": "Issue First GST Tax Invoice", "desc": "Auto CGST/SGST/IGST switching with Print Preview & Sender.", "url": "/api/v1/finances/portal/sales/new/?type=INVOICE", "cta": "New Invoice"},
        {"done": purchases > 0, "title": "Record First PO or Vendor Bill", "desc": "Track payables and eligible Input Tax Credit (ITC).", "url": "/api/v1/purchases/portal/", "cta": "Purchases"},
    ]


def get_accounting_insights(user, role="seller"):
    today = date.today()
    months = _last_n_months(6)
    sales_qs = ERPSalesDocument.objects.filter(owner=user)
    purch_qs = ERPPurchaseDocument.objects.filter(owner=user)
    if getattr(user, "is_superuser", False) and role == "superuser":
        sales_qs = ERPSalesDocument.objects.all()
        purch_qs = ERPPurchaseDocument.objects.all()

    rec_current = Decimal("0.00")
    rec_overdue = Decimal("0.00")
    income_by_m = {}
    for d in sales_qs.exclude(status="VOID")[:1000]:
        grand = _d(d.grand_total)
        if d.doc_type in ("INVOICE", "BILL_OF_SUPPLY", "RETAINER"):
            paid = _d(d.amount_paid)
            bal = max(Decimal("0.00"), grand - paid)
            if (d.status or "").upper() != "PAID" and bal > 0:
                if d.due_date and d.due_date < today:
                    rec_overdue += bal
                else:
                    rec_current += bal
            if d.doc_date:
                key = (d.doc_date.year, d.doc_date.month)
                income_by_m[key] = income_by_m.get(key, Decimal("0.00")) + grand

    pay_current = Decimal("0.00")
    pay_overdue = Decimal("0.00")
    exp_by_m = {}
    for p in purch_qs.exclude(status="VOID")[:1000]:
        grand = _d(getattr(p, "grand_total", None) or getattr(p, "total_amount", 0))
        if getattr(p, "doc_type", "") in ("BILL", "EXPENSE"):
            paid = _d(getattr(p, "amount_paid", 0))
            bal = max(Decimal("0.00"), grand - paid)
            if (getattr(p, "status", "") or "").upper() != "PAID" and bal > 0:
                due = getattr(p, "due_date", None)
                if due and due < today:
                    pay_overdue += bal
                else:
                    pay_current += bal
            dt = getattr(p, "doc_date", None) or getattr(p, "bill_date", None)
            if dt:
                key = (dt.year, dt.month)
                exp_by_m[key] = exp_by_m.get(key, Decimal("0.00")) + grand

    dc_qs = ERPDeliveryChallan.objects.all() if (getattr(user, "is_superuser", False) and role == "superuser") else ERPDeliveryChallan.objects.filter(owner=user)
    open_dcs = [c for c in dc_qs[:500] if (c.status or "").upper() in ("OPEN", "DRAFT", "PARTIAL", "DISPATCHED")]

    raw_series = []
    max_val = Decimal("1.00")
    total_income_6m = Decimal("0.00")
    total_exp_6m = Decimal("0.00")
    for y, m, lbl in months:
        inc = income_by_m.get((y, m), Decimal("0.00"))
        exp = exp_by_m.get((y, m), Decimal("0.00"))
        total_income_6m += inc
        total_exp_6m += exp
        if inc > max_val:
            max_val = inc
        if exp > max_val:
            max_val = exp
        raw_series.append({"label": lbl, "a": float(inc), "b": float(exp)})

    series = [
        {
            "label": r["label"],
            "a": r["a"],
            "b": r["b"],
            "a_pct": min(100, int(round((r["a"] / float(max_val)) * 100))) if r["a"] > 0 else 2,
            "b_pct": min(100, int(round((r["b"] / float(max_val)) * 100))) if r["b"] > 0 else 2,
        }
        for r in raw_series
    ]

    steps = _build_setup_steps(user)
    done_cnt = sum(1 for s in steps if s["done"])
    return {
        "mode": "accounting",
        "prefix": "brxAcctOv",
        "kpis": [
            {"label": "Total Receivables", "value": f"₹{(rec_current + rec_overdue):,.2f}", "sub": f"Current: ₹{rec_current:,.0f} · Overdue: ₹{rec_overdue:,.0f}", "tone": "indigo", "url": "/api/v1/finances/portal/sales/?type=INVOICE"},
            {"label": "Total Payables", "value": f"₹{(pay_current + pay_overdue):,.2f}", "sub": f"Current: ₹{pay_current:,.0f} · Overdue: ₹{pay_overdue:,.0f}", "tone": "rose", "url": "/api/v1/purchases/portal/?doc=bill"},
            {"label": "Open Delivery Challans", "value": str(len(open_dcs)), "sub": f"Est. Value: ₹{sum((_d(c.total_value) for c in open_dcs), Decimal('0.00')):,.0f}", "tone": "sky", "url": "/api/v1/finances/portal/sales/?type=DC"},
            {"label": "6M Net (In - Out)", "value": f"₹{(total_income_6m - total_exp_6m):,.2f}", "sub": f"In: ₹{total_income_6m:,.0f} · Out: ₹{total_exp_6m:,.0f}", "tone": "emerald", "url": "/api/v1/finances/portal/sales/"},
        ],
        "chart_title": "Income vs Expenses (Last 6 Months)",
        "chart_a_label": "Income (Sales)",
        "chart_b_label": "Expenses & Bills",
        "series": series,
        "funnel": [],
        "setup_steps": steps,
        "setup_done": done_cnt,
        "setup_total": len(steps),
        "setup_pct": int(round((done_cnt / max(1, len(steps))) * 100)),
        "updates": get_recent_updates(),
    }


def get_hybrid_overview_insights(user):
    months = _last_n_months(6)
    sales_qs = list(ERPSalesDocument.objects.filter(owner=user).exclude(status="VOID")[:500])
    dcs = list(ERPDeliveryChallan.objects.filter(owner=user)[:500])
    parties_count = ERPParty.objects.filter(owner=user).count()
    online_cnt, online_val, online_by_m = _safe_online_orders_summary(user)

    quotes_cnt = sum(1 for d in sales_qs if d.doc_type == "QUOTE")
    so_cnt = sum(1 for d in sales_qs if d.doc_type == "SALES_ORDER")
    inv_docs = [d for d in sales_qs if d.doc_type in ("INVOICE", "BILL_OF_SUPPLY", "RETAINER")]
    paid_cnt = sum(1 for d in inv_docs if (d.status or "").upper() == "PAID")
    inv_val = sum((_d(d.grand_total) for d in inv_docs), Decimal("0.00"))
    open_dcs = [c for c in dcs if (c.status or "").upper() in ("OPEN", "DRAFT", "PARTIAL", "DISPATCHED")]

    direct_by_m = {}
    for d in inv_docs:
        if d.doc_date:
            key = (d.doc_date.year, d.doc_date.month)
            direct_by_m[key] = direct_by_m.get(key, Decimal("0.00")) + _d(d.grand_total)

    raw_series = []
    max_val = Decimal("1.00")
    for y, m, lbl in months:
        a = online_by_m.get((y, m), Decimal("0.00"))
        b = direct_by_m.get((y, m), Decimal("0.00"))
        if a > max_val:
            max_val = a
        if b > max_val:
            max_val = b
        raw_series.append({"label": lbl, "a": float(a), "b": float(b)})

    series = [
        {
            "label": r["label"],
            "a": r["a"],
            "b": r["b"],
            "a_pct": min(100, int(round((r["a"] / float(max_val)) * 100))) if r["a"] > 0 else 2,
            "b_pct": min(100, int(round((r["b"] / float(max_val)) * 100))) if r["b"] > 0 else 2,
        }
        for r in raw_series
    ]

    f_max = max(1, quotes_cnt, so_cnt, len(dcs), len(inv_docs), paid_cnt)
    funnel = [
        {"label": "Quotes / Est", "count": quotes_cnt, "pct": int(round((quotes_cnt / f_max) * 100)), "url": "/api/v1/finances/portal/sales/?type=QUOTE", "color": "bg-slate-500"},
        {"label": "Sales Orders", "count": so_cnt, "pct": int(round((so_cnt / f_max) * 100)), "url": "/api/v1/finances/portal/sales/?type=SALES_ORDER", "color": "bg-indigo-500"},
        {"label": "Delivery Challans", "count": len(dcs), "pct": int(round((len(dcs) / f_max) * 100)), "url": "/api/v1/finances/portal/sales/?type=DC", "color": "bg-sky-500"},
        {"label": "Tax Invoices", "count": len(inv_docs), "pct": int(round((len(inv_docs) / f_max) * 100)), "url": "/api/v1/finances/portal/sales/?type=INVOICE", "color": "bg-amber-500"},
        {"label": "Paid Invoices", "count": paid_cnt, "pct": int(round((paid_cnt / f_max) * 100)), "url": "/api/v1/finances/portal/sales/?type=INVOICE", "color": "bg-emerald-500"},
    ]

    steps = _build_setup_steps(user)
    done_cnt = sum(1 for s in steps if s["done"])
    return {
        "mode": "hybrid",
        "prefix": "brxHybOv",
        "kpis": [
            {"label": "Online Orders", "value": str(online_cnt), "sub": f"Value: ₹{online_val:,.2f}", "tone": "indigo", "url": "/api/v1/orders/"},
            {"label": "Direct Tax Invoices", "value": str(len(inv_docs)), "sub": f"Value: ₹{inv_val:,.2f}", "tone": "emerald", "url": "/api/v1/finances/portal/sales/?type=INVOICE"},
            {"label": "Open DCs", "value": str(len(open_dcs)), "sub": f"Total DCs: {len(dcs)}", "tone": "sky", "url": "/api/v1/finances/portal/sales/?type=DC"},
            {"label": "Parties (Master)", "value": str(parties_count), "sub": f"Quotes: {quotes_cnt} · SOs: {so_cnt}", "tone": "amber", "url": "/api/v1/finances/portal/parties/"},
        ],
        "chart_title": "Hybrid Revenue Mix (Online Orders vs Direct Invoices)",
        "chart_a_label": "Online Orders",
        "chart_b_label": "Direct Invoices",
        "series": series,
        "funnel": funnel,
        "setup_steps": steps,
        "setup_done": done_cnt,
        "setup_total": len(steps),
        "setup_pct": int(round((done_cnt / max(1, len(steps))) * 100)),
        "updates": get_recent_updates(),
    }


def get_purchase_insights(user):
    today = date.today()
    months = _last_n_months(6)
    qs = ERPPurchaseDocument.objects.all() if getattr(user, "is_superuser", False) else ERPPurchaseDocument.objects.filter(owner=user)
    docs = list(qs.exclude(status="VOID")[:500])

    po_docs = [p for p in docs if getattr(p, "doc_type", "") == "PO"]
    bill_docs = [p for p in docs if getattr(p, "doc_type", "") == "BILL"]
    exp_docs = [p for p in docs if getattr(p, "doc_type", "") == "EXPENSE"]
    vc_docs = [p for p in docs if getattr(p, "doc_type", "") in ("VENDOR_CREDIT", "DEBIT_NOTE")]

    unpaid_cur = Decimal("0.00")
    unpaid_over = Decimal("0.00")
    bill_by_m = {}
    po_by_m = {}
    paid_bills = 0

    for p in po_docs:
        dt = getattr(p, "doc_date", None) or getattr(p, "bill_date", None)
        if dt:
            k = (dt.year, dt.month)
            po_by_m[k] = po_by_m.get(k, Decimal("0.00")) + _d(getattr(p, "grand_total", None) or getattr(p, "total_amount", 0))

    for p in bill_docs + exp_docs:
        grand = _d(getattr(p, "grand_total", None) or getattr(p, "total_amount", 0))
        paid = _d(getattr(p, "amount_paid", 0))
        st = (getattr(p, "status", "") or "").upper()
        if st == "PAID" or paid >= grand > 0:
            if p in bill_docs:
                paid_bills += 1
        else:
            bal = max(Decimal("0.00"), grand - paid)
            due = getattr(p, "due_date", None)
            if due and due < today:
                unpaid_over += bal
            else:
                unpaid_cur += bal
        dt = getattr(p, "doc_date", None) or getattr(p, "bill_date", None)
        if dt:
            k = (dt.year, dt.month)
            bill_by_m[k] = bill_by_m.get(k, Decimal("0.00")) + grand

    raw_series, max_val = [], Decimal("1.00")
    tot_bills, tot_pos = Decimal("0.00"), Decimal("0.00")
    for y, m, lbl in months:
        a = bill_by_m.get((y, m), Decimal("0.00"))
        b = po_by_m.get((y, m), Decimal("0.00"))
        tot_bills += a
        tot_pos += b
        max_val = max(max_val, a, b)
        raw_series.append({"label": lbl, "a": float(a), "b": float(b)})

    series = [
        {"label": r["label"], "a": r["a"], "b": r["b"],
         "a_pct": min(100, int(round((r["a"] / float(max_val)) * 100))) if r["a"] > 0 else 2,
         "b_pct": min(100, int(round((r["b"] / float(max_val)) * 100))) if r["b"] > 0 else 2}
        for r in raw_series
    ]
    f_max = max(1, len(po_docs), len(bill_docs), len(vc_docs), paid_bills)
    funnel = [
        {"label": "Purchase Orders", "count": len(po_docs), "pct": int(round((len(po_docs) / f_max) * 100)), "url": "/api/v1/purchases/portal/?doc=po", "color": "bg-indigo-500"},
        {"label": "Vendor Bills", "count": len(bill_docs), "pct": int(round((len(bill_docs) / f_max) * 100)), "url": "/api/v1/purchases/portal/?doc=bill", "color": "bg-amber-500"},
        {"label": "Debit Notes / Credits", "count": len(vc_docs), "pct": int(round((len(vc_docs) / f_max) * 100)), "url": "/api/v1/purchases/portal/?doc=debit_note", "color": "bg-rose-500"},
        {"label": "Paid Bills", "count": paid_bills, "pct": int(round((paid_bills / f_max) * 100)), "url": "/api/v1/purchases/portal/?doc=bill", "color": "bg-emerald-500"},
    ]
    steps = _build_setup_steps(user)
    done_cnt = sum(1 for s in steps if s["done"])
    return {
        "mode": "purchase",
        "prefix": "brxPurOv",
        "kpis": [
            {"label": "Open POs", "value": str(len(po_docs)), "sub": f"6M PO Value: ₹{tot_pos:,.0f}", "tone": "indigo", "url": "/api/v1/purchases/portal/?doc=po"},
            {"label": "Unpaid Payables", "value": f"₹{(unpaid_cur + unpaid_over):,.2f}", "sub": f"Cur: ₹{unpaid_cur:,.0f} · Over: ₹{unpaid_over:,.0f}", "tone": "rose", "url": "/api/v1/purchases/portal/?doc=bill"},
            {"label": "Debit Notes", "value": str(len(vc_docs)), "sub": f"Vendor Bills: {len(bill_docs)}", "tone": "amber", "url": "/api/v1/purchases/portal/?doc=debit_note"},
            {"label": "6M Bills & Exp", "value": f"₹{tot_bills:,.2f}", "sub": f"Expenses: {len(exp_docs)}", "tone": "emerald", "url": "/api/v1/purchases/portal/"},
        ],
        "chart_title": "Purchase Bills vs POs (Last 6 Months)",
        "chart_a_label": "Bills & Expenses",
        "chart_b_label": "Purchase Orders",
        "series": series,
        "funnel": funnel,
        "setup_steps": steps,
        "setup_done": done_cnt,
        "setup_total": len(steps),
        "setup_pct": int(round((done_cnt / max(1, len(steps))) * 100)),
        "updates": get_recent_updates(),
    }


def get_manufacturing_insights(user):
    months = _last_n_months(6)
    dc_qs = ERPDeliveryChallan.objects.all() if getattr(user, "is_superuser", False) else ERPDeliveryChallan.objects.filter(owner=user)
    dcs = list(dc_qs[:500])
    jw_out = [c for c in dcs if c.dc_direction == "OUTWARD" and "JOB" in (c.dc_type or "").upper()]
    jw_in = [c for c in dcs if c.dc_direction == "INWARD"]
    open_dcs = [c for c in dcs if (c.status or "").upper() in ("OPEN", "DRAFT", "PARTIAL")]

    out_m, in_m = {}, {}
    for c in dcs:
        if c.dc_date:
            k = (c.dc_date.year, c.dc_date.month)
            if c.dc_direction == "INWARD":
                in_m[k] = in_m.get(k, Decimal("0.00")) + _d(c.total_value)
            else:
                out_m[k] = out_m.get(k, Decimal("0.00")) + _d(c.total_value)

    raw_series, max_val = [], Decimal("1.00")
    for y, m, lbl in months:
        a, b = out_m.get((y, m), Decimal("0.00")), in_m.get((y, m), Decimal("0.00"))
        max_val = max(max_val, a, b)
        raw_series.append({"label": lbl, "a": float(a), "b": float(b)})

    series = [
        {"label": r["label"], "a": r["a"], "b": r["b"],
         "a_pct": min(100, int(round((r["a"] / float(max_val)) * 100))) if r["a"] > 0 else 2,
         "b_pct": min(100, int(round((r["b"] / float(max_val)) * 100))) if r["b"] > 0 else 2}
        for r in raw_series
    ]
    steps = _build_setup_steps(user)
    done_cnt = sum(1 for s in steps if s["done"])
    return {
        "mode": "manufacturing",
        "prefix": "brxMfgOv",
        "kpis": [
            {"label": "Job Work Out", "value": str(len(jw_out)), "sub": "Outward Job Work DCs", "tone": "indigo", "url": "/api/v1/manufacturing/portal/?tab=job_out"},
            {"label": "Job Work In", "value": str(len(jw_in)), "sub": "Inward DCs", "tone": "emerald", "url": "/api/v1/manufacturing/portal/?tab=job_in"},
            {"label": "Open DCs", "value": str(len(open_dcs)), "sub": f"Total DCs: {len(dcs)}", "tone": "sky", "url": "/api/v1/finances/portal/sales/?type=DC"},
            {"label": "6M DC Value", "value": f"₹{sum((_d(c.total_value) for c in dcs), Decimal('0.00')):,.0f}", "sub": "Transit / Job Work", "tone": "amber", "url": "/api/v1/manufacturing/portal/"},
        ],
        "chart_title": "Outward vs Inward DCs (Last 6 Months)",
        "chart_a_label": "Outward DC",
        "chart_b_label": "Inward DC",
        "series": series,
        "funnel": [],
        "setup_steps": steps,
        "setup_done": done_cnt,
        "setup_total": len(steps),
        "setup_pct": int(round((done_cnt / max(1, len(steps))) * 100)),
        "updates": get_recent_updates(),
    }


def get_pos_khata_insights(user):
    months = _last_n_months(6)
    today = date.today()
    total_bills, today_bills = 0, 0
    today_val, total_val = Decimal("0.00"), Decimal("0.00")
    pos_m = {}
    khata_cnt = 0
    try:
        from django.apps import apps
        POSBill = apps.get_model("sellers", "POSBill")
        SellerLedgerEntry = apps.get_model("sellers", "SellerLedgerEntry")
        for b in POSBill.objects.filter(seller=user).order_by("-id")[:500]:
            total_bills += 1
            amt = _d(getattr(b, "grand_total", None) or getattr(b, "total_amount", 0))
            total_val += amt
            dt = getattr(b, "created_at", None) or getattr(b, "bill_date", None)
            if dt:
                d_only = dt.date() if hasattr(dt, "date") else dt
                if d_only == today:
                    today_bills += 1
                    today_val += amt
                k = (d_only.year, d_only.month)
                pos_m[k] = pos_m.get(k, Decimal("0.00")) + amt
        khata_cnt = SellerLedgerEntry.objects.filter(seller=user).count()
    except Exception:
        pass

    raw_series, max_val = [], Decimal("1.00")
    for y, m, lbl in months:
        a = pos_m.get((y, m), Decimal("0.00"))
        max_val = max(max_val, a)
        raw_series.append({"label": lbl, "a": float(a), "b": 0.0})
    series = [
        {"label": r["label"], "a": r["a"], "b": 0.0,
         "a_pct": min(100, int(round((r["a"] / float(max_val)) * 100))) if r["a"] > 0 else 2,
         "b_pct": 0}
        for r in raw_series
    ]
    steps = _build_setup_steps(user)
    done_cnt = sum(1 for s in steps if s["done"])
    return {
        "mode": "pos",
        "prefix": "brxPosOv",
        "kpis": [
            {"label": "Today POS Sales", "value": f"₹{today_val:,.2f}", "sub": f"{today_bills} bill(s) today", "tone": "emerald", "url": "/api/v1/users/sellers/pos-khata/"},
            {"label": "Total POS Bills", "value": str(total_bills), "sub": f"₹{total_val:,.0f} cumulative", "tone": "indigo", "url": "/api/v1/users/sellers/pos-khata/"},
            {"label": "Khata Entries", "value": str(khata_cnt), "sub": "Customer ledger txns", "tone": "amber", "url": "/api/v1/users/sellers/pos-khata/"},
            {"label": "Open DCs", "value": str(ERPDeliveryChallan.objects.filter(owner=user).exclude(status="RETURNED").count()), "sub": "Pending challans", "tone": "sky", "url": "/api/v1/finances/portal/sales/?type=DC"},
        ],
        "chart_title": "POS Sales Trend (Last 6 Months)",
        "chart_a_label": "POS Sales",
        "chart_b_label": "Khata",
        "series": series,
        "funnel": [],
        "setup_steps": steps,
        "setup_done": done_cnt,
        "setup_total": len(steps),
        "setup_pct": int(round((done_cnt / max(1, len(steps))) * 100)),
        "updates": get_recent_updates(),
    }


def get_service_desk_insights(user):
    months = _last_n_months(6)
    today = date.today()
    amc_cnt, amc_exp30, inst_cnt, tkt_cnt = 0, 0, 0, 0
    try:
        from django.apps import apps
        for model_name in ("AMCRecord", "AMCContract", "ServiceAMC"):
            try:
                M = apps.get_model("professional_network", model_name)
                for row in M.objects.all()[:500]:
                    amc_cnt += 1
                    ed = getattr(row, "end_date", None)
                    if ed and 0 <= (ed - today).days <= 30:
                        amc_exp30 += 1
                break
            except Exception:
                continue
        for model_name in ("InstallationReport", "ServiceReport"):
            try:
                M = apps.get_model("professional_network", model_name)
                inst_cnt = M.objects.count()
                break
            except Exception:
                continue
        for model_name in ("ServiceTicket", "ServiceRequest"):
            try:
                M = apps.get_model("professional_network", model_name)
                tkt_cnt = M.objects.count()
                break
            except Exception:
                continue
    except Exception:
        pass

    series = [{"label": lbl, "a": 0.0, "b": 0.0, "a_pct": 2, "b_pct": 2} for _, _, lbl in months]
    steps = _build_setup_steps(user)
    done_cnt = sum(1 for s in steps if s["done"])
    return {
        "mode": "service_desk",
        "prefix": "brxDeskOv",
        "kpis": [
            {"label": "Active AMCs", "value": str(amc_cnt), "sub": "Covered machines", "tone": "indigo", "url": "/api/v1/professional_network/portal/desk/"},
            {"label": "Expiring (30d)", "value": str(amc_exp30), "sub": "Renewal pipeline", "tone": "rose", "url": "/api/v1/professional_network/portal/desk/"},
            {"label": "Installations", "value": str(inst_cnt), "sub": "Completed reports", "tone": "emerald", "url": "/api/v1/professional_network/portal/desk/"},
            {"label": "Service Tickets", "value": str(tkt_cnt), "sub": "Warranty & support", "tone": "amber", "url": "/api/v1/professional_network/portal/desk/"},
        ],
        "chart_title": "Service & AMC Activity (Last 6 Months)",
        "chart_a_label": "Tickets",
        "chart_b_label": "Renewals",
        "series": series,
        "funnel": [],
        "setup_steps": steps,
        "setup_done": done_cnt,
        "setup_total": len(steps),
        "setup_pct": int(round((done_cnt / max(1, len(steps))) * 100)),
        "updates": get_recent_updates(),
    }


def get_logistics_insights(user):
    months = _last_n_months(6)
    dc_qs = ERPDeliveryChallan.objects.all() if getattr(user, "is_superuser", False) else ERPDeliveryChallan.objects.filter(owner=user)
    dcs = list(dc_qs[:500])
    out_dcs = [c for c in dcs if c.dc_direction == "OUTWARD"]
    open_dcs = [c for c in dcs if (c.status or "").upper() in ("OPEN", "DRAFT", "PARTIAL", "DISPATCHED")]
    ret_dcs = [c for c in dcs if (c.status or "").upper() == "RETURNED"]
    ship_cnt = 0
    try:
        from django.apps import apps
        Shipment = apps.get_model("shipments", "Shipment")
        ship_cnt = Shipment.objects.count()
    except Exception:
        pass

    out_m, ret_m = {}, {}
    for c in dcs:
        if c.dc_date:
            k = (c.dc_date.year, c.dc_date.month)
            if (c.status or "").upper() == "RETURNED":
                ret_m[k] = ret_m.get(k, 0) + 1
            else:
                out_m[k] = out_m.get(k, 0) + 1

    raw_series, max_val = [], 1
    for y, m, lbl in months:
        a, b = out_m.get((y, m), 0), ret_m.get((y, m), 0)
        max_val = max(max_val, a, b)
        raw_series.append({"label": lbl, "a": float(a), "b": float(b)})
    series = [
        {"label": r["label"], "a": r["a"], "b": r["b"],
         "a_pct": min(100, int(round((r["a"] / max_val) * 100))) if r["a"] > 0 else 2,
         "b_pct": min(100, int(round((r["b"] / max_val) * 100))) if r["b"] > 0 else 2}
        for r in raw_series
    ]
    steps = _build_setup_steps(user)
    done_cnt = sum(1 for s in steps if s["done"])
    return {
        "mode": "logistics",
        "prefix": "brxLogOv",
        "kpis": [
            {"label": "Total Shipments", "value": str(ship_cnt), "sub": "Tracked parcels", "tone": "indigo", "url": "/api/v1/logistics/shipments/dashboard/"},
            {"label": "Open / In-Transit DCs", "value": str(len(open_dcs)), "sub": f"Outward: {len(out_dcs)}", "tone": "sky", "url": "/api/v1/finances/portal/sales/?type=DC"},
            {"label": "Returned DCs", "value": str(len(ret_dcs)), "sub": "Settled returnable", "tone": "emerald", "url": "/api/v1/finances/portal/sales/?type=DC"},
            {"label": "Total Challans", "value": str(len(dcs)), "sub": "Rule 55 transit", "tone": "amber", "url": "/api/v1/finances/portal/sales/?type=DC"},
        ],
        "chart_title": "Dispatch & Return Activity (Last 6 Months)",
        "chart_a_label": "Dispatched / Open",
        "chart_b_label": "Returned",
        "series": series,
        "funnel": [],
        "setup_steps": steps,
        "setup_done": done_cnt,
        "setup_total": len(steps),
        "setup_pct": int(round((done_cnt / max(1, len(steps))) * 100)),
        "updates": get_recent_updates(),
    }


def get_role_area_insights(user, area="merchant"):
    if area == "logistics":
        return get_logistics_insights(user)
    if area == "merchant":
        ov = get_hybrid_overview_insights(user)
        ov["prefix"] = "brxMerOv"
        ov["chart_title"] = "B2B Revenue Mix (Online Orders vs Direct Invoices)"
        return ov
    if area == "executive":
        ov = get_hybrid_overview_insights(user)
        ov["prefix"] = "brxExeOv"
        ov["chart_title"] = "Territory Activity (Orders vs Direct Invoices)"
        return ov
    # member
    months = _last_n_months(6)
    ord_cnt, ord_val, ord_m = _safe_online_orders_summary(user)
    raw_series, max_val = [], Decimal("1.00")
    for y, m, lbl in months:
        a = ord_m.get((y, m), Decimal("0.00"))
        max_val = max(max_val, a)
        raw_series.append({"label": lbl, "a": float(a), "b": 0.0})
    series = [
        {"label": r["label"], "a": r["a"], "b": 0.0,
         "a_pct": min(100, int(round((r["a"] / float(max_val)) * 100))) if r["a"] > 0 else 2,
         "b_pct": 0}
        for r in raw_series
    ]
    return {
        "mode": "member",
        "prefix": "brxMemOv",
        "kpis": [
            {"label": "My Orders", "value": str(ord_cnt), "sub": f"Spend: ₹{ord_val:,.0f}", "tone": "indigo", "url": "/api/v1/orders/"},
            {"label": "Wishlist", "value": "View", "sub": "Saved products", "tone": "rose", "url": "/api/v1/catalogs/core_catalogs/wishlist/"},
            {"label": "Wallet & Rewards", "value": "View", "sub": "Loyalty balance", "tone": "emerald", "url": "/api/v1/finances/portal/wallet/"},
            {"label": "Help & Support", "value": "Open", "sub": "Tickets & enquiries", "tone": "sky", "url": "/api/v1/support/tickets/"},
        ],
        "chart_title": "My Order Spend (Last 6 Months)",
        "chart_a_label": "Orders",
        "chart_b_label": "Savings",
        "series": series,
        "funnel": [],
        "setup_steps": [
            {"done": ord_cnt > 0, "title": "Place Your First Order", "desc": "Browse verified Sellers & Merchants on Brovex.", "url": "/api/v1/catalogs/core_catalogs/marketplace/", "cta": "Shop Now"},
            {"done": True, "title": "Explore Your Member Dashboard", "desc": "Track orders, wishlist, wallet, and support in one place.", "url": "/api/v1/users/members/dashboard/", "cta": "Dashboard"},
        ],
        "setup_done": 2 if ord_cnt > 0 else 1,
        "setup_total": 2,
        "setup_pct": 100 if ord_cnt > 0 else 50,
        "updates": get_recent_updates(),
    }
