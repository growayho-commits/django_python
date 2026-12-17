from django.urls import path
from apps.users.members.views import member_views

app_name = 'members'

from apps.users.members.views import member_id_views

urlpatterns = [
    path("id-card/", member_id_views.my_digital_member_card_view, name="my_digital_member_card"),
    path("m/<str:member_id>/", member_id_views.public_member_verify_view, name="public_member_verify"),
    path("api/pos-lookup/", member_id_views.pos_lookup_member_api, name="pos_lookup_member_api"),
    path('dashboard/', member_views.member_dashboard_view, name='dashboard'),
    path('catalogs/', member_views.member_catalogs_view, name='catalogs'),
    path('catalogs/add-to-cart/<int:product_id>/', member_views.add_to_cart_view, name='add_to_cart'),
    path('catalogs/toggle-wishlist/<int:product_id>/', member_views.toggle_wishlist_view, name='toggle_wishlist'),
    path('orders/', member_views.member_orders_view, name='orders'),
    path('profile/', member_views.member_profile_view, name='profile'),
    path('requests/', member_views.member_requests_view, name='requests'),
    path('services/', member_views.member_services_view, name='services'),
]