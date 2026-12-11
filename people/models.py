from django.db import models

from organization.models import Division


class Person(models.Model):

    name = models.CharField(
        max_length=100,
        db_index=True,
    )

    email = models.EmailField(
        blank=True,
    )

    division = models.ForeignKey(
        Division,
        on_delete=models.PROTECT,
        related_name='people',
        null=True,
        blank=True,
    )

    organization_name = models.CharField(
        max_length=150,
        blank=True,
    )

    is_active = models.BooleanField(
        default=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ['name']
        verbose_name_plural = 'People'

    def __str__(self):
        return self.name
