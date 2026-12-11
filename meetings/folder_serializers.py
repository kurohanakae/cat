
from rest_framework import serializers

from .models import MeetingFolder


class MeetingFolderSerializer(serializers.ModelSerializer):

    meeting_count = serializers.IntegerField(
        read_only=True,
        default=0,
    )

    class Meta:

        model = MeetingFolder

        fields = [
            'id',
            'name',
            'meeting_count',
            'created_at',
        ]

        read_only_fields = [
            'id',
            'meeting_count',
            'created_at',
        ]

        extra_kwargs = {
            'name': {
                'max_length': 100,
            },
        }

    def validate_name(self, value):

        value = ' '.join(value.split())

        if not value:

            raise serializers.ValidationError(
                'Folder name is required.'
            )

        if any(ord(char) < 32 for char in value):

            raise serializers.ValidationError(
                'Invalid folder name.'
            )

        queryset = MeetingFolder.objects.filter(
            name__iexact=value,
        )

        if self.instance:

            queryset = queryset.exclude(
                pk=self.instance.pk,
            )

        if queryset.exists():

            raise serializers.ValidationError(
                'A folder with this name already exists.'
            )

        return value
