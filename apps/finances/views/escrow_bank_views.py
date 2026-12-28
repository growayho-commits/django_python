from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.shortcuts import redirect, render

from apps.finances.payment_gateways.services.escrow_service import EscrowPaymentService
from apps.finances.selectors.finance_portal_selectors import FinancePortalSelector
from apps.finances.services.finance_portal_service import FinancePortalService


@login_required
def escrow_dashboard_view(request):
    is_admin = request.user.is_superuser
    if request.method == "POST" and is_admin:
        action = request.POST.get("action")
        order_id = request.POST.get("order_id")
        if action == "hold_escrow" and order_id:
            EscrowPaymentService.hold_payment_in_escrow(order_id)
            messages.success(request, "Payment held in Escrow.")
        elif action == "release_escrow" and order_id:
            result = EscrowPaymentService.release_escrow_to_seller(order_id)
            messages.success(request, f"Escrow released & {len(result['splits'])} commission record(s) generated.")
        return redirect("finances:escrow_dashboard")

    orders, escrows = FinancePortalSelector.get_escrow_data(request.user, is_admin)
    return render(request, "finances/escrow_dashboard.html", {
        "is_admin": is_admin,
        "orders": orders,
        "escrows": escrows,
    })


@login_required
def bank_accounts_portal_view(request):
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "add_bank":
            holder = request.POST.get("account_holder_name", "").strip()
            number = request.POST.get("account_number", "").strip()
            ifsc = request.POST.get("ifsc_code", "").strip().upper()
            bank_name = request.POST.get("bank_name", "").strip()
            is_primary = bool(request.POST.get("is_primary"))
            if holder and number and ifsc and bank_name:
                try:
                    acc = FinancePortalService.add_bank_account(request.user, holder, number, ifsc, bank_name, is_primary)
                    _upi = (request.POST.get("upi_id") or "").strip()[:120]
                    _qr = request.FILES.get("upi_qr_image")
                    if acc and (_upi or _qr):
                        if _upi: acc.upi_id = _upi
                        if _qr: acc.upi_qr_image = _qr
                        acc.save()
                    messages.success(request, "Bank account added successfully.")
                except IntegrityError:
                    messages.error(request, "This account number is already registered.")
        elif action == "set_primary":
            acc = FinancePortalService.set_primary_bank(request.user, request.POST.get("account_id"))
            messages.success(request, f"{acc.bank_name} set as primary.")
        elif action == "update_upi":
            from apps.finances.bank_accounts.models import BankAccountProfile
            acc = BankAccountProfile.objects.filter(pk=request.POST.get("account_id")).first()
            if acc and (request.user.is_superuser or getattr(acc, "owner_id", None) == request.user.id or getattr(acc, "user_id", None) == request.user.id):
                acc.upi_id = (request.POST.get("upi_id") or "").strip()[:120]
                if request.FILES.get("upi_qr_image"):
                    acc.upi_qr_image = request.FILES["upi_qr_image"]
                acc.save()
                messages.success(request, f"UPI updated for {acc.bank_name}.")
        elif action == "delete_bank":
            FinancePortalService.delete_bank(request.user, request.POST.get("account_id"))
            messages.info(request, "Bank account removed.")
        return redirect("finances:bank_portal")

    accounts = FinancePortalSelector.get_bank_accounts(request.user)
    return render(request, "finances/bank_accounts.html", {"accounts": accounts})
