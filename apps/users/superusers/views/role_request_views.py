from apps.users.superusers.views.role_request_admin_views import (
    assign_role_view,
    handle_role_request,
    manage_roles_view,
    toggle_role_status_view,
    update_role_requirement,
)
from apps.users.superusers.views.role_request_api_views import (
    SuperuserRoleUpgradeRequestManageView,
    UserRoleUpgradeRequestAPIView,
)
from apps.users.superusers.views.role_request_submit_views import submit_role_request_view

role_request_view = submit_role_request_view

__all__ = [
    "submit_role_request_view",
    "role_request_view",
    "manage_roles_view",
    "handle_role_request",
    "assign_role_view",
    "toggle_role_status_view",
    "update_role_requirement",
    "UserRoleUpgradeRequestAPIView",
    "SuperuserRoleUpgradeRequestManageView",
]
