from django.conf import settings
from django.db import models
from apps.professional_network.profiles.models.skill_profile import ProfessionalProfile
from apps.professional_network.service_categries.models.service_categries_model import ServiceCategory


class ServiceRequest(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('ACCEPTED', 'Accepted'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
    ]

    client = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='client_service_requests',
    )
    professional = models.ForeignKey(
        ProfessionalProfile,
        on_delete=models.CASCADE,
        related_name='received_service_requests',
        null=True,
        blank=True,
    )
    category = models.ForeignKey(
        ServiceCategory,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='buy_leads',
    )
    title = models.CharField(max_length=200, blank=True, default='')
    description = models.TextField()
    pincode = models.CharField(max_length=12, blank=True, default='')
    urgency = models.CharField(max_length=40, blank=True, default='Within 1 Week')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    budget = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        client_name = getattr(self.client, 'email', 'Client')
        prof_name = getattr(self.professional.user, 'email', 'Open BuyLead') if self.professional else 'Open BuyLead'
        return f"Request by {client_name} -> {prof_name} [{self.status}]"


from django.db.models.signals import post_save
from django.dispatch import receiver

@receiver(post_save, sender=ServiceRequest)
def auto_call_on_booking_accept(sender, instance, **kwargs):
    """Auto-create a ServiceCall in provider Call Register when booking is ACCEPTED."""
    if str(getattr(instance, "status", "") or "").upper() != "ACCEPTED":
        return
    try:
        from apps.professional_network.models.service_desk import ServiceCall
        call_no = f"BK-{instance.pk}"
        if ServiceCall.objects.filter(call_no=call_no).exists():
            return
        prof = getattr(instance, "professional", None)
        owner = getattr(prof, "user", None) or getattr(instance, "client", None)
        if not owner:
            return
        client = getattr(instance, "client", None)
        cname = (getattr(client, "get_full_name", lambda: "")() or getattr(client, "email", "") or "Customer").strip()[:120]
        cphone = str(getattr(client, "phone_number", "") or getattr(client, "mobile", "") or "")[:30]
        ServiceCall.objects.create(
            owner=owner,
            call_no=call_no,
            call_type="REPAIR",
            customer_name=cname,
            customer_phone=cphone,
            product_name=str(getattr(instance, "title", "") or "Service Booking")[:160],
            complaint=str(getattr(instance, "description", "") or getattr(instance, "title", "") or "")[:500],
            status="OPEN",
            source="ONLINE",
        )
    except Exception:
        pass
