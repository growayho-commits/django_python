from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from apps.finances.services.accounting_service import AccountingService
from apps.finances.taxes.models.accounting_models import JournalEntry
from apps.users.sellers.models.seller_profile import SellerProfile
from apps.users.superusers.services.role_request_service import get_user_current_role
@login_required
def accounting_portal_view(request):
    role = "superuser" if request.user.is_superuser else (get_user_current_role(request.user) or "member").lower()
    if role not in {"seller", "superuser", "merchant"}:
        messages.error(request, "Accounting ERP is available for Sellers and Superusers.")
        return redirect("finances:escrow_dashboard")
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
    return render(request, "finances/accounting_portal.html", {"role": role, "data": data, "heads_choices": JournalEntry.ACCOUNT_HEADS, "sellers": sellers, "selected_seller_id": sid or ""})
