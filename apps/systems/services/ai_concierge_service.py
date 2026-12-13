import json
import os
import re
import urllib.request
from decimal import Decimal

from django.db.models import Q
from django.urls import reverse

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
    "compare", "vs", "versus", "difference", "between", "this", "product", "item", "price", "quote",
    "gst", "hsn", "warranty", "delivery", "shipping", "summarize", "explain", "details", "calculate",
    "similar", "alternative", "alternatives", "estimate", "cost", "timeline", "check", "my",
}


def _safe_cat_url(cat_id: int) -> str:
    try:
        return reverse("catalogs:core_catalogs:catalogue_detail", args=[cat_id])
    except Exception:
        return f"/api/v1/catalogs/core_catalogs/marketplace/{cat_id}/"


def _safe_svc_url(prof_id: int) -> str:
    try:
        return reverse("professional_network:service_provider_detail", args=[prof_id])
    except Exception:
        return f"/api/v1/professional_network/portal/provider/{prof_id}/"


def _cat_image(cat) -> str:
    media = cat.medias.filter(is_primary=True).first() or cat.medias.first()
    if not media:
        return ""
    if getattr(media, "media_url", ""):
        return media.media_url
    img = getattr(media, "image", None)
    return img.url if img else ""


def parse_ai_intent(query: str, default_pincode: str = "") -> dict:
    raw = (query or "").strip()
    low = raw.lower()
    is_compare = any(w in low for w in ("compare", " vs ", "versus", "difference", "side by side"))
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if api_key and raw:
        try:
            prompt = (
                "Extract marketplace search intent from this user query in India. "
                f"Query: '{raw}'. Return ONLY valid JSON with keys: "
                "intent ('all'|'catalogue'|'service'), keywords (list of 1-4 core nouns), "
                "max_budget (number or null), min_qty (integer or 1), "
                "location (city/district/pincode string or ''), channel ('all'|'b2b'|'b2c'), "
                "is_compare (boolean)."
            )
            payload = {
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"responseMimeType": "application/json"},
            }
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=8) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                parsed = json.loads(data["candidates"][0]["content"]["parts"][0]["text"])
                parsed["ai_mode"] = "gemini_2.5_flash"
                parsed["is_compare"] = bool(parsed.get("is_compare", is_compare))
                if not parsed.get("location") and default_pincode:
                    parsed["location"] = default_pincode
                return parsed
        except Exception:
            pass

    budget_match = re.search(r"(?:under|below|max|less than|within|budget|rs\.?|inr)\s*(\d+(?:\.\d+)?)", low)
    max_budget = float(budget_match.group(1)) if budget_match else None
    qty_match = re.search(r"(\d+)\s*(?:pcs|pieces|units|qty|pack|packs|nos)", low)
    min_qty = int(qty_match.group(1)) if qty_match else (10 if any(w in low for w in ("bulk", "wholesale", "b2b")) else 1)
    pin_match = re.search(r"\b(\d{6})\b", low)
    loc_match = re.search(r"(?:in|at|near)\s+([a-zA-Z]{3,25})", low)
    location = pin_match.group(1) if pin_match else (loc_match.group(1).title() if loc_match else default_pincode)

    channel = "b2b" if any(w in low for w in ("bulk", "wholesale", "b2b", "dealer", "factory")) else "all"
    svc_words = ("repair", "service", "technician", "plumber", "electrician", "ac", "consultant", "designer", "architect", "ca", "legal", "install", "cleaning", "cad", "logistics", "solar", "photography", "gst", "msme")
    cat_words = ("shirt", "polo", "honey", "mixer", "grinder", "headphone", "headphones", "sunglass", "sunglasses", "flask", "camera", "bulb", "cable", "phone", "oil", "rice", "chair", "cotton", "kit", "bundle", "catalogue", "buy", "product")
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
        "is_compare": is_compare,
    }


