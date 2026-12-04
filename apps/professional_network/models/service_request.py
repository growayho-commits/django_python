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
