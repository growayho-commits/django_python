from apps.professional_network.views.service_desk_views import machine_qr_portal_view
from django.urls import include, path

from .views.professional_views import ProfessionalProfileViewSet, ServiceRequestViewSet
from .views.service_portal_views import (
    service_directory_view,
    service_provider_detail_view,
    service_workspace_view,
)

from .views.service_desk_views import service_desk_api, service_desk_form_view, service_desk_workspace_view
from .views.workspace_views import service_form_view

app_name = 'professional_network'

urlpatterns = [
    path("portal/machine/<str:machine_code>/", machine_qr_portal_view, name="machine_qr_portal"),
    path('enquiries/', include('apps.professional_network.enquiries.urls')),
    path('profiles/', include('apps.professional_network.profiles.urls')),
    path('ratings/', include('apps.professional_network.ratings.urls')),
    path('search_engine/', include('apps.professional_network.search_engine.urls')),
    path('service_categries/', include('apps.professional_network.service_categries.urls')),
    path('portal/', service_directory_view, name='service_directory'),
    path('portal/provider/<int:pk>/', service_provider_detail_view, name='service_provider_detail'),
    path('portal/workspace/', service_workspace_view, name='service_workspace'),
    path('portal/workspace/new/', service_form_view, name='service_new'),
    path('portal/workspace/<int:pk>/edit/', service_form_view, name='service_edit'),
    path('portal/desk/', service_desk_workspace_view, name='service_desk_workspace'),
    path('portal/desk/new/', service_desk_form_view, name='service_desk_new'),
    path('portal/desk/calls/', service_desk_workspace_view, {'forced_type': 'CALL'}, name='service_calls_page'),
    path('portal/desk/calls/new/', service_desk_form_view, {'forced_type': 'CALL'}, name='service_calls_new'),
    path('portal/desk/installations/', service_desk_workspace_view, {'forced_type': 'INSTALLATION'}, name='service_installations_page'),
    path('portal/desk/installations/new/', service_desk_form_view, {'forced_type': 'INSTALLATION'}, name='service_installations_new'),
    path('portal/desk/reports/', service_desk_workspace_view, {'forced_type': 'REPORT'}, name='service_reports_page'),
    path('portal/desk/reports/new/', service_desk_form_view, {'forced_type': 'REPORT'}, name='service_reports_new'),
    path('portal/desk/amc/', service_desk_workspace_view, {'forced_type': 'AMC'}, name='service_amc_page'),
    path('portal/desk/amc/new/', service_desk_form_view, {'forced_type': 'AMC'}, name='service_amc_new'),
    path('api/desk/', service_desk_api, name='service_desk_api'),
    path('professional-profile/', ProfessionalProfileViewSet.as_view({'get': 'list', 'post': 'create', 'put': 'update', 'delete': 'destroy'}), name='professional_profile'),
    path('service-request/', ServiceRequestViewSet.as_view({'get': 'list', 'post': 'create', 'put': 'update', 'delete': 'destroy'}), name='service_request'),
]