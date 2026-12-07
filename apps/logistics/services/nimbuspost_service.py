import json, os, urllib.request, uuid
from django.core.cache import cache
from apps.logistics.logistics_partners.models.partner_profile import LogisticsPartnerProfile
from apps.logistics.services.logistics_portal_service import LogisticsPortalService

class NimbusPostService:
    BASE = "https://api.nimbuspost.com/v1"
    @staticmethod
    def get_token() -> str:
        tok = os.environ.get("NIMBUSPOST_API_TOKEN", "").strip() or cache.get("nimbus_jwt_token", "")
        if tok: return tok
        em, pw = os.environ.get("NIMBUSPOST_EMAIL", "").strip(), os.environ.get("NIMBUSPOST_PASSWORD", "").strip()
        if not (em and pw): return ""
        req = urllib.request.Request(f"{NimbusPostService.BASE}/users/login", data=json.dumps({"email": em, "password": pw}).encode(), headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=15) as r:
            res = json.loads(r.read().decode())
        tok = res.get("data", "")
        if tok: cache.set("nimbus_jwt_token", tok, 43200)
        return tok
    @staticmethod
    def check_serviceability(origin_pin: str, dest_pin: str, weight_grams: int = 500, cod: bool = False, order_amount: float = 0) -> dict:
        tok = NimbusPostService.get_token()
        if not tok:
            return {"demo_mode": True, "serviceable": True, "couriers": [{"id": 1, "name": "Delhivery Surface (Demo)", "freight_charges": 58, "edd": "3-4 Days"}, {"id": 2, "name": "Xpressbees Air (Demo)", "freight_charges": 74, "edd": "2-3 Days"}]}
        pl = json.dumps({"origin": origin_pin, "destination": dest_pin, "payment_type": "cod" if cod else "prepaid", "order_amount": order_amount, "weight": max(50, int(weight_grams or 500))}).encode()
        req = urllib.request.Request(f"{NimbusPostService.BASE}/courier/serviceability", data=pl, headers={"Content-Type": "application/json", "Authorization": f"Bearer {tok}"}, method="POST")
        with urllib.request.urlopen(req, timeout=15) as r: return json.loads(r.read().decode())
    @staticmethod
    def create_shipment_awb(order_id: str, partner_name: str = "NimbusPost Express", origin_pin: str = "641001", dest_pin: str = "600001", weight_grams: int = 500) -> dict:
        partner, _ = LogisticsPartnerProfile.objects.get_or_create(partner_name=partner_name, defaults={"is_active": True})
        awb = f"NMB-{uuid.uuid4().hex[:8].upper()}"
        tok = NimbusPostService.get_token()
        label_url = ""
        if tok:
            pl = json.dumps({"order_number": str(order_id), "payment_type": "prepaid", "order_amount": 500, "package_weight": max(50, int(weight_grams or 500)), "pickup": {"pincode": origin_pin}, "consignee": {"pincode": dest_pin}}).encode()
            req = urllib.request.Request(f"{NimbusPostService.BASE}/shipments", data=pl, headers={"Content-Type": "application/json", "Authorization": f"Bearer {tok}"}, method="POST")
            with urllib.request.urlopen(req, timeout=15) as r:
                d = json.loads(r.read().decode()).get("data", {})
                awb = d.get("awb_number") or awb
                label_url = d.get("label") or ""
        shp = LogisticsPortalService.create_shipment_and_notify(order_id, partner.pk, awb)
        return {"shipment": shp, "awb": awb, "label_url": label_url, "demo_mode": not bool(tok)}
