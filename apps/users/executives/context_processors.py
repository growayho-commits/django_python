from apps.users.executives.services.executive_nav_service import build_executive_modules
from apps.users.superusers.services.role_request_service import get_user_current_role


def executive_navigation_context(request):
    """Role-based 3-dot navigation menu for Executives."""
    if not request.user.is_authenticated or request.user.is_superuser:
        return {}

    if (get_user_current_role(request.user) or "").lower() != "executive":
        return {}

    from apps.users.superusers.views.superuser_views import get_user_dashboard_url

    return {
        "enterprise_modules": build_executive_modules(request.user),
        "active_user_role": "executive",
        "user_dashboard_url": get_user_dashboard_url(request.user),
    }
