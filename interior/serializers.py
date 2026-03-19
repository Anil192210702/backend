from rest_framework import serializers
from .models import CeilingEstimate, CeilingPackage

class LocationInputSerializer(serializers.Serializer):
    state = serializers.CharField()
    city = serializers.CharField()

class CeilingEstimateSerializer(serializers.ModelSerializer):
    multiplier = serializers.FloatField(required=False, default=1.0)

    class Meta:
        model = CeilingEstimate
        fields = '__all__'
        read_only_fields = ['total_sqft', 'total_cost']