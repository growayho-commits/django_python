def compute_listing_health_score(cat) -> dict:
    score, tips = 0, []
    for ok, pts, tip in [(bool(cat.name and len(cat.name)>=5), 15, "Title"), (bool(cat.brand_name), 10, "Brand"), (bool(cat.description and len(cat.description)>=25), 15, "Description"), (bool(cat.hsn_sac_code), 10, "HSN"), (bool(cat.barcode_gtin), 10, "Barcode"), (bool(cat.key_features), 10, "Features"), (bool(cat.warranty_summary), 10, "Warranty")]:
        if ok: score += pts
        else: tips.append(tip)
    if cat.medias.exists(): score += 10
    else: tips.append("Photo")
    if cat.specifications.exists(): score += 10
    else: tips.append("Specs")
    return {"score": min(100, score), "tips": tips[:3]}

def suggest_margin_guard_price(base_price, mrp_price) -> dict:
    bp, mrp = float(base_price or 0), float(mrp_price or 0)
    if mrp > 0 and bp > mrp: return {"ok": False, "warning": "Base price exceeds MRP!"}
    if bp <= 0: return {"ok": False, "warning": "Set a positive selling price."}
    return {"ok": True, "warning": ""}
