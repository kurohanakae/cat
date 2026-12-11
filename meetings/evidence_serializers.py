
from pathlib import Path

from rest_framework import serializers

from .models import Evidence


MAX_UPLOAD_SIZE = 50 * 1024 * 1024

ALLOWED_EXTENSIONS = {
    'photo': {
        '.jpg', '.jpeg', '.png', '.webp', '.gif',
    },
    'video': {
        '.mp4', '.mov', '.webm', '.m4v',
    },
    'audio': {
        '.mp3', '.wav', '.m4a', '.ogg',
    },
    'file': {
        '.pdf', '.doc', '.docx',
        '.xls', '.xlsx',
        '.ppt', '.pptx',
        '.txt', '.csv',
    },
}


class EvidenceSerializer(serializers.ModelSerializer):

    uploaded_by_name = serializers.CharField(
        source='uploaded_by.username',
        read_only=True,
    )

    device_name = serializers.CharField(
        source='uploaded_device.name',
        read_only=True,
    )

    download_url = serializers.SerializerMethodField()

    class Meta:
        model = Evidence

        fields = [
            'id',
            'evidence_type',
            'original_name',
            'mime_type',
            'file_size',
            'note',
            'uploaded_by_name',
            'device_name',
            'created_at',
            'download_url',
        ]

        read_only_fields = fields

    def get_download_url(self, obj):

        if not obj.file:
            return None

        return (
            f'/api/v1/evidence/'
            f'{obj.id}/download/'
        )


class EvidenceUploadSerializer(serializers.Serializer):

    revision = serializers.IntegerField(
        min_value=1,
    )

    evidence_type = serializers.ChoiceField(
        choices=Evidence.Type.choices,
    )

    file = serializers.FileField(
        required=False,
        allow_empty_file=False,
    )

    note = serializers.CharField(
        required=False,
        allow_blank=True,
        max_length=10000,
    )

    def validate(self, attrs):

        evidence_type = attrs['evidence_type']
        uploaded_file = attrs.get('file')
        note = attrs.get('note', '').strip()

        if evidence_type == Evidence.Type.NOTE:

            if not note:
                raise serializers.ValidationError({
                    'note': 'Evidence note is required.',
                })

            if uploaded_file:
                raise serializers.ValidationError({
                    'file': 'Note evidence cannot contain a file.',
                })

        else:

            if not uploaded_file:
                raise serializers.ValidationError({
                    'file': 'A file is required.',
                })

            if uploaded_file.size > MAX_UPLOAD_SIZE:
                raise serializers.ValidationError({
                    'file': 'Maximum file size is 50 MB.',
                })

            extension = Path(
                uploaded_file.name
            ).suffix.lower()

            allowed = ALLOWED_EXTENSIONS.get(
                evidence_type,
                set(),
            )

            if extension not in allowed:
                raise serializers.ValidationError({
                    'file': 'Unsupported file extension.',
                })

        attrs['note'] = note

        return attrs
