from apps.finances.bank_accounts.models.bank_account_profile import BankAccountProfile
from apps.finances.payment_gateways.models.gateway_profile import PaymentGatewayConfig
from apps.finances.payouts.models.payout_profile import PayoutProfile
from apps.finances.taxes.models.tax_profile import TaxProfile


class FinanceSmallSelector:
    @staticmethod
    def all_bank_accounts(): return BankAccountProfile.objects.all()

    @staticmethod
    def all_gateways(): return PaymentGatewayConfig.objects.all()

    @staticmethod
    def all_payouts(): return PayoutProfile.objects.all()

    @staticmethod
    def all_taxes(): return TaxProfile.objects.all()
