import json
from django.contrib.auth import get_user_model
from django.test import Client, TestCase


class NativeBrovexERPTest(TestCase):
    def setUp(self):
        U = get_user_model()
        self.user = U.objects.create_user(username="normal_user_erp", email="user_erp@brovex.in", password="pw")
        self.client = Client()
        self.client.force_login(self.user)

    def test_all_users_native_erp_and_pos_bom_gst_flow(self):
        # 1. Normal user (no SellerProfile) can open native ERP workspace
        r = self.client.get("/api/v1/finances/portal/erp/")
        self.assertEqual(r.status_code, 200)
        self.assertNotContains(r, "erp.brovex.in")

        # 2. Set Regular GST profile
        r = self.client.post(
            "/api/v1/finances/erp/profile/",
            data=json.dumps({"business_name": "Kovai Textiles", "gstin": "33ABCDE1234F1Z5", "tax_regime": "REGULAR"}),
            content_type="application/json",
        )
        self.assertEqual(r.status_code, 200)

        # 3. Create raw & finished item + BOM + produce
        raw = self.client.post("/api/v1/finances/erp/items/", data=json.dumps({"name": "Cotton Yarn", "purchase_price": 100, "stock_qty": 20}), content_type="application/json").json()
        fin = self.client.post("/api/v1/finances/erp/items/", data=json.dumps({"name": "Cotton Shirt", "sale_price": 500, "gst_rate": 5, "stock_qty": 0}), content_type="application/json").json()
        self.client.post("/api/v1/finances/erp/bom/", data=json.dumps({"finished_item_id": fin["id"], "raw_item_id": raw["id"], "qty_required": 2}), content_type="application/json")
        prod = self.client.post("/api/v1/finances/erp/bom/", data=json.dumps({"action": "produce", "finished_item_id": fin["id"], "qty": 3}), content_type="application/json").json()
        self.assertEqual(prod["new_stock"], 3.0)

        # 4. Post POS bill (Regular GST 5% -> 2.5% CGST + 2.5% SGST) + Print receipt
        bill = self.client.post(
            "/api/v1/finances/erp/pos/bills/",
            data=json.dumps({"status": "POSTED", "payment_mode": "UPI", "items": [{"item_id": fin["id"], "name": "Cotton Shirt", "qty": 1, "price": 500, "gst_rate": 5}]}),
            content_type="application/json",
        ).json()
        self.assertTrue(bill["ok"])
        self.assertEqual(bill["bill_title"], "TAX INVOICE")
        self.assertEqual(bill["grand_total"], 525.0)
        pr = self.client.get(bill["print_url"])
        self.assertEqual(pr.status_code, 200)

        # 5. Purchase ITC + Bank Rec CSV + Khata + GSTR summary
        self.client.post("/api/v1/finances/erp/purchases/", data=json.dumps({"vendor_name": "Mill", "vendor_gstin": "33ZZZZZ1234F1Z5", "taxable_amount": 200, "gst_rate": 5}), content_type="application/json")
        rec = self.client.post("/api/v1/finances/erp/bank-rec/", data=json.dumps({"csv_text": "2026-12-15,UPI Sale,525.00,0"}), content_type="application/json").json()
        self.assertEqual(rec["matched"], 1)
        gst = self.client.get("/api/v1/finances/erp/gst/summary/").json()
        self.assertEqual(gst["gstr1"]["b2c_total"], 525.0)
        self.assertEqual(gst["gstr3b"]["input_itc"]["cgst"], 5.0)

        # 6. Switch to NON_GST -> 0% tax + BILL OF SUPPLY / RETAIL BILL
        self.client.post("/api/v1/finances/erp/profile/", data=json.dumps({"tax_regime": "NON_GST"}), content_type="application/json")
        bill2 = self.client.post("/api/v1/finances/erp/pos/bills/", data=json.dumps({"status": "POSTED", "items": [{"name": "Item", "qty": 1, "price": 100, "gst_rate": 18}]}), content_type="application/json").json()
        self.assertEqual(bill2["bill_title"], "BILL OF SUPPLY / RETAIL BILL")
        self.assertEqual(bill2["grand_total"], 100.0)
