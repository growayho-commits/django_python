from apps.professional_network.selectors.portal_selectors import ServicePortalSelector
from rest_framework import viewsets, permissions
from apps.professional_network.models import ProfessionalProfile, ServiceRequest
from apps.professional_network.serializers.professional_serializer import (
    ProfessionalProfileSerializer, 
    ServiceRequestSerializer
)

class ProfessionalProfileViewSet(viewsets.ModelViewSet):
    queryset = ServicePortalSelector.all_profiles()
    serializer_class = ProfessionalProfileSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class ServiceRequestViewSet(viewsets.ModelViewSet):
    serializer_class = ServiceRequestSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        return ServicePortalSelector.get_service_requests_for_user(user)

    def perform_create(self, serializer):
        serializer.save(client=self.request.user)