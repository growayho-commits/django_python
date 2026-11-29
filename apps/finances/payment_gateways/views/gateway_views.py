from apps.finances.selectors.small_selectors import FinanceSmallSelector
from rest_framework import viewsets, permissions
from ..models.gateway_profile import PaymentGatewayConfig
from ..serializers.gateway_serializer import PaymentGatewayConfigSerializer

class PaymentGatewayViewSet(viewsets.ModelViewSet):
    queryset = FinanceSmallSelector.all_gateways()
    serializer_class = PaymentGatewayConfigSerializer
    permission_classes = [permissions.IsAdminUser]