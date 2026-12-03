import io, json, os, shutil, time, urllib.parse, urllib.request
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

GLB_BASE = "https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Assets/main/Models"
GLB_MAP = {
    "shoes": f"{GLB_BASE}/MaterialsVariantsShoe/glTF-Binary/MaterialsVariantsShoe.glb",
    "camera": f"{GLB_BASE}/AntiqueCamera/glTF-Binary/AntiqueCamera.glb",
    "bottle": f"{GLB_BASE}/WaterBottle/glTF-Binary/WaterBottle.glb",
    "lantern": f"{GLB_BASE}/Lantern/glTF-Binary/Lantern.glb",
    "chair": f"{GLB_BASE}/SheenChair/glTF-Binary/SheenChair.glb",
    "glasses": f"{GLB_BASE}/SunglassesKhronos/glTF-Binary/SunglassesKhronos.glb",
    "helmet": f"{GLB_BASE}/DamagedHelmet/glTF-Binary/DamagedHelmet.glb",
}


def fetch_hifi_photo(query):
    hdr = {"User-Agent": "GronexoBot/1.0 (https://gronexo.duckdns.org)"}
    for extra in ("&category=photograph&size=large", "&category=photograph", ""):
        url = (
            "https://api.openverse.org/v1/images/?q="
            + urllib.parse.quote(query)
            + extra
            + "&page_size=10&format=json"
        )
        try:
            data = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=hdr), timeout=15).read().decode())
        except Exception:
            continue
        for r in data.get("results", []):
            img_u = r.get("url")
            if not img_u:
                continue
            try:
                raw = urllib.request.urlopen(urllib.request.Request(img_u, headers=hdr), timeout=15).read()
                im = Image.open(io.BytesIO(raw)).convert("RGB")
                if im.width >= 600 and im.height >= 400:
                    return im
            except Exception:
                continue
    return None


def download_glb(key, out_path):
    url = GLB_MAP.get(key)
    if not url or os.path.exists(out_path):
        return os.path.exists(out_path)
    try:
        raw = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "GronexoBot/1.0"}), timeout=25).read()
        if len(raw) > 10000:
            with open(out_path, "wb") as f:
                f.write(raw)
            return True
    except Exception:
        pass
    return False


