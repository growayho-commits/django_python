import json
from decimal import Decimal
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Sum
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from apps.finances.taxes.models.erp_models import (
    ERPAccountHead,
    ERPBudget,
    ERPDocumentVault,
    ERPInventoryAdjustment,
    ERPItem,
    ERPManualJournal,
    ERPParty,
    ERPPriceList,
    ERPProject,
    ERPSalesDocument,
    ERPTimesheet,
    ERPWorkflowRule,
)


def _body(request):
    try:
        return json.loads(request.body.decode("utf-8") or "{}")
    except Exception:
        return {}


@login_required
@require_http_methods(["GET", "POST"])
def erp_price_lists_api(request):
    if request.method == "GET":
        rows = list(ERPPriceList.objects.filter(owner=request.user).order_by("-id").values(
            "id", "name", "list_type", "adjustment_pct", "items_json", "is_active"
        ))
        return JsonResponse({"ok": True, "price_lists": rows})
    d = _body(request)
    pl = ERPPriceList.objects.create(
        owner=request.user,
        name=d.get("name", "Standard Wholesale"),
        list_type=d.get("list_type", "SALE"),
        adjustment_pct=Decimal(str(d.get("adjustment_pct") or 0)),
        items_json=d.get("items_json") or [],
    )
    return JsonResponse({"ok": True, "id": pl.id})


@login_required
@require_http_methods(["GET", "POST"])
def erp_inventory_adjustments_api(request):
    if request.method == "GET":
        rows = [
            {
                "id": r.id,
                "item_name": r.item.name,
                "adjustment_type": r.adjustment_type,
                "qty_delta": str(r.qty_delta),
                "value_delta": str(r.value_delta),
                "reason": r.reason,
                "adjusted_at": r.adjusted_at.isoformat(),
            }
            for r in ERPInventoryAdjustment.objects.filter(owner=request.user).select_related("item").order_by("-id")[:100]
        ]
        return JsonResponse({"ok": True, "adjustments": rows})
    d = _body(request)
    with transaction.atomic():
        item = get_object_or_404(ERPItem, id=d.get("item_id"), owner=request.user)
        qty_delta = Decimal(str(d.get("qty_delta") or 0))
        item.stock_qty = item.stock_qty + qty_delta
        item.save(update_fields=["stock_qty"])
        adj = ERPInventoryAdjustment.objects.create(
            owner=request.user,
            item=item,
            adjustment_type=d.get("adjustment_type", "QTY"),
            qty_delta=qty_delta,
            value_delta=Decimal(str(d.get("value_delta") or 0)),
            reason=d.get("reason", "Stock Adjustment"),
        )
    return JsonResponse({"ok": True, "id": adj.id, "new_stock": str(item.stock_qty)})


def _seed_default_coa(user):
    if ERPAccountHead.objects.filter(owner=user).exists():
        return
    defaults = [
        ("1001", "Cash on Hand", "ASSET"),
        ("1002", "Bank Account", "ASSET"),
        ("1100", "Accounts Receivable", "ASSET"),
        ("1200", "Inventory Asset", "ASSET"),
        ("2001", "Accounts Payable", "LIABILITY"),
        ("2100", "GST Output Payable", "LIABILITY"),
        ("2110", "TDS Payable", "LIABILITY"),
        ("3001", "Owner Capital", "EQUITY"),
        ("4001", "Sales Revenue", "INCOME"),
        ("5001", "Cost of Goods Sold", "EXPENSE"),
        ("5100", "Job Work & Subcontracting", "EXPENSE"),
        ("5200", "Operating Expenses", "EXPENSE"),
    ]
    ERPAccountHead.objects.bulk_create([
        ERPAccountHead(owner=user, code=c, name=n, account_type=t, is_system=True)
        for c, n, t in defaults
    ])


