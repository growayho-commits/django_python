import uuid
from django.shortcuts import get_object_or_404
from apps.finances.bank_accounts.models.bank_account_profile import BankAccountProfile
from apps.finances.payouts.models.payout_profile import LoyaltyWallet, PayoutProfile, WalletTransaction
from apps.finances.payouts.models.payout_profile import PayoutProfile


class FinancePortalService:
    @staticmethod
    def add_bank_account(user, holder, number, ifsc, bank_name, is_primary: bool):
        if is_primary:
            BankAccountProfile.objects.filter(user=user).update(is_primary=False)
        return BankAccountProfile.objects.create(
            user=user, account_holder_name=holder, account_number=number,
            ifsc_code=ifsc, bank_name=bank_name, is_primary=is_primary,
        )

    @staticmethod
    def set_primary_bank(user, account_id):
        acc = get_object_or_404(BankAccountProfile, pk=account_id, user=user)
        BankAccountProfile.objects.filter(user=user).update(is_primary=False)
        acc.is_primary = True
        acc.save(update_fields=["is_primary"])
        return acc

    @staticmethod
    def delete_bank(user, account_id):
        BankAccountProfile.objects.filter(pk=account_id, user=user).delete()

    @staticmethod
    def create_payout(vendor, amount):
        return PayoutProfile.objects.create(
            vendor=vendor, amount=amount, status="processing",
            transaction_reference=f"PAY-{uuid.uuid4().hex[:8].upper()}",
        )

    @staticmethod
    def credit_loyalty_points(target_user, points: int, note: str):
        target_wallet, _ = LoyaltyWallet.objects.get_or_create(user=target_user)
        target_wallet.loyalty_points += points
        target_wallet.save(update_fields=["loyalty_points"])
        return WalletTransaction.objects.create(
            wallet=target_wallet, tx_type="credit", points_delta=points, reference_note=note
        )


    @staticmethod
    def mark_payout_paid(payout_id):
        from django.shortcuts import get_object_or_404
        from django.utils import timezone
        from apps.finances.payouts.models.payout_profile import PayoutProfile
        payout = get_object_or_404(PayoutProfile, pk=payout_id)
        payout.status = "paid"
        payout.processed_at = timezone.now()
        payout.save(update_fields=["status", "processed_at"])
        return payout

    @staticmethod
    def generate_gst_if_allowed(order_id, user, is_admin, is_inter_state, place_of_supply):
        from django.shortcuts import get_object_or_404
        from apps.finances.taxes.services.gst_invoice_service import InHouseGSTInvoiceService
        from apps.marketing_leads.orders.models.order_profile import OrderProfile
        order = get_object_or_404(OrderProfile, pk=order_id)
        if is_admin or order.user_id == user.id or order.items.filter(catalogue__owner=user).exists():
            invoices = InHouseGSTInvoiceService.generate_invoices_for_order(
                order=order, is_inter_state=is_inter_state, place_of_supply=place_of_supply,
            )
            return order, invoices
        return order, None
