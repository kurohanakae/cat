from .nested_serializers import (
    AttendeeSerializer,
    AgendaSerializer,
    ActionItemSerializer,
)

from rest_framework import serializers

from .models import Meeting

from audit.models import AuditLog


class MeetingSerializer(serializers.ModelSerializer):

    division_name = serializers.CharField(
        source='division.name',
        read_only=True,
        allow_null=True,
    )

    plant_name = serializers.CharField(
        source='plant.name',
        read_only=True,
        allow_null=True,
    )

    folder_name = serializers.CharField(
        source='folder.name',
        read_only=True,
        allow_null=True,
    )

    created_by_name = serializers.CharField(
        source='created_by.username',
        read_only=True,
    )

    updated_by_name = serializers.CharField(
        source='updated_by.username',
        read_only=True,
    )

    cc_emails = serializers.ListField(
        child=serializers.EmailField(),
        required=False,
        max_length=50,
    )

    attendees = AttendeeSerializer(
        many=True,
        required=False,
        max_length=100,
    )

    agenda_items = AgendaSerializer(
        many=True,
        required=False,
        max_length=60,
    )

    action_items = ActionItemSerializer(
        many=True,
        required=False,
        max_length=120,
    )

    class Meta:
        model = Meeting

        fields = [
            'id',
            'number',
            'subject',
            'date',
            'start_time',
            'end_time',
            'location',
            'division',
            'division_name',
            'plant',
            'plant_name',
            'folder',
            'folder_name',
            'cc_emails',
            'created_by_name',
            'updated_by_name',
            'revision',
            'created_at',
            'updated_at',
            'deleted_at',
            'attendees',
            'agenda_items',
            'action_items',
        ]

        read_only_fields = [
            'id',
            'number',
            'revision',
            'created_at',
            'updated_at',
            'deleted_at',
        ]

    def validate_subject(self, value):
        value = value.strip()

        if not value:
            raise serializers.ValidationError(
                'Meeting subject is required.'
            )

        return value

    def validate(self, attrs):

        instance = self.instance

        start = attrs.get(
            'start_time',
            getattr(instance, 'start_time', None),
        )

        end = attrs.get(
            'end_time',
            getattr(instance, 'end_time', None),
        )

        if start and end and end <= start:
            raise serializers.ValidationError({
                'end_time': (
                    'End time must be after start time.'
                ),
            })

        for field in ('division', 'plant'):

            obj = attrs.get(field)

            if obj and not obj.is_active:

                old_id = getattr(
                    instance,
                    f'{field}_id',
                    None,
                )

                if obj.pk != old_id:
                    raise serializers.ValidationError({
                        field: 'This option is inactive.',
                    })

        return attrs


class RevisionSerializer(serializers.Serializer):

    revision = serializers.IntegerField(
        min_value=1,
    )


class AuditHistorySerializer(serializers.ModelSerializer):

    class Meta:
        model = AuditLog

        fields = [
            'id',
            'event',
            'actor_name',
            'device_name',
            'revision',
            'changes',
            'created_at',
        ]

        read_only_fields = fields