def _build_quote_estimate(cat, qty: int) -> dict:
    qty = max(1, int(qty or 1))
    pricing = CataloguePricingCalculatorService.calculate_price_breakdown(cat, quantity=qty)
    unit_p = float(pricing.get("unit_price") or cat.base_price or 0)
    gst_pct = float(cat.gst_percentage or 0)
    subtotal = round(unit_p * qty, 2)
    promo_disc = round(subtotal * 0.10, 2)
    taxable = round(subtotal - promo_disc, 2)
    gst_amt = round(taxable * (gst_pct / 100.0), 2)
    total = round(taxable + gst_amt, 2)
    return {
        "title": cat.name,
        "qty": qty,
        "unit_price": round(unit_p, 2),
        "subtotal": subtotal,
        "promo_code": "WELCOME10",
        "promo_discount": promo_disc,
        "gst_pct": gst_pct,
        "gst_amount": gst_amt,
        "estimated_total": total,
        "hsn": cat.hsn_sac_code or "N/A",
    }


def _generate_ai_summary(query: str, parsed: dict, cats: list, svcs: list, active_ctx: dict | None, quote_est: dict | None) -> str:
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if api_key and (cats or svcs or active_ctx):
        try:
            ctx_blob = {
                "active_item": active_ctx,
                "quote_estimate": quote_est,
                "top_catalogues": [{"title": c["title"], "price": c["price"], "gst": c["gst_pct"], "hsn": c["hsn"], "moq": c["moq"], "channel": c["channel"]} for c in cats[:3]],
                "top_services": [{"title": s["title"], "price": s["price"], "sla": s["sla"], "verified": s["verified"]} for s in svcs[:3]],
            }
            prompt = (
                "You are Brovex AI Shopping & Sourcing Copilot in India. "
                f"User query: {query}. Grounded marketplace data: {json.dumps(ctx_blob)}. "
                "Write a concise 2-3 sentence helpful answer in English mentioning exact INR prices, GST/HSN or warranty/SLA, and WELCOME10 (10% off) if relevant. Do not invent facts."
            )
            payload = {"contents": [{"parts": [{"text": prompt}]}]}
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
            req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
            with urllib.request.urlopen(req, timeout=8) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                txt = (data["candidates"][0]["content"]["parts"][0]["text"] or "").strip()
                if txt:
                    return txt
        except Exception:
            pass

    parts = []
    if active_ctx:
        if active_ctx["type"] == "catalogue":
            parts.append(
                f"Viewing {active_ctx['title']} at INR {active_ctx['price']} "
                f"(HSN {active_ctx['hsn']}, GST {active_ctx['gst_pct']}%, MOQ {active_ctx['moq']})."
            )
        else:
            parts.append(
                f"Viewing {active_ctx['title']} starting at INR {active_ctx['price']} "
                f"({active_ctx['sla']}, {active_ctx['warranty']})."
            )
    if quote_est:
        parts.append(
            f"For {quote_est['qty']} unit(s), estimated total with WELCOME10 (10% off) + {quote_est['gst_pct']}% GST is INR {quote_est['estimated_total']}."
        )
    if cats:
        best = cats[0]
        parts.append(f"Top catalogue match: {best['title']} (INR {best['price']}, {best['match_score']}% match).")
    if svcs:
        best_s = svcs[0]
        parts.append(f"Top service match: {best_s['title']} (from INR {best_s['price']}, {best_s['sla']}).")
    if not parts:
        return "No exact catalogue or service matched your filters. Try broader keywords or remove budget limits."
    return " ".join(parts)


