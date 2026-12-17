import re
from decimal import Decimal
from django.apps import apps
from django.db.models import F, Q
from django.utils import timezone


def detect_user_role(user):
    if not user or not getattr(user, "is_authenticated", False):
        return "guest"
    if getattr(user, "is_superuser", False):
        return "superuser"
    for attr, label in [
        ("seller_profile", "seller"),
        ("merchants_profile", "merchant"),
        ("executive_profile", "executive"),
        ("member_profile", "member"),
    ]:
        if hasattr(user, attr):
            try:
                if getattr(user, attr) is not None:
                    return label
            except Exception:
                pass
    if hasattr(user, "professional_skills") and user.professional_skills.exists():
        return "service_provider"
    return "member"


ROLE_SUGGESTIONS = {
    "seller": (
        ["Daily CEO Briefing", "Check ITC Risk & MSME 45-day alerts", "Show 30/60/90d AI CFO Cash Flow"],
        [{"label": "Brovex ERP", "url": "/api/v1/finances/portal/erp/"}, {"label": "Seller Dashboard", "url": "/api/v1/users/sellers/"}],
    ),
    "merchant": (
        ["Daily CEO Briefing", "Show 30/60/90d AI CFO Cash Flow", "Check ITC Risk & MSME 45-day alerts"],
        [{"label": "Merchant Dashboard", "url": "/api/v1/users/merchants/"}, {"label": "Brovex ERP", "url": "/api/v1/finances/portal/erp/"}],
    ),
    "executive": (
        ["Daily CEO Briefing", "View Vendor Onboarding & Leads", "Raise a Helpdesk Ticket"],
        [{"label": "Executive Dashboard", "url": "/api/v1/users/executives/dashboard/"}],
    ),
    "service_provider": (
        ["Open Service Workspace & Enquiries", "Browse Service Directory", "Raise a Helpdesk Ticket"],
        [{"label": "Service Workspace", "url": "/api/v1/professional_network/portal/workspace/"}],
    ),
    "superuser": (
        ["Daily CEO Briefing", "Check ITC Risk & MSME 45-day alerts", "Show 30/60/90d AI CFO Cash Flow"],
        [{"label": "Command Center", "url": "/api/v1/users/superusers/dashboard/"}, {"label": "Role Requests", "url": "/api/v1/users/superusers/manage-roles/"}],
    ),
    "member": (
        ["Check my recent orders & tracking", "Browse Verified Catalogs & Services", "Raise a Helpdesk Ticket"],
        [{"label": "My Orders", "url": "/api/v1/marketing_leads/orders/my-orders/"}, {"label": "Helpdesk", "url": "/api/v1/customer_supports/portal/"}],
    ),
    "guest": (
        ["Browse Verified Catalogues", "Explore Brovex Services & Quotes", "How do I Register / Login?"],
        [{"label": "Catalogues", "url": "/api/v1/users/superusers/guest-home/"}, {"label": "Login / Register", "url": "/api/v1/common/auth/"}],
    ),
}


def discover_live_routes(keyword: str):
    from django.urls import get_resolver, URLPattern, URLResolver
    kw = (keyword or "").lower()
    hits = []
    def walk(patterns, prefix=""):
        for p in patterns:
            if isinstance(p, URLPattern):
                path_str = "/" + (prefix + str(p.pattern)).lstrip("/")
                if "<" not in path_str and kw and kw in path_str.lower() and "/erp/members" not in path_str and "/ai-" not in path_str and ("/portal/" in path_str or "/dashboard" in path_str or "/guest-" in path_str):
                    hits.append(path_str)
            elif isinstance(p, URLResolver):
                walk(p.url_patterns, prefix + str(p.pattern))
    walk(get_resolver().url_patterns)
    return sorted(set(hits))[:5]


def get_proactive_alerts(user):
    if not user or not getattr(user, "is_authenticated", False):
        return {"count": 0, "alerts": []}
    alerts = []
    try:
        ERPItem = apps.get_model("taxes", "ERPItem")
        low_cnt = ERPItem.objects.filter(owner=user, stock_qty__lte=F("low_stock_alert")).count()
        if low_cnt:
            alerts.append(f"{low_cnt} low-stock ERP item(s) need reorder")
    except Exception:
        pass
    try:
        Ticket = apps.get_model("helpdesk_tickets", "HelpdeskTicket")
        open_t = Ticket.objects.filter(user=user, status__in=["Open", "In Progress"]).count()
        if open_t:
            alerts.append(f"{open_t} active Helpdesk Ticket(s)")
    except Exception:
        pass
    try:
        from apps.finances.services.world_no1_service import compute_itc_risk_radar
        radar = compute_itc_risk_radar(user)
        if radar.get("msme_43bh_count"):
            alerts.append(f"{radar['msme_43bh_count']} MSME bill(s) > 45d Sec 43B(h) risk")
    except Exception:
        pass
    return {"count": len(alerts), "alerts": alerts}


def answer_copilot_query(query: str, metrics: dict, role: str = "superuser", warnings: list = None) -> str:
    q = (query or "").strip()
    if not q:
        return "Ask about revenue, pending approvals, orders, ERP GST, or helpdesk tickets."
    return run_advanced_copilot(user=None, query=q, role=role)["reply"]


