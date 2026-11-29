from apps.customer_supports.faqs.models.faq_profile import FAQProfile
from apps.customer_supports.helpdesk_tickets.models.ticket_profile import HelpdeskTicket
from apps.customer_supports.live_chats.models.chat_profile import LiveChatMessage
from apps.customer_supports.return_refunds.models.refund_profile import ReturnRefundProfile
from apps.marketing_leads.push_notifications.models.notification_profile import PushNotificationProfile


class SupportPortalService:
    @staticmethod
    def create_ticket(user, subject, priority, description):
        return HelpdeskTicket.objects.create(user=user, subject=subject, priority=priority, description=description)

    @staticmethod
    def update_ticket_status(ticket, new_status):
        ticket.status = new_status
        ticket.save(update_fields=["status"])
        PushNotificationProfile.objects.create(
            user=ticket.user, title=f"Ticket #{ticket.id} Updated",
            message=f"Your ticket '{ticket.subject}' is now {new_status}.",
        )

    @staticmethod
    def create_refund(user, order_ref, reason, refund_amount, description):
        return ReturnRefundProfile.objects.create(
            user=user, order=order_ref, reason=reason, refund_amount=refund_amount, description=description
        )

    @staticmethod
    def update_refund_status(refund, new_status, admin_notes):
        refund.status = new_status
        refund.admin_notes = admin_notes
        refund.save(update_fields=["status", "admin_notes"])
        PushNotificationProfile.objects.create(
            user=refund.user, title=f"Refund Request {new_status}",
            message=f"Your refund request for Order {refund.order} is now {new_status}.",
        )

    @staticmethod
    def send_chat(sender, receiver, msg):
        return LiveChatMessage.objects.create(sender=sender, receiver=receiver, message=msg)

    @staticmethod
    def create_faq(question, answer):
        return FAQProfile.objects.create(question=question, answer=answer, is_active=True)
