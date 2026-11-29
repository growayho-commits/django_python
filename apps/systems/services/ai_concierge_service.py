import json
import os
import re
import urllib.request
from decimal import Decimal

from django.db.models import Avg, Q

from apps.catalogs.core_catalogs.models.core_catalog_models import CoreCatalogProfile
from apps.catalogs.core_catalogs.services.delivery_coverage_service import CatalogueDeliveryCoverageService
from apps.catalogs.core_catalogs.services.pricing_calculator_service import CataloguePricingCalculatorService
from apps.common.location_service import LocationCoverageService
from apps.professional_network.profiles.models.skill_profile import ProfessionalProfile


STOP_WORDS = {
    "i", "need", "want", "find", "show", "me", "best", "top", "good", "cheap", "cheapest",
    "buy", "get", "for", "in", "at", "near", "under", "below", "less", "than", "above",
    "rs", "inr", "rupees", "pcs", "pieces", "units", "bulk", "wholesale", "b2b", "b2c",
    "catalogue", "catalogues", "service", "services", "provider", "with", "and", "or", "the", "a", "an",
}


def parse_ai_intent(query: str, default_pincode: str = "") -> dict:
    raw = (query or "").strip()
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if api_key and raw:
        try:
            prompt = (
                "Extract marketplace search intent from this user query in India. "
                f"Query: '{raw}'. Return ONLY valid JSON with keys: "
                "intent ('all'|'catalogue'|'service'), keywords (list of 1-4 core nouns), "
                "max_budget (number or null), min_qty (integer or 1), "
                "location (city/district/pincode string or ''), channel ('all'|'b2b'|'b2c')."
            )
            payload = {
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"responseMimeType": "application/json"},
            }
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
            req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
            with urllib.request.urlopen(req, timeout=8) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                parsed = json.loads(data["candidates"][0]["content"]["parts"][0]["text"])
                parsed["ai_mode"] = "gemini_ai"
                if not parsed.get("location") and default_pincode:
                    parsed["location"] = default_pincode
                return parsed
        except Exception:
            pass

    low = raw.lower()
    budget_match = re.search(r"(?:under|below|max|less than|within|budget|rs\.?|inr)\s*(\d+(?:\.\d+)?)", low)
    max_budget = float(budget_match.group(1)) if budget_match else None
    qty_match = re.search(r"(\d+)\s*(?:pcs|pieces|units|qty|pack|packs)", low)
    min_qty = int(qty_match.group(1)) if qty_match else (10 if any(w in low for w in ("bulk", "wholesale", "b2b")) else 1)
    pin_match = re.search(r"(\d{6})", low)
    loc_match = re.search(r"(?:in|at|near)\s+([a-zA-Z]{3,25})", low)
    location = pin_match.group(1) if pin_match else (loc_match.group(1).title() if loc_match else default_pincode)

    channel = "b2b" if any(w in low for w in ("bulk", "wholesale", "b2b", "dealer", "factory")) else "all"
    svc_words = ("repair", "service", "technician", "plumber", "electrician", "ac", "consultant", "designer", "architect", "ca", "legal", "install", "cleaning")
    cat_words = ("shirt", "bulb", "cable", "phone", "shoe", "oil", "rice", "chair", "cotton", "kit", "bundle", "catalogue", "buy")
    if any(w in low for w in svc_words) and not any(w in low for w in cat_words):
        intent = "service"
    elif any(w in low for w in cat_words) and not any(w in low for w in svc_words):
        intent = "catalogue"
    else:
        intent = "all"

    tokens = [t for t in re.split(r"[^a-zA-Z0-9]+", low) if len(t) >= 2 and not t.isdigit() and t not in STOP_WORDS]
    return {
        "ai_mode": "smart_nlp",
        "intent": intent,
        "keywords": tokens[:4],
        "max_budget": max_budget,
        "min_qty": min_qty,
        "location": location or "",
        "channel": channel,
    }


