from django.db import models
from django.contrib.auth import get_user_model
from apps.professional_network.profiles.models.skill_profile import ProfessionalProfile

User = get_user_model()


class SkillEnquiry(models.Model):
    BOOKING_STATUS_CHOICES = [
        ("pending", "Pending"),
        ("quoted", "Quoted"),
        ("confirmed", "Slot Confirmed"),
        ("rescheduled", "Rescheduled"),
        ("completed", "Completed"),
    ]
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_enquiries')
    provider_profile = models.ForeignKey(ProfessionalProfile, on_delete=models.CASCADE, related_name='received_enquiries')
    message = models.TextField()
    quoted_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    provider_reply = models.TextField(blank=True, default="")
    replied_at = models.DateTimeField(null=True, blank=True)
    booking_date = models.DateField(null=True, blank=True)
    booking_slot = models.CharField(max_length=60, blank=True, default="")
    booking_status = models.CharField(max_length=20, choices=BOOKING_STATUS_CHOICES, default="pending")
    is_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Enquiry from {self.sender.email} to {self.provider_profile.skill_title}"
