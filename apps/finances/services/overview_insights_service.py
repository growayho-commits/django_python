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
