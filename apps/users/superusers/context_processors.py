from apps.users.superusers.services.navigation_service import build_enterprise_modules
from apps.users.superusers.services.role_request_service import get_user_current_role


def enterprise_navigation_context(request):
    """
    Dynamic role-based navigation context processor for the 3-dot menu,
    flyout submenus, and dashboard module cards across all user roles.
    """
    if not request.user.is_authenticated:
        return {}

    from apps.users.superusers.views.superuser_views import get_user_dashboard_url

    user = request.user
    current_role = (get_user_current_role(user) or "member").lower()
    if user.is_superuser:
        current_role = "superuser"

    return {
        "enterprise_modules": build_enterprise_modules(user, current_role),
        "active_user_role": current_role,
        "user_dashboard_url": get_user_dashboard_url(user),
    }
