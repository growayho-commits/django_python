from apps.catalogs.core_catalogs.models.core_catalog_models import CoreCatalogProfile
from apps.marketing_leads.customer_leads.models.lead_profile import CustomerLeadProfile
from apps.marketing_leads.push_notifications.models.notification_profile import PushNotificationProfile
from apps.professional_network.enquiries.models.enquiry import SkillEnquiry
from apps.professional_network.profiles.models.skill_profile import ProfessionalProfile


def dispatch_ai_auto_rfq(user, query: str, catalogue_ids: list, provider_ids: list, quantity: int = 10, target_price=None) -> dict:
    leads_created = 0
    enquiries_created = 0
    full_name = user.get_full_name() or user.email.split("@")[0]

    for cat in CoreCatalogProfile.objects.filter(pk__in=catalogue_ids[:3], approval_status="approved").select_related("owner"):
        CustomerLeadProfile.objects.create(
            user=user,
            catalogue=cat,
            full_name=full_name,
            email=user.email,
            requested_quantity=max(1, int(quantity or 1)),
            target_unit_price=target_price or None,
            notes=f"[AI Auto-RFQ] {query}",
            status="new",
            source="AI Auto-RFQ",
        )
        leads_created += 1
        if cat.owner and cat.owner_id != user.id:
            PushNotificationProfile.objects.create(
                user=cat.owner,
                title=f"AI Matched RFQ: {cat.name}",
                message=f"{full_name} requested a quote for {quantity} units via AI Concierge.",
            )

    for prof in ProfessionalProfile.objects.filter(pk__in=provider_ids[:3], approval_status="approved").select_related("user"):
        SkillEnquiry.objects.create(
            customer=user,
            provider=prof,
            message=f"[AI Auto-Match] {query}",
        )
        enquiries_created += 1
        if prof.user_id != user.id:
            PushNotificationProfile.objects.create(
                user=prof.user,
                title=f"AI Matched Service Lead: {prof.skill_title}",
                message=f"{full_name} sent an AI-matched service enquiry.",
            )

    return {"leads_created": leads_created, "enquiries_created": enquiries_created}
