from apps.marketing_leads.customer_leads.models.lead_profile import CustomerLeadProfile
from apps.systems.audits.models.audit_profile import AuditLogProfile
from apps.systems.integrations.models.integration_profile import IntegrationProfile


class SystemsPortalService:
    @staticmethod
    def add_integration(user, service_name, webhook_url, api_key):
        obj = IntegrationProfile.objects.create(
            service_name=service_name, webhook_url=webhook_url or None, api_key=api_key or None, is_active=True
        )
        AuditLogProfile.objects.create(
            user=user, action="CREATE", module_name="Integrations", description=f"Added integration '{service_name}'."
        )
        return obj

    @staticmethod
    def create_external_lead(full_name, email, phone, notes, ip_addr):
        lead = CustomerLeadProfile.objects.create(
            full_name=full_name, email=email, phone_number=phone, notes=notes, status="new", source="External API"
        )
        AuditLogProfile.objects.create(
            action="EXTERNAL_LEAD", module_name="Integrations",
            description=f"External website enquiry #{lead.id} from {email}.", ip_address=ip_addr,
        )
        return lead


    @staticmethod
    def toggle_integration(integration_id):
        from django.shortcuts import get_object_or_404
        from apps.systems.integrations.models.integration_profile import IntegrationProfile
        integ = get_object_or_404(IntegrationProfile, pk=integration_id)
        integ.is_active = not integ.is_active
        integ.save(update_fields=["is_active"])
        return integ
