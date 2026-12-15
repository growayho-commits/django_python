from django.views.decorators.http import require_http_methods
import json

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST

from apps.systems.services.ai_auto_rfq_service import dispatch_ai_auto_rfq
from apps.systems.services.ai_concierge_service import advise_catalogue_pricing, search_and_rank_concierge


def _int_or_none(val):
    try:
        return int(val) if str(val or "").strip().isdigit() else None
    except Exception:
        return None


def ai_concierge_api_view(request):
    query = (request.GET.get("q") or "").strip()
    cat_id = _int_or_none(request.GET.get("catalogue_id"))
    svc_id = _int_or_none(request.GET.get("service_id"))
    if not query and request.method == "POST":
        try:
            body = json.loads(request.body.decode("utf-8"))
            query = (body.get("q") or "").strip()
            cat_id = cat_id or _int_or_none(body.get("catalogue_id"))
            svc_id = svc_id or _int_or_none(body.get("service_id"))
        except Exception:
            query = (request.POST.get("q") or "").strip()

    if not query:
        return JsonResponse({"error": "Query 'q' is required."}, status=400)

    default_pin = (request.COOKIES.get("hm_pincode") or "").strip()
    result = search_and_rank_concierge(
        query,
        default_pincode=default_pin,
        catalogue_id=cat_id,
        service_id=svc_id,
        user=request.user if request.user.is_authenticated else None,
    )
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


@require_http_methods(["GET", "POST"])
def ai_copilot_chat_view(request):
    from django.http import JsonResponse
    from apps.systems.services.copilot_service import get_proactive_alerts, run_advanced_copilot
    import json

    if request.method == "GET":
        if request.GET.get("alerts") == "1":
            return JsonResponse({"ok": True, **get_proactive_alerts(request.user)})
        res = run_advanced_copilot(request.user, request.GET.get("q", ""), current_page=request.GET.get("page", ""))
        return JsonResponse({"ok": True, **res})
    try:
        d = json.loads(request.body.decode("utf-8") or "{}")
    except Exception:
        d = {}
    res = run_advanced_copilot(
        request.user,
        d.get("query", ""),
        role=d.get("role", "auto"),
        create_ticket=bool(d.get("create_ticket", False)),
        current_page=d.get("current_page", ""),
        transcript=d.get("transcript", ""),
    )
    return JsonResponse({"ok": True, **res})
