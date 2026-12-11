from .nested_services import (
    nested_snapshot,
    sync_meeting_children,
)

from django.core.exceptions import ValidationError
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone

from rest_framework.exceptions import (
    PermissionDenied,
    ValidationError as APIValidationError,
)

from accounts.permissions import (
    is_cat_admin,
    is_cat_user,
)

from audit.models import AuditLog
from audit.services import (
    compare_changes,
    record_audit,
)

from devices.models import Device

from .exceptions import RevisionConflict
from .models import Meeting, MeetingSequence


EDITABLE_FIELDS = (
    'subject',
    'date',
    'start_time',
    'end_time',
    'location',
    'division_id',
    'plant_id',
    'folder_id',
    'cc_emails',
)


def validate_actor(actor, device):

    if not is_cat_user(actor):
        raise PermissionDenied(
            'CAT access is required.'
        )

    if not Device.objects.filter(
        pk=device.pk,
        user=actor,
        is_active=True,
    ).exists():
        raise PermissionDenied(
            'A registered device is required.'
        )


def validate_model(meeting):

    try:
        meeting.full_clean()

    except ValidationError as error:
        raise APIValidationError(
            error.message_dict
        ) from error


def meeting_snapshot(meeting):

    snapshot = {
        field: getattr(meeting, field)
        for field in EDITABLE_FIELDS
    }

    snapshot.update(
        nested_snapshot(meeting)
    )

    return snapshot

def clean_meeting_data(data):

    data = dict(data)

    for field in ('division', 'plant', 'folder'):

        if field in data:
            obj = data.pop(field)

            data[f'{field}_id'] = (
                obj.pk if obj else None
            )

    return {
        key: value
        for key, value in data.items()
        if key in EDITABLE_FIELDS
    }


def validate_revision(meeting, expected_revision):

    if meeting.revision != expected_revision:

        raise RevisionConflict({
            'message': (
                'Someone else changed this meeting. '
                'Please review the latest version.'
            ),
            'current_revision': meeting.revision,
            'expected_revision': expected_revision,
            'updated_by': meeting.updated_by.username,
            'updated_at': meeting.updated_at.isoformat(),
        })


def generate_meeting_number():

    sequence, _ = (
        MeetingSequence.objects
        .select_for_update()
        .get_or_create(key='meeting')
    )

    while True:

        sequence.last_number += 1

        number = f'MoM-{sequence.last_number:03d}'

        if not Meeting.objects.filter(
            number=number,
        ).exists():
            break

    sequence.save(
        update_fields=['last_number'],
    )

    return number



@transaction.atomic
def create_meeting(
    *,
    data,
    actor,
    device,
    request=None,
):

    validate_actor(actor, device)

    meeting = Meeting(
        number=generate_meeting_number(),
        created_by=actor,
        updated_by=actor,
        **clean_meeting_data(data),
    )

    validate_model(meeting)
    meeting.save()

    sync_meeting_children(
        meeting,
        data,
        actor,
    )

    record_audit(
        meeting=meeting,
        event=AuditLog.Event.CREATED,
        actor=actor,
        device=device,
        changes=compare_changes(
            {},
            meeting_snapshot(meeting),
        ),
        request=request,
    )

    return meeting


@transaction.atomic
def update_meeting(
    *,
    meeting_id,
    expected_revision,
    data,
    actor,
    device,
    request=None,
):

    validate_actor(actor, device)

    meeting = get_object_or_404(
        Meeting.objects.select_for_update(),
        id=meeting_id,
        deleted_at__isnull=True,
    )

    validate_revision(
        meeting,
        expected_revision,
    )

    before = meeting_snapshot(meeting)

    for field, value in clean_meeting_data(data).items():
        setattr(meeting, field, value)

    validate_model(meeting)

    sync_meeting_children(
        meeting,
        data,
        actor,
    )

    after = meeting_snapshot(meeting)

    changes = compare_changes(before, after)

    if not changes:
        return meeting

    meeting.updated_by = actor
    meeting.revision += 1
    meeting.save()

    record_audit(
        meeting=meeting,
        event=AuditLog.Event.EDITED,
        actor=actor,
        device=device,
        changes=changes,
        request=request,
    )

    return meeting



@transaction.atomic
def delete_meeting(
    *,
    meeting_id,
    expected_revision,
    actor,
    device,
    request=None,
):

    validate_actor(actor, device)

    meeting = get_object_or_404(
        Meeting.objects.select_for_update(),
        id=meeting_id,
        deleted_at__isnull=True,
    )

    if not is_cat_admin(actor):

        record_audit(
            meeting=meeting,
            event=AuditLog.Event.DELETE_DENIED,
            actor=actor,
            device=device,
            request=request,
        )

        return False

    validate_revision(
        meeting,
        expected_revision,
    )

    meeting.deleted_at = timezone.now()
    meeting.deleted_by = actor
    meeting.updated_by = actor
    meeting.revision += 1

    meeting.save()

    record_audit(
        meeting=meeting,
        event=AuditLog.Event.DELETED,
        actor=actor,
        device=device,
        changes=[
            {
                'field': 'deleted_at',
                'before': None,
                'after': meeting.deleted_at,
            },
        ],
        request=request,
    )

    return True


@transaction.atomic
def restore_meeting(
    *,
    meeting_id,
    expected_revision,
    actor,
    device,
    request=None,
):

    validate_actor(actor, device)

    if not is_cat_admin(actor):
        raise PermissionDenied(
            'Only admins can restore meetings.'
        )

    meeting = get_object_or_404(
        Meeting.objects.select_for_update(),
        id=meeting_id,
        deleted_at__isnull=False,
    )

    validate_revision(
        meeting,
        expected_revision,
    )

    deleted_at = meeting.deleted_at

    meeting.deleted_at = None
    meeting.deleted_by = None
    meeting.updated_by = actor
    meeting.revision += 1

    meeting.save()

    record_audit(
        meeting=meeting,
        event=AuditLog.Event.RESTORED,
        actor=actor,
        device=device,
        changes=[
            {
                'field': 'deleted_at',
                'before': deleted_at,
                'after': None,
            },
        ],
        request=request,
    )

    return meeting
