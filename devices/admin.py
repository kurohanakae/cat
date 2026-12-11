
from django.contrib import admin

from .models import Device


@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'user',
        'browser',
        'operating_system',
        'ip_address',
        'is_active',
        'last_seen',
    )

    list_filter = (
        'is_active',
        'operating_system',
        'browser',
    )

    search_fields = (
        'name',
        'user__username',
        'ip_address',
    )

    readonly_fields = (
        'id',
        'created_at',
        'last_seen',
    )