@login_required
@require_http_methods(["GET", "POST"])
def erp_accountant_api(request):
    _seed_default_coa(request.user)
    if request.method == "GET":
        accounts = list(ERPAccountHead.objects.filter(owner=request.user).order_by("code").values(
            "id", "code", "name", "account_type", "opening_balance", "is_system"
        ))
        journals = list(ERPManualJournal.objects.filter(owner=request.user).order_by("-id")[:50].values(
            "id", "journal_number", "journal_date", "notes", "total_debit", "total_credit", "status"
        ))
        budgets = list(ERPBudget.objects.filter(owner=request.user).order_by("-id")[:20].values(
            "id", "name", "fiscal_year", "period", "allocations_json"
        ))
        trial = {}
        for j in ERPManualJournal.objects.filter(owner=request.user, status="POSTED"):
            for line in (j.lines_json or []):
                acc = line.get("account", "Misc")
                trial.setdefault(acc, {"debit": Decimal("0"), "credit": Decimal("0")})
                trial[acc]["debit"] += Decimal(str(line.get("debit") or 0))
                trial[acc]["credit"] += Decimal(str(line.get("credit") or 0))
        trial_rows = [{"account": k, "debit": str(v["debit"]), "credit": str(v["credit"])} for k, v in trial.items()]
        return JsonResponse({
            "ok": True,
            "accounts": accounts,
            "journals": journals,
            "budgets": budgets,
            "trial_balance": trial_rows,
        })

    d = _body(request)
    action = d.get("action", "journal")
    if action == "account":
        acc = ERPAccountHead.objects.create(
            owner=request.user,
            code=d.get("code", "5999"),
            name=d.get("name", "Custom Account"),
            account_type=d.get("account_type", "EXPENSE"),
            opening_balance=Decimal(str(d.get("opening_balance") or 0)),
        )
        return JsonResponse({"ok": True, "id": acc.id})
    if action == "budget":
        b = ERPBudget.objects.create(
            owner=request.user,
            name=d.get("name", "FY Budget"),
            fiscal_year=d.get("fiscal_year", "2026-27"),
            period=d.get("period", "MONTHLY"),
            allocations_json=d.get("allocations_json") or [],
        )
        return JsonResponse({"ok": True, "id": b.id})
    lines = d.get("lines_json") or []
    td = sum(Decimal(str(l.get("debit") or 0)) for l in lines)
    tc = sum(Decimal(str(l.get("credit") or 0)) for l in lines)
    if td != tc:
        return JsonResponse({"ok": False, "error": "Debit and Credit totals must match"}, status=400)
    j = ERPManualJournal.objects.create(
        owner=request.user,
        journal_number=d.get("journal_number") or f"JRN-{timezone.now().strftime('%H%M%S')}",
        journal_date=d.get("journal_date") or timezone.localdate(),
        notes=d.get("notes", ""),
        lines_json=lines,
        total_debit=td,
        total_credit=tc,
    )
    return JsonResponse({"ok": True, "id": j.id})