def run_advanced_copilot(user, query: str, role: str = "auto", create_ticket: bool = False, current_page: str = "", transcript: str = ""):
    q = (query or "").strip()
    low = q.lower()
    is_auth = bool(user and getattr(user, "is_authenticated", False))
    resolved_role = role if role != "auto" else detect_user_role(user)

    # 1. Transcript-Linked Helpdesk Ticket Creation
    if create_ticket or any(k in low for k in ["create ticket", "raise ticket", "open ticket", "complaint", "support ticket"]):
        if not is_auth:
            return {
                "reply": "To create a tracked Helpdesk Ticket linked to your account, please log in first — or share your requirement on the Instant Lead & RFQ form.",
                "role": resolved_role,
                "next_questions": ["How do I log in or register?", "Show verified catalogues", "Show Brovex services"],
                "actions": [{"label": "Login / Register", "url": "/api/v1/common/auth/"}],
            }
        Ticket = apps.get_model("helpdesk_tickets", "HelpdeskTicket")
        dept = "SUPPORT"
        if any(k in low for k in ["gst", "invoice", "erp", "payout", "payment", "refund", "tax"]):
            dept = "FINANCE"
        elif any(k in low for k in ["ship", "delivery", "track", "courier", "logistics"]):
            dept = "LOGISTICS"
        elif any(k in low for k in ["catalog", "stock", "product", "price"]):
            dept = "CATALOGS"
        desc = f"Raised via Brovex AI Copilot ({resolved_role}) from {current_page or '/'}:\n{q}"
        if transcript:
            desc += f"\n\n--- Chat Transcript ---\n{transcript[:1000]}"
        t = Ticket.objects.create(
            user=user,
            subject=q[:120] or "AI Copilot Support Request",
            description=desc,
            department=dept,
            priority="High" if any(k in low for k in ["urgent", "fail", "stuck", "error"]) else "Medium",
        )
        return {
            "reply": f"Helpdesk Ticket #{t.id} created with chat transcript and routed to {dept} department.",
            "role": resolved_role,
            "ticket_id": t.id,
            "next_questions": ["Daily CEO Briefing", "Check my recent orders", "Open Brovex ERP"],
            "actions": [{"label": "View My Tickets", "url": "/api/v1/customer_supports/helpdesk_tickets/ticket-list/"}],
        }

    # 2. Autonomous Daily CEO Briefing
    if is_auth and any(k in low for k in ["briefing", "daily summary", "business summary", "ceo", "overview"]):
        from apps.finances.services.autonomous_cfo_service import compute_ai_cfo_forecast
        from apps.finances.services.world_no1_service import compute_itc_risk_radar
        cfo = compute_ai_cfo_forecast(user)
        radar = compute_itc_risk_radar(user)
        alerts = get_proactive_alerts(user)
        Order = apps.get_model("orders", "OrderProfile")
        ord_cnt = Order.objects.filter(user=user).count()
        return {
            "reply": (
                f"Daily CEO Briefing ({resolved_role.title()}):\n"
                f"• Receivables: ₹{cfo['total_receivable']} | Payables: ₹{cfo['total_payable']}\n"
                f"• 30-Day Net Cash Forecast: ₹{cfo['horizon_30d']['net']}\n"
                f"• ITC GSTR-2B Risks: {radar['gstr2b_risk_count']} | MSME 45d Risks: {radar['msme_43bh_count']}\n"
                f"• Orders: {ord_cnt} | Active Alerts: {alerts['count']}"
            ),
            "role": resolved_role,
            "next_questions": ["Show 30/60/90d AI CFO Cash Flow", "Check ITC Risk & MSME 45-day alerts", "Create Invoice for Walk-in 1000"],
            "actions": [{"label": "Open Brovex ERP", "url": "/api/v1/finances/portal/erp/"}],
        }

    # 3. 1-Click Autonomous Document Creator (Create Invoice / Challan / Quote inside Chat)
    if is_auth and any(k in low for k in ["create invoice", "make invoice", "create challan", "create dc", "create quote"]):
        amt_m = re.search(r"(\d+(?:\.\d{1,2})?)", low)
        amt = Decimal(amt_m.group(1)) if amt_m else Decimal("1000")
        party_m = re.search(r"for\s+([a-zA-Z0-9_\s]+?)(?:\s+\d|$)", q, re.I)
        party_name = (party_m.group(1).strip() if party_m else "Walk-in Customer")[:160]
        if "challan" in low or "create dc" in low:
            DC = apps.get_model("taxes", "ERPDeliveryChallan")
            dc = DC.objects.create(
                owner=user,
                challan_number=f"DC-AI-{timezone.now().strftime('%H%M%S')}",
                party_name=party_name,
                challan_date=timezone.localdate(),
                challan_type="OUTWARD_RETURNABLE",
                items_json=[{"name": "Copilot Item", "qty": 1, "rate": str(amt), "amount": str(amt)}],
                total_value=amt,
            )
            return {
                "reply": f"Delivery Challan {dc.challan_number} created for {party_name} (₹{amt}).",
                "role": resolved_role,
                "next_questions": ["Daily CEO Briefing", "Open Brovex ERP", "Check ITC Risk & MSME 45-day alerts"],
                "actions": [{"label": "Open Brovex ERP", "url": "/api/v1/finances/portal/erp/"}],
            }
        Sales = apps.get_model("taxes", "ERPSalesDocument")
        doc_type = "QUOTE" if "quote" in low else "INVOICE"
        doc = Sales.objects.create(
            owner=user,
            doc_type=doc_type,
            doc_number=f"{'QT' if doc_type=='QUOTE' else 'INV'}-AI-{timezone.now().strftime('%H%M%S')}",
            party_name=party_name,
            doc_date=timezone.localdate(),
            items_json=[{"name": "Copilot Item", "qty": 1, "rate": str(amt), "amount": str(amt)}],
            subtotal=amt,
            grand_total=amt,
            amount_paid=Decimal("0"),
            status="DRAFT",
        )
        return {
            "reply": f"{doc_type.title()} {doc.doc_number} created for {party_name} (₹{amt}).",
            "role": resolved_role,
            "next_questions": ["Daily CEO Briefing", "Open Brovex ERP", "Show 30/60/90d AI CFO Cash Flow"],
            "actions": [
                {"label": f"Print {doc.doc_number}", "url": f"/api/v1/finances/erp/sales-docs/{doc.id}/print/"},
                {"label": "Open Brovex ERP", "url": "/api/v1/finances/portal/erp/"},
            ],
        }

    # 4. Live Action: Tamil / Tanglish / English Bookkeeping inside Copilot
    if is_auth and any(k in low for k in ["kuduthen", "vanthuchu", "paid", "received", "expense", "khata"]) and any(ch.isdigit() for ch in low):
        from apps.finances.services.world_no1_service import parse_tamil_tanglish_bookkeeping
        from apps.finances.taxes.models.erp_models import ERPKhataEntry, ERPPurchaseDocument
        parsed = parse_tamil_tanglish_bookkeeping(q)
        amt = Decimal(parsed["amount"])
        if amt > 0:
            if parsed["entry_kind"] == "EXPENSE_OR_PAID":
                ERPPurchaseDocument.objects.create(
                    owner=user, doc_type="EXPENSE",
                    doc_number=f"AI-EXP-{timezone.now().strftime('%H%M%S')}",
                    party_name=parsed["party_guess"], doc_date=timezone.localdate(),
                    subtotal=amt, grand_total=amt, amount_paid=amt, status="PAID",
                    notes=f"Copilot Voice/Text: {q}",
                )
            else:
                ERPKhataEntry.objects.create(
                    owner=user, party_name=parsed["party_guess"],
                    entry_type="PAYMENT_RECEIVED", amount=amt, note=f"Copilot: {q}",
                )
            return {
                "reply": f"Posted automatically to Brovex ERP! {parsed['entry_kind']} | Party: {parsed['party_guess']} | ₹{amt} ({parsed['payment_mode']}).",
                "role": resolved_role,
                "next_questions": ["Daily CEO Briefing", "Show 30/60/90d AI CFO Cash Flow", "Open Brovex ERP"],
                "actions": [{"label": "Open Brovex ERP", "url": "/api/v1/finances/portal/erp/"}],
            }

    # 5. Live Action: ITC Risk Radar & MSME 45-Day Sec 43B(h)
    if is_auth and any(k in low for k in ["itc", "radar", "msme", "43b", "2b", "risk"]):
        from apps.finances.services.world_no1_service import compute_itc_risk_radar
        radar = compute_itc_risk_radar(user)
        return {
            "reply": f"Live ITC Risk Radar: {radar['gstr2b_risk_count']} unmatched GSTR-2B bill(s), {radar['msme_43bh_count']} MSME bill(s) overdue > 45 days (Sec 43B(h) risk).",
            "role": resolved_role,
            "next_questions": ["Show 30/60/90d AI CFO Cash Flow", "Daily CEO Briefing", "Open Brovex ERP"],
            "actions": [{"label": "Open Brovex ERP", "url": "/api/v1/finances/portal/erp/"}],
        }

    # 6. Live Action: AI CFO 30/60/90-Day Cash-Flow Forecast
    if is_auth and any(k in low for k in ["cfo", "cash flow", "cashflow", "forecast", "receivable", "payable"]):
        from apps.finances.services.autonomous_cfo_service import compute_ai_cfo_forecast
        c = compute_ai_cfo_forecast(user)
        return {
            "reply": f"AI CFO Live Forecast: Receivables ₹{c['total_receivable']} | Payables ₹{c['total_payable']}. Net Cash Flow -> 30d: ₹{c['horizon_30d']['net']} | 60d: ₹{c['horizon_60d']['net']} | 90d: ₹{c['horizon_90d']['net']}.",
            "role": resolved_role,
            "next_questions": ["Check ITC Risk & MSME 45-day alerts", "Daily CEO Briefing", "Open Brovex ERP"],
            "actions": [{"label": "Open Brovex ERP", "url": "/api/v1/finances/portal/erp/"}],
        }

    # 7. Helpdesk / Tickets / Refunds / FAQs
    if any(k in low for k in ["ticket", "helpdesk", "refund", "return", "faq", "help", "support", "issue"]):
        FAQ = apps.get_model("faqs", "FAQProfile") if apps.is_installed("apps.customer_supports.faqs") else None
        faq_hits = []
        if FAQ:
            for f in FAQ.objects.filter(Q(question__icontains=q[:40]) | Q(answer__icontains=q[:40]))[:3]:
                faq_hits.append(f"Q: {f.question} -> {f.answer[:120]}")
        t_count = apps.get_model("helpdesk_tickets", "HelpdeskTicket").objects.filter(user=user).count() if is_auth else 0
        extra = ("\n" + "\n".join(faq_hits)) if faq_hits else ""
        return {
            "reply": f"You currently have {t_count} Helpdesk Ticket(s). I can answer FAQs, check refunds, or escalate this chat into a Helpdesk Ticket.{extra}",
            "role": resolved_role,
            "next_questions": ["Raise a new Helpdesk Ticket", "How do returns & refunds work?", "Check my recent orders"],
            "actions": [
                {"label": "Support Portal", "url": "/api/v1/customer_supports/portal/"},
                {"label": "My Tickets", "url": "/api/v1/customer_supports/helpdesk_tickets/ticket-list/"},
            ],
        }

    # 8. General ERP / Delivery Challan / POS / BOM
    if any(k in low for k in ["erp", "gst", "challan", "dc", "bill of supply", "invoice", "bom", "pos", "khata", "hsn"]):
        summary = ""
        if is_auth:
            Sales = apps.get_model("taxes", "ERPSalesDocument")
            Items = apps.get_model("taxes", "ERPItem")
            summary = f" Your ERP has {Sales.objects.filter(owner=user).count()} sales docs and {Items.objects.filter(owner=user).count()} items."
        return {
            "reply": f"Brovex Inbuilt ERP supports Quotes, Sales Orders, Invoices, Bill of Supply, Returnable/Non-Returnable & Job Work Delivery Challans (Multi-DC 1-Click Invoice), POS, BOM, Khata, GSTR-1/2B/3B, ITC Radar, and AI CFO.{summary}",
            "role": resolved_role,
            "next_questions": ["Create Invoice for Walk-in 1500", "Check ITC Risk & MSME 45-day alerts", "Show 30/60/90d AI CFO Cash Flow"],
            "actions": [{"label": "Open Brovex ERP", "url": "/api/v1/finances/portal/erp/"}],
        }

    # 9. Orders / Tracking
    if any(k in low for k in ["order", "track", "shipment", "delivery", "dispatch", "status"]):
        if not is_auth:
            return {
                "reply": "Please log in to view your live orders and NimbusPost shipment tracking.",
                "role": resolved_role,
                "next_questions": ["Login to my account", "Browse verified catalogues", "How does Escrow protection work?"],
                "actions": [{"label": "Login", "url": "/api/v1/common/auth/"}],
            }
        Order = apps.get_model("orders", "OrderProfile")
        recent = list(Order.objects.filter(user=user).order_by("-id")[:3].values("order_number", "status", "total_amount"))
        reply = ("Your latest orders: " + ", ".join(f"#{o['order_number']} ({o['status']}, ₹{o['total_amount']})" for o in recent)) if recent else "You have no orders yet."
        return {
            "reply": reply,
            "role": resolved_role,
            "next_questions": ["Raise a Helpdesk Ticket for an order", "Request a return or refund", "Browse Verified Catalogues"],
            "actions": [{"label": "My Orders", "url": "/api/v1/marketing_leads/orders/my-orders/"}],
        }

    # 10. Catalogs & Services Search
    CoreCat = apps.get_model("core_catalogs", "CoreCatalogProfile")
    Prof = apps.get_model("profiles", "ProfessionalProfile")
    words = [w for w in q.split() if len(w) > 2][:3]
    cat_hits, svc_hits = [], []
    for w in words:
        cat_hits.extend(list(CoreCat.objects.filter(approval_status="approved", name__icontains=w).values("id", "name", "base_price")[:3]))
        svc_hits.extend(list(Prof.objects.filter(skill_title__icontains=w).values("id", "skill_title", "starting_fee")[:3]))
    is_howto_q = any(k in (query or "").lower() for k in ("how ", "where ", "what ", "why ", "can i ", "add member", "register", "upgrade", "help"))
    if (cat_hits or svc_hits) and not is_howto_q:
        parts = []
        if cat_hits:
            parts.append("Catalogs: " + ", ".join(f"{c['name']} (₹{c['base_price']})" for c in cat_hits[:3]))
        if svc_hits:
            parts.append("Services: " + ", ".join(f"{s['skill_title']} (₹{s['starting_fee']}+)" for s in svc_hits[:3]))
        return {
            "reply": "Found on Brovex:\n" + "\n".join(parts),
            "role": resolved_role,
            "next_questions": ["Compare B2B bulk pricing / MOQ", "Get a custom service quote", "Raise a Helpdesk Ticket"],
            "actions": [
                {"label": "Browse Catalogs", "url": "/api/v1/catalogs/core_catalogs/marketplace/"},
                {"label": "Service Directory", "url": "/api/v1/professional_network/portal/"},
            ],
        }

    # 11. Auto-discover live routes
    dyn_routes = []
    for w in [w for w in q.split() if len(w) > 3][:2]:
        dyn_routes.extend(discover_live_routes(w))
    if dyn_routes:
        return {
            "reply": f"Live Brovex sections matching '{q}':",
            "role": resolved_role,
            "next_questions": ["Daily CEO Briefing", "Raise a Helpdesk Ticket", "Open Brovex ERP"],
            "actions": [{"label": r.strip("/").split("/")[-1].replace("-", " ").title() or "Open", "url": r} for r in dyn_routes[:3]],
        }

    # 12. Page-Context + Role-Aware Welcome
    sugg_q, sugg_act = ROLE_SUGGESTIONS.get(resolved_role, ROLE_SUGGESTIONS["member"])
    if "erp" in (current_page or "").lower():
        sugg_q = ["Daily CEO Briefing", "Check ITC Risk & MSME 45-day alerts", "Create Invoice for Walk-in 1500"]
    elif "marketplace" in (current_page or "").lower():
        sugg_q = ["Search cotton yarn or textiles", "How does Escrow protection work?", "Raise a Helpdesk Ticket"]
    return {
        "reply": f"Welcome ({resolved_role.title()})! I'm your World #1 Autonomous Brovex AI Copilot. I can give a Daily CEO Briefing, create Invoices/Challans, run ITC/CFO checks, post Tamil/Tanglish ERP entries, or raise transcript-linked Helpdesk Tickets.",
        "role": resolved_role,
        "next_questions": sugg_q,
        "actions": sugg_act,
    }



