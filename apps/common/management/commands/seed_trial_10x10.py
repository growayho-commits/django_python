import io, json, os, time, urllib.parse, urllib.request
from decimal import Decimal
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils.text import slugify
from PIL import Image, ImageDraw, ImageEnhance, ImageOps

from apps.catalogs.core_catalogs.models import CoreCatalogProfile
from apps.catalogs.inventories.models.inventory_profile import InventoryProfile
from apps.professional_network.profiles.models import ProfessionalProfile
from apps.users.executives.models import ExecutiveProfile
from apps.users.members.models import MemberProfile
from apps.users.merchants.models import MerchantProfile
from apps.users.sellers.models import SellerProfile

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
    hdr = {"User-Agent": "BrovexBot/1.0 (https://brovex.in)"}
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


def make_studio_fallback(title):
    im = Image.new("RGB", (1200, 900), (24, 32, 64))
    draw = ImageDraw.Draw(im)
    for y in range(900):
        r = int(20 + (y / 900) * 35)
        g = int(30 + (y / 900) * 45)
        b = int(75 + (y / 900) * 80)
        draw.line([(0, y), (1200, y)], fill=(r, g, b))
    draw.rounded_rectangle([80, 120, 1120, 780], radius=36, outline=(129, 140, 248), width=4)
    draw.text((130, 380), title[:42], fill=(255, 255, 255))
    draw.text((130, 450), "BROVEX VERIFIED TRIAL ASSET", fill=(165, 180, 252))
    return im


def download_glb(key, out_path):
    url = GLB_MAP.get(key)
    if not url:
        return False
    if os.path.exists(out_path) and os.path.getsize(out_path) > 10000:
        return True
    try:
        raw = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "BrovexBot/1.0"}), timeout=25).read()
        if len(raw) > 10000:
            with open(out_path, "wb") as f:
                f.write(raw)
            return True
    except Exception:
        pass
    return False


def get_or_create_user(User, email, full_name, password):
    u = User.objects.filter(email__iexact=email).first()
    if not u:
        kwargs = {"email": email, "password": password}
        if User.USERNAME_FIELD != "email":
            kwargs[User.USERNAME_FIELD] = email
        if hasattr(User, "first_name"):
            kwargs["first_name"] = full_name.split()[0]
        if hasattr(User, "last_name"):
            kwargs["last_name"] = " ".join(full_name.split()[1:]) or "Trial"
        u = User.objects.create_user(**kwargs)
    else:
        u.set_password(password)
        u.save(update_fields=["password"])
    return u


def safe_profile_defaults(Model, preferred):
    valid = {f.name for f in Model._meta.fields}
    return {k: v for k, v in preferred.items() if k in valid}


