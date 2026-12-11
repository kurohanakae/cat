from rest_framework import serializers

from .models import Person


class PersonSerializer(serializers.ModelSerializer):

    division_name = serializers.CharField(
        source='division.name',
        read_only=True,
        allow_null=True,
    )

    class Meta:
        model = Person

        fields = [
            'id',
            'name',
            'email',
            'division',
            'division_name',
            'organization_name',
            'is_active',
        ]

        read_only_fields = fields
