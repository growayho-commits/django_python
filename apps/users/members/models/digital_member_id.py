import re
import secrets
from django.conf import settings
from django.db import models

CROCKFORD_ALPHABET = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"


def _compute_check_char(payload9: str) -> str:
    total = 0
    for idx, ch in enumerate(payload9.upper()):
        val = ord(ch) if ch not in CROCKFORD_ALPHABET else CROCKFORD_ALPHABET.index(ch)
        total = (total + (idx + 1) * val) % 32
    return CROCKFORD_ALPHABET[total]


def generate_universal_member_id(country_code: str = "IN") -> str:
    cc = re.sub(r"[^A-Z]", "", (country_code or "IN").upper())[:2].ljust(2, "X")
    body = "".join(secrets.choice(CROCKFORD_ALPHABET) for _ in range(7))
    payload9 = cc + body
    return payload9 + _compute_check_char(payload9)


def format_member_id(norm: str) -> str:
    s = re.sub(r"[^A-Z0-9]", "", (norm or "").upper())
    if len(s) == 10:
        return f"{s[:2]}-{s[2:6]}-{s[6:10]}"
    return norm or ""


def normalize_and_validate_member_id(raw: str) -> str | None:
    if not raw:
        return None
    text = raw.strip()
    m = re.search(r"/m/([A-Za-z0-9\-]+)", text)
    if m:
        text = m.group(1)
    norm = re.sub(r"[\s\-]", "", text).upper()
    if not re.match(r"^[A-Z]{2}[0-9A-HJKMNP-TV-Z]{8}$", norm):
        return None
    if _compute_check_char(norm[:9]) != norm[9]:
        return None
    return norm


class DigitalMemberCard(models.Model):
    STATUS_CHOICES = [
        ("ACTIVE", "Active"),
        ("INACTIVE", "Inactive"),
        ("SUSPENDED", "Suspended"),
    ]
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="digital_member_card",
    )
    member_id = models.CharField(max_length=10, unique=True, db_index=True)
    country_code = models.CharField(max_length=2, default="IN")
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default="ACTIVE")
    issued_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.display_id} ({self.user_id})"

    @property
    def display_id(self) -> str:
        return format_member_id(self.member_id)

    @property
    def member_since_year(self) -> int:
        return self.issued_at.year if self.issued_at else 2026

    @classmethod
    def get_or_issue(cls, user, country_code: str = "IN"):
        existing = cls.objects.filter(user=user).first()
        if existing:
            return existing
        for _ in range(10):
            cand = generate_universal_member_id(country_code)
            if not cls.objects.filter(member_id=cand).exists():
                return cls.objects.create(user=user, member_id=cand, country_code=cand[:2], status="ACTIVE")
        raise RuntimeError("Could not allocate unique universal member ID")
