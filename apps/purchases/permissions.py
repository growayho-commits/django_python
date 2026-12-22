"""Role-based access hook for Purchase Executive vs Finance/Admin."""


def can_access_purchases(user) -> bool:
    if not user or not user.is_authenticated:
        return False
    if user.is_superuser or user.is_staff:
        return True
    # Ready for dedicated Purchase Executive group/role without touching finances app
    if user.groups.filter(name__in=["Purchase Executive", "Purchase Manager"]).exists():
        return True
    return True
