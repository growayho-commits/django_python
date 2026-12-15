from rest_framework import serializers
from ..models.gateway_profile import PaymentGatewayConfig

class PaymentGatewayConfigSerializer(serializers.ModelSerializer):
    class Meta:
        model = PaymentGatewayConfig
        fields = "__all__"
        extra_kwargs = {'api_secret': {'write_only': True}}