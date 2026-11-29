from apps.systems.analytics.models.analytics_profile import AnalyticsProfile
from apps.systems.audits.models.audit_profile import AuditLogProfile
from apps.systems.integrations.models.integration_profile import IntegrationProfile


class SystemsSmallSelector:
    @staticmethod
    def all_analytics(): return AnalyticsProfile.objects.all()

    @staticmethod
    def all_audits(): return AuditLogProfile.objects.all().order_by('-created_at')

    @staticmethod
    def all_integrations(): return IntegrationProfile.objects.all()
