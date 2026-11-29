from django.contrib.auth import get_user_model
from django.db.models import Q
from apps.customer_supports.faqs.models.faq_profile import FAQProfile
from apps.customer_supports.helpdesk_tickets.models.ticket_profile import HelpdeskTicket
from apps.customer_supports.live_chats.models.chat_profile import LiveChatMessage
from apps.customer_supports.return_refunds.models.refund_profile import ReturnRefundProfile
from apps.marketing_leads.orders.models.order_profile import OrderProfile


class SupportPortalSelector:
    @staticmethod
    def is_support_executive(user) -> bool:
        try:
            from apps.users.executives.models.executive_profile import ExecutiveProfile
            ep = ExecutiveProfile.objects.filter(user=user).first()
            return "customer_supports" in set(getattr(ep, "assigned_activities", []) or [])
        except Exception:
            return False

    @staticmethod
    def find_chat_receiver(email: str, can_manage: bool):
        User = get_user_model()
        receiver = User.objects.filter(email__iexact=email).first() if email else None
        if not receiver and not can_manage:
            receiver = User.objects.filter(is_superuser=True).order_by("id").first()
        return receiver

    @staticmethod
    def get_portal_data(user, can_manage: bool):
        if can_manage:
            tickets = HelpdeskTicket.objects.select_related("user").order_by("-created_at")[:50]
            refunds = ReturnRefundProfile.objects.select_related("user").order_by("-created_at")[:50]
            chats = LiveChatMessage.objects.select_related("sender", "receiver").order_by("-timestamp")[:40]
        else:
            tickets = HelpdeskTicket.objects.filter(user=user).order_by("-created_at")[:30]
            refunds = ReturnRefundProfile.objects.filter(user=user).order_by("-created_at")[:30]
            chats = LiveChatMessage.objects.filter(Q(sender=user) | Q(receiver=user)).select_related("sender", "receiver").order_by("-timestamp")[:40]
        faqs = FAQProfile.objects.filter(is_active=True).order_by("-created_at")
        orders = OrderProfile.objects.filter(user=user).order_by("-created_at")[:20]
        return tickets, refunds, chats, faqs, orders
