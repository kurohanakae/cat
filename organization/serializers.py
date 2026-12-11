from rest_framework import serializers

from .models import Division, Plant


class DivisionSerializer(serializers.ModelSerializer):

    class Meta:
        model = Division
        fields = ['id', 'name', 'is_active']
        read_only_fields = fields


class PlantSerializer(serializers.ModelSerializer):

    class Meta:
        model = Plant
        fields = ['id', 'name', 'is_active']
        read_only_fields = fields
