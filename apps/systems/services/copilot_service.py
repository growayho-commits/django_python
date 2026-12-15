from decimal import Decimal
from django.apps import apps
from django.db.models import Q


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
        ["Open Inbuilt Brovex ERP (POS & BOM)", "Check my Seller Orders & Payouts", "Raise a Helpdesk Ticket"],
        [{"label": "Brovex ERP", "url": "/api/v1/finances/portal/erp/"}, {"label": "Seller Dashboard", "url": "/api/v1/users/sellers/dashboard/"}],
    ),
    "merchant": (
        ["Manage B2B Catalogs & Bundles", "Check Escrow & Warehouse Transfers", "Open Brovex ERP"],
        [{"label": "Merchant Dashboard", "url": "/api/v1/users/merchants/dashboard/"}, {"label": "Brovex ERP", "url": "/api/v1/finances/portal/erp/"}],
    ),
    "executive": (
        ["View Vendor Onboarding & Leads", "Check Field Inspections & Commissions", "Raise a Helpdesk Ticket"],
        [{"label": "Executive Dashboard", "url": "/api/v1/users/executives/dashboard/"}],
    ),
    "service_provider": (
        ["Open Service Workspace & Enquiries", "Browse Service Directory", "Raise a Helpdesk Ticket"],
        [{"label": "Service Workspace", "url": "/api/v1/professional_network/portal/workspace/"}],
    ),
    "superuser": (
        ["Open Systems Command Center", "Review Role Upgrade Requests", "Check Audit Logs & ITC Radar"],
        [{"label": "Command Center", "url": "/api/v1/systems/portal/command-center/"}, {"label": "Role Requests", "url": "/api/v1/users/superusers/role-requests/"}],
    ),
    "member": (
        ["Check my recent orders & tracking", "Browse Verified Catalogs & Services", "Raise a Helpdesk Ticket"],
        [{"label": "My Orders", "url": "/api/v1/marketing_leads/orders/my-orders/"}, {"label": "Helpdesk", "url": "/api/v1/customer_supports/portal/"}],
    ),
    "guest": (
        ["Browse Verified Catalogues", "Explore Brovex Services & Quotes", "How do I Register / Login?"],
        [{"label": "Catalogues", "url": "/api/v1/users/superusers/guest-home/"}, {"label": "Login / Register", "url": "/api/v1/users/superusers/login/"}],
    ),
}

def answer_copilot_query(query: str, metrics: dict, role: str = "superuser", warnings: list = None) -> str:
    q = (query or "").strip()
    if not q:
        return "Ask about revenue, pending approvals, orders, ERP GST, or helpdesk tickets."
    res = run_advanced_copilot(user=None, query=q, role=role)
    return res["reply"]



def discover_live_routes(keyword: str):
    from django.urls import get_resolver, URLPattern, URLResolver
    kw = (keyword or "").lower()
    hits = []
    def walk(patterns, prefix=""):
        for p in patterns:
            if isinstance(p, URLPattern):
                path_str = "/" + (prefix + str(p.pattern)).lstrip("/")
                if "<" not in path_str and kw and kw in path_str.lower():
                    hits.append(path_str)
            elif isinstance(p, URLResolver):
                walk(p.url_patterns, prefix + str(p.pattern))
    walk(get_resolver().url_patterns)
    return sorted(set(hits))[:5]

