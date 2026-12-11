
import uuid

from django.conf import settings
from django.db import models


class Device(models.Model):

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='devices',
    )

    name = models.CharField(max_length=100)

    browser = models.CharField(
        max_length=100,
        blank=True,
    )

    operating_system = models.CharField(
        max_length=100,
        blank=True,
    )

    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True,
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    last_seen = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ['-last_seen']

    def __str__(self):
        return f'{self.name} ({self.user.username})'
