from apps.marketing_leads.orders.selectors.portal_selectors import OrderPortalSelector
from django.apps import apps
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from apps.finances.taxes.models.tax_profile import InHouseGSTInvoice
from apps.logistics.services.logistics_portal_service import LogisticsPortalService
from apps.logistics.shipments.models.shipment_profile import ShipmentProfile
from apps.marketing_leads.orders.models.order_profile import OrderProfile
from apps.users.superusers.services.role_request_service import get_user_current_role


@login_required
def my_orders_view(request):
    """Buyer order history + incoming orders for Seller / Merchant / Superuser."""
    current_role = (get_user_current_role(request.user) or "member").lower()
    if request.user.is_superuser:
        current_role = "superuser"

    my_orders = OrderPortalSelector.get_my_orders(request.user)

    incoming_orders = []
    if current_role == "superuser":
        incoming_orders = OrderPortalSelector.get_incoming_orders(request.user, True)
    elif current_role in {"seller", "merchant", "executive"}:
        incoming_orders = OrderPortalSelector.get_incoming_orders(request.user, False)

    SalesDoc = apps.get_model("taxes", "ERPSalesDocument")
    erp_sales_orders = list(
        SalesDoc.objects.filter(doc_type="SALES_ORDER")
        .filter(Q(owner=request.user) | Q(party__email=request.user.email))
        .order_by("-doc_date", "-id")[:30]
    )
    scope = (request.GET.get("scope") or "").strip().lower()
    if scope == "bought":
        incoming_orders = []
        erp_sales_orders = []
    elif scope == "received":
        my_orders = []
    return render(request, "orders/my_orders.html", {
        "current_role": current_role,
        "scope": scope,
        "my_orders": my_orders,
        "incoming_orders": incoming_orders,
        "erp_sales_orders": erp_sales_orders,
    })


@login_required
def order_detail_view(request, pk):
    """Order detail receipt & status management."""
    order = OrderPortalSelector.get_order_detail(pk)
    is_buyer = order.user_id == request.user.id
    is_seller_owner = order.items.filter(catalogue__owner=request.user).exists()
    can_update_status = request.user.is_superuser or is_seller_owner

    if not (is_buyer or can_update_status):
        messages.error(request, "Permission denied.")
        return redirect("marketing_leads:orders:my_orders")

    if request.method == "POST" and can_update_status:
        new_status = request.POST.get("status", "").strip()
        valid_statuses = {choice[0] for choice in OrderProfile.ORDER_STATUS_CHOICES}
        if new_status in valid_statuses:
            if new_status == "delivered":
                LogisticsPortalService.mark_order_delivered(order.order_number)
                from apps.finances.commissions.services.executive_incentive_service import ExecutiveIncentiveService
                ExecutiveIncentiveService.process_order_delivered(order)
            else:
                order.status = new_status
                order.save(update_fields=["status"])
                if new_status == "cancelled":
                    from apps.finances.commissions.services.executive_incentive_service import ExecutiveIncentiveService
                    ExecutiveIncentiveService.clawback_order_incentives(order, reason=f"Order {order.order_number} cancelled")
            messages.success(request, f"Order {order.order_number} status updated to {order.get_status_display()}.")
        return redirect("marketing_leads:orders:order_detail", pk=order.pk)

    return render(request, "orders/order_detail.html", {
        "order": order,
        "can_update_status": can_update_status,
        "status_choices": OrderProfile.ORDER_STATUS_CHOICES,
        "shipment": ShipmentProfile.objects.filter(order_id=order.order_number).first(),
        "gst_invoices": InHouseGSTInvoice.objects.filter(order=order),
        "escrow": getattr(order, "escrow_transaction", None),
    })