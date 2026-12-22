from apps.systems.integrations.views.plugin_views import plugin_manager_view
from django.urls import include, path

from apps.systems.views.systems_portal_views import (
    ai_auto_rfq_api_view,
    ai_concierge_api_view,
    ai_copilot_chat_view,
    ai_price_advisor_api_view,
    erp_catalog_sync_api_view,
    erp_member_sync_api_view,
    erp_seller_sync_api_view,
    external_catalogue_feed_view,
    external_enquiry_webhook_view,
    external_stock_sync_webhook_view,
    pwa_manifest_view,
    pwa_service_worker_view,
    systems_command_center_view,
)

app_name = 'systems'

urlpatterns = [
    path('plugins/', plugin_manager_view, name='plugin_manager'),
    path('analytics/', include('apps.systems.analytics.urls')),
    path('audits/', include('apps.systems.audits.urls')),
    path('integrations/', include('apps.systems.integrations.urls')),
    path('portal/', systems_command_center_view, name='command_center'),
    path('portal/ai-concierge/', ai_concierge_api_view, name='ai_concierge'),
    path('portal/ai-copilot/', ai_copilot_chat_view, name='ai_copilot'),
    path('portal/ai-auto-rfq/', ai_auto_rfq_api_view, name='ai_auto_rfq'),
    path('portal/ai-price-advisor/', ai_price_advisor_api_view, name='ai_price_advisor'),
    path('erp-seller-sync/', erp_seller_sync_api_view, name='erp_seller_sync'),
    path('erp-catalog-sync/', erp_catalog_sync_api_view, name='erp_catalog_sync'),
    path('erp-member-sync/', erp_member_sync_api_view, name='erp_member_sync'),
    path('portal/external-feed/', external_catalogue_feed_view, name='external_feed'),
    path('portal/external-enquiry/', external_enquiry_webhook_view, name='external_enquiry'),
    path('portal/external-stock-sync/', external_stock_sync_webhook_view, name='external_stock_sync'),
    path('pwa/manifest.json', pwa_manifest_view, name='pwa_manifest'),
    path('pwa/sw.js', pwa_service_worker_view, name='pwa_sw'),
]
