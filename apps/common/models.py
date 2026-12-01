from django.conf import settings
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.db import models


class ApprovalThreadMessage(models.Model):
    """Reusable two-way cyclic clarification thread for Role Requests, Catalogues, and Services."""

    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveIntegerField(db_index=True)
    target = GenericForeignKey("content_type", "object_id")
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="approval_thread_messages")
    message = models.TextField(blank=True, default="")
    attachment = models.FileField(upload_to="approvals/attachments/", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at", "id"]
        indexes = [models.Index(fields=["content_type", "object_id"])]

    def __str__(self):
        return f"ApprovalMsg #{self.pk} by {self.sender_id}"
