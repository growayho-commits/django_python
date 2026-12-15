import json
from decimal import Decimal
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from apps.finances.services.world_no1_service import (
    compute_itc_risk_radar,
    compute_party_trust_and_upi,
    parse_tamil_tanglish_bookkeeping,
)
from apps.finances.taxes.models.erp_models import ERPKhataEntry, ERPPurchaseDocument


def _body(request):
    try:
        return json.loads(request.body.decode("utf-8") or "{}")
    except Exception:
        return {}


@login_required
@require_http_methods(["POST"])
def erp_ai_voice_bookkeeping_api(request):
    d = _body(request)
    parsed = parse_tamil_tanglish_bookkeeping(d.get("text", ""))
    amt = Decimal(parsed["amount"])
    if d.get("auto_save") and amt > 0:
        if parsed["entry_kind"] == "EXPENSE_OR_PAID":
            ERPPurchaseDocument.objects.create(
                owner=request.user,
                doc_type="EXPENSE",
                doc_number=f"AI-EXP-{timezone.now().strftime('%H%M%S')}",
                party_name=parsed["party_guess"],
                doc_date=timezone.localdate(),
                subtotal=amt,
                total_amount=amt,
                balance_due=Decimal("0"),
                status="PAID",
                notes=f"Voice/AI Entry: {parsed['raw_text']}",
            )
        else:
            ERPKhataEntry.objects.create(
                owner=request.user,
                party_name=parsed["party_guess"],
                entry_type="CREDIT_GIVEN" if parsed["entry_kind"] == "KHATA_NOTE" else "PAYMENT_RECEIVED",
                amount=amt,
                note=f"Voice/AI: {parsed['raw_text']}",
            )
        parsed["saved"] = True
    return JsonResponse({"ok": True, "parsed": parsed})


@login_required
@require_http_methods(["GET"])
def erp_itc_radar_trust_api(request):
    radar = compute_itc_risk_radar(request.user)
    trust_rows = compute_party_trust_and_upi(request.user)
    return JsonResponse({"ok": True, "radar": radar, "party_trust": trust_rows})
