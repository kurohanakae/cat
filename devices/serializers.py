
from rest_framework import serializers

from .models import Device


class DeviceSerializer(serializers.ModelSerializer):

    class Meta:
        model = Device

        fields = [
            'id',
            'name',
            'browser',
            'operating_system',
            'ip_address',
            'is_active',
            'created_at',
            'last_seen',
        ]

        read_only_fields = fields


class DeviceRegistrationSerializer(serializers.Serializer):

    device_id = serializers.UUIDField(
        required=False,
        allow_null=True,
    )

    name = serializers.CharField(
        min_length=2,
        max_length=100,
        trim_whitespace=True,
    )

    browser = serializers.CharField(
        max_length=100,
        required=False,
        allow_blank=True,
    )

    operating_system = serializers.CharField(
        max_length=100,
        required=False,
        allow_blank=True,
    )


class DeviceRenameSerializer(serializers.Serializer):

    name = serializers.CharField(
        min_length=2,
        max_length=100,
        trim_whitespace=True,
    )