class Command(BaseCommand):
    help = "Wipe old catalogues/services and freshly seed every Major Category with Hi-Fi photos and 3D GLB models."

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
        if options["fetch_photos"]:
            for d in ("media/catalogues", "media/services"):
                shutil.rmtree(d, ignore_errors=True)

        # Every Major Category covered (min 1 each)
        catalogues_data = [
            ("b2b", merchant, "Electricals", "MRC-ELEC-001", "Smart LED Industrial High-Bay Luminaire 150W", "LumiCore", "9405", "18.00", "4800.00", "3450.00", 5, "Die-cast aluminum 150W IP65 industrial LED lighting fixture.", "modern architectural lighting lamp", "lantern", [("Power", "150W LED"), ("Protection", "IP65 Waterproof"), ("Warranty", "3 Years")]),
            ("b2b", merchant, "Packaging", "MRC-PACK-001", "Royal Matte Rigid Gift & Product Boxes (Set of 25)", "PackPro India", "4819", "18.00", "3200.00", "2250.00", 2, "Premium rigid magnetic-flap packaging boxes for luxury retail.", "luxury gift box packaging", None, [("Board", "1200 GSM Rigid"), ("Finish", "Matte Laminated"), ("Pack", "25 Units")]),
            ("b2c", seller, "Appliances", "SLR-APPL-001", "AeroPure HEPA-13 Smart Air Purifier", "PureAir", "8421", "18.00", "14999.00", "9899.00", 1, "True HEPA-13 medical-grade purifier with real-time AQI display.", "modern home air purifier", "bottle", [("Filter", "True HEPA-13"), ("Coverage", "550 Sq. Ft."), ("Noise", "22 dB Whisper")]),
            ("b2b", merchant, "Tools", "MRC-TOOL-001", "Titanium Pro 108-Piece Mechanic Socket & Wrench Kit", "TorqueMaster", "8206", "18.00", "5999.00", "4199.00", 1, "Chrome-vanadium precision ratchet and socket toolkit in hard case.", "mechanic tools wrench set", "helmet", [("Alloy", "Cr-V Steel"), ("Pieces", "108 Pcs"), ("Case", "Molded ABS")]),
            ("b2b", merchant, "Textiles & Fabrics", "MRC-TEXT-001", "Royal Combed Mercerized Cotton Fabric Roll (50m)", "Tiruppur Mills", "5208", "5.00", "18500.00", "14200.00", 1, "Lustrous mercerized 100% cotton suiting & shirting fabric roll.", "luxury textile fabric roll", "chair", [("GSM", "210 GSM"), ("Width", "58 Inches"), ("Length", "50 Meters")]),
            ("b2b", merchant, "Solar & Power Equipment", "MRC-SOLR-001", "5kW Hybrid MPPT Solar Inverter & Lithium System", "VoltEdge Energy", "8504", "12.00", "58000.00", "46500.00", 1, "High-efficiency 5kW hybrid solar inverter with smart Wi-Fi monitoring.", "solar panels clean energy", "lantern", [("Capacity", "5 kW MPPT"), ("Efficiency", "97.6%"), ("Warranty", "5 Years")]),
            ("b2b", merchant, "Packaging & Shipping Supplies", "MRC-SHIP-001", "Heavy-Duty 5-Ply Kraft Shipping Cartons (Pack of 50)", "PackPro India", "4819", "18.00", "2400.00", "1750.00", 2, "Export-grade 5-ply corrugated shipping boxes for safe fulfillment.", "cardboard shipping boxes", None, [("Ply", "5-Ply Kraft"), ("Size", "14x10x8 In"), ("Quantity", "50 Cartons")]),
            ("b2b", merchant, "Industrial Machinery & Tools", "MRC-MACH-001", "Brushless 20V Industrial Rotary Hammer Drill", "TorqueMaster", "8467", "18.00", "7499.00", "5499.00", 1, "Heavy-duty brushless rotary hammer drill with dual 4.0Ah Li-Ion batteries.", "power drill workshop", "helmet", [("Motor", "20V Brushless"), ("Torque", "65 Nm"), ("Battery", "2 x 4.0Ah")]),
            ("b2c", seller, "Apparel & Fashion", "SLR-FASH-001", "Royal Tailored Navy Cotton Polo & Eyewear Edit", "LoomCraft", "6105", "5.00", "1999.00", "1199.00", 1, "Mercerized Supima cotton polo crafted for all-day breathable comfort.", "mens fashion polo shirt", "glasses", [("Fabric", "100% Supima Cotton"), ("Fit", "Tailored Royal"), ("Care", "Gentle Wash")]),
            ("b2c", seller, "Electronics & Audio", "SLR-ELEC-001", "ProPods Studio ANC Wireless Audio & Camera Kit", "SonicPulse", "8518", "18.00", "4999.00", "2799.00", 1, "Studio-grade wireless audio with 38dB hybrid active noise cancellation.", "wireless headphones studio", "camera", [("ANC", "38dB Hybrid"), ("Battery", "40 Hours"), ("Bluetooth", "v5.3")]),
            ("b2c", seller, "Home & Kitchen Appliances", "SLR-HOME-001", "ChefPro Copper 750W Kitchen Mixer & Insulated Flask", "ChefPro", "8509", "18.00", "4599.00", "2999.00", 1, "Pure copper 750W motor mixer grinder with 3 stainless steel jars.", "modern kitchen blender", "bottle", [("Motor", "750W Copper"), ("Jars", "3 SS Jars"), ("Speed", "3 Speed + Pulse")]),
            ("b2c", seller, "Organic Food & Gourmet", "SLR-FOOD-001", "Nilgiri Wild Forest Raw Honey (1 Kg Glass Jar)", "Nilgiri Naturals", "0409", "5.00", "799.00", "549.00", 1, "Single-origin unprocessed raw forest honey harvested in the Nilgiris.", "golden honey glass jar", "bottle", [("Origin", "Nilgiris Forest"), ("Purity", "100% Raw"), ("Pack", "1 Kg Glass Jar")]),
            ("b2c", seller, "Footwear & Sports", "SLR-SHOE-001", "AeroRun Carbon-Plate Breathable Running Shoes", "StrideMax", "6404", "12.00", "3499.00", "1899.00", 1, "Ultra-lightweight cushioned running sneakers with 3D knit upper.", "running shoes product", "shoes", [("Sole", "EVA + Carbon"), ("Upper", "3D Knit Mesh"), ("Weight", "230g")]),
        ]

        os.makedirs("media/catalogues/photos", exist_ok=True)
        os.makedirs("media/catalogues/3d", exist_ok=True)
        for ch, owner, cat_name, sku, name, brand, hsn, gst, mrp, base, moq, desc, img_q, glb_key, specs in catalogues_data:
            cat_obj = CategoryProfile.objects.filter(name__iexact=cat_name, parent__isnull=True).first()
            if not cat_obj:
                cat_obj = CategoryProfile.objects.create(name=cat_name, slug=slugify(cat_name), is_active=True)
            c = CoreCatalogProfile.objects.create(
                owner=owner, category=cat_obj, name=name, slug=slugify(f"{sku}-{name}")[:180], sku=sku,
                brand_name=brand, description=desc,
                key_features=f"- Flagship {brand} royal finish\n- Verified GST invoice (HSN {hsn})\n- Pan-India insured dispatch",
                in_box_contents=f"1 x {name}, Authenticity Card & User Guide",
                warranty_summary="1 Year Brand Warranty" if ch == "b2c" else "Commercial Manufacturer Warranty",
                return_policy="7 Days Easy Replacement", country_of_origin="India",
                hsn_sac_code=hsn, gst_percentage=Decimal(gst), mrp_price=Decimal(mrp), base_price=Decimal(base),
                min_order_quantity=moq, transport_included=True, delivery_scope="all_india",
                trade_channel=ch, approval_status="approved", is_active=True,
            )
            for idx, (sk, sv) in enumerate(specs, start=1):
                SpecModel.objects.create(catalogue=c, spec_group="Specifications", spec_key=sk, spec_value=sv, display_order=idx)
            ReviewModel.objects.create(catalogue=c, reviewer=su, reviewer_name="Verified Buyer", rating_score=5, comment="Royal build quality and super fast delivery!", is_approved=True)

            slug_sku = sku.lower()
            if options["fetch_photos"]:
                im = fetch_hifi_photo(img_q)
                if im:
                    im.thumbnail((1200, 900))
                    w, h = im.size
                    im.save(f"media/catalogues/photos/{slug_sku}_deg0.jpg", "JPEG", quality=94)
                    im.crop((int(w*0.08), int(h*0.08), int(w*0.92), int(h*0.92))).resize((w, h)).save(f"media/catalogues/photos/{slug_sku}_deg90.jpg", "JPEG", quality=92)
                    ImageOps.mirror(im).save(f"media/catalogues/photos/{slug_sku}_deg180.jpg", "JPEG", quality=92)
                    ImageEnhance.Contrast(ImageOps.mirror(im.crop((int(w*0.05), int(h*0.05), int(w*0.95), int(h*0.95))).resize((w, h)))).enhance(1.05).save(f"media/catalogues/photos/{slug_sku}_deg270.jpg", "JPEG", quality=92)
                    self.stdout.write(f"HIFI_CAT_OK: {slug_sku}")
                if glb_key:
                    glb_path = f"media/catalogues/3d/{glb_key}.glb"
                    if download_glb(glb_key, glb_path):
                        MediaModel.objects.create(catalogue=c, media_type="3d_model", media_url=f"/media/catalogues/3d/{glb_key}.glb", alt_text=f"{name} 3D", is_primary=False, display_order=0)
                        self.stdout.write(f"3D_GLB_OK: {slug_sku} -> {glb_key}.glb")
                time.sleep(0.3)
            elif glb_key and os.path.exists(f"media/catalogues/3d/{glb_key}.glb"):
                MediaModel.objects.create(catalogue=c, media_type="3d_model", media_url=f"/media/catalogues/3d/{glb_key}.glb", alt_text=f"{name} 3D", is_primary=False, display_order=0)

            for idx, deg in enumerate(["deg0", "deg90", "deg180", "deg270"], start=1):
                MediaModel.objects.create(catalogue=c, media_type="image", media_url=f"/media/catalogues/photos/{slug_sku}_{deg}.jpg", alt_text=name, is_primary=(idx == 1), display_order=idx)

        services_data = [
            ("Electrical", "9987", "Licensed Commercial & Industrial Electrical Contracting", "999.00", "Chennai", 8, "LT/HT panel installation, load balancing, and certified safety audits.", "electrical engineer panel"),
            ("IT & Cloud", "9983", "Enterprise Cloud Infrastructure & Django Automation", "2499.00", "Bengaluru", 9, "Zero-downtime cloud migration, SSL security, and automated backups.", "modern server room cloud"),
            ("Accounting", "9982", "Chartered Accounting, Bookkeeping & Audit Advisory", "1299.00", "Mumbai", 10, "Monthly ledger reconciliation, TDS returns, and balance sheet finalization.", "finance accounting office"),
            ("Textile & Apparel Sourcing", "9983", "Industrial Textile & Apparel Sourcing Consultant", "1499.00", "Coimbatore", 8, "End-to-end yarn, fabric & garment factory sourcing across Tiruppur.", "textile factory loom"),
            ("Solar & Electrical Engineering", "9987", "Commercial Rooftop Solar Engineering & AMC", "1199.00", "Chennai", 6, "Commercial solar design, net-metering approval, and inverter maintenance.", "solar panel engineer"),
            ("GST, Tax & MSME Compliance", "9982", "GST, Udyam MSME & Pvt Ltd Registration Desk", "599.00", "Bengaluru", 7, "Complete GST registration, monthly GSTR filing, and MCA incorporation.", "business legal document"),
            ("Industrial CNC & Machinery", "9987", "CNC & Industrial Machinery Calibration & AMC", "1799.00", "Coimbatore", 10, "Precision spindle alignment and preventive maintenance for CNC plants.", "cnc industrial machining"),
            ("Product & 360 Photography", "9983", "Royal Studio Product, 360 & 3D Asset Photography", "1499.00", "Mumbai", 6, "Luxury lighting shoots and interactive 360-degree e-commerce visuals.", "studio camera photography"),
            ("Pan-India Logistics & Cold Chain", "9965", "Cold Chain & Express Pan-India B2B Freight", "899.00", "Hyderabad", 9, "Insured palletized and temperature-controlled pan-India shipping.", "modern cargo logistics"),
            ("Fashion Pattern & Tech-Pack", "9983", "Custom Apparel CAD Pattern & Tech-Pack Studio", "1800.00", "Tiruppur", 6, "Production-ready garment grading, spec sheets, and sample development.", "fashion design studio"),
            ("Commercial Water & RO Systems", "9987", "Commercial RO Plant Installation & Servicing", "750.00", "Madurai", 8, "High-capacity RO membrane servicing, TDS calibration, and AMC.", "water treatment facility"),
            ("Digital Marketing & Ads", "9983", "Performance Marketing & Marketplace Growth", "1499.00", "Bengaluru", 5, "Targeted ad campaigns, SEO catalogue ranking, and ROAS optimization.", "digital marketing workspace"),
            ("Packaging & Die-Cut Design", "9983", "Luxury Structural Packaging & Die-Cut Engineering", "950.00", "Chennai", 5, "Custom box dielines, foil-stamp artwork, and unboxing design.", "luxury packaging design"),
        ]

        os.makedirs("media/services/galleries", exist_ok=True)
        for idx, (cat_name, sac, title, fee, city, exp, desc, img_q) in enumerate(services_data, start=1):
            sc = ServiceCategory.objects.filter(name__iexact=cat_name, parent__isnull=True).first()
            if not sc:
                sc = ServiceCategory.objects.create(name=cat_name, sac_code=sac, is_active=True)
            prof = ProfessionalProfile.objects.create(
                user=merchant if idx % 2 else seller,
                service_category=sc, skill_title=title, hsn_service_code=sac,
                description=desc, experience_years=exp, starting_fee=Decimal(fee),
                city=city, pincode="641001", delivery_scope="all_india",
                approval_status="approved", is_verified=True,
                service_warranty="30-Day Service Warranty", response_sla="Replies within 15 mins",
                service_inclusions=["Certified Specialist Consultation", "Detailed Deliverable Report", "GST Tax Invoice"],
                service_exclusions=["Third-party spare parts / Govt statutory fees"],
                service_packages=[
                    {"name": "Basic", "price": str(fee), "desc": "Initial assessment & consultation"},
                    {"name": "Standard", "price": str(int(float(fee)*2)), "desc": "Full execution & compliance report"},
                    {"name": "Enterprise", "price": str(int(float(fee)*3.5)), "desc": "Priority SLA + dedicated support"},
                ],
            )
            ProfAvail.objects.create(profile=prof, is_available=True, working_hours="9:00 AM - 7:00 PM")
            rel = f"services/galleries/svc_{idx}.jpg"
            if options["fetch_photos"]:
                im = fetch_hifi_photo(img_q)
                if im:
                    im.thumbnail((1200, 800))
                    im.save(os.path.join("media", rel), "JPEG", quality=94)
                    self.stdout.write(f"HIFI_SVC_OK: {idx}")
                time.sleep(0.3)
            ProfMedia.objects.create(profile=prof, media_type="image", file=rel, caption=title[:120])

        call_command("seed_demo_data")
        self.stdout.write(self.style.SUCCESS("ROYAL_FRESH_SEED_OK"))
