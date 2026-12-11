from rest_framework import serializers

from .models import (
    MeetingAttendee,
    MeetingAgenda,
    ActionItem,
    ActionAssignment,
)


class AttendeeSerializer(serializers.ModelSerializer):

    id = serializers.IntegerField(required=False)

    person = serializers.PrimaryKeyRelatedField(
        read_only=True,
    )

    person_id = serializers.IntegerField(
        required=False,
        min_value=1,
        write_only=True,
    )

    class Meta:
        model = MeetingAttendee

        fields = [
            'id',
            'person',
            'person_id',
            'name',
            'email',
            'division_name',
            'attendance',
            'position',
        ]

        validators = []


class AgendaSerializer(serializers.ModelSerializer):

    id = serializers.IntegerField(required=False)

    class Meta:
        model = MeetingAgenda

        fields = [
            'id',
            'topic',
            'position',
        ]


class AssignmentSerializer(serializers.ModelSerializer):

    person = serializers.PrimaryKeyRelatedField(
        read_only=True,
    )

    person_id = serializers.IntegerField(
        required=False,
        min_value=1,
        write_only=True,
    )

    class Meta:
        model = ActionAssignment

        fields = [
            'person',
            'person_id',
            'name',
            'email',
        ]

        validators = []


class ActionItemSerializer(serializers.ModelSerializer):

    id = serializers.UUIDField(required=False)

    assignments = AssignmentSerializer(
        many=True,
        required=False,
        max_length=30,
    )

    pic_emails = serializers.ListField(
        child=serializers.EmailField(),
        required=False,
        max_length=50,
    )

    evidence_count = serializers.IntegerField(
        source='evidence.count',
        read_only=True,
    )

    class Meta:
        model = ActionItem

        fields = [
            'id',
            'discussion',
            'solution',
            'due_date',
            'assignments',
            'pic_emails',
            'remarks',
            'status',
            'priority',
            'reminder_minutes',
            'position',
            'completed_at',
            'evidence_count',
        ]

        read_only_fields = [
            'completed_at',
        ]
