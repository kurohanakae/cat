
from pathlib import Path
import mimetypes

from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone

from rest_framework.exceptions import (
    PermissionDenied,
    ValidationError,
)

from accounts.permissions import is_cat_admin

from audit.models import AuditLog
from audit.services import record_audit

from .models import (
    Meeting,
    ActionItem,
    Evidence,
)

from .services import (
    validate_actor,
    validate_revision,
)


def lock_action(action_id):

    action_ref = get_object_or_404(
        ActionItem,
        pk=action_id,
        meeting__deleted_at__isnull=True,
    )

    meeting = get_object_or_404(
        Meeting.objects.select_for_update(),
        pk=action_ref.meeting_id,
        deleted_at__isnull=True,
    )

    action = get_object_or_404(
        ActionItem.objects.select_for_update(),
        pk=action_id,
        meeting=meeting,
    )

    return meeting, action


def evidence_snapshot(evidence):

    return {
        'id': str(evidence.id),
        'action_id': str(evidence.action_id),
        'evidence_type': evidence.evidence_type,
        'original_name': evidence.original_name,
        'file_size': evidence.file_size,
        'note': evidence.note,
    }


def advance_revision(meeting, actor):

    meeting.revision += 1
    meeting.updated_by = actor

    meeting.save(
        update_fields=[
            'revision',
            'updated_by',
            'updated_at',
        ],
    )


def require_evidence_permission(action, actor):

    if (
        action.status == ActionItem.Status.DONE
        and not is_cat_admin(actor)
    ):

        raise PermissionDenied(
            'Only admins can modify evidence '
            'on completed actions.'
        )


def add_evidence(
    *,
    action_id,
    expected_revision,
    data,
    actor,
    device,
    request=None,
):

    evidence = None

    try:

        with transaction.atomic():

            validate_actor(actor, device)

            meeting, action = lock_action(action_id)

            validate_revision(
                meeting,
                expected_revision,
            )

            require_evidence_permission(
                action,
                actor,
            )

            evidence = Evidence(
                action=action,
                evidence_type=data['evidence_type'],
                note=data.get('note', ''),
                uploaded_by=actor,
                uploaded_device=device,
            )

            uploaded_file = data.get('file')

            if uploaded_file:

                evidence.original_name = Path(
                    uploaded_file.name
                ).name[:255]

                evidence.file_size = uploaded_file.size

                evidence.mime_type = (
                    mimetypes.guess_type(
                        evidence.original_name
                    )[0]
                    or 'application/octet-stream'
                )

                evidence.file = uploaded_file

            evidence.save()

            advance_revision(meeting, actor)

            record_audit(
                meeting=meeting,
                event=AuditLog.Event.EVIDENCE_ADDED,
                actor=actor,
                device=device,
                changes=[
                    {
                        'field': 'evidence',
                        'before': None,
                        'after': evidence_snapshot(evidence),
                    },
                ],
                request=request,
            )

        return evidence, meeting

    except Exception:

        if (
            evidence is not None
            and evidence.file
            and evidence.file._committed
        ):

            evidence.file.delete(save=False)

        raise


@transaction.atomic
def remove_evidence(
    *,
    evidence_id,
    expected_revision,
    actor,
    device,
    request=None,
):

    validate_actor(actor, device)

    evidence_ref = get_object_or_404(
        Evidence,
        pk=evidence_id,
        action__meeting__deleted_at__isnull=True,
    )

    meeting, action = lock_action(
        evidence_ref.action_id,
    )

    evidence = get_object_or_404(
        Evidence.objects.select_for_update(),
        pk=evidence_id,
        action=action,
    )

    validate_revision(
        meeting,
        expected_revision,
    )

    require_evidence_permission(action, actor)

    if (
        action.status == ActionItem.Status.DONE
        and action.evidence.count() <= 1
    ):

        raise ValidationError({
            'evidence': (
                'A completed action must retain '
                'at least one evidence record.'
            ),
        })

    before = evidence_snapshot(evidence)

    evidence.delete()

    advance_revision(meeting, actor)

    record_audit(
        meeting=meeting,
        event=AuditLog.Event.EVIDENCE_REMOVED,
        actor=actor,
        device=device,
        changes=[
            {
                'field': 'evidence',
                'before': before,
                'after': None,
            },
        ],
        request=request,
    )

    return meeting


@transaction.atomic
def complete_action(
    *,
    action_id,
    expected_revision,
    actor,
    device,
    request=None,
):

    validate_actor(actor, device)

    if not is_cat_admin(actor):

        raise PermissionDenied(
            'Only admins can complete actions.'
        )

    meeting, action = lock_action(action_id)

    validate_revision(
        meeting,
        expected_revision,
    )

    if action.status == ActionItem.Status.DONE:

        return action, meeting

    has_evidence = False

    for evidence in action.evidence.all():

        if evidence.evidence_type == Evidence.Type.NOTE:

            if evidence.note.strip():
                has_evidence = True
                break

        elif evidence.file:

            if evidence.file.storage.exists(
                evidence.file.name
            ):
                has_evidence = True
                break

    if not has_evidence:

        raise ValidationError({
            'evidence': (
                'At least one available evidence '
                'record is required.'
            ),
        })

    previous_status = action.status

    action.status = ActionItem.Status.DONE
    action.completed_at = timezone.now()
    action.completed_by = actor

    action.save()

    advance_revision(meeting, actor)

    record_audit(
        meeting=meeting,
        event=AuditLog.Event.ACTION_COMPLETED,
        actor=actor,
        device=device,
        changes=[
            {
                'field': 'action.status',
                'action_id': str(action.id),
                'before': previous_status,
                'after': action.status,
            },
        ],
        request=request,
    )

    return action, meeting


@transaction.atomic
def reopen_action(
    *,
    action_id,
    expected_revision,
    actor,
    device,
    request=None,
):

    validate_actor(actor, device)

    if not is_cat_admin(actor):

        raise PermissionDenied(
            'Only admins can reopen actions.'
        )

    meeting, action = lock_action(action_id)

    validate_revision(
        meeting,
        expected_revision,
    )

    if action.status != ActionItem.Status.DONE:

        raise ValidationError({
            'status': 'This action is not completed.',
        })

    previous_status = action.status

    action.status = ActionItem.Status.OPEN
    action.completed_at = None
    action.completed_by = None

    action.save()

    advance_revision(meeting, actor)

    record_audit(
        meeting=meeting,
        event=AuditLog.Event.ACTION_REOPENED,
        actor=actor,
        device=device,
        changes=[
            {
                'field': 'action.status',
                'action_id': str(action.id),
                'before': previous_status,
                'after': action.status,
            },
        ],
        request=request,
    )

    return action, meeting
