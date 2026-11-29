import json

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST

from apps.systems.services.ai_auto_rfq_service import dispatch_ai_auto_rfq
from apps.systems.services.ai_concierge_service import advise_catalogue_pricing, search_and_rank_concierge


def ai_concierge_api_view(request):
    query = (request.GET.get("q") or "").strip()
    if not query and request.method == "POST":
        try:
            body = json.loads(request.body.decode("utf-8"))
            query = (body.get("q") or "").strip()
        except Exception:
            query = (request.POST.get("q") or "").strip()

    if not query:
        return JsonResponse({"error": "Query 'q' is required."}, status=400)

    default_pin = (request.COOKIES.get("hm_pincode") or "").strip()
    result = search_and_rank_concierge(query, default_pincode=default_pin)
    return JsonResponse({"status": "ok", "query": query, **result})


@login_required
@require_POST
def ai_auto_rfq_api_view(request):
    try:
        body = json.loads(request.body.decode("utf-8"))
    except Exception:
        body = request.POST

    query = (body.get("query") or "").strip()
    cat_ids = body.get("catalogue_ids") or []
    prov_ids = body.get("provider_ids") or []
    qty = int(body.get("quantity") or 10)
    target_price = body.get("target_price") or None

    if not query or (not cat_ids and not prov_ids):
        return JsonResponse({"error": "Select at least one catalogue or service match."}, status=400)

    res = dispatch_ai_auto_rfq(request.user, query, cat_ids, prov_ids, quantity=qty, target_price=target_price)
    return JsonResponse({"status": "ok", **res})


@login_required
def ai_price_advisor_api_view(request):
    mrp = float(request.GET.get("mrp") or 0)
    base = float(request.GET.get("base") or 0)
    gst = float(request.GET.get("gst") or 18)
    channel = request.GET.get("channel", "b2c").strip().lower()
    return JsonResponse({"status": "ok", **advise_catalogue_pricing(mrp, base, gst, channel)})
