from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.shortcuts import redirect, render

from apps.systems.selectors.systems_portal_selectors import SystemsPortalSelector
from apps.systems.services.copilot_service import answer_copilot_query
from apps.systems.services.risk_warning_service import scan_risk_warnings
from apps.users.sellers.models.seller_addons import SellerAddonSubscription
from apps.systems.services.systems_portal_service import SystemsPortalService
from apps.users.superusers.services.role_request_service import get_user_current_role


def _can_access_systems(user) -> bool:
    if user.is_superuser:
        return True
    if get_user_current_role(user) == "executive":
        return SystemsPortalSelector.is_systems_executive(user)
    return False


@login_required
def systems_command_center_view(request):
    """Analytics, Demand Forecasting, AI Copilot, Audit/Fraud Alerts & External Integrations."""
    if not _can_access_systems(request.user):
        messages.error(request, "Permission denied. Systems access required.")
        return redirect("users:role_dashboard_redirect")

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "add_integration":
            service_name = request.POST.get("service_name", "").strip()
            webhook_url = request.POST.get("webhook_url", "").strip()
            api_key = request.POST.get("api_key", "").strip()
            if service_name:
                try:
                    SystemsPortalService.add_integration(request.user, service_name, webhook_url, api_key)
                    messages.success(request, f"Integration '{service_name}' added.")
                except IntegrityError:
                    messages.error(request, f"Integration '{service_name}' already exists.")
        elif action == "toggle_integration":
            integ = SystemsPortalService.toggle_integration(request.POST.get("integration_id"))
            messages.info(request, f"Integration '{integ.service_name}' updated.")
        return redirect("systems:command_center")

    metrics, top_items, audit_logs, integrations = SystemsPortalSelector.get_command_center_metrics()
    forecast_rows = [
        {
            "name": row["catalogue__name"],
            "sku": row["catalogue__sku"],
            "units_30d": row["units_sold"] or 0,
            "projected_next_30d": int((row["units_sold"] or 0) * 1.15) + 1,
            "orders": row["order_count"],
        }
        for row in top_items
    ]
    warnings = scan_risk_warnings(request.user)
    c_role = request.GET.get("copilot_role", "superuser").strip()
    saas_active = SellerAddonSubscription.objects.filter(is_active=True).count()
    copilot_query = request.GET.get("copilot_q", "").strip()
    return render(request, "systems/command_center.html", {
        "metrics": metrics,
        "forecast_rows": forecast_rows,
        "copilot_query": copilot_query,
        "copilot_role": c_role, "risk_warnings": warnings, "saas_active": saas_active, "copilot_answer": answer_copilot_query(copilot_query, metrics, c_role, warnings),
        "audit_logs": audit_logs,
        "integrations": integrations,
        "feed_url": request.build_absolute_uri("/api/v1/systems/portal/external-feed/"),
        "enquiry_url": request.build_absolute_uri("/api/v1/systems/portal/external-enquiry/"),
    })
