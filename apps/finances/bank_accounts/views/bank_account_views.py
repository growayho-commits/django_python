from apps.finances.selectors.small_selectors import FinanceSmallSelector
from rest_framework import viewsets
from ..models.bank_account_profile import BankAccountProfile
from ..serializers.bank_account_serializer import BankAccountSerializer

class BankAccountViewSet(viewsets.ModelViewSet):
    queryset = FinanceSmallSelector.all_bank_accounts()
    serializer_class = BankAccountSerializer
    