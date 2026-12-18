"""Official GS1 GTIN Mod-10 barcode validator (no fabricated barcodes allowed)."""

import re


def normalize_gtin(raw: str) -> str:
    return re.sub(r"[\s-]+", "", str(raw or "").strip())


def gs1_format_label(code: str) -> str:
    if len(code) == 8:
        return "EAN-8"
    if len(code) == 12:
        return "UPC-A"
    if len(code) == 13:
        if code.startswith(("978", "979")):
            return "ISBN-13"
        if code.startswith("890"):
            return "EAN-13 (India)"
        return "EAN-13"
    if len(code) == 14:
        return "GTIN-14"
    return "GTIN"


def validate_gs1_gtin(raw: str) -> tuple[bool, str, str]:
    """Validate optional manufacturer/worldwide GS1 barcode.

    Returns (is_valid, normalized_code, message).
    Empty string is allowed for local/unbranded items without a manufacturer barcode.
    """
    code = normalize_gtin(raw)
    if not code:
        return True, "", ""
    if not code.isdigit():
        return False, code, "Barcode / GTIN must contain digits only (no invented codes)."
    if len(code) not in (8, 12, 13, 14):
        return False, code, "Only worldwide standard lengths allowed: EAN-8 (8), UPC-A (12), EAN-13/ISBN-13 (13), or GTIN-14 (14)."

    digits = [int(ch) for ch in code]
    check_digit = digits[-1]
    body = digits[:-1]
    total = 0
    for idx, d in enumerate(reversed(body)):
        total += d * (3 if idx % 2 == 0 else 1)
    expected = (10 - (total % 10)) % 10
    if check_digit != expected:
        return False, code, f"Invalid GS1 check digit (expected {expected}). Enter a genuine manufacturer barcode only."

    return True, code, f"Valid {gs1_format_label(code)} (GS1)"
