import uuid

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.shortcuts import redirect, render

from apps.logistics.selectors.logistics_portal_selectors import LogisticsPortalSelector
from apps.logistics.services.courier_simulator_service import CourierSimulatorService
from apps.logistics.services.nimbuspost_service import NimbusPostService
from apps.logistics.services.logistics_portal_service import LogisticsPortalService
from apps.logistics.shipments.models.shipment_profile import ShipmentProfile
from apps.users.superusers.services.role_request_service import get_user_current_role


def _can_manage_logistics(user) -> bool:
    if user.is_superuser:
        return True
    role = (get_user_current_role(user) or "").lower()
    if role in {"seller", "merchant"}:
        return True
    if role == "executive":
        return LogisticsPortalSelector.is_logistics_executive(user)
    return False


@login_required
def logistics_dashboard_view(request):
    """Shipments, Live Tracking, Demo Courier Simulator, and Logistics Partner management."""
    can_manage = _can_manage_logistics(request.user)
    is_admin = request.user.is_superuser or (get_user_current_role(request.user) == "executive")

    if request.method == "POST" and can_manage:
        action = request.POST.get("action")
        if action == "create_shipment":
            order_id = request.POST.get("order_id", "").strip()
            partner_id = request.POST.get("partner_id") or None
            tracking_number = request.POST.get("tracking_number", "").strip() or f"TRK-{uuid.uuid4().hex[:8].upper()}"
            if order_id:
                try:
                    LogisticsPortalService.create_shipment_and_notify(order_id, partner_id, tracking_number)
                    messages.success(request, f"Shipment '{tracking_number}' created for Order {order_id}.")
                except IntegrityError:
                    messages.error(request, "Shipment already exists for this Order or Tracking Number.")
        elif action == "simulate_awb":
            order_id = request.POST.get("order_id", "").strip()
            demo_carrier = request.POST.get("demo_carrier", "Delhivery [Demo]").strip()
            if order_id:
                try:
                    shipment = CourierSimulatorService.generate_demo_awb(order_id, demo_carrier)
                    messages.success(request, f"Demo AWB '{shipment.tracking_number}' generated via {demo_carrier}!")
                except IntegrityError:
                    messages.error(request, "Shipment already exists for this Order.")
        elif action == "nimbus_create_awb":
            oid = request.POST.get("order_id", "").strip()
            if oid:
                res = NimbusPostService.create_shipment_awb(oid, origin_pin=request.POST.get("origin_pin", "641001"), dest_pin=request.POST.get("dest_pin", "600001"))
                messages.success(request, f"NimbusPost AWB {res['awb']} created!")
        elif action == "advance_step":
            shipment = CourierSimulatorService.advance_shipment_step(request.POST.get("shipment_id"))
            if shipment:
                messages.success(request, f"Shipment {shipment.tracking_number} moved to {shipment.get_status_display()}.")
        elif action == "update_shipment_status":
            shipment = LogisticsPortalService.update_shipment_status(request.POST.get("shipment_id"), request.POST.get("status", ""))
            if shipment:
                messages.success(request, f"Shipment {shipment.tracking_number} updated to {shipment.get_status_display()}.")
        elif action == "add_partner" and is_admin:
            partner_name = request.POST.get("partner_name", "").strip()
            tracking_url = request.POST.get("tracking_url_template", "").strip()
            if partner_name:
                try:
                    LogisticsPortalService.create_partner(partner_name, tracking_url)
                    messages.success(request, f"Logistics partner '{partner_name}' added.")
                except IntegrityError:
                    messages.error(request, f"Partner '{partner_name}' already exists.")
        return redirect("logistics:logistics_dashboard")

    track_query = request.GET.get("track", "").strip()
    tracked_shipment, shipments, orders, partners = LogisticsPortalSelector.get_dashboard_data(
        request.user, is_admin, can_manage, track_query
    )
    return render(request, "logistics/logistics_dashboard.html", {
        "can_manage": can_manage,
        "is_admin": is_admin,
        "shipments": shipments,
        "orders": orders,
        "partners": partners,
        "status_choices": ShipmentProfile.STATUS_CHOICES,
        "track_query": track_query,
        "tracked_shipment": tracked_shipment,
        "courier_live_enabled": CourierSimulatorService.is_live_configured(),
    })
