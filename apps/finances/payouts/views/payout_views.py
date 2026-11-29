from apps.finances.selectors.small_selectors import FinanceSmallSelector
from rest_framework import viewsets, permissions
from ..models.payout_profile import PayoutProfile
from ..serializers.payout_serializer import PayoutSerializer

class PayoutViewSet(viewsets.ModelViewSet):
    queryset = FinanceSmallSelector.all_payouts()
    serializer_class = PayoutSerializer
    permission_classes = [permissions.IsAuthenticated]