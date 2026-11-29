from apps.customer_supports.selectors.support_portal_selectors import SupportPortalSelector
from apps.customer_supports.services.support_portal_service import SupportPortalService
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from apps.customer_supports.faqs.models.faq_profile import FAQProfile
from apps.customer_supports.helpdesk_tickets.models.ticket_profile import HelpdeskTicket
from apps.customer_supports.live_chats.models.chat_profile import LiveChatMessage
from apps.customer_supports.return_refunds.models.refund_profile import ReturnRefundProfile
from apps.marketing_leads.orders.models.order_profile import OrderProfile
from apps.marketing_leads.push_notifications.models.notification_profile import PushNotificationProfile
from apps.users.executives.models import ExecutiveProfile
from apps.users.superusers.services.role_request_service import get_user_current_role

CoreUser = get_user_model()


def _can_manage_support(user) -> bool:
    if user.is_superuser:
        return True
    if get_user_current_role(user) == "executive":
        return SupportPortalSelector.is_support_executive(user)
    return False


@login_required
def support_portal_view(request):
    """Unified Customer Support Portal: FAQs, Helpdesk Tickets, Live Chat & Return/Refund Approvals."""
    can_manage = _can_manage_support(request.user)

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "create_ticket":
            subject = request.POST.get("subject", "").strip()
            priority = request.POST.get("priority", "Medium")
            description = request.POST.get("description", "").strip()
            if subject and description:
                ticket = SupportPortalService.create_ticket(request.user, subject, priority, description)
                messages.success(request, f"Support Ticket #{ticket.id} created.")

        elif action == "update_ticket" and can_manage:
            ticket = get_object_or_404(HelpdeskTicket, pk=request.POST.get("ticket_id"))
            new_status = request.POST.get("status", "Open")
            if new_status in {c[0] for c in HelpdeskTicket.STATUS_CHOICES}:
                SupportPortalService.update_ticket_status(ticket, new_status)
                messages.success(request, f"Ticket #{ticket.id} marked {new_status}.")

        elif action == "create_refund":
            order_ref = request.POST.get("order_ref", "").strip()
            reason = request.POST.get("reason", "Defective")
            refund_amount = request.POST.get("refund_amount") or 0
            description = request.POST.get("description", "").strip()
            if order_ref and description:
                SupportPortalService.create_refund(request.user, order_ref, reason, refund_amount, description)
                messages.success(request, f"Return/Refund request submitted for {order_ref}.")

        elif action == "moderate_refund" and can_manage:
            refund = get_object_or_404(ReturnRefundProfile, pk=request.POST.get("refund_id"))
            new_status = request.POST.get("status", "Pending")
            if new_status in {c[0] for c in ReturnRefundProfile.STATUS_CHOICES}:
                refund.status = new_status
                refund.admin_notes = request.POST.get("admin_notes", "").strip()
                refund.save(update_fields=["status", "admin_notes"])
                SupportPortalService.update_refund_status(refund, new_status, admin_notes)
                messages.success(request, f"Refund #{refund.id} marked {new_status}.")

        elif action == "send_chat":
            msg = request.POST.get("message", "").strip()
            receiver_email = request.POST.get("receiver_email", "").strip()
            receiver = SupportPortalSelector.find_chat_receiver(receiver_email, can_manage)
            if msg:
                SupportPortalService.send_chat(request.user, receiver, msg)
                messages.success(request, "Chat message sent.")

        elif action == "create_faq" and can_manage:
            question = request.POST.get("question", "").strip()
            answer = request.POST.get("answer", "").strip()
            if question and answer:
                SupportPortalService.create_faq(question, answer)
                messages.success(request, "FAQ added.")

        return redirect("customer_supports:support_portal")

    tickets, refunds, chats, faqs, user_orders = SupportPortalSelector.get_portal_data(request.user, can_manage)

    return render(request, "customer_supports/support_portal.html", {
        "can_manage": can_manage,
        "tickets": tickets,
        "refunds": refunds,
        "chats": chats,
        "faqs": faqs,
        "user_orders": user_orders,
        "ticket_priorities": HelpdeskTicket.PRIORITY_CHOICES,
        "ticket_statuses": HelpdeskTicket.STATUS_CHOICES,
        "refund_reasons": ReturnRefundProfile.REASON_CHOICES,
        "refund_statuses": ReturnRefundProfile.STATUS_CHOICES,
    })