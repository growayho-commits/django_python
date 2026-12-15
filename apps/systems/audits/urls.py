from django.urls import path
from .views.audit_views import AuditLogViewSet

app_name = 'audits'

urlpatterns = [
    path('audit-log/', AuditLogViewSet.as_view({'get': 'list'}), name='audit_log'),
]
