from django.http import JsonResponse
from apps.common.geo_service import lookup_pincode, reverse_geocode, search_places


def geo_lookup_api(request):
    """Centralized Brovex Geo Location API (pincode, place search, or GPS lat/lon)."""
    lat = (request.GET.get("lat") or "").strip()
    lon = (request.GET.get("lon") or "").strip()
    if lat and lon:
        return JsonResponse(reverse_geocode(lat, lon))

    pincode = (request.GET.get("pincode") or "").strip()
    if pincode:
        return JsonResponse(lookup_pincode(pincode))

    q = (request.GET.get("q") or "").strip()
    if q:
        return JsonResponse(search_places(q))

    return JsonResponse({"ok": False, "error": "Provide ?pincode=, ?q=, or ?lat=&lon="}, status=400)
