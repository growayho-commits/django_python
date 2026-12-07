from django.urls import path
from .views.gateway_views import PaymentGatewayViewSet
from .views.webhook_views import razorpay_webhook_view

app_name = 'payment_gateways'

urlpatterns = [
    path('payment-gateway/', PaymentGatewayViewSet.as_view({'get': 'list', 'post': 'create', 'put': 'update', 'delete': 'destroy'}), name='payment_gateway'),
    path("razorpay-webhook/", razorpay_webhook_view, name="razorpay_webhook"),
]
