from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from apps.finances.services.accounting_service import AccountingService
from apps.finances.services.overview_insights_service import get_accounting_insights
from apps.finances.taxes.models.accounting_models import JournalEntry
from apps.users.sellers.models.seller_profile import SellerProfile
from apps.users.superusers.services.role_request_service import get_user_current_role
@login_required
def accounting_portal_view(request):
    role = "superuser" if request.user.is_superuser else (get_user_current_role(request.user) or "member").lower()
    if role not in {"seller", "superuser", "merchant"}:
        messages.error(request, "Accounting ERP is available for Sellers and Superusers.")
        return redirect("finances:escrow_dashboard")
    if request.method == "POST" and role == "superuser" and request.POST.get("action") == "sync_marketplace_to_erp":
        from datetime import date
        from apps.common.brovex_erp_bridge import BrovexERPBridge
        dash = AccountingService.get_accounting_dashboard(request.user, "superuser", None)
        ref_no = f"BROVEX-MKT-{date.today().isoformat()}"
        entries = [
            {"account": "Marketplace Sales Revenue (brovex.in)", "dr_cr": "CR", "amount": str(dash.get("sales_rev") or 0), "gst_tag": "output_gst"},
            {"account": "Marketplace Purchases (brovex.in)", "dr_cr": "DR", "amount": str(dash.get("purchases") or 0), "gst_tag": "input_itc"},
            {"account": "Marketplace Expenses (brovex.in)", "dr_cr": "DR", "amount": str(dash.get("expenses") or 0), "gst_tag": "none"},
            {"account": "Marketplace Output GST (brovex.in)", "dr_cr": "CR", "amount": str(dash.get("out_gst") or 0), "gst_tag": "gstr1"},
            {"account": "Marketplace Eligible ITC (brovex.in)", "dr_cr": "DR", "amount": str(dash.get("eligible_itc") or 0), "gst_tag": "gstr3b"},
        ]
        try:
            res = BrovexERPBridge().push_payload({
                "type": "marketplace_finance_sync",
                "company_id": 1,
                "ref_no": ref_no,
                "entries": entries,
            })
            if res.get("ok"):
                messages.success(request, f"Synced {res.get('entries_synced', 0)} Marketplace Ledger entries ({ref_no}) to GROWAY SOLUTIONS ERP!")
            else:
                messages.error(request, f"ERP Finance sync failed: {res.get('error', 'Unknown error')}")
        except Exception as exc:
            messages.error(request, f"ERP Finance sync error: {exc}")
        return redirect("finances:accounting_portal")

    if request.method == "POST" and role in {"seller", "superuser"}:
        try:
            AccountingService.create_voucher(request.user, request.POST.get("entry_date") or None, request.POST.get("debit_head"), request.POST.get("credit_head"), request.POST.get("amount"), request.POST.get("gst_amount") or 0, bool(request.POST.get("is_itc_eligible")), request.POST.get("narration", ""))
            messages.success(request, "Double-entry journal voucher posted.")
        except Exception as exc:
            messages.error(request, str(exc))
        return redirect("finances:accounting_portal")
    sid = request.GET.get("seller_id") if role == "superuser" else None
    sellers = SellerProfile.objects.select_related("user").all()[:100] if role == "superuser" else []
    data = AccountingService.get_accounting_dashboard(request.user, role, sid)
    insights = get_accounting_insights(request.user, role)
    return render(request, "finances/accounting_portal.html", {"role": role, "data": data, "insights": insights, "heads_choices": JournalEntry.ACCOUNT_HEADS, "sellers": sellers, "selected_seller_id": sid or ""})
