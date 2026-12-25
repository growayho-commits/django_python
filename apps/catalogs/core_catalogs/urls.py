from .views.catalogue_form_views import catalogue_form_view
from apps.catalogs.core_catalogs.views.hygiene_views import hygiene_queue_view, hygiene_merge_api, hygiene_fix_gs1_api
from apps.catalogs.core_catalogs.views.shared_reference_views import shared_reference_search_api, shared_reference_clone_api
from .views.marketplace_portal_views import marketplace_autocomplete_api
from .views.onboarding_api_views import purchase_bill_snap_api, voice_catalogue_entry_api
from django.urls import path
from .views.core_catalog_views import CoreCatalogListCreateAPIView
from .views.catalogue_portal_views import (
    add_to_cart_session_view,
    ai_analyze_catalogue_api,
    approve_catalogue_view,
    catalogue_detail_view,
    catalogue_marketplace_view,
    barcode_lookup_api,
    worldwide_search_api,
    worldwide_bulk_import_api,
    catalogue_workspace_view,
    category_autocomplete_api,
    configure_catalogue_pricing_view,
    external_url_import_api,
    manage_bundles_view,
    manage_catalogue_details_view,
    manage_categories_view,
    my_wishlist_view,
    submit_catalogue_review_view,
    sync_external_catalogue_view,
    toggle_wishlist_view,
)

app_name = 'core_catalogs'

urlpatterns = [
    path("api/marketplace-autocomplete/", marketplace_autocomplete_api, name="marketplace_autocomplete"),
    path('core-catalog-list-create-a-p-i/', CoreCatalogListCreateAPIView.as_view(), name='core_catalog_list_create_a_p_i'),
    path('workspace/', catalogue_workspace_view, name='catalogue_workspace'),
    path('new/', catalogue_form_view, name='catalogue_new'),
    path('<int:pk>/edit/', catalogue_form_view, name='catalogue_edit'),
    path('manage-details/<int:pk>/', manage_catalogue_details_view, name='manage_catalogue_details'),
    path('categories/', manage_categories_view, name='manage_categories'),
    path('categories-search/', category_autocomplete_api, name='category_autocomplete_api'),
    path('bundles/', manage_bundles_view, name='manage_bundles'),
    path('wishlist/', my_wishlist_view, name='my_wishlist'),
    path('configure-pricing/<int:pk>/', configure_catalogue_pricing_view, name='configure_catalogue_pricing'),
    path('ai-analyze/', ai_analyze_catalogue_api, name='ai_analyze_catalogue_api'),
    path('barcode-lookup/', barcode_lookup_api, name='barcode_lookup_api'),
    path('worldwide-search/', worldwide_search_api, name='worldwide_search_api'),
    path('hygiene/', hygiene_queue_view, name='hygiene_queue'),
    path('hygiene/merge/', hygiene_merge_api, name='hygiene_merge_api'),
    path('hygiene/fix-gs1/', hygiene_fix_gs1_api, name='hygiene_fix_gs1_api'),
    path('shared-reference-search/', shared_reference_search_api, name='shared_reference_search_api'),
    path('shared-reference-clone/', shared_reference_clone_api, name='shared_reference_clone_api'),
    path('worldwide-bulk-import/', worldwide_bulk_import_api, name='worldwide_bulk_import_api'),
    path('external-import/', external_url_import_api, name='external_url_import_api'),
    path('purchase-bill-snap/', purchase_bill_snap_api, name='purchase_bill_snap_api'),
    path('voice-entry/', voice_catalogue_entry_api, name='voice_catalogue_entry_api'),
    path('sync/<int:pk>/', sync_external_catalogue_view, name='sync_external_catalogue'),
    path('approve/<int:pk>/', approve_catalogue_view, name='approve_catalogue'),
    path('marketplace/', catalogue_marketplace_view, name='catalogue_marketplace'),
    path('marketplace/<int:pk>/', catalogue_detail_view, name='catalogue_detail'),
    path('wishlist/toggle/<int:pk>/', toggle_wishlist_view, name='toggle_wishlist'),
    path('review/submit/<int:pk>/', submit_catalogue_review_view, name='submit_catalogue_review'),
    path('cart/add/<int:pk>/', add_to_cart_session_view, name='add_to_cart_session'),
]
