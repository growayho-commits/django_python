from apps.finances.selectors.small_selectors import FinanceSmallSelector
from rest_framework import viewsets, permissions
from ..models.tax_profile import TaxProfile
from ..serializers.tax_serializer import TaxSerializer

class TaxViewSet(viewsets.ModelViewSet):
    queryset = FinanceSmallSelector.all_taxes()
    serializer_class = TaxSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]