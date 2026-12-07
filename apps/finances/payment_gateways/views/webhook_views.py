import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from apps.finances.payment_gateways.models.gateway_profile import EscrowTransaction
from apps.finances.payment_gateways.services.razorpay_service import RazorpayGatewayService

@csrf_exempt
def razorpay_webhook_view(request):
    if request.method != "POST": return JsonResponse({"error": "POST required"}, status=405)
    sig = request.headers.get("X-Razorpay-Signature", "")
    if RazorpayGatewayService.is_configured() and not RazorpayGatewayService.verify_webhook_signature(request.body, sig):
        return JsonResponse({"error": "Invalid signature"}, status=400)
    ev = json.loads(request.body.decode("utf-8") or "{}")
    pay_id = ev.get("payload", {}).get("payment", {}).get("entity", {}).get("id", "")
    if pay_id:
        EscrowTransaction.objects.filter(gateway_reference=pay_id).update(gateway_name="Razorpay (Webhook Verified)")
    return JsonResponse({"ok": True, "event": ev.get("event", "")})
