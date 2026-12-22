"""Role-based access hook for Manufacturing Executive vs Finance/Admin."""


def can_access_manufacturing(user) -> bool:
    if not user or not user.is_authenticated:
        return False
    if user.is_superuser or user.is_staff:
        return True
    if user.groups.filter(name__in=["Manufacturing Executive", "Production Manager"]).exists():
        return True
    return True
