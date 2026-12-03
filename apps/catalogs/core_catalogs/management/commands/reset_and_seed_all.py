



import base64
import json
from datetime import date, timedelta
from decimal import Decimal

from django.apps import apps
from django.contrib.auth import get_user_model
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.db import models, transaction
from django.utils import timezone
from django.utils.text import slugify

TINY_PNG_BYTES = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
)


def get_marketplace_model(model_name):
    for app_config in apps.get_app_configs():
        if "catalogs" in app_config.name or "professional_network" in app_config.name:
            for model in app_config.get_models():
                if model.__name__ == model_name:
                    return model
    raise LookupError(f"Model {model_name} not found in catalogs or professional_network")


def pick_choice(model, field_name, preferred_values):
    field = model._meta.get_field(field_name)
    choices = getattr(field, "choices", None) or []
    if not choices:
        return preferred_values[0]
    valid_keys = [c[0] for c in choices]
    for pref in preferred_values:
        if pref in valid_keys:
            return pref
        for key in valid_keys:
            if str(pref).lower() in str(key).lower():
                return key
    return valid_keys[0]


def format_field_value(model, field_name, value):
    field = model._meta.get_field(field_name)
    internal_type = field.get_internal_type()
    if isinstance(field, models.FileField):
        if not value:
            return None
        filename = f"{slugify(str(value))[:40] or 'media'}.png"
        return ContentFile(TINY_PNG_BYTES, name=filename)
    if internal_type == "JSONField":
        return value
    if isinstance(value, (list, dict)):
        return json.dumps(value)
    return value


def safe_create(model, **kwargs):
    valid_fields = {f.name for f in model._meta.get_fields() if not f.auto_created or f.concrete}
    cleaned = {}
    for k, v in kwargs.items():
        if k in valid_fields:
            cleaned[k] = format_field_value(model, k, v)
    return model.objects.create(**cleaned)