def search_and_rank_concierge(query: str, default_pincode: str = "") -> dict:
    parsed = parse_ai_intent(query, default_pincode=default_pincode)
    keywords = parsed.get("keywords") or []
    max_budget = parsed.get("max_budget")
    loc = (parsed.get("location") or "").strip()
    pincode = loc if loc.isdigit() and len(loc) == 6 else None
    district = loc if loc and not pincode else None
    intent = parsed.get("intent", "all")
    channel = parsed.get("channel", "all")

    cat_results, svc_results = [], []

    if intent in ("all", "catalogue"):
        qs = CoreCatalogProfile.objects.filter(approval_status="approved").select_related("category", "owner").prefetch_related("medias")
        if channel in ("b2b", "b2c"):
            qs = qs.filter(trade_channel=channel)
        if keywords:
            q_obj = Q()
            for kw in keywords:
                q_obj |= Q(name__icontains=kw) | Q(description__icontains=kw) | Q(category__name__icontains=kw) | Q(brand_name__icontains=kw)
            filtered = qs.filter(q_obj)
            qs = filtered if filtered.exists() else qs

        for cat in qs.order_by("-id")[:24]:
            pricing = CataloguePricingCalculatorService.calculate_price_breakdown(cat, quantity=cat.min_order_quantity or 1)
            unit_p = float(pricing.get("unit_price") or pricing.get("final_total") or cat.base_price or 0)
            if max_budget and unit_p > max_budget * 1.15:
                continue
            score = 72
            if keywords and any(kw in (cat.name + " " + cat.description).lower() for kw in keywords):
                score += 14
            if max_budget and unit_p <= max_budget:
                score += 8
            if loc and CatalogueDeliveryCoverageService.is_deliverable_to(cat, pincode=pincode, district=district):
                score += 6
            media = cat.medias.first()
            cat_results.append({
                "type": "catalogue",
                "id": cat.id,
                "title": cat.name,
                "subtitle": f"{cat.category.name if cat.category else 'General'} | {cat.trade_channel.upper()}",
                "price": round(unit_p, 2),
                "match_score": min(99, score),
                "badge": "AI Best Value" if (max_budget and unit_p <= max_budget) else ("Bulk B2B Deal" if cat.trade_channel == "b2b" else "Top Match"),
                "url": f"/api/v1/catalogs/core_catalogs/marketplace/{cat.id}/",
                "image": media.image.url if media and media.image else "",
            })
        cat_results.sort(key=lambda x: (-x["match_score"], x["price"]))

    if intent in ("all", "service"):
        sqs = ProfessionalProfile.objects.filter(approval_status="approved").select_related("service_category", "user", "availability").prefetch_related("galleries")
        if keywords:
            sq = Q()
            for kw in keywords:
                sq |= Q(skill_title__icontains=kw) | Q(description__icontains=kw) | Q(service_category__name__icontains=kw) | Q(city__icontains=kw)
            filtered_s = sqs.filter(sq)
            sqs = filtered_s if filtered_s.exists() else sqs

        for prof in sqs.order_by("-is_verified", "-created_at")[:18]:
            fee = float(prof.starting_fee or 0)
            if max_budget and fee > max_budget * 1.15:
                continue
            score = 74
            if prof.is_verified:
                score += 10
            avail = getattr(prof, "availability", None)
            if avail and avail.is_available and not avail.is_on_leave:
                score += 8
            if loc and LocationCoverageService.is_location_covered(scope=prof.delivery_scope, locations=prof.delivery_locations, pincode=pincode, district=district):
                score += 6
            gal = prof.galleries.first()
            svc_results.append({
                "type": "service",
                "id": prof.id,
                "title": prof.skill_title,
                "subtitle": f"{prof.city or 'India'} | {'Verified Pro' if prof.is_verified else 'Provider'}",
                "price": round(fee, 2),
                "match_score": min(99, score),
                "badge": "Verified & Available" if prof.is_verified else "Service Match",
                "url": f"/api/v1/professional_network/portal/{prof.id}/",
                "image": gal.media_file.url if gal and gal.media_file else "",
            })
        svc_results.sort(key=lambda x: (-x["match_score"], x["price"]))

    return {
        "parsed": parsed,
        "catalogues": cat_results[:6],
        "services": svc_results[:4],
    }


def advise_catalogue_pricing(mrp_price: float, base_price: float, gst_pct: float = 18.0, channel: str = "b2c") -> dict:
    mrp = Decimal(str(mrp_price or 0))
    base = Decimal(str(base_price or 0))
    if mrp <= 0 and base > 0:
        mrp = (base * Decimal("1.25")).quantize(Decimal("0.01"))
    if base <= 0 and mrp > 0:
        base = (mrp * Decimal("0.80")).quantize(Decimal("0.01"))
    rec_price = (mrp * Decimal("0.82" if channel == "b2c" else "0.74")).quantize(Decimal("0.01"))
    if base > 0:
        rec_price = min(rec_price, base) if mrp > base else base
    discount_pct = int(round(((mrp - rec_price) / mrp) * 100)) if mrp > rec_price > 0 else 0
    return {
        "recommended_price": float(rec_price),
        "discount_pct": discount_pct,
        "bulk_tiers": [
            {"min_qty": 10, "unit_price": float((rec_price * Decimal("0.94")).quantize(Decimal("0.01")))},
            {"min_qty": 50, "unit_price": float((rec_price * Decimal("0.88")).quantize(Decimal("0.01")))},
            {"min_qty": 100, "unit_price": float((rec_price * Decimal("0.82")).quantize(Decimal("0.01")))},
        ],
        "badge": "AI Best Value" if discount_pct >= 15 else "Competitive Price",
    }