def run_advanced_copilot(user, query: str, role: str = "auto", create_ticket: bool = False):
    q = (query or "").strip()
    low = q.lower()
    is_auth = bool(user and getattr(user, "is_authenticated", False))
    resolved_role = role if role != "auto" else detect_user_role(user)

    # 1. Explicit Helpdesk Ticket Creation
    if create_ticket or any(k in low for k in ["create ticket", "raise ticket", "open ticket", "complaint", "support ticket"]):
        if not is_auth:
            return {
                "reply": "To create a tracked Helpdesk Ticket linked to your account, please log in first — or share your requirement on the Instant Lead & RFQ form.",
                "next_questions": ["How do I log in or register?", "Show verified catalogues", "Show Brovex services"],
                "actions": [{"label": "Login / Register", "url": "/api/v1/users/superusers/login/"}],
            }
        Ticket = apps.get_model("helpdesk_tickets", "HelpdeskTicket")
        dept = "SUPPORT"
        if any(k in low for k in ["gst", "invoice", "erp", "payout", "payment", "refund", "tax"]):
            dept = "FINANCE"
        elif any(k in low for k in ["ship", "delivery", "track", "courier", "logistics"]):
            dept = "LOGISTICS"
        elif any(k in low for k in ["catalog", "stock", "product", "price"]):
            dept = "CATALOGS"
        t = Ticket.objects.create(
            user=user,
            subject=q[:120] or "AI Copilot Support Request",
            description=f"Raised via Brovex AI Copilot ({resolved_role}): {q}",
            department=dept,
            priority="High" if any(k in low for k in ["urgent", "fail", "stuck", "error"]) else "Medium",
        )
        return {
            "reply": f"Helpdesk Ticket #{t.id} created and routed to the {dept} department. You can track its live status anytime in Helpdesk Tickets.",
            "ticket_id": t.id,
            "next_questions": ["Show my open tickets", "Check my recent orders", "Open Brovex ERP"],
            "actions": [{"label": "View My Tickets", "url": "/api/v1/customer_supports/helpdesk_tickets/ticket-list/"}],
        }

    # 2. Helpdesk / Tickets / Refunds / FAQs
    if any(k in low for k in ["ticket", "helpdesk", "refund", "return", "faq", "help", "support", "issue"]):
        FAQ = apps.get_model("faqs", "FAQProfile") if apps.is_installed("apps.customer_supports.faqs") else None
        faq_hits = []
        if FAQ:
            for f in FAQ.objects.filter(Q(question__icontains=q[:40]) | Q(answer__icontains=q[:40]))[:3]:
                faq_hits.append(f"Q: {f.question} -> {f.answer[:120]}")
        t_count = 0
        if is_auth:
            Ticket = apps.get_model("helpdesk_tickets", "HelpdeskTicket")
            t_count = Ticket.objects.filter(user=user).count()
        extra = ("\n" + "\n".join(faq_hits)) if faq_hits else ""
        return {
            "reply": f"You currently have {t_count} Helpdesk Ticket(s) on file. I can answer common questions, check refund status, or raise a new Helpdesk Ticket for you right here.{extra}",
            "next_questions": ["Raise a new Helpdesk Ticket", "How do returns & refunds work?", "Check my recent orders"],
            "actions": [
                {"label": "Open Support Portal", "url": "/api/v1/customer_supports/portal/"},
                {"label": "My Tickets", "url": "/api/v1/customer_supports/helpdesk_tickets/ticket-list/"},
            ],
        }

    # 3. ERP / GST / Delivery Challan / Bill of Supply / POS / BOM
    if any(k in low for k in ["erp", "gst", "challan", "dc", "bill of supply", "invoice", "bom", "pos", "khata", "itc", "cfo", "hsn"]):
        summary = ""
        if is_auth:
            Sales = apps.get_model("taxes", "ERPSalesDocument")
            Items = apps.get_model("taxes", "ERPItem")
            summary = f" Your ERP currently has {Sales.objects.filter(owner=user).count()} sales docs and {Items.objects.filter(owner=user).count()} items."
        return {
            "reply": f"Brovex Inbuilt ERP supports Quotes, Sales Orders, Tax Invoices, Bill of Supply, Returnable/Non-Returnable & Job Work Delivery Challans (including Multi-DC 1-Click Invoice), POS, BOM, Khata, GSTR-1/2B/3B, ITC Risk Radar, and AI CFO.{summary}",
            "next_questions": ["How do I convert multiple Delivery Challans into 1 Invoice?", "Check ITC Risk Radar & MSME 45-day alerts", "Open Brovex ERP Workspace"],
            "actions": [{"label": "Open Brovex ERP", "url": "/api/v1/finances/portal/erp/"}],
        }

    # 4. Orders / Tracking / Delivery
    if any(k in low for k in ["order", "track", "shipment", "delivery", "dispatch", "status"]):
        if not is_auth:
            return {
                "reply": "Please log in to view your live orders and NimbusPost shipment tracking.",
                "next_questions": ["Login to my account", "Browse verified catalogues", "How does Escrow protection work?"],
                "actions": [{"label": "Login", "url": "/api/v1/users/superusers/login/"}],
            }
        Order = apps.get_model("orders", "OrderProfile")
        recent = list(Order.objects.filter(user=user).order_by("-id")[:3].values("order_number", "status", "total_amount"))
        if recent:
            lines = ", ".join(f"#{o['order_number']} ({o['status']}, ₹{o['total_amount']})" for o in recent)
            reply = f"Your latest orders: {lines}."
        else:
            reply = "You have no orders placed yet. You can explore Verified Catalogues or B2B quotes anytime."
        return {
            "reply": reply,
            "next_questions": ["Raise a Helpdesk Ticket for an order", "Request a return or refund", "Browse Verified Catalogues"],
            "actions": [{"label": "My Orders", "url": "/api/v1/marketing_leads/orders/my-orders/"}],
        }

    # 5. Products / Catalogs / Services Search
    CoreCat = apps.get_model("core_catalogs", "CoreCatalogProfile")
    Prof = apps.get_model("profiles", "ProfessionalProfile")
    words = [w for w in q.split() if len(w) > 2][:3]
    cat_hits = []
    svc_hits = []
    for w in words:
        cat_hits.extend(list(CoreCat.objects.filter(approval_status="approved", name__icontains=w).values("id", "name", "base_price")[:3]))
        svc_hits.extend(list(Prof.objects.filter(skill_title__icontains=w).values("id", "skill_title", "starting_fee")[:3]))

    if cat_hits or svc_hits:
        parts = []
        if cat_hits:
            parts.append("Catalogs: " + ", ".join(f"{c['name']} (₹{c['base_price']})" for c in cat_hits[:3]))
        if svc_hits:
            parts.append("Services: " + ", ".join(f"{s['skill_title']} (₹{s['starting_fee']}+)" for s in svc_hits[:3]))
        return {
            "reply": "Here is what I found on Brovex:\n" + "\n".join(parts),
            "next_questions": ["Compare B2B bulk pricing / MOQ", "Get a custom service quote", "Raise a Helpdesk Ticket"],
            "actions": [
                {"label": "Browse Catalogs", "url": "/api/v1/catalogs/core_catalogs/marketplace/"},
                {"label": "Service Directory", "url": "/api/v1/professional_network/portal/"},
            ],
        }

    # 5b. Auto-discover any matching live routes from current codebase
    words_dyn = [w for w in q.split() if len(w) > 3][:2]
    dyn_routes = []
    for w in words_dyn:
        dyn_routes.extend(discover_live_routes(w))
    if dyn_routes:
        return {
            "reply": f"I found live Brovex sections matching '{q}':",
            "next_questions": ["Raise a Helpdesk Ticket", "Check my recent orders", "Open Brovex ERP"],
            "actions": [{"label": r.strip("/").split("/")[-1].replace("-", " ").title() or "Open", "url": r} for r in dyn_routes[:3]],
        }

    # 6. Smart Role-Aware Fallback with Guided Next Questions
    sugg_q, sugg_act = ROLE_SUGGESTIONS.get(resolved_role, ROLE_SUGGESTIONS["member"])
    return {
        "reply": f"Welcome ({resolved_role.title()})! I'm your Brovex AI Copilot & Helpdesk Assistant. Ask me anything about your workspace, Catalogs, Services, Orders, ERP/GST, or Helpdesk Tickets.",
        "role": resolved_role,
        "next_questions": sugg_q,
        "actions": sugg_act,
    }
