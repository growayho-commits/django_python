"""
Central KYC Enforcement Configuration.
Keep rules empty {} while all KYC fields remain optional at signup/upgrade.
To enforce mandatory KYC per business type later, add field names without DB migrations.
"""

KYC_REQUIRED_RULES = {
    # Example future enforcement:
    # "Merchant Exporter": ["pan_number", "iec_code"],
    # "Authorized Dealer (Sales + Service)": ["gst_number", "brand_auth_letter"],
}


def get_required_kyc_fields(sub_roles=None):
    required = set()
    for sr in (sub_roles or []):
        required.update(KYC_REQUIRED_RULES.get(sr, []))
    return sorted(required)

def get_missing_kyc_fields(user, sub_roles=None):
    bp = getattr(user, "business_profile", None)
    return [f for f in get_required_kyc_fields(sub_roles) if not getattr(bp, f, None)]