@login_required
@require_http_methods(["GET", "POST"])
def erp_projects_timesheets_api(request):
    if request.method == "GET":
        projects = list(ERPProject.objects.filter(owner=request.user).order_by("-id").values(
            "id", "name", "party_id", "hourly_rate", "status"
        ))
        timesheets = list(ERPTimesheet.objects.filter(owner=request.user).order_by("-id")[:100].values(
            "id", "project_id", "task_name", "work_date", "hours", "is_billable", "is_billed", "notes"
        ))
        return JsonResponse({"ok": True, "projects": projects, "timesheets": timesheets})

    d = _body(request)
    action = d.get("action", "project")
    if action == "timesheet":
        proj = get_object_or_404(ERPProject, id=d.get("project_id"), owner=request.user)
        ts = ERPTimesheet.objects.create(
            owner=request.user,
            project=proj,
            task_name=d.get("task_name", "Design / Consulting"),
            work_date=d.get("work_date") or timezone.localdate(),
            hours=Decimal(str(d.get("hours") or 1)),
            is_billable=bool(d.get("is_billable", True)),
            notes=d.get("notes", ""),
        )
        return JsonResponse({"ok": True, "id": ts.id})
    if action == "bill_project":
        proj = get_object_or_404(ERPProject, id=d.get("project_id"), owner=request.user)
        unbilled = ERPTimesheet.objects.filter(owner=request.user, project=proj, is_billable=True, is_billed=False)
        total_hrs = unbilled.aggregate(s=Sum("hours"))["s"] or Decimal("0")
        if total_hrs <= 0:
            return JsonResponse({"ok": False, "error": "No unbilled hours found"}, status=400)
        amt = (total_hrs * proj.hourly_rate).quantize(Decimal("0.01"))
        inv = ERPSalesDocument.objects.create(
            owner=request.user,
            doc_type="INVOICE",
            doc_number=f"INV-PRJ-{timezone.now().strftime('%H%M%S')}",
            party=proj.party,
            party_name=proj.party.name if proj.party else proj.name,
            doc_date=timezone.localdate(),
            items_json=[{"name": f"{proj.name} ({total_hrs} hrs)", "qty": str(total_hrs), "rate": str(proj.hourly_rate), "amount": str(amt)}],
            subtotal=amt,
            grand_total=amt,
            amount_paid=Decimal('0'),
            status="SENT",
        )
        unbilled.update(is_billed=True)
        return JsonResponse({"ok": True, "invoice_id": inv.id, "doc_number": inv.doc_number, "total": str(amt)})

    party = ERPParty.objects.filter(owner=request.user, id=d.get("party_id")).first() if d.get("party_id") else None
    proj = ERPProject.objects.create(
        owner=request.user,
        name=d.get("name", "Client Project"),
        party=party,
        hourly_rate=Decimal(str(d.get("hourly_rate") or 500)),
    )
    return JsonResponse({"ok": True, "id": proj.id})


@login_required
@require_http_methods(["GET", "POST"])
def erp_documents_vault_api(request):
    if request.method == "GET":
        rows = list(ERPDocumentVault.objects.filter(owner=request.user).order_by("-id")[:100].values(
            "id", "title", "category", "file_url", "linked_ref", "notes", "created_at"
        ))
        return JsonResponse({"ok": True, "documents": rows})
    d = _body(request)
    doc = ERPDocumentVault.objects.create(
        owner=request.user,
        title=d.get("title", "Supporting Document"),
        category=d.get("category", "INVOICE_ATTACHMENT"),
        file_url=d.get("file_url", ""),
        linked_ref=d.get("linked_ref", ""),
        notes=d.get("notes", ""),
    )
    return JsonResponse({"ok": True, "id": doc.id})


@login_required
@require_http_methods(["GET", "POST"])
def erp_workflows_api(request):
    if request.method == "GET":
        rows = list(ERPWorkflowRule.objects.filter(owner=request.user).order_by("-id").values(
            "id", "name", "trigger_event", "condition_text", "action_type", "is_active"
        ))
        return JsonResponse({"ok": True, "workflows": rows})
    d = _body(request)
    wf = ERPWorkflowRule.objects.create(
        owner=request.user,
        name=d.get("name", "Overdue Payment Reminder"),
        trigger_event=d.get("trigger_event", "INVOICE_OVERDUE"),
        condition_text=d.get("condition_text", "Due > 7 days"),
        action_type=d.get("action_type", "SEND_REMINDER"),
        is_active=bool(d.get("is_active", True)),
    )
    return JsonResponse({"ok": True, "id": wf.id})


@login_required
@require_http_methods(["GET", "POST"])
def erp_marketplace_sync_api(request):
    from django.apps import apps as django_apps; CoreCatalogProfile = django_apps.get_model('core_catalogs', 'CoreCatalogProfile')
    from apps.finances.services.marketplace_erp_sync import bulk_sync_user_marketplace
    from apps.finances.taxes.models.erp_models import ERPItem

    if request.method == "POST":
        res = bulk_sync_user_marketplace(request.user)
        return JsonResponse({"ok": True, **res})
    return JsonResponse({
        "ok": True,
        "marketplace_catalogs": CoreCatalogProfile.objects.filter(owner=request.user).count(),
        "erp_items": ERPItem.objects.filter(owner=request.user).count(),
        "synced_invoices": ERPSalesDocument.objects.filter(owner=request.user, doc_number__startswith="MKT-").count(),
    })
