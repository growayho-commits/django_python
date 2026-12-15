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

    def test_upsert_edit_and_delete_catalog_from_erp(self):
        from apps.catalogs.core_catalogs.models.core_catalog_models import CoreCatalogProfile
        headers = {"HTTP_X_BROVEX_BRIDGE_TOKEN": "brovex-erp-bridge-2026"}
        r1 = self.client.post(
            "/api/v1/systems/erp-catalog-sync/",
            data=json.dumps({
                "action": "upsert",
                "sku": "ERP-SKU-901",
                "name": "ERP Synced Kurta",
                "unit_price": 899,
                "gst_pct": 5,
                "hsn_code": "6204",
            }),
            content_type="application/json",
            **headers,
        )
        self.assertEqual(r1.status_code, 200)
        cat = CoreCatalogProfile.objects.get(sku="ERP-SKU-901")
        self.assertEqual(cat.name, "ERP Synced Kurta")
        self.assertEqual(float(cat.base_price), 899.0)

        r_del = self.client.post(
            "/api/v1/systems/erp-catalog-sync/",
            data=json.dumps({"action": "delete", "brovex_catalog_id": str(cat.id)}),
            content_type="application/json",
            **headers,
        )
        self.assertEqual(r_del.status_code, 200)
        self.assertTrue(r_del.json()["deleted"])
        self.assertFalse(CoreCatalogProfile.objects.filter(pk=cat.pk).exists())

    def test_walkin_new_member_goes_to_seller_referred_line(self):
        from django.contrib.auth import get_user_model
        from apps.users.members.models.member_profile import MemberProfile
        from apps.users.sellers.models.seller_profile import SellerProfile
        U = get_user_model()
        seller_u = U.objects.create_user(email="pos_seller_ref@brovex.in", password="Password123!")
        SellerProfile.objects.create(user=seller_u, store_name="POS Ref Store")
        headers = {"HTTP_X_BROVEX_BRIDGE_TOKEN": "brovex-erp-bridge-2026"}

        r1 = self.client.post(
            "/api/v1/systems/erp-member-sync/",
            data=json.dumps({"brovex_org_id": str(seller_u.id), "name": "Karthik Walkin", "phone": "9876543210"}),
            content_type="application/json",
            **headers,
        )
        self.assertEqual(r1.status_code, 200)
        d1 = r1.json()
        self.assertTrue(d1["ok"])
        self.assertTrue(d1["created"])
        self.assertTrue(d1["referred"])

        mp = MemberProfile.objects.get(user__phone_number="9876543210")
        self.assertEqual(mp.referred_by_id, seller_u.id)
        self.assertEqual(mp.assigned_seller.user_id, seller_u.id)

        rg = self.client.get(f"/api/v1/systems/erp-member-sync/?brovex_org_id={seller_u.id}", **headers)
        self.assertEqual(rg.status_code, 200)
        self.assertTrue(any(m["phone"] == "9876543210" for m in rg.json()["members"]))

    def test_build_sso_iframe_url(self):
        from django.contrib.auth import get_user_model
        from apps.common.brovex_erp_bridge import BrovexErpBridge
        u = get_user_model().objects.create_user(email="sso_test_u@brovex.in", password="Password123!")
        url = BrovexErpBridge().build_sso_iframe_url(u, "/pipeline/pos/")
        self.assertIn("/sso/brovex/?p=", url)
        self.assertIn("&sig=", url)
