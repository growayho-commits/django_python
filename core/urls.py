from django.conf import settings
from django.urls import re_path
from django.views.static import serve
"""
Tier-1 Core Main URL Configuration â€” 9-Tier Enterprise Architecture
Auto-synchronized by cli/create_urls.py (Namespaced & Root Handled)
"""
from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView


from django.http import HttpResponse
from apps.users.sellers.views.storefront_views import seller_mini_storefront_view
from apps.systems.views.external_api_views import pwa_install_page_view, pwa_service_worker_view


def robots_txt_view(request):
    lines = [
        "User-agent: *",
        "Allow: /",
        "Disallow: /admin/",
        f"Sitemap: https://brovex.in/sitemap.xml",
    ]
    return HttpResponse("\n".join(lines), content_type="text/plain")


def sitemap_xml_view(request):
    from apps.catalogs.core_catalogs.models.core_catalog_models import CoreCatalogProfile
    from apps.professional_network.profiles.models.skill_profile import ProfessionalProfile
    urls = [
        "https://brovex.in/api/v1/users/superusers/guest-home/",
        "https://brovex.in/api/v1/users/superusers/guest-services/",
    ]
    for cid in CoreCatalogProfile.objects.filter(approval_status="approved").values_list("id", flat=True)[:500]:
        urls.append(f"https://brovex.in/api/v1/catalogs/core_catalogs/marketplace/{cid}/")
    for sid in ProfessionalProfile.objects.filter(approval_status="approved").values_list("id", flat=True)[:500]:
        urls.append(f"https://brovex.in/api/v1/professional_network/portal/provider/{sid}/")
    items = "".join(f"<url><loc>{u}</loc></url>" for u in urls)
    xml = f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{items}</urlset>'
    return HttpResponse(xml, content_type="application/xml")

urlpatterns = [
    path('robots.txt', robots_txt_view, name='robots_txt'),
    path('sitemap.xml', sitemap_xml_view, name='sitemap_xml'),
    # Direct Root mapping to Guest Home page view
    path('', RedirectView.as_view(pattern_name='users:guest_home', permanent=False), name='home'),
    # Django Admin Panel
    path('admin/', admin.site.urls),
    # --- Tier-3: Group App API Routers ---
    path('api/v1/common/', include(('apps.common.urls', 'common'))),
    path('api/v1/catalogs/', include(('apps.catalogs.urls', 'catalogs'))),
    path('api/v1/customer_supports/', include(('apps.customer_supports.urls', 'customer_supports'))),
    path('api/v1/finances/', include(('apps.finances.urls', 'finances'))),
    path('api/v1/purchases/', include(('apps.purchases.urls', 'purchases'))),
    path('api/v1/manufacturing/', include(('apps.manufacturing.urls', 'manufacturing'))),
    path('api/v1/logistics/', include(('apps.logistics.urls', 'logistics'))),
    path('api/v1/marketing_leads/', include(('apps.marketing_leads.urls', 'marketing_leads'))),
    path('api/v1/professional_network/', include(('apps.professional_network.urls', 'professional_network'))),
    path('api/v1/systems/', include(('apps.systems.urls', 'systems'))),
    path('api/v1/users/', include(('apps.users.urls', 'users'))),
]

urlpatterns += [re_path(r"^media/(?P<path>.*)$", serve, {"document_root": settings.MEDIA_ROOT})]
urlpatterns += [
    path("app/", pwa_install_page_view, name="pwa_install"),
    path("sw.js", pwa_service_worker_view, name="pwa_sw_root"),
    path("<slug:store_slug>/", seller_mini_storefront_view, name="seller_mini_storefront"),
]
