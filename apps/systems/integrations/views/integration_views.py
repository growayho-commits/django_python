from apps.systems.selectors.small_selectors import SystemsSmallSelector
# apps/systems/integrations/views/integration_views.py

from rest_framework import viewsets, permissions
from ..models.integration_profile import IntegrationProfile
from ..serializers.integration_serializer import IntegrationProfileSerializer

class IntegrationProfileViewSet(viewsets.ModelViewSet):
    queryset = SystemsSmallSelector.all_integrations()
    serializer_class = IntegrationProfileSerializer
    permission_classes = [permissions.IsAdminUser]