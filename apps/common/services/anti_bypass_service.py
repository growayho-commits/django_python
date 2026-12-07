import re

PHONE_RE = re.compile(r"(?:\+?91[\s-]?)?[6-9]\d{9}\b")
UPI_RE = re.compile(r"\b[a-zA-Z0-9._-]{2,}@[a-zA-Z]{3,}\b")

def sanitize_and_flag(text: str) -> tuple[str, bool]:
    if not text: return "", False
    cleaned, f1 = PHONE_RE.subn("[Contact Hidden Until Order]", text)
    cleaned, f2 = UPI_RE.subn("[UPI Hidden Until Order]", cleaned)
    return cleaned, (f1 + f2) > 0
