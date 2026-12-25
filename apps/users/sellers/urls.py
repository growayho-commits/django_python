from .views.pos_khata_views import pos_bill_new_view
from django.urls import path
from . import views

app_name = 'sellers'

urlpatterns = [
    path('', views.overview_view, name='overview'),
    path('overview/', views.overview_view, name='overview'),
    path('products/', views.products_view, name='products'),
    path('inventory/', views.inventory_view, name='inventory'),
    path('orders/', views.orders_view, name='orders'),
    path('payouts/', views.payouts_view, name='payouts'),
    path('support/', views.support_view, name='support'),
    path('pos-khata/', views.pos_khata_view, name='pos_khata'),
    path('pos-khata/new/', pos_bill_new_view, name='pos_bill_new'),
    path('bom-gst/', views.bom_gst_view, name='bom_gst'),
    path('erp-toolkit/', views.erp_toolkit_view, name='erp_toolkit'),
    path('erp-sso/', views.erp_sso_redirect_view, name='erp_sso_redirect'),
    path('gstr1-export/', views.export_gstr1_json_view, name='gstr1_export'),
    path('profile/', views.profile_view, name='profile'),
]