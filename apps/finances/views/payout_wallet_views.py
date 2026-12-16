from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from apps.finances.selectors.finance_portal_selectors import FinancePortalSelector
from apps.finances.services.finance_portal_service import FinancePortalService


@login_required
def payouts_portal_view(request):
    is_admin = request.user.is_superuser
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "request_payout":
            try:
                amount = float(request.POST.get("amount") or 0)
            except ValueError:
                amount = 0
            if amount > 0:
                FinancePortalService.create_payout(request.user, amount)
                messages.success(request, f"Payout request for INR {amount:.2f} submitted.")
        elif action == "mark_paid" and is_admin:
            payout = FinancePortalService.mark_payout_paid(request.POST.get("payout_id"))
            messages.success(request, f"Payout #{payout.id} marked as Paid.")
        return redirect("finances:payout_portal")

    commissions, payouts, total_earned = FinancePortalSelector.get_payouts_and_commissions(request.user, is_admin)
    return render(request, "finances/payouts_portal.html", {
        "is_admin": is_admin,
        "commissions": commissions,
        "payouts": payouts,
        "total_earned": total_earned,
    })


@login_required
def loyalty_wallet_view(request):
    wallet = FinancePortalSelector.get_or_create_wallet(request.user)
    is_admin = request.user.is_superuser
    if request.method == "POST" and is_admin:
        target_email = request.POST.get("target_email", "").strip()
        points = Decimal(str(request.POST.get("points") or 0))
        note = request.POST.get("note", "Referral / Loyalty Reward").strip()
        target_user = FinancePortalSelector.find_user_by_email(target_email)
        if target_user and points > 0:
            FinancePortalService.credit_loyalty_points(target_user, points, note)
            messages.success(request, f"Credited {points} loyalty points to {target_user.email}.")
        else:
            messages.error(request, "Valid user email and positive points required.")
        return redirect("finances:loyalty_wallet")

    transactions = wallet.transactions.order_by("-created_at")[:50]
    return render(request, "finances/loyalty_wallet.html", {
        "wallet": wallet,
        "transactions": transactions,
        "is_admin": is_admin,
    })



@login_required
def executive_incentives_api(request):
    from django.http import JsonResponse
    from apps.finances.commissions.services.executive_incentive_service import ExecutiveIncentiveService

    summary = ExecutiveIncentiveService.get_wallet_summary(request.user)
    return JsonResponse({"ok": True, **summary})
