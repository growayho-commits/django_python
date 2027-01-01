from django.urls import path
from apps.common.auth_views import common_auth_portal_view, login_view, logout_view, register_view
from apps.common.views import coverage_scopes_api
from apps.common.geo_views import geo_lookup_api

app_name = 'common'

urlpatterns = [
    path('auth/', common_auth_portal_view, name='auth_portal'),
    path('login/', login_view, name='login'),
    path('register/', register_view, name='register'),
    path('logout/', logout_view, name='logout'),
    path('coverage-scopes/', coverage_scopes_api, name='coverage_scopes'),
    path('geo/', geo_lookup_api, name='geo_lookup'),
]
