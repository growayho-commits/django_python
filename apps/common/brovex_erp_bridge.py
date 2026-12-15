import json
import os
import urllib.request


class BrovexErpBridge:
    """2-Way Sync Bridge between brovex.in and erp.brovex.in."""

    def __init__(self, base_url=None, token=None):
        self.base_url = (base_url or os.environ.get("BROVEX_ERP_URL", "https://erp.brovex.in")).rstrip("/")
        self.token = token or os.environ.get("BROVEX_BRIDGE_TOKEN", "brovex-erp-bridge-2026")
        self.endpoint = f"{self.base_url}/api/bridge/brovex-sync/"

    def _headers(self):
        return {
            "Content-Type": "application/json",
            "X-Brovex-Bridge-Token": self.token,
        }

    def push_payload(self, payload):
        req = urllib.request.Request(
            self.endpoint,
            data=json.dumps(payload).encode("utf-8"),
            headers=self._headers(),
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def push_pos_order(self, bill_no, customer_name, gross_amount, payment_mode="upi_qr", upi_discount_pct=1):
        return self.push_payload({
            "type": "pos_order",
            "bill_no": bill_no,
            "customer_name": customer_name,
            "gross_amount": str(gross_amount),
            "payment_mode": payment_mode,
            "upi_discount_pct": str(upi_discount_pct),
        })

    def push_service_ticket(self, ticket_no, client_name, equipment_or_amc, engineer_name="", status="scheduled"):
        return self.push_payload({
            "type": "service_ticket",
            "ticket_no": ticket_no,
            "client_name": client_name,
            "equipment_or_amc": equipment_or_amc,
            "engineer_name": engineer_name,
            "status": status,
        })

    def push_sales_order(self, order_no, customer, item_code, qty, delivery_date, fabric_route="route_a"):
        return self.push_payload({
            "type": "sales_order",
            "order_no": order_no,
            "customer": customer,
            "item_code": item_code,
            "qty": qty,
            "delivery_date": delivery_date,
            "fabric_route": fabric_route,
        })

    def pull_erp_snapshot(self):
        req = urllib.request.Request(self.endpoint, headers=self._headers(), method="GET")
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def provision_erp_company(
        self, name, code, industry_mode="apparel_textile",
        gstin="", brovex_org_id="", owner_email="",
        is_manufacturer=False, is_trader=True, is_service_provider=False,
    ):
        return self.push_payload({
            "type": "provision_company",
            "name": name,
            "code": code,
            "industry_mode": industry_mode,
            "gstin": (gstin or "").strip().upper(),
            "brovex_org_id": str(brovex_org_id or ""),
            "owner_email": (owner_email or "").strip().lower(),
            "is_manufacturer": bool(is_manufacturer),
            "is_trader": bool(is_trader),
            "is_service_provider": bool(is_service_provider),
        })

    def sync_if_adopted(self, erp_enabled, company_id, payload):
        if not (erp_enabled and company_id):
            return {"ok": True, "skipped": True, "reason": "ERP not adopted"}
        data = dict(payload)
        data["company_id"] = company_id
        return self.push_payload(data)

    def migrate_seller_basic_erp_to_full(
        self, name, code, industry_mode="apparel_textile",
        sales_orders=None, pos_orders=None, service_tickets=None, stock_lots=None
    ):
        prov = self.provision_erp_company(name, code, industry_mode=industry_mode)
        if not prov.get("ok"):
            return prov
        return self.push_payload({
            "type": "bulk_initial_sync",
            "company_id": prov["company_id"],
            "sales_orders": sales_orders or [],
            "pos_orders": pos_orders or [],
            "service_tickets": service_tickets or [],
            "stock_lots": stock_lots or [],
        })

    def delete_erp_company(self, brovex_org_id="", code=""):
        return self.push_payload({
            "type": "delete_company",
            "brovex_org_id": str(brovex_org_id or ""),
            "code": (code or "").strip().upper()[:16],
        })


    def build_sso_iframe_url(self, user, next_path="/pipeline/pos/"):
        import base64
        import hashlib
        import hmac
        import time
        sp = getattr(user, "seller_profile", None)
        payload = {
            "email": getattr(user, "email", "") or getattr(user, "username", ""),
            "brovex_org_id": str(getattr(user, "id", "") or ""),
            "name": (getattr(sp, "store_name", "") if sp else "") or getattr(user, "username", "") or "Seller Store",
            "gstin": (getattr(sp, "gstin", "") if sp else "") or "",
            "next": next_path,
            "ts": int(time.time()),
        }
        p_b64 = base64.urlsafe_b64encode(json.dumps(payload).encode("utf-8")).decode("utf-8").rstrip("=")
        sig = hmac.new(self.token.encode("utf-8"), p_b64.encode("utf-8"), hashlib.sha256).hexdigest()
        return f"{self.base_url}/sso/brovex/?p={p_b64}&sig={sig}"


BrovexERPBridge = BrovexErpBridge
