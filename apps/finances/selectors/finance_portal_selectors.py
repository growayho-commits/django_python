from django.contrib.auth import get_user_model
from django.db.models import Q, Sum
from django.shortcuts import get_object_or_404
from apps.finances.bank_accounts.models.bank_account_profile import BankAccountProfile
from apps.finances.commissions.models.commission_profile import CommissionProfile
from apps.finances.payouts.models.payout_profile import LoyaltyWallet, PayoutProfile, WalletTransaction
from apps.finances.payment_gateways.models.gateway_profile import EscrowTransaction
from apps.finances.payouts.models.payout_profile import PayoutProfile
from apps.finances.taxes.models.tax_profile import InHouseGSTInvoice
from apps.marketing_leads.orders.models.order_profile import OrderProfile


class FinancePortalSelector:
    @staticmethod
    def get_escrow_data(user, is_admin: bool):
        if is_admin:
            return (
                OrderProfile.objects.select_related("user").order_by("-created_at")[:50],
                EscrowTransaction.objects.select_related("order", "buyer").order_by("-held_at")[:50],
            )
        return (
            OrderProfile.objects.filter(user=user).order_by("-created_at")[:30],
            EscrowTransaction.objects.filter(buyer=user).select_related("order").order_by("-held_at")[:30],
        )

    @staticmethod
    def get_bank_accounts(user):
        return BankAccountProfile.objects.filter(user=user).order_by("-is_primary", "-created_at")

    @staticmethod
    def get_payouts_and_commissions(user, is_admin: bool):
        if is_admin:
            commissions = CommissionProfile.objects.select_related("vendor").order_by("-created_at")[:50]
            payouts = PayoutProfile.objects.select_related("vendor").order_by("-created_at")[:50]
        else:
            commissions = CommissionProfile.objects.filter(vendor=user).order_by("-created_at")[:50]
            payouts = PayoutProfile.objects.filter(vendor=user).order_by("-created_at")[:50]
        total_earned = CommissionProfile.objects.filter(vendor=user).aggregate(s=Sum("commission_amount"))["s"] or 0
        return commissions, payouts, total_earned

    @staticmethod
    def get_or_create_wallet(user):
        wallet, _ = LoyaltyWallet.objects.get_or_create(user=user)
        return wallet

    @staticmethod
    def find_user_by_email(email: str):
        return get_user_model().objects.filter(email__iexact=email).first() if email else None

    @staticmethod
    def get_gst_invoices_data(user, is_admin: bool):
        if is_admin:
            return (
                InHouseGSTInvoice.objects.select_related("order", "seller", "buyer").order_by("-issued_at")[:50],
                OrderProfile.objects.order_by("-created_at")[:30],
            )
        return (
            InHouseGSTInvoice.objects.filter(Q(buyer=user) | Q(seller=user)).select_related("order", "seller", "buyer").order_by("-issued_at")[:50],
            OrderProfile.objects.filter(Q(user=user) | Q(items__catalogue__owner=user)).distinct().order_by("-created_at")[:30],
        )

    @staticmethod
    def get_invoice_detail(pk):
        return get_object_or_404(InHouseGSTInvoice.objects.select_related("order", "seller", "buyer"), pk=pk)
