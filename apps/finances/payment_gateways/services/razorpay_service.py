import base64
import hashlib
import hmac
import json
import os
import urllib.request
from decimal import Decimal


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
        kid, sec = RazorpayGatewayService.get_credentials()
        if not (kid and sec):
            raise ValueError("Razorpay API keys are not configured in .env.")
        paise = max(100, int((Decimal(str(amount_inr)) * Decimal("100")).quantize(Decimal("1"))))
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
        return {"id": data["id"], "amount": data["amount"], "currency": data.get("currency", "INR"), "key_id": kid}

    @staticmethod
    def verify_signature(rzp_order_id: str, rzp_payment_id: str, rzp_signature: str) -> bool:
        _, sec = RazorpayGatewayService.get_credentials()
        if not sec:
            return False
        msg = f"{rzp_order_id}|{rzp_payment_id}".encode("utf-8")
        expected = hmac.new(sec.encode("utf-8"), msg, hashlib.sha256).hexdigest()
        return hmac.compare_digest(expected, rzp_signature or "")
