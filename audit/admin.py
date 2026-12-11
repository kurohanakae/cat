from django.contrib import admin

from .models import AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):

    list_display = (
        'meeting_number',
        'event',
        'actor_name',
        'device_name',
        'revision',
        'created_at',
    )

    list_filter = (
        'event',
        'created_at',
    )

    search_fields = (
        'meeting_number',
        'meeting_subject',
        'actor_name',
        'device_name',
    )

    date_hierarchy = 'created_at'

    list_per_page = 50

    def has_add_permission(self, request):
        return False

    def has_change_permission(
        self, request, obj=None
    ):
        return False

    def has_delete_permission(
        self, request, obj=None
    ):
        return False