class Command(BaseCommand):
    help = "Wipe all existing catalogues and services, then re-seed with split categories/subcategories, simple names, attributes, variants, and all sub-apps."

    def add_arguments(self, parser):
        parser.add_argument(
            "--confirm-wipe",
            action="store_true",
            help="Required flag to confirm deleting all existing catalogue and service records.",
        )

    def _get_or_create_seed_users(self):
        User = get_user_model()
        users = list(User.objects.filter(is_active=True).order_by("id"))

        def find_by_role(role_names):
            for u in users:
                role_val = str(getattr(u, "role", getattr(u, "user_type", ""))).lower()
                if any(r in role_val for r in role_names):
                    return u
            return None

        superuser = next((u for u in users if u.is_superuser), None) or (users[0] if users else None)
        merchant = find_by_role(["merchant"]) or superuser
        seller = find_by_role(["seller"]) or superuser
        member = find_by_role(["member", "buyer", "customer"]) or superuser

        if not superuser:
            superuser = User.objects.create_superuser(
                username="seed_admin",
                email="admin@gronexo.local",
                password="SeedUser@12345",
            )
            merchant = seller = member = superuser

        return {
            "superuser": superuser,
            "merchant": merchant,
            "seller": seller,
            "member": member,
        }

    def handle(self, *args, **options):
        if not options["confirm_wipe"]:
            self.stderr.write(
                self.style.ERROR("Aborted: Pass --confirm-wipe to proceed.")
            )
            return

        CategoryProfile = get_marketplace_model("CategoryProfile")
        AttributeProfile = get_marketplace_model("AttributeProfile")
        CatalogStatusProfile = get_marketplace_model("CatalogStatusProfile")
        SearchFilterProfile = get_marketplace_model("SearchFilterProfile")
        CoreCatalogProfile = get_marketplace_model("CoreCatalogProfile")
        CatalogVariantProfile = get_marketplace_model("CatalogVariantProfile")
        SpecificationProfile = get_marketplace_model("SpecificationProfile")
        CatalogMediaProfile = get_marketplace_model("CatalogMediaProfile")
        InventoryProfile = get_marketplace_model("InventoryProfile")
        PricingTierProfile = get_marketplace_model("PricingTierProfile")
        PricingExtraProfile = get_marketplace_model("PricingExtraProfile")
        BundleKitProfile = get_marketplace_model("BundleKitProfile")
        ReviewRatingProfile = get_marketplace_model("ReviewRatingProfile")
        CatalogWishlistProfile = get_marketplace_model("CatalogWishlistProfile")

        ServiceCategory = get_marketplace_model("ServiceCategory")
        ServiceAttribute = get_marketplace_model("ServiceAttribute")
        ServiceListing = get_marketplace_model("ServiceListing")
        ServiceVariationPlan = get_marketplace_model("ServiceVariationPlan")
        ProfessionalProfile = get_marketplace_model("ProfessionalProfile")
        ProfessionalMedia = get_marketplace_model("ProfessionalMedia")
        ProfessionalStory = get_marketplace_model("ProfessionalStory")
        ProfessionalEvent = get_marketplace_model("ProfessionalEvent")
        ProviderAvailability = get_marketplace_model("ProviderAvailability")
        ServiceRequest = get_marketplace_model("ServiceRequest")
        SkillEnquiry = get_marketplace_model("SkillEnquiry")
        SkillRating = get_marketplace_model("SkillRating")
        SearchLog = get_marketplace_model("SearchLog")

        actors = self._get_or_create_seed_users()

        with transaction.atomic():
            self.stdout.write("1. Wiping existing Professional Network records...")
            for model in [
                SkillRating,
                SkillEnquiry,
                ServiceRequest,
                SearchLog,
                ProviderAvailability,
                ProfessionalEvent,
                ProfessionalStory,
                ProfessionalMedia,
                ProfessionalProfile,
                ServiceVariationPlan,
                ServiceListing,
                ServiceAttribute,
                ServiceCategory,
            ]:
                deleted_count, _ = model.objects.all().delete()
                self.stdout.write(f"   Deleted {deleted_count} from {model.__name__}")

            self.stdout.write("2. Wiping existing Catalogue records (all 14 sub-apps)...")
            for model in [
                CatalogWishlistProfile,
                ReviewRatingProfile,
                BundleKitProfile,
                PricingExtraProfile,
                PricingTierProfile,
                InventoryProfile,
                CatalogMediaProfile,
                SpecificationProfile,
                CatalogVariantProfile,
                CoreCatalogProfile,
                AttributeProfile,
                CategoryProfile,
                CatalogStatusProfile,
                SearchFilterProfile,
            ]:
                deleted_count, _ = model.objects.all().delete()
                self.stdout.write(f"   Deleted {deleted_count} from {model.__name__}")

            self.stdout.write("3. Seeding Statuses, Search Filters, Categories & Subcategories...")
            for s_name, s_code, s_desc, is_def in [
                ("Active", "active", "Live for ordering", True),
                ("Draft", "draft", "Pending review", False),
                ("Out of Stock", "out_of_stock", "Temporarily unavailable", False),
                ("Archived", "archived", "Discontinued catalogue", False),
            ]:
                safe_create(
                    CatalogStatusProfile,
                    status_name=s_name,
                    status_code=s_code,
                    description=s_desc,
                    is_default=is_def,
                )

            for f_name, f_key, f_type in [
                ("Category", "category", "select"),
                ("Channel", "trade_channel", "select"),
                ("Price", "base_price", "range"),
                ("Delivery", "delivery_scope", "select"),
                ("Brand", "brand_name", "text"),
                ("Rating", "rating_score", "range"),
            ]:
                safe_create(
                    SearchFilterProfile,
                    filter_name=f_name,
                    filter_key=f_key,
                    filter_type=pick_choice(SearchFilterProfile, "filter_type", [f_type, "text"]),
                    is_active=True,
                )

            cat_electrical = safe_create(
                CategoryProfile,
                name="Electricals",
                slug="electricals",
                parent=None,
                google_taxonomy_id="222",
                description="Power backup and electrical hardware.",
                is_active=True,
            )
            cat_packaging = safe_create(
                CategoryProfile,
                name="Packaging",
                slug="packaging",
                parent=None,
                google_taxonomy_id="5181",
                description="Boxes, tapes, and dispatch supplies.",
                is_active=True,
            )
            cat_appliances = safe_create(
                CategoryProfile,
                name="Appliances",
                slug="appliances",
                parent=None,
                google_taxonomy_id="604",
                description="Home and office smart appliances.",
                is_active=True,
            )
            cat_tools = safe_create(
                CategoryProfile,
                name="Tools",
                slug="tools",
                parent=None,
                google_taxonomy_id="1167",
                description="Hand and power tools.",
                is_active=True,
            )

            sub_inverters = safe_create(
                CategoryProfile,
                name="Inverters",
                slug="inverters",
                parent=cat_electrical,
                google_taxonomy_id="222",
                description="Pure sine wave inverters and UPS.",
                is_active=True,
            )
            sub_boxes = safe_create(
                CategoryProfile,
                name="Carton Boxes",
                slug="carton-boxes",
                parent=cat_packaging,
                google_taxonomy_id="5181",
                description="Corrugated shipping boxes.",
                is_active=True,
            )
            sub_purifiers = safe_create(
                CategoryProfile,
                name="Air Purifiers",
                slug="air-purifiers",
                parent=cat_appliances,
                google_taxonomy_id="604",
                description="HEPA air purifiers.",
                is_active=True,
            )
            sub_drills = safe_create(
                CategoryProfile,
                name="Power Drills",
                slug="power-drills",
                parent=cat_tools,
                google_taxonomy_id="1167",
                description="Cordless and corded drills.",
                is_active=True,
            )

            self.stdout.write("4. Seeding Subcategory Attributes...")
            attr_specs = [
                ("Color", "color", sub_inverters, "text", "select", ["Black", "Grey", "White"], "", True, True, True),
                ("Capacity", "capacity", sub_inverters, "text", "select", ["1 kVA", "2 kVA", "5 kVA"], "kVA", True, True, True),
                ("Warranty", "warranty", sub_inverters, "text", "select", ["1 Year", "2 Years"], "Years", False, True, False),
                ("Box Size", "box_size", sub_boxes, "text", "select", ["12x10x8 in", "16x12x10 in", "20x16x14 in"], "in", True, True, True),
                ("Ply Grade", "ply_grade", sub_boxes, "text", "select", ["3-Ply", "5-Ply", "7-Ply"], "Ply", True, True, True),
                ("Finish", "finish", sub_purifiers, "text", "select", ["White", "Grey", "Silver"], "", True, True, True),
                ("Voltage", "voltage", sub_drills, "text", "select", ["18V", "21V"], "V", True, True, True),
                ("Chuck", "chuck", sub_drills, "text", "select", ["10 mm", "13 mm"], "mm", True, True, False),
            ]
            for name, code, cat, dtype, itype, opts, unit, is_var, is_filt, is_req in attr_specs:
                safe_create(
                    AttributeProfile,
                    name=name,
                    code=code,
                    category=cat,
                    data_type=pick_choice(AttributeProfile, "data_type", [dtype, "string", "text"]),
                    input_type=pick_choice(AttributeProfile, "input_type", [itype, "dropdown", "text"]),
                    options=opts,
                    unit=unit,
                    is_variant_axis=is_var,
                    is_filterable=is_filt,
                    is_required=is_req,
                )

            self.stdout.write("5. Seeding Simple Catalogues + Variants + All Sub-Apps...")
            catalog_seed_data = [
                {
                    "owner": actors["merchant"],
                    "category": sub_inverters,
                    "name": "VoltGuard Inverter",
                    "sku": "CAT-INV-001",
                    "brand_name": "VoltGuard",
                    "trade_channel": "b2b",
                    "mrp_price": Decimal("18500.00"),
                    "base_price": Decimal("14200.00"),
                    "moq": 5,
                    "max_oq": 500,
                    "hsn": "85044090",
                    "gst": Decimal("18.00"),
                    "unit": "Unit",
                    "transport_included": True,
                    "delivery_scope": "all_india",
                    "delivery_locations": ["All India"],
                    "variants": [
                        ("1 kVA - Black", "CAT-INV-001-1K", {"Capacity": "1 kVA", "Color": "Black"}, 5, Decimal("0.00"), 120),
                        ("2 kVA - Grey", "CAT-INV-001-2K", {"Capacity": "2 kVA", "Color": "Grey"}, 3, Decimal("4500.00"), 85),
                        ("5 kVA - White", "CAT-INV-001-5K", {"Capacity": "5 kVA", "Color": "White"}, 2, Decimal("12000.00"), 40),
                    ],
                    "specs": [
                        ("Power", "Waveform", "Pure Sine Wave", 1),
                        ("Power", "Input Range", "90V - 290V AC", 2),
                        ("Safety", "Protection", "Overload Cutoff", 3),
                    ],
                },
                {
                    "owner": actors["merchant"],
                    "category": sub_boxes,
                    "name": "PackPro Carton Box",
                    "sku": "CAT-BOX-002",
                    "brand_name": "PackPro",
                    "trade_channel": "b2b",
                    "mrp_price": Decimal("4200.00"),
                    "base_price": Decimal("3150.00"),
                    "moq": 10,
                    "max_oq": 2000,
                    "hsn": "48191010",
                    "gst": Decimal("18.00"),
                    "unit": "Pack of 50",
                    "transport_included": False,
                    "delivery_scope": "state",
                    "delivery_locations": ["Tamil Nadu", "Coimbatore", "Chennai"],
                    "variants": [
                        ("12x10x8 in - 3-Ply", "CAT-BOX-002-3P", {"Box Size": "12x10x8 in", "Ply Grade": "3-Ply"}, 10, Decimal("0.00"), 400),
                        ("16x12x10 in - 5-Ply", "CAT-BOX-002-5P", {"Box Size": "16x12x10 in", "Ply Grade": "5-Ply"}, 10, Decimal("850.00"), 320),
                        ("20x16x14 in - 7-Ply", "CAT-BOX-002-7P", {"Box Size": "20x16x14 in", "Ply Grade": "7-Ply"}, 5, Decimal("1650.00"), 180),
                    ],
                    "specs": [
                        ("Material", "Paper", "180 GSM Kraft", 1),
                        ("Strength", "Bursting", "14 kg/cm2", 2),
                    ],
                },
                {
                    "owner": actors["seller"],
                    "category": sub_purifiers,
                    "name": "AeroPure Air Purifier",
                    "sku": "CAT-AIR-003",
                    "brand_name": "AeroPure",
                    "trade_channel": "b2c",
                    "mrp_price": Decimal("14999.00"),
                    "base_price": Decimal("11499.00"),
                    "moq": 1,
                    "max_oq": 50,
                    "hsn": "84213990",
                    "gst": Decimal("18.00"),
                    "unit": "Unit",
                    "transport_included": True,
                    "delivery_scope": "all_india",
                    "delivery_locations": ["All India"],
                    "variants": [
                        ("White - Standard", "CAT-AIR-003-WHT", {"Finish": "White"}, 1, Decimal("0.00"), 95),
                        ("Grey - WiFi", "CAT-AIR-003-GRY", {"Finish": "Grey"}, 1, Decimal("1500.00"), 60),
                        ("Silver - UV Pro", "CAT-AIR-003-SLV", {"Finish": "Silver"}, 1, Decimal("2800.00"), 35),
                    ],
                    "specs": [
                        ("Filter", "Grade", "True HEPA H13", 1),
                        ("Area", "Coverage", "520 sq. ft.", 2),
                        ("Performance", "CADR", "400 m3/h", 3),
                    ],
                },
                {
                    "owner": actors["seller"],
                    "category": sub_drills,
                    "name": "TorqueMax Cordless Drill",
                    "sku": "CAT-DRL-004",
                    "brand_name": "TorqueMax",
                    "trade_channel": "b2c",
                    "mrp_price": Decimal("8999.00"),
                    "base_price": Decimal("6799.00"),
                    "moq": 1,
                    "max_oq": 100,
                    "hsn": "84672100",
                    "gst": Decimal("18.00"),
                    "unit": "Kit",
                    "transport_included": True,
                    "delivery_scope": "multi_district",
                    "delivery_locations": ["Coimbatore", "Erode", "Salem"],
                    "variants": [
                        ("18V - 10 mm", "CAT-DRL-004-18V", {"Voltage": "18V", "Chuck": "10 mm"}, 1, Decimal("0.00"), 75),
                        ("21V - 13 mm", "CAT-DRL-004-21V", {"Voltage": "21V", "Chuck": "13 mm"}, 1, Decimal("1400.00"), 50),
                    ],
                    "specs": [
                        ("Motor", "Type", "Brushless", 1),
                        ("Battery", "Pack", "2 x 2.0Ah Li-Ion", 2),
                        ("Torque", "Max", "65 Nm", 3),
                    ],
                },
            ]

            created_catalogues = []
            for item in catalog_seed_data:
                cat_obj = safe_create(
                    CoreCatalogProfile,
                    owner=item["owner"],
                    category=item["category"],
                    name=item["name"],
                    slug=slugify(item["name"]),
                    sku=item["sku"],
                    brand_name=item["brand_name"],
                    description=f"{item['name']} ({item['trade_channel'].upper()} catalogue) with multi-variant options.",
                    key_features=[
                        "Verified Marketplace Quality",
                        "GST Invoice Included",
                        "Fast Dispatch",
                    ],
                    in_box_contents=[
                        "Main Unit",
                        "Warranty Card",
                        "User Manual",
                    ],
                    warranty_summary="12 Months Standard Warranty",
                    return_policy="7 Days Replacement",
                    country_of_origin="India",
                    certifications="ISO 9001:2015",
                    lead_time_days=3,
                    sample_available=(item["trade_channel"] == "b2b"),
                    search_tags=f"{item['brand_name']}, {item['category'].name}, {item['trade_channel']}",
                    hsn_sac_code=item["hsn"],
                    gst_percentage=item["gst"],
                    unit=item["unit"],
                    mrp_price=item["mrp_price"],
                    base_price=item["base_price"],
                    min_order_quantity=item["moq"],
                    max_order_quantity=item["max_oq"],
                    transport_included=item["transport_included"],
                    delivery_scope=pick_choice(CoreCatalogProfile, "delivery_scope", [item["delivery_scope"], "all_india"]),
                    delivery_locations=item["delivery_locations"],
                    trade_channel=pick_choice(CoreCatalogProfile, "trade_channel", [item["trade_channel"]]),
                    approval_status=pick_choice(CoreCatalogProfile, "approval_status", ["approved", "active"]),
                    is_active=True,
                )
                created_catalogues.append(cat_obj)

                for v_name, v_sku, v_attrs, v_moq, v_adj, v_stock in item["variants"]:
                    safe_create(
                        CatalogVariantProfile,
                        catalogue=cat_obj,
                        variant_name=v_name,
                        sku=v_sku,
                        gtin_barcode=f"890{abs(hash(v_sku)) % 10000000000:010d}",
                        attributes_json=v_attrs,
                        b2b_moq=v_moq,
                        price_adjustment=v_adj,
                        stock_quantity=v_stock,
                        is_active=True,
                    )

                for s_grp, s_key, s_val, s_ord in item["specs"]:
                    safe_create(
                        SpecificationProfile,
                        catalogue=cat_obj,
                        spec_group=s_grp,
                        spec_key=s_key,
                        spec_value=s_val,
                        display_order=s_ord,
                    )

                for idx_m, label in enumerate(["Front", "Side", "Box"], start=1):
                    safe_create(
                        CatalogMediaProfile,
                        catalogue=cat_obj,
                        media_type=pick_choice(CatalogMediaProfile, "media_type", ["image", "photo"]),
                        media_url=f"https://placehold.co/800x600/0f172a/f8fafc?text={slugify(item['name'])}+{idx_m}",
                        alt_text=f"{item['name']} - {label}",
                        is_primary=(idx_m == 1),
                        display_order=idx_m,
                    )

                safe_create(
                    InventoryProfile,
                    owner=item["owner"],
                    catalogue=cat_obj,
                    sku=item["sku"],
                    stock_quantity=sum(v[5] for v in item["variants"]),
                    reserved_quantity=5,
                    low_stock_threshold=15,
                    warehouse_location="Coimbatore Hub",
                    is_in_stock=True,
                )

                for t_name, min_q, max_q, t_val in [
                    ("Standard", item["moq"], item["moq"] + 9, Decimal("0.00")),
                    ("Wholesale", item["moq"] + 10, item["moq"] + 49, Decimal("5.00")),
                    ("Bulk", item["moq"] + 50, item["max_oq"], Decimal("10.00")),
                ]:
                    safe_create(
                        PricingTierProfile,
                        catalogue=cat_obj,
                        tier_name=t_name,
                        min_quantity=min_q,
                        max_quantity=max_q,
                        adjustment_type=pick_choice(PricingTierProfile, "adjustment_type", ["percent", "percentage", "discount_percent"]),
                        tier_value=t_val,
                        is_active=True,
                    )

                safe_create(
                    PricingExtraProfile,
                    catalogue=cat_obj,
                    configured_by=actors["superuser"],
                    superuser_commission_mode=pick_choice(PricingExtraProfile, "superuser_commission_mode", ["percent", "percentage"]),
                    superuser_commission_value=Decimal("2.50"),
                    executive_commission_mode=pick_choice(PricingExtraProfile, "executive_commission_mode", ["percent", "percentage"]),
                    executive_commission_value=Decimal("1.50"),
                    seller_commission_mode=pick_choice(PricingExtraProfile, "seller_commission_mode", ["flat", "fixed"]),
                    seller_commission_value=Decimal("150.00"),
                    extra_handling_charge=Decimal("0.00") if item["transport_included"] else Decimal("120.00"),
                    estimated_delivery_charge=Decimal("0.00") if item["transport_included"] else Decimal("250.00"),
                    is_active=True,
                )

                safe_create(
                    ReviewRatingProfile,
                    catalogue=cat_obj,
                    reviewer=actors["member"],
                    product_sku=item["sku"],
                    reviewer_name=(actors["member"].get_full_name() or "").strip() or getattr(actors["member"], "username", None) or getattr(actors["member"], "email", None) or "Verified Buyer",
                    rating_score=5,
                    comment=f"Great quality and quick delivery for {item['name']}.",
                    is_approved=True,
                )

                safe_create(
                    CatalogWishlistProfile,
                    user=actors["member"],
                    catalogue=cat_obj,
                    user_identifier=getattr(actors["member"], "username", None) or getattr(actors["member"], "email", None) or str(actors["member"].pk),
                    product_sku=item["sku"],
                    notes="Saved for next order",
                )

            b2b_bundle = safe_create(
                BundleKitProfile,
                owner=actors["merchant"],
                bundle_name="B2B Power & Packing Kit",
                bundle_sku="BND-B2B-001",
                description="VoltGuard Inverter + PackPro Carton Box bundle.",
                bundle_price=Decimal("16500.00"),
                is_active=True,
            )
            b2b_bundle.catalogues.add(created_catalogues[0], created_catalogues[1])

            b2c_bundle = safe_create(
                BundleKitProfile,
                owner=actors["seller"],
                bundle_name="Home & Workshop Kit",
                bundle_sku="BND-B2C-002",
                description="AeroPure Air Purifier + TorqueMax Cordless Drill bundle.",
                bundle_price=Decimal("17200.00"),
                is_active=True,
            )
            b2c_bundle.catalogues.add(created_catalogues[2], created_catalogues[3])

            self.stdout.write("6. Seeding Service Categories, Subcategories, Attributes, Listings & Plans...")
            svc_parent_elec = safe_create(
                ServiceCategory,
                name="Electrical",
                parent=None,
                google_business_category="Electrician",
                sac_code="995461",
                is_active=True,
            )
            svc_parent_it = safe_create(
                ServiceCategory,
                name="IT & Cloud",
                parent=None,
                google_business_category="Software Company",
                sac_code="998314",
                is_active=True,
            )
            svc_parent_acc = safe_create(
                ServiceCategory,
                name="Accounting",
                parent=None,
                google_business_category="Accounting Firm",
                sac_code="998222",
                is_active=True,
            )

            svc_sub_inverter = safe_create(
                ServiceCategory,
                name="Inverter & Wiring",
                parent=svc_parent_elec,
                google_business_category="Electrician",
                sac_code="995461",
                is_active=True,
            )
            svc_sub_django = safe_create(
                ServiceCategory,
                name="Django & DevOps",
                parent=svc_parent_it,
                google_business_category="Software Company",
                sac_code="998314",
                is_active=True,
            )
            svc_sub_gst = safe_create(
                ServiceCategory,
                name="GST Filing",
                parent=svc_parent_acc,
                google_business_category="Accounting Firm",
                sac_code="998222",
                is_active=True,
            )

            for s_cat, attr_titles in [
                (svc_sub_inverter, ["Site Visit", "Safety Check", "Emergency SLA"]),
                (svc_sub_django, ["Tech Stack", "SSL & Backup", "Code Handover"]),
                (svc_sub_gst, ["Filing Cycle", "CA Review", "Audit Help"]),
            ]:
                for t in attr_titles:
                    safe_create(ServiceAttribute, category=s_cat, title=t)

            svc_listings = [
                (
                    svc_sub_inverter,
                    "Inverter Setup & Load Audit",
                    "Office and warehouse inverter installation and earthing check.",
                    [
                        ("Basic", "Single-phase load check", Decimal("999.00"), "2 Hours"),
                        ("Standard", "Full inverter setup + earthing", Decimal("3499.00"), "1 Day"),
                        ("Annual AMC", "Quarterly maintenance for 1 year", Decimal("11999.00"), "12 Months"),
                    ],
                ),
                (
                    svc_sub_django,
                    "Django Cloud Deployment",
                    "Django, PostgreSQL, Redis, and Nginx production setup.",
                    [
                        ("Audit", "Server security & speed check", Decimal("2499.00"), "4 Hours"),
                        ("Deploy", "Full Gunicorn + Nginx + SSL setup", Decimal("9999.00"), "2 Days"),
                        ("Monthly", "Monitoring, backups & updates", Decimal("19999.00"), "1 Month"),
                    ],
                ),
                (
                    svc_sub_gst,
                    "Monthly GST Filing",
                    "GSTR-1, GSTR-3B, and e-invoicing compliance online.",
                    [
                        ("Basic", "Up to 50 invoices/month", Decimal("1499.00"), "Monthly"),
                        ("Growth", "Up to 250 invoices + ITC check", Decimal("3999.00"), "Monthly"),
                        ("Annual", "Full year GST + annual return", Decimal("29999.00"), "12 Months"),
                    ],
                ),
            ]

            for s_cat, l_title, l_desc, plans in svc_listings:
                listing = safe_create(
                    ServiceListing,
                    title=l_title,
                    category=s_cat,
                    description=l_desc,
                )
                for p_name, p_desc, p_price, p_dur in plans:
                    safe_create(
                        ServiceVariationPlan,
                        service=listing,
                        plan_name=p_name,
                        description=p_desc,
                        price=p_price,
                        estimated_duration=p_dur,
                    )

            self.stdout.write("7. Seeding Verified Professionals, Availability, Media, Stories, Events & Ratings...")
            prof_elec = safe_create(
                ProfessionalProfile,
                user=actors["merchant"],
                service_category=svc_sub_inverter,
                skill_title="Electrical & Inverter Specialist",
                hsn_service_code="995461",
                description="10 years experience in commercial wiring, inverter setup, and load audits.",
                experience_years=10,
                starting_fee=Decimal("999.00"),
                city="Coimbatore",
                pincode="641001",
                delivery_scope=pick_choice(ProfessionalProfile, "delivery_scope", ["multi_district", "state", "district"]),
                delivery_locations=["Coimbatore", "Tiruppur", "Erode"],
                approval_status=pick_choice(ProfessionalProfile, "approval_status", ["approved", "active"]),
                service_inclusions=["Site load check", "Earthing test", "Digital report"],
                service_exclusions=["Civil trenching", "Extra spare parts"],
                service_packages=[
                    {"name": "Basic", "price": 999, "duration": "2 Hours"},
                    {"name": "Standard", "price": 3499, "duration": "1 Day"},
                ],
                service_warranty="90 Days Work Warranty",
                response_sla="2 Hours",
                is_verified=True,
            )

            prof_it = safe_create(
                ProfessionalProfile,
                user=actors["seller"],
                service_category=svc_sub_django,
                skill_title="Django & Cloud Engineer",
                hsn_service_code="998314",
                description="Remote Django deployment, PostgreSQL tuning, and automated backups.",
                experience_years=8,
                starting_fee=Decimal("2499.00"),
                city="Coimbatore",
                pincode="641014",
                delivery_scope=pick_choice(ProfessionalProfile, "delivery_scope", ["online", "all_india"]),
                delivery_locations=["Online", "All India"],
                approval_status=pick_choice(ProfessionalProfile, "approval_status", ["approved", "active"]),
                service_inclusions=["SSL & Nginx setup", "Auto DB backup", "Handover guide"],
                service_exclusions=["Cloud hosting fees"],
                service_packages=[
                    {"name": "Audit", "price": 2499, "duration": "4 Hours"},
                    {"name": "Deploy", "price": 9999, "duration": "2 Days"},
                ],
                service_warranty="30 Days Bug-Fix Support",
                response_sla="1 Hour",
                is_verified=True,
            )

            for prof in [prof_elec, prof_it]:
                safe_create(
                    ProviderAvailability,
                    profile=prof,
                    is_available=True,
                    is_on_leave=False,
                    working_hours={
                        "Mon-Fri": "09:00 AM - 07:00 PM",
                        "Sat": "10:00 AM - 04:00 PM",
                        "Sun": "Closed",
                    },
                )
                safe_create(
                    ProfessionalMedia,
                    profile=prof,
                    media_type=pick_choice(ProfessionalMedia, "media_type", ["image", "photo"]),
                    file=f"{prof.skill_title}-sample",
                    caption=f"Work sample - {prof.skill_title}",
                )
                safe_create(
                    ProfessionalStory,
                    profile=prof,
                    title=f"{prof.city} Project Story",
                    content="Completed on time with full safety and quality checks.",
                    cover_image=f"{prof.skill_title}-story",
                )
                safe_create(
                    ProfessionalEvent,
                    profile=prof,
                    event_name=f"{prof.service_category.name} Q&A",
                    description="Live consultation session for buyers.",
                    event_date=timezone.now() + timedelta(days=7),
                    location="Online & Coimbatore",
                    banner=f"{prof.skill_title}-event",
                    is_active=True,
                )

            safe_create(
                ServiceRequest,
                client=actors["member"],
                professional=prof_elec,
                description="Need inverter setup and load audit for office.",
                status=pick_choice(ServiceRequest, "status", ["open", "pending", "accepted"]),
                budget=Decimal("4000.00"),
            )

            enq = safe_create(
                SkillEnquiry,
                sender=actors["member"],
                provider_profile=prof_elec,
                message="Need quote for inverter setup this week.",
                quoted_price=Decimal("3499.00"),
                provider_reply="Available Friday morning. Includes earthing test.",
                replied_at=timezone.now(),
                booking_date=date.today() + timedelta(days=2),
                booking_slot="10:00 AM - 01:00 PM",
                booking_status=pick_choice(SkillEnquiry, "booking_status", ["completed", "confirmed", "accepted"]),
                is_completed=True,
            )

            safe_create(
                SkillRating,
                enquiry=enq,
                customer=actors["member"],
                provider_profile=prof_elec,
                stars=5,
                feedback="Clean work and on-time completion.",
            )

            safe_create(
                SearchLog,
                user=actors["member"],
                query_text="Inverter Setup",
                location_text="Coimbatore",
            )

        self.stdout.write(
            self.style.SUCCESS(
                "Successfully wiped old data and seeded split Categories/Subcategories, all 14 Catalogue sub-apps, and all Professional Network sub-apps."
            )
        )

