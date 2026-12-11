from django.contrib import admin

from .models import (
    MeetingFolder,
    Meeting,
    MeetingAttendee,
    MeetingAgenda,
    ActionItem,
    ActionAssignment,
    Evidence,
)


class ReadOnlyAdmin(admin.ModelAdmin):

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(MeetingFolder)
class MeetingFolderAdmin(ReadOnlyAdmin):

    list_display = (
        'name',
        'created_at',
    )

    search_fields = ('name',)


@admin.register(Meeting)
class MeetingAdmin(ReadOnlyAdmin):

    list_display = (
        'number',
        'subject',
        'date',
        'division',
        'plant',
        'revision',
        'created_by',
        'updated_at',
        'deleted_at',
    )

    list_filter = (
        'division',
        'plant',
        'date',
    )

    search_fields = (
        'number',
        'subject',
        'location',
    )


@admin.register(MeetingAttendee)
class MeetingAttendeeAdmin(ReadOnlyAdmin):

    list_display = (
        'name',
        'meeting',
        'division_name',
        'attendance',
    )

    search_fields = (
        'name',
        'email',
        'meeting__subject',
    )


@admin.register(MeetingAgenda)
class MeetingAgendaAdmin(ReadOnlyAdmin):

    list_display = (
        'meeting',
        'topic',
        'position',
    )


@admin.register(ActionItem)
class ActionItemAdmin(ReadOnlyAdmin):

    list_display = (
        'meeting',
        'discussion',
        'status',
        'priority',
        'due_date',
    )

    list_filter = (
        'status',
        'priority',
        'due_date',
    )


@admin.register(ActionAssignment)
class ActionAssignmentAdmin(ReadOnlyAdmin):

    list_display = (
        'name',
        'action',
        'assigned_at',
    )


@admin.register(Evidence)
class EvidenceAdmin(ReadOnlyAdmin):

    list_display = (
        'original_name',
        'evidence_type',
        'action',
        'uploaded_by',
        'uploaded_device',
        'created_at',
    )

    list_filter = (
        'evidence_type',
        'created_at',
    )
