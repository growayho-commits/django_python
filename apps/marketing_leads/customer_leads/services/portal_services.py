from apps.marketing_leads.customer_leads.models.lead_profile import CustomerLeadProfile
from apps.marketing_leads.push_notifications.models.notification_profile import PushNotificationProfile


class LeadPortalService:
    @staticmethod
    def create_rfq_lead(user, catalogue, full_name, email, phone, qty, target_price, notes):
        lead = CustomerLeadProfile.objects.create(
            user=user, catalogue=catalogue, full_name=full_name, email=email, phone_number=phone,
            requested_quantity=qty, target_unit_price=target_price, notes=notes, status="new", source="B2B RFQ",
        )
        if catalogue and catalogue.owner and catalogue.owner_id != user.id:
            PushNotificationProfile.objects.create(
                user=catalogue.owner,
                title=f"New B2B RFQ for {catalogue.name}",
                message=f"{full_name} requested a quote for {qty} units of '{catalogue.name}'.",
            )
        return lead

    @staticmethod
    def update_lead_status(lead, new_status: str):
        lead.status = new_status
        lead.save(update_fields=["status"])
        if lead.user:
            PushNotificationProfile.objects.create(
                user=lead.user,
                title=f"RFQ #{lead.id} Status Updated",
                message=f"Your quote request status is now '{lead.get_status_display()}'.",
            )
