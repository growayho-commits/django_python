from rest_framework import serializers
from apps.catalogs.specifications.models.specification_profile import SpecificationProfile

class SpecificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = SpecificationProfile
        fields = "__all__"