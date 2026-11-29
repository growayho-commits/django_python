from apps.customer_supports.faqs.models.faq_profile import FAQProfile
from apps.customer_supports.helpdesk_tickets.models.ticket_profile import HelpdeskTicket
from apps.customer_supports.return_refunds.models.refund_profile import ReturnRefundProfile


class SupportSmallSelector:
    @staticmethod
    def all_faqs(): return FAQProfile.objects.all()

    @staticmethod
    def user_tickets(user): return HelpdeskTicket.objects.filter(user=user)

    @staticmethod
    def user_refunds(user): return ReturnRefundProfile.objects.filter(user=user)
