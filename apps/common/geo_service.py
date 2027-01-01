import json
import urllib.parse
import urllib.request
from django.core.cache import cache

CACHE_TTL = 60 * 60 * 24  # 24 hours
REQ_HEADERS = {"User-Agent": "BrovexApp/1.0 (https://brovex.in)"}


def _fetch_json(url, timeout=8):
    req = urllib.request.Request(url, headers=REQ_HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _clean_taluk(po):
    raw = po.get("Block")
    if not raw or raw == "NA":
        raw = po.get("Taluk")
    if not raw or raw == "NA":
        return ""
    return str(raw).strip()


def _normalize_offices(raw_list):
    out = []
    for po in (raw_list or []):
        item = {
            "name": str(po.get("Name") or "").strip(),
            "taluk": _clean_taluk(po),
            "district": str(po.get("District") or "").strip(),
            "state": str(po.get("State") or "").strip(),
            "pincode": str(po.get("Pincode") or "").strip(),
            "delivery": po.get("DeliveryStatus") == "Delivery",
        }
        if item["name"] or item["district"] or item["state"]:
            out.append(item)
    return out


def _build_display(parts):
    uniq = []
    for p in parts:
        p = str(p or "").strip()
        if p and not any(x.lower() == p.lower() for x in uniq):
            uniq.append(p)
    return ", ".join(uniq)


def lookup_pincode(pin):
    clean = "".join(ch for ch in str(pin or "") if ch.isdigit())[:6]
    if len(clean) != 6:
        return {"ok": False, "error": "Enter a valid 6-digit pincode."}

    ck = f"brx_geo_pin_{clean}"
    cached = cache.get(ck)
    if cached:
        return cached

    try:
        data = _fetch_json(f"https://api.postalpincode.in/pincode/{clean}")
        first = data[0] if isinstance(data, list) and data else {}
        if first.get("Status") == "Success" and first.get("PostOffice"):
            offices = _normalize_offices(first["PostOffice"])
            po = next((o for o in offices if o["delivery"]), offices[0])
            res = {
                "ok": True,
                "source": "postalpincode",
                "pincode": clean,
                "name": po["name"],
                "area": po["name"],
                "taluk": po["taluk"],
                "district": po["district"],
                "state": po["state"],
                "label": f"{po['name']}, {po['district']} - {clean}" if po["district"] else f"{po['name']} - {clean}",
                "display": _build_display([po["name"], po["taluk"], po["district"], po["state"]]),
                "offices": offices,
            }
            cache.set(ck, res, CACHE_TTL)
            return res
        return {"ok": False, "error": f"Pincode {clean} not found."}
    except Exception:
        return {"ok": False, "offline": True, "pincode": clean, "offices": [], "error": "Geo service temporarily unavailable."}


def _nominatim_search(query):
    q = urllib.parse.quote(str(query or "").strip())
    url = f"https://nominatim.openstreetmap.org/search?format=jsonv2&addressdetails=1&countrycodes=in&limit=8&q={q}"
    data = _fetch_json(url)
    offices = []
    for row in (data or []):
        addr = row.get("address") or {}
        area = addr.get("suburb") or addr.get("neighbourhood") or addr.get("village") or addr.get("town") or addr.get("city") or ""
        taluk = addr.get("county") or addr.get("city_district") or addr.get("subdistrict") or ""
        district = addr.get("state_district") or addr.get("city") or addr.get("county") or ""
        state = addr.get("state") or ""
        postcode = str(addr.get("postcode") or "").strip()
        if area or district or state:
            offices.append({
                "name": str(area or district).strip(),
                "taluk": str(taluk).strip(),
                "district": str(district).strip(),
                "state": str(state).strip(),
                "pincode": postcode,
                "delivery": True,
            })
    return offices


def search_places(query):
    q = str(query or "").strip()
    if not q:
        return {"ok": False, "error": "Enter a pincode or place name."}
    if q.isdigit() and len(q) == 6:
        return lookup_pincode(q)

    ck = f"brx_geo_q_{q.lower()[:80]}"
    cached = cache.get(ck)
    if cached:
        return cached

    offices = []
    source = "postalpincode"
    try:
        data = _fetch_json(f"https://api.postalpincode.in/postoffice/{urllib.parse.quote(q)}")
        first = data[0] if isinstance(data, list) and data else {}
        if first.get("Status") == "Success" and first.get("PostOffice"):
            offices = _normalize_offices(first["PostOffice"])
    except Exception:
        offices = []

    if not offices:
        try:
            offices = _nominatim_search(q)
            source = "nominatim"
        except Exception:
            offices = []

    if not offices:
        return {"ok": False, "error": f"No matching location found for '{q}'."}

    po = next((o for o in offices if o["delivery"]), offices[0])
    res = {
        "ok": True,
        "source": source,
        "query": q,
        "pincode": po["pincode"],
        "name": po["name"],
        "area": po["name"],
        "taluk": po["taluk"],
        "district": po["district"],
        "state": po["state"],
        "display": _build_display([po["name"], po["taluk"], po["district"], po["state"]]),
        "offices": offices,
    }
    cache.set(ck, res, CACHE_TTL)
    return res


def reverse_geocode(lat, lon):
    try:
        lat_f = round(float(lat), 4)
        lon_f = round(float(lon), 4)
    except (TypeError, ValueError):
        return {"ok": False, "error": "Invalid coordinates."}

    ck = f"brx_geo_rev_{lat_f}_{lon_f}"
    cached = cache.get(ck)
    if cached:
        return cached

    try:
        url = f"https://nominatim.openstreetmap.org/reverse?format=jsonv2&zoom=18&addressdetails=1&lat={lat_f}&lon={lon_f}"
        data = _fetch_json(url)
        addr = (data or {}).get("address") or {}
        area = addr.get("suburb") or addr.get("neighbourhood") or addr.get("road") or addr.get("village") or addr.get("town") or ""
        taluk = addr.get("county") or addr.get("city_district") or addr.get("subdistrict") or ""
        district = addr.get("state_district") or addr.get("city") or addr.get("county") or ""
        state = addr.get("state") or ""
        postal = str(addr.get("postcode") or "").strip()
        place = f"{area}, {district}" if (area and district and area.lower() != district.lower()) else (district or area or state)
        if not place:
            return {"ok": False, "error": "Location not resolved."}
        res = {
            "ok": True,
            "source": "nominatim",
            "pincode": postal,
            "name": area or district,
            "area": area,
            "taluk": taluk,
            "district": district,
            "state": state,
            "label": f"{place} - {postal}" if postal else place,
            "display": _build_display([area, taluk, district, state]),
        }
        cache.set(ck, res, CACHE_TTL)
        return res
    except Exception:
        return {"ok": False, "offline": True, "error": "Reverse geocoding unavailable."}
