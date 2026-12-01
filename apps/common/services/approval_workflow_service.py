from collections import defaultdict

from django.contrib.contenttypes.models import ContentType
from django.db import transaction

from apps.common.models import ApprovalThreadMessage


class ApprovalWorkflowService:
    """Shared cyclic approval workflow: Draft -> Pending <-> Clarification Requested -> Approved / Rejected."""

    ACTION_TO_STATUS = {
        "approve": "approved",
        "approved": "approved",
        "reject": "rejected",
        "rejected": "rejected",
        "reconsider": "reconsidered",
        "reconsidered": "reconsidered",
        "pending": "pending",
    }

    @staticmethod
    def submit_for_approval(obj, status_field="approval_status"):
        setattr(obj, status_field, "pending")
        obj.save(update_fields=[status_field])
        return obj

    @staticmethod
    @transaction.atomic
    def moderate(obj, action: str, reviewer, message_text: str = "", attachment=None, status_field="approval_status"):
        new_status = ApprovalWorkflowService.ACTION_TO_STATUS.get((action or "").lower())
        if not new_status:
            raise ValueError("Invalid moderation action.")
        setattr(obj, status_field, new_status)
        if hasattr(obj, "is_verified") and status_field == "approval_status":
            obj.is_verified = (new_status == "approved")
            obj.save(update_fields=[status_field, "is_verified"])
        else:
            obj.save(update_fields=[status_field])
        if reviewer and (message_text or attachment):
            ApprovalWorkflowService.add_message(obj, reviewer, message_text, attachment, False, status_field)
        return obj

    @staticmethod
    @transaction.atomic
    def add_message(obj, sender, message_text: str = "", attachment=None, mark_reconsider: bool = False, status_field="approval_status"):
        if not message_text and not attachment:
            raise ValueError("Message or attachment is required.")
        ct = ContentType.objects.get_for_model(obj.__class__)
        msg = ApprovalThreadMessage.objects.create(
            content_type=ct, object_id=obj.pk, sender=sender, message=message_text, attachment=attachment,
        )
        if mark_reconsider and getattr(obj, status_field, "") in {"pending", "reconsidered"}:
            setattr(obj, status_field, "reconsidered")
            obj.save(update_fields=[status_field])
        return msg

    @staticmethod
    def attach_threads(objs):
        items = list(objs)
        if not items:
            return items
        ct = ContentType.objects.get_for_model(items[0].__class__)
        ids = [o.pk for o in items]
        grouped = defaultdict(list)
        for m in ApprovalThreadMessage.objects.filter(content_type=ct, object_id__in=ids).select_related("sender"):
            grouped[m.object_id].append(m)
        for o in items:
            o.thread_messages = grouped.get(o.pk, [])
        return items