_orig_run_advanced_copilot = run_advanced_copilot


def _answer_brovex_howto(query: str, role: str) -> dict | None:
    import re as _re
    ql = (query or "").lower().strip()
    has_tamil = bool(_re.search(r"[\u0b80-\u0bff]", query or ""))
    dash_url = {
        "seller": "/api/v1/users/sellers/",
        "merchant": "/api/v1/users/merchants/",
        "executive": "/api/v1/users/executives/dashboard/",
        "superuser": "/api/v1/users/superusers/dashboard/",
    }.get(role, "/api/v1/users/superusers/guest-home/")

    if any(k in ql for k in ["tamil", "tanglish", "english", "language", "speak", "voice", "mic", "pesalama", "pesalam", "தமிழ்"]):
        return {
            "reply": (
                "ஆம்! நீங்கள் இங்கேயே தமிழ், Tanglish, அல்லது English-ல் type செய்யலாம் அல்லது Mic பட்டனை அழுத்திப் பேசலாம்."
                if has_tamil
                else "Yes! You can type or speak in Tamil, Tanglish, or English right here. Click the Mic button to speak, or type in any of the three languages anytime."
            ),
            "actions": [],
        }

    if ql in {"sari", "seri", "ok", "okay", "okey", "fine", "good", "super", "great", "cool", "nandri", "thanks", "thank you", "சரி", "ஓகே", "நன்றி", "நல்லது"}:
        return {
            "reply": (
                "சரிங்க! வேற ஏதாவது கேள்வி அல்லது உதவி தேவைப்பட்டால் தாராளமாகக் கேளுங்கள்."
                if (has_tamil or ql in {"sari", "seri", "nandri"})
                else "Sounds good! Feel free to ask anytime if you need help with anything else."
            ),
            "actions": [],
        }

    if ql in {"hi", "hello", "hey", "vanakkam", "வணக்கம்"}:
        return {
            "reply": (
                "வணக்கம்! Quotes, Invoices, Products, Services, Orders, அல்லது Support பற்றி எது வேண்டுமானாலும் கேளுங்கள்."
                if has_tamil
                else "Hello! Ask me anything in Tamil, Tanglish, or English about Quotes, Invoices, Products, Services, Orders, or Support."
            ),
            "actions": [],
        }

    if any(k in ql for k in ["add seller", "create seller", "new seller", "seller onboard", "become seller", "register seller", "seller add", "role upgrade", "upgrade role", "add merchant", "add executive", "செல்லர்"]):
        return {
            "reply": (
                "புதிய Seller சேர்க்க / Role Upgrade செய்ய:\n"
                "1. Executive / Superuser: Dashboard -> Manage Roles (/api/v1/users/superusers/manage-roles/) திறந்து Pending Request-ஐ Approve செய்யலாம் (40 Sellers/Executive வரம்பு).\n"
                "2. Member / Guest: Profile அல்லது Dashboard-இல் 'Upgrade Role -> Seller' request submit செய்து shop & pincode details அளிக்கவும்.\n"
                "3. Approval ஆனதும் Sellers Profile (/api/v1/users/sellers/profile/) மற்றும் Add Catalogue Workspace உடனே open ஆகும்."
                if has_tamil
                else (
                    "To add a Seller or request a Role Upgrade:\n"
                    "1. Superuser / Executive: Go to Manage Roles (/api/v1/users/superusers/manage-roles/) to review and approve Seller requests (subject to the 40-Seller/Executive cap).\n"
                    "2. Member / Guest: Submit a Role Upgrade request from your Dashboard with your shop details and pickup pincode.\n"
                    "3. Once approved, Seller Profile (/api/v1/users/sellers/profile/) and Add Catalogue Workspace unlock automatically."
                )
            ),
            "actions": [
                {"label": "Manage Roles", "url": "/api/v1/users/superusers/manage-roles/"},
                {"label": "Seller Profile", "url": "/api/v1/users/sellers/profile/"},
            ],
        }

    if any(k in ql for k in ["quote", "quotation", "estimate", "proforma", "rfq", "கொட்டேஷன்"]):
        return {
            "reply": (
                "Quote / Estimate இரண்டு இடங்களில் போடலாம்:\n"
                "1. Product / GST Quotes: Brovex ERP -> Sales Documents -> Type 'Quote / Estimate' தேர்ந்தெடுத்து Party & Items சேர்த்து Save & Print அழுத்தவும்.\n"
                "2. Service Quotes / RFQs: Service Workspace-ல் service quotation அனுப்பலாம்.\n"
                "குறிப்பு: இங்கேயே 'create quote for <Party Name> <Amount>' என்றும் type செய்யலாம்."
                if has_tamil
                else "You can add a Quote / Estimate in two places depending on your need:\n"
                "1. Product / GST Quotes: Open Brovex ERP -> Sales Documents -> select Type 'Quote / Estimate', choose your Party & Items, and click Save & Print.\n"
                "2. Service Quotes / RFQs: Open Service Workspace to send or manage service quotations.\n"
                "Tip: You can also type 'create quote for <Party Name> <Amount>' right here to generate a draft quote immediately."
            ),
            "actions": [
                {"label": "Open Brovex ERP (Add Quote)", "url": "/api/v1/finances/portal/erp/"},
                {"label": "Service Workspace", "url": "/api/v1/professional_network/portal/workspace/"},
            ],
        }

    if any(k in ql for k in ["invoice", "bill", "pos", "challan", "dc", "bom", "job work", "gst", "gstr", "khata", "erp", "பில்", "ரசீது"]):
        return {
            "reply": (
                "Billing, POS, Delivery Challan (DC), BOM / Job Work, Khata, மற்றும் GST Reports அனைத்தும் Brovex ERP-க்குள் உள்ளன."
                if has_tamil
                else "All billing, POS, Delivery Challans (DC), BOM / Job Work, Khata, and GST Reports are inside Brovex ERP:\n"
                "• Open Brovex ERP -> choose Sales Documents (Invoice/Quote), POS Quick Bill, Delivery Challans, Manufacturing BOM, or GST Reports."
            ),
            "actions": [
                {"label": "Open Brovex ERP", "url": "/api/v1/finances/portal/erp/"},
            ],
        }

    if any(k in ql for k in ["product", "catalog", "catalogue", "item", "listing", "stock", "பொருள்", "சரக்கு"]):
        return {
            "reply": (
                "புதிய பொருட்களைச் சேர்க்க உங்கள் Dashboard -> Catalogs / Add Product பகுதிக்குச் செல்லவும். Live பட்டியலைப் பார்க்க Marketplace Catalogs-ஐத் திறக்கவும்."
                if has_tamil
                else "To add or manage products:\n"
                "• Open your Dashboard -> go to Catalogs / Add Product to publish items with price, GST/HSN, and photos.\n"
                "• To browse live listings, open Marketplace Catalogs."
            ),
            "actions": [
                {"label": "Go to Dashboard", "url": dash_url},
                {"label": "Marketplace Catalogs", "url": "/api/v1/catalogs/core_catalogs/marketplace/"},
            ],
        }

    if any(k in ql for k in ["member", "staff", "team", "employee", "user", "நபர்", "ஊழியர்"]):
        return {
            "reply": (
                "உங்கள் Dashboard-ல் உள்ள Members பகுதியிலேயே நேரடியாக Members-ஐ add/manage செய்யலாம்."
                if has_tamil
                else "You can add and manage Members directly from your Dashboard (Members section) — no separate ERP member entry is needed."
            ),
            "actions": [
                {"label": "Open Dashboard", "url": dash_url},
            ],
        }

    if any(k in ql for k in ["service", "provider", "plumber", "cad", "consult", "சேவை"]):
        return {
            "reply": (
                "சேவைகளைப் பார்க்க Service Catalogue-க்கும், உங்கள் சொந்த service profile & quotes-ஐ நிர்வகிக்க Service Workspace-க்கும் செல்லவும்."
                if has_tamil
                else "To browse services or request a quote, open the Service Catalogue. To manage your own service listings and quotes, open Service Workspace."
            ),
            "actions": [
                {"label": "Service Catalogue", "url": "/api/v1/professional_network/portal/"},
                {"label": "Service Workspace", "url": "/api/v1/professional_network/portal/workspace/"},
            ],
        }

    if any(k in ql for k in ["order", "delivery", "track", "shipment", "ஆர்டர்"]):
        return {
            "reply": (
                "உங்கள் ஆர்டர்கள் மற்றும் shipment tracking விவரங்களை My Orders பக்கத்தில் பார்க்கலாம்."
                if has_tamil
                else "You can view all your orders and live NimbusPost shipment tracking on the My Orders page."
            ),
            "actions": [
                {"label": "My Orders", "url": "/api/v1/marketing_leads/orders/my-orders/"},
            ],
        }

    if any(k in ql for k in ["ticket", "support", "complaint", "helpdesk", "புகார்"]):
        return {
            "reply": (
                "பழைய ticket-களை My Tickets-ல் பார்க்கலாம், அல்லது உங்கள் பிரச்சனையைச் சொல்லி 'create ticket' என்று கேட்டால் உடனே பதிவு செய்து தருவேன்."
                if has_tamil
                else "You can view existing tickets in My Tickets, or tell me your issue and say 'create ticket' to log one with this chat attached."
            ),
            "actions": [
                {"label": "View My Tickets", "url": "/api/v1/customer_supports/helpdesk_tickets/ticket-list/"},
            ],
        }

    if any(k in ql for k in ["login", "register", "sign in", "account", "லாகின்"]):
        return {
            "reply": (
                "Login / Register பக்கத்தில் உங்கள் கணக்கில் உள்நுழையலாம் அல்லது புதிய கணக்கு தொடங்கலாம்."
                if has_tamil
                else "You can sign in or create a new Brovex account on the Login / Register page."
            ),
            "actions": [
                {"label": "Login / Register", "url": "/api/v1/common/auth/"},
            ],
        }

    return None

