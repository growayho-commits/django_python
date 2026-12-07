import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from apps.logistics.services.logistics_portal_service import LogisticsPortalService
from apps.logistics.services.nimbuspost_service import NimbusPostService
from apps.logistics.shipments.models.shipment_profile import ShipmentProfile

def nimbus_serviceability_api(request):
    o = request.GET.get("origin", "641001").strip()
    d = request.GET.get("dest", "600001").strip()
    w = int(request.GET.get("weight", 500) or 500)
    return JsonResponse(NimbusPostService.check_serviceability(o, d, w))

@csrf_exempt
def nimbuspost_webhook_view(request):
    if request.method != "POST": return JsonResponse({"error": "POST required"}, status=405)
    ev = json.loads(request.body.decode("utf-8") or "{}")
    awb = (ev.get("awb_number") or "").strip()
    st_map = {"PP": "dispatched", "IT": "in_transit", "OFD": "in_transit", "DL": "delivered"}
    mapped = st_map.get((ev.get("status") or "").upper())
    if awb and mapped:
        shp = ShipmentProfile.objects.filter(tracking_number=awb).first()
        if shp: LogisticsPortalService.update_shipment_status(shp.pk, mapped)
    return JsonResponse({"ok": True})