def search_and_rank_concierge(
    query: str,
    default_pincode: str = "",
    catalogue_id: int | None = None,
    service_id: int | None = None,
    user=None,
) -> dict:
    parsed = parse_ai_intent(query, default_pincode=default_pincode)
    keywords = parsed.get("keywords") or []
    max_budget = parsed.get("max_budget")
    min_qty = int(parsed.get("min_qty") or 1)
    loc = (parsed.get("location") or "").strip()
    pincode = loc if loc.isdigit() and len(loc) == 6 else None
    district = loc if loc and not pincode else None
    intent = parsed.get("intent", "all")
    channel = parsed.get("channel", "all")

    active_ctx = None
    active_cat_obj = None
    if catalogue_id:
        active_cat_obj = CoreCatalogProfile.objects.filter(pk=catalogue_id, approval_status="approved").select_related("category").first()
        if active_cat_obj:
            p_info = CataloguePricingCalculatorService.calculate_price_breakdown(active_cat_obj, quantity=min_qty)
            u_price = float(p_info.get("unit_price") or active_cat_obj.base_price or 0)
            active_ctx = {
                "type": "catalogue",
                "id": active_cat_obj.id,
                "title": active_cat_obj.name,
                "price": round(u_price, 2),
                "hsn": active_cat_obj.hsn_sac_code or "N/A",
                "gst_pct": float(active_cat_obj.gst_percentage or 0),
                "moq": active_cat_obj.min_order_quantity or 1,
                "warranty": active_cat_obj.warranty_summary or "Standard Warranty",
                "url": _safe_cat_url(active_cat_obj.id),
            }
            if not keywords and active_cat_obj.category:
                keywords = [w.lower() for w in re.split(r"[^a-zA-Z0-9]+", active_cat_obj.category.name) if len(w) >= 3][:2]

    if service_id and not active_ctx:
        active_prof = ProfessionalProfile.objects.filter(pk=service_id, approval_status="approved").select_related("service_category").first()
        if active_prof:
            active_ctx = {
                "type": "service",
                "id": active_prof.id,
                "title": active_prof.skill_title,
                "price": round(float(active_prof.starting_fee or 0), 2),
                "sla": active_prof.response_sla or "15m Reply",
                "warranty": active_prof.service_warranty or "30-Day Service Warranty",
                "url": _safe_svc_url(active_prof.id),
            }
            if not keywords and active_prof.service_category:
                keywords = [w.lower() for w in re.split(r"[^a-zA-Z0-9]+", active_prof.service_category.name) if len(w) >= 3][:2]

    cat_results, svc_results = [], []

    if intent in ("all", "catalogue"):
        qs = CoreCatalogProfile.objects.filter(approval_status="approved").select_related("category", "owner").prefetch_related("medias")
        if channel in ("b2b", "b2c"):
            qs = qs.filter(trade_channel=channel)
        if keywords:
            q_obj = Q()
            for kw in keywords:
                q_obj |= (
                    Q(name__icontains=kw)
                    | Q(description__icontains=kw)
                    | Q(category__name__icontains=kw)
                    | Q(brand_name__icontains=kw)
                    | Q(search_tags__icontains=kw)
                    | Q(hsn_sac_code__icontains=kw)
                )
            filtered = qs.filter(q_obj)
            if filtered.exists():
                qs = filtered

        for cat in qs.order_by("-id")[:24]:
            qty_for_price = max(min_qty, cat.min_order_quantity or 1)
            pricing = CataloguePricingCalculatorService.calculate_price_breakdown(cat, quantity=qty_for_price)
            unit_p = float(pricing.get("unit_price") or (float(pricing.get("subtotal") or 0) / qty_for_price if pricing.get("subtotal") else 0) or cat.base_price or 0)
            if max_budget and unit_p > max_budget * 1.15:
                continue
            blob = f"{cat.name} {cat.description} {cat.brand_name} {cat.search_tags}".lower()
            kw_hits = sum(1 for kw in keywords if kw in blob)
            score = 70 + min(20, kw_hits * 8)
            if max_budget and unit_p <= max_budget:
                score += 6
            if loc and CatalogueDeliveryCoverageService.is_deliverable_to(cat, pincode=pincode, district=district):
                score += 4
            cat_results.append({
                "type": "catalogue",
                "id": cat.id,
                "title": cat.name,
                "subtitle": f"{cat.category.name if cat.category else 'General'} | {cat.trade_channel.upper()} | HSN {cat.hsn_sac_code or 'N/A'}",
                "price": round(unit_p, 2),
                "gst_pct": float(cat.gst_percentage or 0),
                "hsn": cat.hsn_sac_code or "N/A",
                "moq": cat.min_order_quantity or 1,
                "channel": cat.trade_channel.upper(),
                "warranty": cat.warranty_summary or "Standard",
                "match_score": min(99, score),
                "badge": "AI Best Value" if (max_budget and unit_p <= max_budget) else ("Bulk B2B Deal" if cat.trade_channel == "b2b" else "Top Match"),
                "url": _safe_cat_url(cat.id),
                "image": _cat_image(cat),
            })
        cat_results.sort(key=lambda x: (-x["match_score"], x["price"]))

    if intent in ("all", "service"):
        sqs = ProfessionalProfile.objects.filter(approval_status="approved").select_related("service_category", "user", "availability").prefetch_related("galleries")
        if keywords:
            sq = Q()
            for kw in keywords:
                sq |= Q(skill_title__icontains=kw) | Q(description__icontains=kw) | Q(service_category__name__icontains=kw) | Q(city__icontains=kw)
            filtered_s = sqs.filter(sq)
            if filtered_s.exists():
                sqs = filtered_s

        for prof in sqs.order_by("-is_verified", "-created_at")[:18]:
            fee = float(prof.starting_fee or 0)
            if max_budget and fee > max_budget * 1.15:
                continue
            blob = f"{prof.skill_title} {prof.description} {prof.city}".lower()
            kw_hits = sum(1 for kw in keywords if kw in blob)
            score = 72 + min(16, kw_hits * 7)
            if prof.is_verified:
                score += 6
            avail = getattr(prof, "availability", None)
            if avail and avail.is_available and not avail.is_on_leave:
                score += 4
            if loc and LocationCoverageService.is_location_covered(scope=prof.delivery_scope, locations=prof.delivery_locations, pincode=pincode, district=district):
                score += 4
            gal = prof.galleries.first()
            img_url = ""
            if gal:
                img_url = getattr(gal, "media_url", "") or (gal.media_file.url if getattr(gal, "media_file", None) else "")
            svc_results.append({
                "type": "service",
                "id": prof.id,
                "title": prof.skill_title,
                "subtitle": f"{prof.city or 'Pan-India'} | {prof.response_sla or '15m Reply'} | {'TrustSEAL' if prof.is_verified else 'Verified'}",
                "price": round(fee, 2),
                "sla": prof.response_sla or "15m Reply",
                "verified": bool(prof.is_verified),
                "warranty": prof.service_warranty or "30-Day Service Warranty",
                "match_score": min(99, score),
                "badge": "TrustSEAL Pro" if prof.is_verified else "Service Match",
                "url": _safe_svc_url(prof.id),
                "image": img_url,
            })
        svc_results.sort(key=lambda x: (-x["match_score"], x["price"]))

    top_cats = cat_results[:6]
    top_svcs = svc_results[:4]

    quote_estimate = None
    if active_cat_obj and (min_qty > 1 or any(w in query.lower() for w in ("quote", "price", "bulk", "gst", "total", "calculate"))):
        quote_estimate = _build_quote_estimate(active_cat_obj, min_qty)
    elif min_qty > 1 and top_cats:
        first_cat = CoreCatalogProfile.objects.filter(pk=top_cats[0]["id"]).first()
        if first_cat:
            quote_estimate = _build_quote_estimate(first_cat, min_qty)

    comparison = []
    if parsed.get("is_compare") or len(top_cats) >= 2 and any(w in query.lower() for w in ("compare", "vs", "best", "top")):
        for c in top_cats[:3]:
            comparison.append({
                "title": c["title"],
                "kind": c["channel"],
                "price": f"INR {c['price']}",
                "tax_or_sla": f"GST {c['gst_pct']}% | HSN {c['hsn']}",
                "extra": f"MOQ {c['moq']} | {c['warranty']}",
                "url": c["url"],
            })
        for s in top_svcs[:3 - len(comparison)]:
            comparison.append({
                "title": s["title"],
                "kind": "SERVICE",
                "price": f"INR {s['price']}+",
                "tax_or_sla": s["sla"],
                "extra": s["warranty"],
                "url": s["url"],
            })

    followups = []
    if top_cats:
        followups.append("Compare top 3 matches")
        followups.append("Bulk quote for 50 pcs with WELCOME10")
    if top_svcs:
        followups.append("Verified services under 1500")
    if not followups:
        followups = ["Best deals under 1000", "Bulk wholesale B2B 50 pcs", "GST & MSME services"]

    ai_summary = _generate_ai_summary(query, parsed, top_cats, top_svcs, active_ctx, quote_estimate)

    return {
        "parsed": parsed,
        "active_context": active_ctx,
        "ai_summary": ai_summary,
        "quote_estimate": quote_estimate,
        "comparison": comparison,
        "followups": followups[:3],
        "catalogues": top_cats,
        "services": top_svcs,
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
