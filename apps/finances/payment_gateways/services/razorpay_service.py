import base64
import hashlib
import hmac
import json
import os
import urllib.request
import uuid
from decimal import Decimal

from apps.finances.payment_gateways.models.gateway_profile import EscrowTransaction


class RazorpayGatewayService:
    @staticmethod
    def get_credentials() -> tuple[str, str]:
        return (
            os.environ.get("RAZORPAY_KEY_ID", "").strip(),
            os.environ.get("RAZORPAY_KEY_SECRET", "").strip(),
        )

    @staticmethod
    def is_configured() -> bool:
        kid, sec = RazorpayGatewayService.get_credentials()
        return bool(kid and sec)

    @staticmethod
    def create_order(amount_inr, receipt_ref: str) -> dict:
        paise = max(100, int((Decimal(str(amount_inr)) * Decimal("100")).quantize(Decimal("1"))))
        kid, sec = RazorpayGatewayService.get_credentials()
        if not (kid and sec):
            demo_order_id = f"order_demo_{uuid.uuid4().hex[:12].upper()}"
            return {
                "id": demo_order_id,
                "amount": paise,
                "amount_inr": str(Decimal(paise) / Decimal("100")),
                "currency": "INR",
                "key_id": "rzp_test_demo_sandbox",
                "demo_mode": True,
            }
        auth = base64.b64encode(f"{kid}:{sec}".encode("utf-8")).decode("utf-8")
        payload = json.dumps({"amount": paise, "currency": "INR", "receipt": receipt_ref[:40]}).encode("utf-8")
        req = urllib.request.Request(
            "https://api.razorpay.com/v1/orders",
            data=payload,
            headers={"Content-Type": "application/json", "Authorization": f"Basic {auth}"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return {
            "id": data["id"],
            "amount": data["amount"],
            "amount_inr": str(Decimal(data["amount"]) / Decimal("100")),
            "currency": data.get("currency", "INR"),
            "key_id": kid,
            "demo_mode": False,
        }

    @staticmethod
    def verify_signature(rzp_order_id: str, rzp_payment_id: str, rzp_signature: str) -> bool:
        _, sec = RazorpayGatewayService.get_credentials()
        if not sec:
            return (
                bool(rzp_order_id.startswith("order_demo_"))
                and bool(rzp_payment_id.startswith("pay_demo_"))
                and rzp_signature == f"demo_sig_{rzp_order_id}"
            )
        msg = f"{rzp_order_id}|{rzp_payment_id}".encode("utf-8")
        expected = hmac.new(sec.encode("utf-8"), msg, hashlib.sha256).hexdigest()
        return hmac.compare_digest(expected, rzp_signature or "")

    @staticmethod
    def attach_gateway_reference(order, payment_id: str) -> None:
        label = "Razorpay" if RazorpayGatewayService.is_configured() else "Razorpay Sandbox (Demo)"
        EscrowTransaction.objects.filter(order=order).update(
            gateway_name=label, gateway_reference=payment_id,
        )

    @staticmethod
    def verify_webhook_signature(body_bytes: bytes, signature: str) -> bool:
        sec = os.environ.get("RAZORPAY_WEBHOOK_SECRET", "").strip()
        if not sec:
            return False
        exp = hmac.new(sec.encode("utf-8"), body_bytes, hashlib.sha256).hexdigest()
        return hmac.compare_digest(exp, signature or "")

    @staticmethod
    def create_route_transfer(payment_id: str, linked_account_id: str, amount_inr, receipt_ref: str) -> dict:
        paise = max(100, int((Decimal(str(amount_inr)) * Decimal("100")).quantize(Decimal("1"))))
        kid, sec = RazorpayGatewayService.get_credentials()
        if not (kid and sec and linked_account_id and payment_id.startswith("pay_") and not payment_id.startswith("pay_demo_")):
            return {"id": f"trf_demo_{uuid.uuid4().hex[:10].upper()}", "amount": paise, "demo_mode": True}
        auth = base64.b64encode(f"{kid}:{sec}".encode("utf-8")).decode("utf-8")
        pl = json.dumps({"transfers": [{"account": linked_account_id, "amount": paise, "currency": "INR", "notes": {"ref": receipt_ref[:30]}}]}).encode("utf-8")
        req = urllib.request.Request(f"https://api.razorpay.com/v1/payments/{payment_id}/transfers", data=pl, headers={"Content-Type": "application/json", "Authorization": f"Basic {auth}"}, method="POST")
        with urllib.request.urlopen(req, timeout=15) as r: return json.loads(r.read().decode("utf-8"))
