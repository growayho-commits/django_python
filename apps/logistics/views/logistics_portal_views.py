from apps.logistics.views.shipment_views import _can_manage_logistics, logistics_dashboard_view
from apps.logistics.views.transfer_return_views import (
    logistics_returns_portal_view,
    warehouse_transfers_portal_view,
)

__all__ = [
    "_can_manage_logistics",
    "logistics_dashboard_view",
    "warehouse_transfers_portal_view",
    "logistics_returns_portal_view",
]