def _pick_positive_followup(query: str, reply: str) -> str:
    import random
    import re as _re
    ql = (query or "").lower()
    has_tamil = bool(_re.search(r"[\u0b80-\u0bff]", query or ""))

    if any(k in ql for k in ["invoice", "bill", "challan", "quote", "estimate", "doc", "ரசீது", "பில்"]):
        pool = (
            [
                "இதன் print view-ஐ திறக்கட்டுமா, அல்லது வேறு invoice/quote உருவாக்கட்டுமா?",
                "இதோடு தொடர்புடைய வேறு document அல்லது payment விவரம் பார்க்க வேண்டுமா?",
            ]
            if has_tamil
            else [
                "Would you like me to create a draft quote/invoice for you here, or help with another step?",
                "Should we check anything else related to billing or quotes next?",
            ]
        )
    elif any(k in ql for k in ["gst", "itc", "tax", "gstr", "msme", "வரி"]):
        pool = (
            [
                "Vendor வாரியான ITC விவரம் அல்லது GSTR-1/3B நிலை பார்க்க வேண்டுமா?",
                "இதில் ஏதேனும் supplier mismatch சரிபார்க்க வேண்டுமா?",
            ]
            if has_tamil
            else [
                "Would you like to review the vendor-wise ITC details or check GSTR-1/3B status next?",
                "Shall I help you check any supplier compliance or MSME due dates?",
            ]
        )
    elif any(k in ql for k in ["stock", "inventory", "cfo", "cash", "flow", "dead", "சரக்கு", "பணம்"]):
        pool = (
            [
                "குறைந்த stock உள்ள பொருட்கள் அல்லது 30/60/90 நாள் cash-flow விவரம் பார்க்க வேண்டுமா?",
                "அதிகம் விற்பனையாகும் பொருட்களின் பட்டியலைப் பார்க்கலாமா?",
            ]
            if has_tamil
            else [
                "Would you like to check low-stock items or explore a 30/60/90-day cash-flow breakdown?",
                "Should we look at fast-moving products or pending receivables next?",
            ]
        )
    elif any(k in ql for k in ["ticket", "help", "issue", "error", "problem", "support", "பிரச்சனை", "உதவி"]):
        pool = (
            [
                "இதை Helpdesk ticket-ஆக பதிவு செய்யட்டுமா, அல்லது பழைய ticket நிலையைப் பார்க்கட்டுமா?",
                "இதுபற்றி வேறு ஏதேனும் விவரம் சேர்க்க வேண்டுமா?",
            ]
            if has_tamil
            else [
                "Would you like me to log this as a Helpdesk ticket or check an existing ticket status?",
                "Is there any other detail you'd like me to help troubleshoot?",
            ]
        )
    else:
        pool = (
            [
                "அடுத்து வேறு என்ன விவரம் பார்க்கலாம் அல்லது உதவி செய்யட்டும்?",
                "இதோடு தொடர்புடைய வேறு ஏதாவது தகவலோ வேலையோ செய்ய வேண்டுமா?",
                "வேறு ஏதாவது சந்தேகம் அல்லது உதவி தேவையா? தயங்காமல் கேளுங்கள்!",
            ]
            if has_tamil
            else [
                "What would you like to check or tackle next?",
                "Would you like me to pull up any related details or help with something else?",
                "Happy to help with the next step—what else can I look up for you?",
            ]
        )
    return random.choice(pool)


