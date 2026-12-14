import json
from django.test import TestCase
from apps.users.sellers.models.seller_profile import SellerProfile


class ErpSellerSyncApiTest(TestCase):
    def test_upsert_edit_and_delete_seller_from_erp(self):
        headers = {"HTTP_X_BROVEX_BRIDGE_TOKEN": "brovex-erp-bridge-2026"}
        r1 = self.client.post(
            "/api/v1/systems/erp-seller-sync/",
            data=json.dumps({
                "action": "upsert",
                "brovex_org_id": "99001",
                "owner_email": "erpsync99@brovex.in",
                "name": "ERP Synced Seller",
                "gstin": "33AABCE9900A1Z2",
            }),
            content_type="application/json",
            **headers,
        )
        self.assertEqual(r1.status_code, 200)
        self.assertTrue(r1.json()["ok"])
        sp = SellerProfile.objects.get(gstin="33AABCE9900A1Z2")
        self.assertEqual(sp.store_name, "ERP Synced Seller")

        # Edit
        r2 = self.client.post(
            "/api/v1/systems/erp-seller-sync/",
            data=json.dumps({
                "action": "upsert",
                "brovex_org_id": str(sp.user_id),
                "name": "ERP Synced Seller Updated",
                "gstin": "33AABCE9900A1Z2",
            }),
            content_type="application/json",
            **headers,
        )
        self.assertEqual(r2.status_code, 200)
        sp.refresh_from_db()
        self.assertEqual(sp.store_name, "ERP Synced Seller Updated")

        # Delete
        r3 = self.client.post(
            "/api/v1/systems/erp-seller-sync/",
            data=json.dumps({
                "action": "delete",
                "brovex_org_id": str(sp.user_id),
            }),
            content_type="application/json",
            **headers,
        )
        self.assertEqual(r3.status_code, 200)
        self.assertTrue(r3.json()["deleted"])
        self.assertFalse(SellerProfile.objects.filter(pk=sp.pk).exists())
