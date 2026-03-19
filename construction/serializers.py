from rest_framework import serializers
from .models import Project, MaterialEstimate

class ProjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Project
        fields = '__all__'

class EstimateSerializer(serializers.ModelSerializer):
    class Meta:
        model = MaterialEstimate
        fields = '__all__'