import uuid

from django.conf import settings
from django.db import models


class AuditLog(models.Model):

    class Event(models.TextChoices):
        CREATED = 'created', 'Created'
        EDITED = 'edited', 'Edited'
        DELETED = 'deleted', 'Deleted'
        RESTORED = 'restored', 'Restored'
        DELETE_DENIED = 'delete_denied', 'Delete denied'
        ACTION_COMPLETED = 'action_completed', 'Action completed'
        ACTION_REOPENED = 'action_reopened', 'Action reopened'
        EVIDENCE_ADDED = 'evidence_added', 'Evidence added'
        EVIDENCE_REMOVED = 'evidence_removed', 'Evidence removed'

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    meeting = models.ForeignKey(
        'meetings.Meeting',
        on_delete=models.PROTECT,
        related_name='audit_logs',
    )

    event = models.CharField(
        max_length=30,
        choices=Event.choices,
        db_index=True,
    )

    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='audit_logs',
    )

    device = models.ForeignKey(
        'devices.Device',
        on_delete=models.PROTECT,
        related_name='audit_logs',
    )

    actor_name = models.CharField(max_length=150)

    device_name = models.CharField(max_length=100)

    meeting_number = models.CharField(max_length=50)

    meeting_subject = models.CharField(max_length=255)

    revision = models.PositiveIntegerField()

    changes = models.JSONField(
        default=list,
        blank=True,
    )

    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True,
    )

    user_agent = models.TextField(blank=True)

    created_at = models.DateTimeField(
        auto_now_add=True,
        db_index=True,
    )

    class Meta:
        ordering = ['-created_at', '-id']

        indexes = [
            models.Index(
                fields=['meeting', 'revision'],
            ),
        ]

    def __str__(self):
        return (
            f'{self.meeting_number} - '
            f'{self.event} - '
            f'{self.actor_name}'
        )
