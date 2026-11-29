import uuid

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.shortcuts import redirect, render

from apps.logistics.returns.models.return_profile import LogisticsReturnProfile
from apps.logistics.selectors.logistics_portal_selectors import LogisticsPortalSelector
from apps.logistics.services.logistics_portal_service import LogisticsPortalService
from apps.logistics.views.shipment_views import _can_manage_logistics
from apps.logistics.warehouse_transfers.models.transfer_profile import WarehouseTransferProfile


@login_required
def warehouse_transfers_portal_view(request):
    """Manage inter-warehouse stock transfers."""
    can_manage = _can_manage_logistics(request.user)
    if request.method == "POST" and can_manage:
        action = request.POST.get("action")
        if action == "create_transfer":
            ref = request.POST.get("transfer_reference", "").strip() or f"TRF-{uuid.uuid4().hex[:8].upper()}"
            src = request.POST.get("source_warehouse", "").strip()
            dst = request.POST.get("destination_warehouse", "").strip()
            if src and dst:
                try:
                    LogisticsPortalService.create_transfer(ref, src, dst)
                    messages.success(request, f"Transfer '{ref}' initiated.")
                except IntegrityError:
                    messages.error(request, "Transfer reference already exists.")
        elif action == "update_transfer":
            trf = LogisticsPortalService.update_transfer_status(request.POST.get("transfer_id"), request.POST.get("status", ""))
            if trf:
                messages.success(request, f"Transfer {trf.transfer_reference} updated.")
        return redirect("logistics:warehouse_transfers_portal")

    return render(request, "logistics/warehouse_transfers.html", {
        "can_manage": can_manage,
        "transfers": LogisticsPortalSelector.get_transfers(),
        "status_choices": WarehouseTransferProfile.TRANSFER_STATUS,
    })


@login_required
def logistics_returns_portal_view(request):
    """Manage return pickups and warehouse inspections."""
    can_manage = _can_manage_logistics(request.user)
    if request.method == "POST" and can_manage:
        action = request.POST.get("action")
        if action == "create_return":
            ret_ref = request.POST.get("return_request_id", "").strip() or f"RET-{uuid.uuid4().hex[:8].upper()}"
            try:
                LogisticsPortalService.create_return(ret_ref, request.POST.get("shipment_id"), request.POST.get("pickup_date") or None)
                messages.success(request, f"Return pickup '{ret_ref}' scheduled.")
            except IntegrityError:
                messages.error(request, "Return request ID already exists.")
        elif action == "update_return":
            ret = LogisticsPortalService.update_return_status(request.POST.get("return_id"), request.POST.get("status", ""))
            if ret:
                messages.success(request, f"Return {ret.return_request_id} updated.")
        return redirect("logistics:logistics_returns_portal")

    returns, shipments = LogisticsPortalSelector.get_returns_and_shipments()
    return render(request, "logistics/logistics_returns.html", {
        "can_manage": can_manage,
        "returns": returns,
        "shipments": shipments,
        "status_choices": LogisticsReturnProfile.RETURN_STATUS,
    })
