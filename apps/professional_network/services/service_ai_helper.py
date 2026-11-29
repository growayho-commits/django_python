def build_default_service_metadata(skill_title: str, starting_fee: float) -> dict:
    fee = max(199.0, float(starting_fee or 499))
    return {
        "service_inclusions": [
            f"On-site / remote {skill_title} assessment & checklist",
            "Transparent upfront estimate before starting work",
            "Post-service quality check & cleanup",
        ],
        "service_exclusions": [
            "Replacement spare parts or third-party consumables (billed at actuals)",
            "Major civil, structural, or unscheduled extra scope",
        ],
        "service_packages": [
            {"name": "Basic", "price": round(fee, 2), "desc": "Initial inspection, diagnosis & standard service"},
            {"name": "Standard", "price": round(fee * 1.8, 2), "desc": "Complete end-to-end execution + 30-day warranty"},
            {"name": "Premium", "price": round(fee * 2.8, 2), "desc": "Priority same-day slot + 60-day warranty + follow-up"},
        ],
    }