class Command(BaseCommand):
    help = "Non-destructively seed 10 Merchants, 10 Sellers, 10 Executives, 10 Members, 10 HD+3D Catalogues, and 10 HD Services."

    def handle(self, *args, **options):
        User = get_user_model()
        pw = os.environ.get("TRIAL_SEED_PASSWORD", "Lakshmi@786789")
        su = User.objects.filter(is_superuser=True).first()

        merchants, sellers = [], []
        with transaction.atomic():
            for i in range(1, 11):
                mu = get_or_create_user(User, f"merchant{i}@brovex.in", f"Trial Merchant {i}", pw)
                MerchantProfile.objects.get_or_create(
                    user=mu,
                    defaults=safe_profile_defaults(MerchantProfile, {
                        "company_name": f"Brovex Trial Merchant {i} Pvt Ltd",
                        "business_name": f"Brovex Trial Merchant {i}",
                        "merchant_type": "distributor",
                        "is_verified": True,
                    }),
                )
                merchants.append(mu)

                su_u = get_or_create_user(User, f"seller{i}@brovex.in", f"Trial Seller {i}", pw)
                SellerProfile.objects.get_or_create(
                    user=su_u,
                    defaults=safe_profile_defaults(SellerProfile, {
                        "store_name": f"Brovex Trial Store {i}",
                        "seller_type": "retailer",
                        "is_verified": True,
                    }),
                )
                sellers.append(su_u)

                eu = get_or_create_user(User, f"exec{i}@brovex.in", f"Trial Executive {i}", pw)
                ExecutiveProfile.objects.get_or_create(
                    user=eu,
                    defaults=safe_profile_defaults(ExecutiveProfile, {
                        "executive_type": "staff_employee" if i <= 5 else "self_employed_support",
                        "is_active_agent": True,
                    }),
                )

                mbu = get_or_create_user(User, f"member{i}@brovex.in", f"Trial Member {i}", pw)
                MemberProfile.objects.get_or_create(
                    user=mbu,
                    defaults=safe_profile_defaults(MemberProfile, {
                        "member_tier": "premium" if i <= 3 else "standard",
                        "buyer_type": "individual",
                        "is_active_member": True,
                    }),
                )

        self.stdout.write("USERS_40_OK (10M + 10S + 10E + 10Mb)")

        catalogues_data = [
            ("b2c", sellers[0], "Footwear & Sports", "TRL-CAT-01", "AeroStride Pro Running Sneakers (3D Edition)", "AeroStride", "6404", "12.00", "3999.00", "2499.00", 1, "Lightweight breathable knit running sneakers with responsive sole.", "modern running sneakers", "shoes", [("Upper", "3D Knit Mesh"), ("Sole", "Dual-Density EVA"), ("Weight", "240g")]),
            ("b2c", sellers[1], "Electronics & Audio", "TRL-CAT-02", "OptiPro Retro Mirrorless Camera Kit", "OptiPro", "9006", "18.00", "24999.00", "18999.00", 1, "Classic metallic mirrorless camera kit with 35mm prime lens.", "vintage mirrorless camera", "camera", [("Sensor", "24.2 MP APS-C"), ("Lens", "35mm f/1.8"), ("Body", "Magnesium Alloy")]),
            ("b2c", sellers[2], "Home & Kitchen Appliances", "TRL-CAT-03", "HydroPeak Insulated Vacuum Flask 1L", "HydroPeak", "9617", "18.00", "1499.00", "899.00", 1, "Double-wall 304 stainless steel flask keeps drinks cold 24h.", "insulated stainless water bottle", "bottle", [("Capacity", "1000 ml"), ("Steel", "304 Food Grade"), ("Insulation", "24h Cold / 12h Hot")]),
            ("b2b", merchants[0], "Electricals", "TRL-CAT-04", "LumiCraft Heritage Brass & LED Lantern", "LumiCraft", "9405", "18.00", "4500.00", "3150.00", 2, "Weatherproof architectural LED lantern for commercial & patio use.", "brass outdoor lantern lamp", "lantern", [("Power", "24W Warm LED"), ("Rating", "IP65 Weatherproof"), ("Body", "Cast Brass")]),
            ("b2b", merchants[1], "Furniture & Decor", "TRL-CAT-05", "NordicSheen Velvet Lounge Accent Chair", "NordicSheen", "9401", "18.00", "14999.00", "10500.00", 1, "Ergonomic velvet-upholstered lounge chair with solid oak legs.", "modern velvet lounge chair", "chair", [("Upholstery", "Performance Velvet"), ("Frame", "Kiln-Dried Oak"), ("Load", "150 Kg")]),
            ("b2c", sellers[3], "Apparel & Fashion", "TRL-CAT-06", "Chronos Polarized Titanium Aviator Sunglasses", "Chronos", "9004", "18.00", "3499.00", "1999.00", 1, "UV400 polarized lenses mounted in ultra-lightweight titanium frame.", "polarized aviator sunglasses", "glasses", [("Lens", "UV400 Polarized"), ("Frame", "Beta Titanium"), ("Weight", "18g")]),
            ("b2b", merchants[2], "Industrial Machinery & Tools", "TRL-CAT-07", "TitanShield Carbon Safety & Tactical Helmet", "TitanShield", "6506", "18.00", "6499.00", "4499.00", 2, "High-impact composite safety helmet with anti-fog visor.", "industrial safety helmet", "helmet", [("Shell", "Carbon Composite"), ("Visor", "Anti-Fog Polycarb"), ("Cert", "IS 2925 / EN397")]),
            ("b2b", merchants[3], "Textiles & Fabrics", "TRL-CAT-08", "Tiruppur Royal 220 GSM Combed Pique Fabric", "Tiruppur Mills", "6006", "5.00", "19500.00", "15200.00", 1, "Bio-washed 220 GSM 100% combed cotton pique roll (50m) for polos.", "cotton pique textile fabric", "chair", [("GSM", "220 GSM"), ("Cotton", "100% Combed"), ("Pack", "50m Roll")]),
            ("b2c", sellers[4], "Footwear & Sports", "TRL-CAT-09", "UrbanTrail All-Weather Court Trainers", "UrbanTrail", "6403", "12.00", "4499.00", "2899.00", 1, "Cushioned everyday court trainers with anti-slip rubber outsole.", "white leather sneakers", "shoes", [("Outsole", "High-Grip Rubber"), ("Insole", "Memory Foam"), ("Sizes", "UK 6 - UK 11")]),
            ("b2b", merchants[4], "Solar & Power Equipment", "TRL-CAT-10", "VoltEdge Smart Solar Floodlight & LiFePO4 Pack", "VoltEdge", "9405", "12.00", "8999.00", "6499.00", 2, "Dusk-to-dawn commercial solar floodlight with LiFePO4 battery.", "solar flood light outdoor", "lantern", [("Battery", "LiFePO4 12Ah"), ("Runtime", "14 Hours"), ("Warranty", "3 Years")]),
        ]

        os.makedirs("media/catalogues/photos", exist_ok=True)
        os.makedirs("media/catalogues/3d", exist_ok=True)
        for ch, owner, cat_name, sku, name, brand, hsn, gst, mrp, base, moq, desc, img_q, glb_key, specs in catalogues_data:
            cat_obj, _ = CategoryProfile.objects.get_or_create(slug=slugify(cat_name), defaults={"name": cat_name, "is_active": True})
            c, _ = CoreCatalogProfile.objects.update_or_create(
                sku=sku,
                defaults={
                    "owner": owner, "category": cat_obj, "name": name, "slug": slugify(f"{sku}-{name}")[:180],
                    "brand_name": brand, "description": desc,
                    "key_features": [f"{brand} Studio Finish", f"GST Invoice Ready (HSN {hsn})", "Interactive 3D & 360 View", "Pan-India Insured Dispatch"],
                    "in_box_contents": f"1 x {name}, Warranty & User Guide",
                    "warranty_summary": "1 Year Brand Warranty" if ch == "b2c" else "Commercial Warranty",
                    "return_policy": "7 Days Replacement", "country_of_origin": "India",
                    "hsn_sac_code": hsn, "gst_percentage": Decimal(gst), "mrp_price": Decimal(mrp), "base_price": Decimal(base),
                    "min_order_quantity": moq, "transport_included": True, "delivery_scope": "all_india",
                    "trade_channel": ch, "approval_status": "approved", "is_active": True,
                },
            )
            InventoryProfile.objects.get_or_create(catalogue=c, defaults={"stock_quantity": 100})
            if not c.specifications.exists():
                for idx, (sk, sv) in enumerate(specs, start=1):
                    SpecModel.objects.create(catalogue=c, spec_group="Specifications", spec_key=sk, spec_value=sv, display_order=idx)
            if not c.reviews.exists() and su:
                ReviewModel.objects.create(catalogue=c, reviewer=su, reviewer_name="Verified Buyer", rating_score=5, comment="Awesome HD look & 3D preview!", is_approved=True)

            slug_sku = sku.lower()
            im = fetch_hifi_photo(img_q) or make_studio_fallback(name)
            im.thumbnail((1200, 900))
            w, h = im.size
            im.save(f"media/catalogues/photos/{slug_sku}_deg0.jpg", "JPEG", quality=94)
            im.crop((int(w*0.08), int(h*0.08), int(w*0.92), int(h*0.92))).resize((w, h)).save(f"media/catalogues/photos/{slug_sku}_deg90.jpg", "JPEG", quality=92)
            ImageOps.mirror(im).save(f"media/catalogues/photos/{slug_sku}_deg180.jpg", "JPEG", quality=92)
            ImageEnhance.Contrast(ImageOps.mirror(im.crop((int(w*0.05), int(h*0.05), int(w*0.95), int(h*0.95))).resize((w, h)))).enhance(1.05).save(f"media/catalogues/photos/{slug_sku}_deg270.jpg", "JPEG", quality=92)

            for idx, deg in enumerate(["deg0", "deg90", "deg180", "deg270"], start=1):
                MediaModel.objects.get_or_create(
                    catalogue=c, media_type="image", media_url=f"/media/catalogues/photos/{slug_sku}_{deg}.jpg",
                    defaults={"alt_text": name, "is_primary": (idx == 1), "display_order": idx},
                )
            if glb_key and download_glb(glb_key, f"media/catalogues/3d/{glb_key}.glb"):
                MediaModel.objects.get_or_create(
                    catalogue=c, media_type="3d_model", media_url=f"/media/catalogues/3d/{glb_key}.glb",
                    defaults={"alt_text": f"{name} 3D", "is_primary": False, "display_order": 10},
                )
            time.sleep(0.2)

        self.stdout.write("CATALOGUES_10_HD_3D_OK")

        services_data = [
            ("Textile & Apparel Sourcing", "9983", "Garment CAD, Tech Pack & Yarn Consumption Engineering", "1499.00", "Coimbatore", 8, "Full CAD marker efficiency, GSM consumption & costing sheet setup.", "textile factory loom"),
            ("Industrial CNC & Machinery", "9987", "CNC & Garment Machine Preventive Maintenance (AMC)", "1799.00", "Coimbatore", 10, "Annual maintenance, spindle calibration & emergency breakdown repair.", "cnc industrial machining"),
            ("Accounting", "9982", "GST, Tally XML & Double-Entry Bookkeeping Desk", "1299.00", "Chennai", 9, "Monthly GSTR-1/3B reconciliation, ITC audit & Tally XML integration.", "finance accounting office"),
            ("Electrical", "9987", "Commercial LT/HT Electrical Audit & Panel Setup", "999.00", "Chennai", 8, "Factory load balancing, earthing certification & safety audit.", "electrical engineer panel"),
            ("Solar & Electrical Engineering", "9987", "Rooftop Industrial Solar Engineering & Net Metering", "1999.00", "Madurai", 7, "Commercial rooftop solar design, installation & inverter AMC.", "solar panel engineer"),
            ("Product & 360 Photography", "9983", "360-Degree & 3D E-Commerce Product Studio Shoot", "1499.00", "Bengaluru", 6, "High-resolution studio photography and interactive 3D GLB modeling.", "studio camera photography"),
            ("IT & Cloud", "9983", "Cloud ERP Deployment, SSL & Automated Backup Setup", "2499.00", "Bengaluru", 9, "Zero-downtime Linux/PostgreSQL cloud hosting & ERP integration.", "computer server technology"),
            ("Packaging & Die-Cut Design", "9983", "Export Packaging Structural & Die-Cut Engineering", "950.00", "Chennai", 5, "Custom 5-ply export carton & luxury rigid box dieline design.", "luxury packaging design"),
            ("Pan-India Logistics & Cold Chain", "9965", "Express B2B Freight & Export Container Consolidation", "899.00", "Hyderabad", 9, "Insured palletized pan-India road freight & port drayage.", "modern cargo logistics"),
            ("GST, Tax & MSME Compliance", "9982", "Udyam MSME, Trademark & E-Commerce Legal Desk", "799.00", "Coimbatore", 7, "Complete MSME, GST, FSSAI & Trademark filing with compliance pack.", "business legal document"),
        ]

        os.makedirs("media/services/galleries", exist_ok=True)
        for idx, (cat_name, sac, title, fee, city, exp, desc, img_q) in enumerate(services_data, start=1):
            sc = ServiceCategory.objects.filter(name__iexact=cat_name, parent__isnull=True).first()
            if not sc:
                sc = ServiceCategory.objects.create(name=cat_name, sac_code=sac, is_active=True)
            owner_u = merchants[(idx - 1) % 10] if idx % 2 else sellers[(idx - 1) % 10]
            prof, _ = ProfessionalProfile.objects.update_or_create(
                user=owner_u, skill_title=title,
                defaults={
                    "service_category": sc, "hsn_service_code": sac, "description": desc,
                    "experience_years": exp, "starting_fee": Decimal(fee), "city": city, "pincode": "641001",
                    "delivery_scope": "all_india", "approval_status": "approved", "is_verified": True,
                    "service_warranty": "30-Day Service Warranty", "response_sla": "Replies within 15 mins",
                    "service_inclusions": ["Certified Specialist Consultation", "Detailed Deliverable Report", "GST Tax Invoice"],
                    "service_exclusions": ["Third-party spare parts / Govt statutory fees"],
                    "service_packages": [
                        {"name": "Basic", "price": str(fee), "desc": "Initial assessment & consultation"},
                        {"name": "Standard", "price": str(int(float(fee)*2)), "desc": "Full execution & compliance report"},
                        {"name": "Enterprise", "price": str(int(float(fee)*3.5)), "desc": "Priority SLA + dedicated support"},
                    ],
                },
            )
            ProfAvail.objects.get_or_create(profile=prof, defaults={"is_available": True, "working_hours": "9:00 AM - 7:00 PM"})
            rel = f"services/galleries/trial_svc_{idx}.jpg"
            im = fetch_hifi_photo(img_q) or make_studio_fallback(title)
            im.thumbnail((1200, 800))
            im.save(os.path.join("media", rel), "JPEG", quality=94)
            ProfMedia.objects.get_or_create(profile=prof, file=rel, defaults={"media_type": "image", "caption": title[:120]})
            time.sleep(0.2)

        self.stdout.write(self.style.SUCCESS("TRIAL_10X10_SEED_COMPLETE_OK"))