def _call_gemini_support(query: str, role: str, current_page: str = "", transcript: str = "") -> str | None:
    import json
    import os
    import urllib.request
    from pathlib import Path
    from django.conf import settings

    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or getattr(settings, "GEMINI_API_KEY", "")
    if not api_key:
        env_path = Path(getattr(settings, "BASE_DIR", ".")) / ".env"
        if env_path.exists():
            for line in env_path.read_text(encoding="utf-8", errors="ignore").splitlines():
                if line.startswith("GEMINI_API_KEY="):
                    api_key = line.split("=", 1)[1].strip().strip('"').strip("'")
                    break
    if not api_key or api_key.startswith("PASTE"):
        return None

    system_prompt = (
        "You are Brovex Support, a warm, concise, helpful assistant for brovex.in (B2B/B2C Hybrid Marketplace + Inbuilt Brovex ERP + Services). "
        "Reply in the exact language/style the user uses (Tamil, Tanglish, or English). "
        "Give a direct, accurate answer first, and end with one short, positive, context-aware follow-up question. "
        "Verified Brovex pages (mention only when relevant, never invent URLs): "
        "Brovex ERP (Quotes, Invoices, POS, Delivery Challans, BOM, GST): /api/v1/finances/portal/erp/ | "
        "Marketplace Catalogs: /api/v1/catalogs/core_catalogs/marketplace/ | "
        "Service Catalogue: /api/v1/professional_network/portal/ | "
        "Service Workspace: /api/v1/professional_network/portal/workspace/ | "
        "My Orders: /api/v1/marketing_leads/orders/my-orders/ | "
        "My Tickets: /api/v1/customer_supports/helpdesk_tickets/ticket-list/ | "
        "Login / Register: /api/v1/common/auth/ | "
        "Seller Dashboard: /api/v1/users/sellers/ | Merchant Dashboard: /api/v1/users/merchants/ | "
        "Executive Dashboard: /api/v1/users/executives/dashboard/. "
        "Note: Users can also type 'create quote for <Party> <Amount>', 'create invoice for <Party> <Amount>', or 'create ticket' directly in this chat."
    )
    user_content = f"User role: {role}\nCurrent page: {current_page or '/'}\n"
    if transcript:
        user_content += f"Recent chat:\n{transcript[-1200:]}\n"
    user_content += f"User message: {query}"

    payload = {
        "system_instruction": {"parts": [{"text": system_prompt}]},
        "contents": [{"role": "user", "parts": [{"text": user_content}]}],
        "generationConfig": {"temperature": 0.4, "maxOutputTokens": 350},
    }
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        parts = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
        text = "".join(p.get("text", "") for p in parts).strip()
        return text or None
    except Exception:
        return None


