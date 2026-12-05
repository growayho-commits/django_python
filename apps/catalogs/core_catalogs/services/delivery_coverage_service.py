class CatalogueDeliveryCoverageService:
    """Checks and filters catalogues based on buyer delivery location."""

    @staticmethod
    def _normalized_set(locations) -> set[str]:
        if not locations:
            return set()
        return {str(loc).strip().lower() for loc in locations if str(loc).strip()}

    @classmethod
    def is_deliverable_to(cls, catalogue, pincode=None, taluk=None, district=None, state=None) -> bool:
        scope = getattr(catalogue, "delivery_scope", "all_india")
        if scope == "all_india":
            return True

        covered = cls._normalized_set(getattr(catalogue, "delivery_locations", []))
        if not covered:
            return False

        if scope == "pincode":
            return bool(pincode and str(pincode).strip().lower() in covered)
        if scope == "taluk":
            return bool(taluk and str(taluk).strip().lower() in covered)
        if scope in ("district", "multi_district"):
            return bool(district and str(district).strip().lower() in covered)
        if scope in ("state", "multi_state"):
            return bool(state and str(state).strip().lower() in covered)

        return False

    @classmethod
    def filter_deliverable_catalogues(cls, queryset, pincode=None, taluk=None, district=None, state=None):
        """Return only catalogues deliverable to the given address details."""
        if not any([pincode, taluk, district, state]):
            return queryset

        matching_ids = [
            cat.id
            for cat in queryset
            if cls.is_deliverable_to(cat, pincode=pincode, taluk=taluk, district=district, state=state)
        ]
        return queryset.filter(id__in=matching_ids)

def enforce_intra_state_scope_for_seller(user, delivery_scope):
    """CBIC Notification 34/2023: Unregistered / Composition sellers are restricted to intra-state delivery."""
    from apps.users.superusers.services.role_request_service import get_user_current_role
    if not user or not getattr(user, "is_authenticated", False) or user.is_superuser:
        return delivery_scope, False
    if get_user_current_role(user) != "seller":
        return delivery_scope, False
    sp = getattr(user, "seller_profile", None)
    if not sp:
        return delivery_scope, False
    if sp.tax_mode in ("unregistered_enrolment", "composition") and not sp.gstin:
        if delivery_scope in ("multi_state", "all_india"):
            return "state", True
    return delivery_scope, False


def get_seller_tax_summary(user):
    sp = getattr(user, "seller_profile", None)
    if sp and sp.tax_mode == "unregistered_enrolment" and not sp.gstin:
        return {
            "is_gst_registered": False,
            "tax_mode": sp.tax_mode,
            "invoice_label": "Bill of Supply (Non-GST)",
        }
    return {
        "is_gst_registered": True,
        "tax_mode": getattr(sp, "tax_mode", "regular_gstin"),
        "invoice_label": "Tax Invoice (GST)",
    }
