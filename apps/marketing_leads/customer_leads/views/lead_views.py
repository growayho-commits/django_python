from apps.marketing_leads.customer_leads.selectors.portal_selectors import LeadPortalSelector
# apps/marketing_leads/customer_leads/views/lead_views.py

from rest_framework import viewsets, permissions
from ..models.lead_profile import CustomerLeadProfile
from ..serializers.lead_serializer import CustomerLeadSerializer

class CustomerLeadViewSet(viewsets.ModelViewSet):
    queryset = LeadPortalSelector.get_all_leads()
    serializer_class = CustomerLeadSerializer
    permission_classes = [permissions.IsAuthenticated]