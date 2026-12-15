from rest_framework import serializers
from apps.professional_network.models import ProfessionalProfile, ServiceRequest

class ProfessionalProfileSerializer(serializers.ModelSerializer):
    user_username = serializers.ReadOnlyField(source='user.username')
    user_email = serializers.ReadOnlyField(source='user.email')

    class Meta:
        model = ProfessionalProfile
        fields = "__all__"
        read_only_fields = "__all__"


class ServiceRequestSerializer(serializers.ModelSerializer):
    client_username = serializers.ReadOnlyField(source='client.username')
    professional_title = serializers.ReadOnlyField(source='professional.title')

    class Meta:
        model = ServiceRequest
        fields = "__all__"
        read_only_fields = "__all__"