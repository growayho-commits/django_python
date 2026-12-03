import io, json, os, time, urllib.parse, urllib.request
from decimal import Decimal
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.utils.text import slugify
from PIL import Image, ImageEnhance, ImageOps

from apps.catalogs.core_catalogs.models import CoreCatalogProfile
from apps.marketing_leads.orders.models.order_profile import OrderProfile
from apps.professional_network.profiles.models import ProfessionalProfile

CategoryProfile = CoreCatalogProfile._meta.get_field("category").related_model
MediaModel = CoreCatalogProfile._meta.get_field("medias").related_model
SpecModel = CoreCatalogProfile._meta.get_field("specifications").related_model
ReviewModel = CoreCatalogProfile._meta.get_field("reviews").related_model
ServiceCategory = ProfessionalProfile._meta.get_field("service_category").related_model
ProfMedia = ProfessionalProfile._meta.get_field("galleries").related_model
ProfAvail = ProfessionalProfile._meta.get_field("availability").related_model


def fetch_openverse(query):
    hdr = {"User-Agent": "GronexoBot/1.0 (https://gronexo.duckdns.org)"}
    url = (
        "https://api.openverse.org/v1/images/?q="
        + urllib.parse.quote(query)
        + "&page_size=8&format=json"
    )
    data = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=hdr), timeout=15).read().decode())
    for r in data.get("results", []):
        img_u = r.get("url")
        if not img_u:
            continue
        try:
            raw = urllib.request.urlopen(urllib.request.Request(img_u, headers=hdr), timeout=15).read()
            im = Image.open(io.BytesIO(raw)).convert("RGB")
            if im.width >= 400 and im.height >= 300:
                return im
        except Exception:
            continue
    return None


