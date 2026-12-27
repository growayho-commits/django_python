import uuid
from decimal import Decimal

from django.apps import apps
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.shortcuts import get_object_or_404, redirect, render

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
    """Unified Logistics, Live Tracking, NimbusPost, and Advanced Delivery Challan Hub."""
    can_manage = _can_manage_logistics(request.user)
    is_admin = request.user.is_superuser or (get_user_current_role(request.user) == "executive")
    ERPDeliveryChallan = apps.get_model("taxes", "ERPDeliveryChallan")
    ERPSalesDocument = apps.get_model("taxes", "ERPSalesDocument")
    ERPParty = apps.get_model("taxes", "ERPParty")
    ERPItem = apps.get_model("taxes", "ERPItem")

    if request.method == "POST" and can_manage:
        action = request.POST.get("action")
        if action == "create_dc":
            dc_type = (request.POST.get("dc_type") or "SAMPLE_TEST_RETURNABLE").upper()
            direction = (request.POST.get("dc_direction") or "OUTWARD").upper()
            party_name = (request.POST.get("party_name") or "Customer").strip()[:160]
            item_name = (request.POST.get("item_name") or "Sample / Goods").strip()[:160]
            qty = Decimal(str(request.POST.get("qty") or 1))
            rate = Decimal(str(request.POST.get("rate") or 0))
            item_id = request.POST.get("item_id") or None
            if item_id:
                it = ERPItem.objects.filter(owner=request.user, pk=item_id, is_service=False).first()
                if it:
                    item_name = it.name[:160]
                    if rate == 0:
                        rate = it.sale_price
                    if direction == "OUTWARD":
                        it.stock_qty = max(Decimal("0"), it.stock_qty - qty)
                    else:
                        it.stock_qty += qty
                    it.save(update_fields=["stock_qty"])
            seq = ERPDeliveryChallan.objects.filter(owner=request.user).count() + 1
            prefix = "DC-SMP" if dc_type == "SAMPLE_TEST_RETURNABLE" else ("DC-IN" if direction == "INWARD" else "DC-OUT")
            dc = ERPDeliveryChallan.objects.create(
                owner=request.user,
                dc_direction=direction,
                dc_type=dc_type,
                dc_number=f"{prefix}-U{request.user.id}-{seq:04d}",
                party_name=party_name,
                items_json=[{"item_id": item_id, "name": item_name, "qty": float(qty), "invoiced_qty": 0.0, "returned_qty": 0.0, "rate": float(rate), "gst_rate": 5.0}],
                total_value=qty * rate,
                vehicle_no=(request.POST.get("vehicle_no") or "").strip()[:40],
                transporter=(request.POST.get("transporter") or "").strip()[:120],
                notes=(request.POST.get("notes") or "").strip(),
            )
            messages.success(request, f"Delivery Challan {dc.dc_number} created ({dc.get_dc_type_display()}).")
        elif action in ("dc_to_quote", "dc_to_so", "dc_to_invoice", "dc_return"):
            dc = get_object_or_404(ERPDeliveryChallan, owner=request.user, pk=request.POST.get("dc_id"))
            if action == "dc_return":
                if dc.status != "RETURNED":
                    for ln in (dc.items_json or []):
                        rem = Decimal(str(ln.get("qty") or 0)) - Decimal(str(ln.get("returned_qty") or 0)) - Decimal(str(ln.get("invoiced_qty") or 0))
                        if rem > 0 and ln.get("item_id"):
                            it = ERPItem.objects.filter(owner=request.user, pk=ln["item_id"], is_service=False).first()
                            if it and dc.dc_direction == "OUTWARD":
                                it.stock_qty += rem
                                it.save(update_fields=["stock_qty"])
                        ln["returned_qty"] = float(Decimal(str(ln.get("returned_qty") or 0)) + max(Decimal("0"), rem))
                    dc.status = "RETURNED"
                    dc.save(update_fields=["items_json", "status"])
                messages.success(request, f"{dc.dc_number} marked Returned and stock restored.")
            else:
                from apps.finances.views.erp_zoho_core_views import _compute_lines, get_or_create_business_profile
                profile = get_or_create_business_profile(request.user)
                pos = dc.party.place_of_supply if dc.party else profile.state_code
                lines, sub, cgst, sgst, igst = _compute_lines(dc.items_json or [], profile, pos)
                tmap = {"dc_to_quote": ("QUOTE", "QT"), "dc_to_so": ("SALES_ORDER", "SO"), "dc_to_invoice": ("INVOICE", "INV")}
                doc_type, prefix = tmap[action]
                if doc_type == "INVOICE" and profile.tax_regime in ("NON_GST", "COMPOSITION"):
                    doc_type, prefix = "BILL_OF_SUPPLY", "BOS"
                seq = ERPSalesDocument.objects.filter(owner=request.user, doc_type=doc_type).count() + 1
                doc = ERPSalesDocument.objects.create(
                    owner=request.user, doc_type=doc_type, doc_number=f"{prefix}-U{request.user.id}-{seq:04d}",
                    party=dc.party, party_name=dc.party_name,
                    party_gstin=dc.party.gstin if dc.party else "",
                    place_of_supply=pos, items_json=lines, subtotal=sub,
                    cgst_total=cgst, sgst_total=sgst, igst_total=igst,
                    grand_total=sub + cgst + sgst + igst, status="APPROVED" if doc_type != "INVOICE" else "SENT",
                    notes=f"Converted from DC {dc.dc_number}",
                )
                dc.status = f"CONVERTED_TO_{doc_type}"
                dc.converted_invoice = doc
                dc.save(update_fields=["status", "converted_invoice"])
                messages.success(request, f"{dc.dc_number} converted to {doc.doc_number} ({doc.get_doc_type_display()})!")
        elif action == "create_shipment":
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
        elif action == "manual_courier_dispatch":
            oid = (request.POST.get("order_id") or "").strip()[:100]
            cname = (request.POST.get("courier_name") or "Local Courier").strip()[:120]
            trk = (request.POST.get("tracking_number") or "").strip()[:100]
            turl = (request.POST.get("tracking_url") or "").strip()[:200]
            if not oid or not trk:
                messages.error(request, "Order ID and Tracking / AWB Number are required.")
            else:
                from django.utils import timezone as _tz
                obj, _ = ShipmentProfile.objects.update_or_create(
                    order_id=oid,
                    defaults={
                        "shipping_mode": "MANUAL",
                        "courier_name": cname,
                        "tracking_number": trk,
                        "tracking_url": turl,
                        "status": "dispatched",
                        "shipped_at": _tz.now(),
                    },
                )
                messages.success(request, f"Dispatched Order {oid} via {cname} — Tracking: {trk}.")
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
    challans = ERPDeliveryChallan.objects.filter(owner=request.user)[:100]
    erp_items = ERPItem.objects.filter(owner=request.user, is_service=False)[:100]
    from apps.finances.services.overview_insights_service import get_role_area_insights
    _brx_ov = get_role_area_insights(request.user, "logistics")
    return render(request, "logistics/logistics_dashboard.html", {"insights": _brx_ov, 
        "can_manage": can_manage,
        "is_admin": is_admin,
        "shipments": shipments,
        "orders": orders,
        "partners": partners,
        "challans": challans,
        "dc_types": ERPDeliveryChallan.TYPES,
        "erp_items": erp_items,
        "status_choices": ShipmentProfile.STATUS_CHOICES,
        "track_query": track_query,
        "tracked_shipment": tracked_shipment,
        "courier_live_enabled": CourierSimulatorService.is_live_configured(),
    })