def run_advanced_copilot(user=None, query: str = "", role: str = "auto", current_page: str = "", create_ticket: bool = False, transcript: str = ""):
    res = _orig_run_advanced_copilot(
        user=user,
        query=query,
        role=role,
        current_page=current_page,
        create_ticket=create_ticket,
        transcript=transcript,
    )
    if isinstance(res, dict):
        resolved_role = res.get("role") or detect_user_role(user)
        reply = (res.get("reply") or "").strip()

        is_howto = any(k in (query or "").lower() for k in ("how ", "where ", "what ", "why ", "can i ", "add member", "register", "upgrade", "help"))
        if reply.startswith("Welcome (") or "Autonomous Brovex AI Copilot" in reply or (reply.startswith("Live Brovex sections matching") and (is_howto or not res.get("actions"))):
            from apps.systems.services.support_ai_engine import (
                call_openweight_llm,
                get_live_user_context,
                register_faq_autosync_signals,
                search_faq_rag,
            )
            register_faq_autosync_signals()
            howto = _answer_brovex_howto(query, resolved_role)
            faq_direct, faq_snippets = search_faq_rag(query)
            live_ctx = get_live_user_context(user)
            if faq_direct:
                res["reply"] = faq_direct
                res["actions"] = howto["actions"] if howto else []
                res["ai_source"] = "faq_cache_zero_cost"
            else:
                ow_reply = call_openweight_llm(query, resolved_role, faq_snippets, live_ctx, transcript=transcript)
                if ow_reply:
                    res["reply"] = ow_reply
                    res["actions"] = howto["actions"] if howto else []
                    res["ai_source"] = "openweight_serverless"
                else:
                    enriched_q = query
                    if live_ctx or faq_snippets:
                        enriched_q = f"{query}\n[Grounded Context: FAQ={faq_snippets[:2]}, UserDB={live_ctx}]"
                    gem_reply = _call_gemini_support(enriched_q, resolved_role, current_page=current_page, transcript=transcript)
                    if gem_reply:
                        res["reply"] = gem_reply
                        res["actions"] = howto["actions"] if howto else []
                        res["ai_source"] = "gemini_fallback"
                    elif howto:
                        res["reply"] = howto["reply"]
                        res["actions"] = howto["actions"]
                        res["ai_source"] = "howto_deterministic"
                    else:
                        res["reply"] = "Could you share a bit more detail on what you're looking for (for example: Quotes, Invoices, Products, Services, Orders, or Support Tickets)?"
                        res["actions"] = []

        res["next_questions"] = []
        res["actions"] = [
            a for a in (res.get("actions") or [])
            if "/erp/members" not in (a.get("url") or "")
        ]
        reply = (res.get("reply") or "").strip()
        if reply and not reply.endswith("?"):
            closing = _pick_positive_followup(query, reply)
            res["reply"] = f"{reply}\n\n{closing}"
    return res