class Command(BaseCommand):
    help = "Wipe old catalogues/services and freshly seed with matching categories and Openverse photos."

    def add_arguments(self, parser):
        parser.add_argument("--fetch-photos", action="store_true")

    def handle(self, *args, **options):
        User = get_user_model()
        su = User.objects.filter(is_superuser=True).first()
        merchant = User.objects.filter(email="merchant@gmail.com").first() or su
        seller = User.objects.filter(email="seller@gmail.com").first() or su

        OrderProfile.objects.all().delete()
        CoreCatalogProfile.objects.all().delete()
        ProfessionalProfile.objects.all().delete()

        catalogues_data = [
            ("b2b", merchant, "Textiles & Fabrics", "MRC-YARN-001", "Organic Cotton Yarn Cone - 40s Combed", "Groway Textiles", "5205", "5.00", "490.00", "385.00", 10, "Coimbatore 40s combed organic cotton yarn cones for high-speed knitting.", "cotton yarn spools", [("Grade", "40s Combed"), ("Material", "100% Organic Cotton"), ("Weight", "1.5 Kg Cone")]),
            ("b2b", merchant, "Solar & Power Equipment", "MRC-SOLAR-002", "5kW Hybrid Solar Inverter Unit", "VoltEdge Energy", "8504", "12.00", "58000.00", "46500.00", 1, "Pure sine-wave MPPT hybrid solar inverter with smart grid sync.", "solar power inverter panels", [("Capacity", "5 kW MPPT"), ("Efficiency", "97.6%"), ("Warranty", "5 Years")]),
            ("b2b", merchant, "Textiles & Fabrics", "MRC-FABRIC-003", "220 GSM Bio-Washed Pique Roll", "Tiruppur Mills", "6006", "5.00", "420.00", "310.00", 20, "Pre-shrunk bio-washed 220 GSM cotton pique fabric roll for polo manufacturing.", "cotton fabric textile roll", [("GSM", "220 GSM"), ("Width", "60 Inches"), ("Finish", "Bio-Washed")]),
            ("b2b", merchant, "Packaging & Shipping Supplies", "MRC-PACK-004", "5-Ply Corrugated Shipping Boxes (Pack of 50)", "PackPro India", "4819", "18.00", "2400.00", "1750.00", 2, "Heavy-duty kraft 5-ply e-commerce shipping cartons with high burst strength.", "cardboard shipping boxes", [("Ply", "5-Ply Kraft"), ("Dimensions", "14x10x8 Inches"), ("Pack Size", "50 Boxes")]),
            ("b2b", merchant, "Industrial Machinery & Tools", "MRC-DRILL-005", "Brushless Industrial Hammer Drill 20V", "TorqueMaster", "8467", "18.00", "6999.00", "5199.00", 1, "Heavy-duty brushless rotary hammer drill with dual lithium-ion batteries.", "cordless power drill", [("Motor", "20V Brushless"), ("Torque", "65 Nm"), ("Battery", "2 x 4.0Ah Li-Ion")]),
            ("b2c", seller, "Apparel & Fashion", "SLR-POLO-001", "Premium 100% Cotton Polo T-Shirt (Navy)", "LoomCraft", "6105", "5.00", "999.00", "599.00", 1, "Breathable 220 GSM combed cotton pique polo with collar ribbing.", "navy polo t-shirt", [("Fabric", "100% Cotton"), ("Fit", "Regular Tailored"), ("Care", "Machine Wash")]),
            ("b2c", seller, "Apparel & Fashion", "SLR-KURTI-002", "Jaipur Pure Cotton Block-Print Kurti Set", "Jaipur Threads", "6204", "5.00", "1899.00", "1149.00", 1, "Hand-block printed breathable cotton straight kurti with matching dupatta.", "indian ethnic kurti dress", [("Fabric", "Pure Mul Cotton"), ("Pattern", "Hand Block Print"), ("Set", "Kurti + Pant + Dupatta")]),
            ("b2c", seller, "Electronics & Audio", "SLR-EARBUD-003", "ProPods ANC Wireless Earbuds", "SonicPulse", "8518", "18.00", "3499.00", "1899.00", 1, "Active Noise Cancellation earbuds with 40-hour charging case and Type-C fast charge.", "wireless earbuds headphones", [("ANC", "38dB Hybrid"), ("Battery", "40 Hours Total"), ("Bluetooth", "v5.3")]),
            ("b2c", seller, "Home & Kitchen Appliances", "SLR-MIXER-004", "Heavy Duty 750W Copper Mixer Grinder", "ChefPro", "8509", "18.00", "4599.00", "2999.00", 1, "High-torque 750W copper motor mixer grinder with 3 stainless steel jars.", "kitchen blender mixer", [("Motor", "750W Pure Copper"), ("Jars", "3 SS Jars"), ("Speed", "3 Speed + Pulse")]),
            ("b2c", seller, "Organic Food & Gourmet", "SLR-HONEY-005", "Wild Forest Raw Honey (1 Kg)", "Nilgiri Naturals", "0409", "5.00", "699.00", "499.00", 1, "Unprocessed raw multiflora forest honey harvested ethically from Nilgiris.", "honey glass jar", [("Origin", "Nilgiris Forest"), ("Purity", "100% Unprocessed"), ("Net Weight", "1 Kg Glass Jar")]),
            ("b2c", seller, "Footwear & Sports", "SLR-SHOES-006", "AeroRun Breathable Sports Shoes", "StrideMax", "6404", "12.00", "2499.00", "1399.00", 1, "Featherlight EVA-cushioned running shoes with breathable engineered knit upper.", "running sports shoes", [("Sole", "EVA Cushioned"), ("Upper", "Breathable Mesh"), ("Weight", "235g")]),
        ]

        os.makedirs("media/catalogues/photos", exist_ok=True)
        for ch, owner, cat_name, sku, name, brand, hsn, gst, mrp, base, moq, desc, img_q, specs in catalogues_data:
            cat_obj, _ = CategoryProfile.objects.get_or_create(slug=slugify(cat_name), defaults={"name": cat_name, "is_active": True})
            c = CoreCatalogProfile.objects.create(
                owner=owner, category=cat_obj, name=name, slug=slugify(f"{sku}-{name}")[:180], sku=sku,
                brand_name=brand, description=desc,
                key_features=f"- Genuine {brand} quality assurance\n- GST invoice (HSN {hsn})\n- Pan-India tracked dispatch",
                in_box_contents=f"1 x {name}, Warranty & User Guide",
                warranty_summary="1 Year Brand Warranty" if ch == "b2c" else "Manufacturer Commercial Warranty",
                return_policy="7 Days Easy Replacement", country_of_origin="India",
                hsn_sac_code=hsn, gst_percentage=Decimal(gst), mrp_price=Decimal(mrp), base_price=Decimal(base),
                min_order_quantity=moq, transport_included=True, delivery_scope="all_india",
                trade_channel=ch, approval_status="approved", is_active=True,
            )
            for idx, (sk, sv) in enumerate(specs, start=1):
                SpecModel.objects.create(catalogue=c, spec_group="Specifications", spec_key=sk, spec_value=sv, display_order=idx)
            ReviewModel.objects.create(catalogue=c, reviewer=su, reviewer_name="Verified Buyer", rating_score=5, comment="Excellent royal finish and prompt delivery!", is_approved=True)

            slug_sku = sku.lower()
            if options["fetch_photos"]:
                im = fetch_openverse(img_q)
                if im:
                    im.thumbnail((900, 750))
                    w, h = im.size
                    im.save(f"media/catalogues/photos/{slug_sku}_deg0.jpg", "JPEG", quality=92)
                    im.crop((int(w*0.08), int(h*0.08), int(w*0.92), int(h*0.92))).resize((w, h)).save(f"media/catalogues/photos/{slug_sku}_deg90.jpg", "JPEG", quality=90)
                    ImageOps.mirror(im).save(f"media/catalogues/photos/{slug_sku}_deg180.jpg", "JPEG", quality=90)
                    ImageEnhance.Contrast(ImageOps.mirror(im.crop((int(w*0.05), int(h*0.05), int(w*0.95), int(h*0.95))).resize((w, h)))).enhance(1.06).save(f"media/catalogues/photos/{slug_sku}_deg270.jpg", "JPEG", quality=90)
                    self.stdout.write(f"CAT_PHOTO_OK: {slug_sku}")
                time.sleep(0.35)
            for idx, deg in enumerate(["deg0", "deg90", "deg180", "deg270"], start=1):
                MediaModel.objects.create(catalogue=c, media_type="image", media_url=f"/media/catalogues/photos/{slug_sku}_{deg}.jpg", alt_text=name, is_primary=(idx == 1), display_order=idx)

        services_data = [
            ("Textile & Apparel Sourcing", "9983", "Industrial Textile & Apparel Sourcing Consultant", "1499.00", "Coimbatore", 8, "End-to-end yarn, fabric & garment factory sourcing across Tiruppur and Coimbatore.", "textile factory loom"),
            ("Solar & Electrical Engineering", "9987", "Commercial Electrical & Solar Maintenance Expert", "999.00", "Chennai", 6, "Rooftop solar audit, inverter servicing and industrial LT panel maintenance.", "solar panel installation"),
            ("GST, Tax & MSME Compliance", "9982", "GST & MSME Business Compliance Filing", "599.00", "Bengaluru", 7, "Monthly GST filing, Udyam MSME registration and Pvt Ltd compliance advisory.", "accounting office desk"),
            ("Industrial CNC & Machinery", "9987", "CNC & Industrial Machinery Maintenance", "1799.00", "Coimbatore", 10, "Preventive calibration, spindle alignment and breakdown support for CNC shops.", "cnc milling machine"),
            ("Product & 360 Photography", "9983", "E-Commerce Product & 360 Photography", "1299.00", "Mumbai", 5, "Studio-lit white-background product shoots and 360-degree marketplace spins.", "camera photography studio"),
            ("Pan-India Logistics & Cold Chain", "9965", "Cold Chain & Pan-India Logistics Partner", "899.00", "Hyderabad", 9, "Temperature-controlled and B2B palletized freight across 18,000+ pin codes.", "cargo delivery truck"),
            ("Fashion Pattern & Tech-Pack", "9983", "Custom Apparel Pattern & Tech-Pack Design", "1800.00", "Tiruppur", 6, "CAD grading, measurement specs and production-ready garment tech-packs.", "fashion design studio"),
            ("Commercial Water & RO Systems", "9987", "RO & Commercial Water Plant Servicing", "750.00", "Madurai", 8, "Membrane replacement, TDS calibration and AMC for commercial RO plants.", "water treatment plant"),
            ("Digital Marketing & Ads", "9983", "Digital Marketing & Marketplace Ad Setup", "1499.00", "Bengaluru", 5, "Performance ads, SEO catalogue optimization and marketplace ROAS scaling.", "digital marketing laptop"),
            ("Packaging & Die-Cut Design", "9983", "Packaging Design & Die-Cut Box Engineering", "950.00", "Chennai", 5, "Custom structural box dielines, luxury unboxing and print-ready artwork.", "packaging cardboard box"),
        ]

        os.makedirs("media/services/galleries", exist_ok=True)
        for idx, (cat_name, sac, title, fee, city, exp, desc, img_q) in enumerate(services_data, start=1):
            sc, _ = ServiceCategory.objects.get_or_create(name=cat_name, defaults={"sac_code": sac, "is_active": True})
            prof = ProfessionalProfile.objects.create(
                user=merchant if idx % 2 else seller,
                service_category=sc, skill_title=title, hsn_service_code=sac,
                description=desc, experience_years=exp, starting_fee=Decimal(fee),
                city=city, pincode="641001", delivery_scope="all_india",
                approval_status="approved", is_verified=True,
                service_warranty="30-Day Service Warranty", response_sla="Replies within 15 mins",
                service_inclusions=["On-site / Remote Expert Consultation", "Detailed Deliverable Report", "GST Tax Invoice"],
                service_exclusions=["Third-party spare parts / Govt statutory fees"],
                service_packages=[
                    {"name": "Basic", "price": str(fee), "desc": "Initial assessment & consultation"},
                    {"name": "Standard", "price": str(int(float(fee)*2)), "desc": "Full execution & compliance report"},
                    {"name": "Enterprise", "price": str(int(float(fee)*3.5)), "desc": "Priority SLA + ongoing support"},
                ],
            )
            ProfAvail.objects.create(profile=prof, is_available=True, working_hours="9:00 AM - 7:00 PM")
            rel = f"services/galleries/svc_{idx}.jpg"
            if options["fetch_photos"]:
                im = fetch_openverse(img_q)
                if im:
                    im.thumbnail((900, 600))
                    im.save(os.path.join("media", rel), "JPEG", quality=92)
                    self.stdout.write(f"SVC_PHOTO_OK: {idx}")
                time.sleep(0.35)
            ProfMedia.objects.create(profile=prof, media_type="image", file=rel, caption=title[:120])

        call_command("seed_demo_data")
        self.stdout.write(self.style.SUCCESS("FRESH_SEED_COMPLETE"))
