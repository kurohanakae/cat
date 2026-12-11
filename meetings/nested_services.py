from rest_framework.exceptions import (
    ValidationError,
    PermissionDenied,
)

from accounts.permissions import is_cat_admin
from people.models import Person

from .models import (
    MeetingAttendee,
    MeetingAgenda,
    ActionItem,
    ActionAssignment,
)


def required_text(value, field):

    value = (value or '').strip()

    if not value:
        raise ValidationError({
            field: 'This field is required.',
        })

    return value


def resolve_person(data, existing=None):

    person_id = data.get('person_id')

    if person_id is not None:

        person = Person.objects.filter(
            pk=person_id,
        ).first()

        if person is None:
            raise ValidationError({
                'person_id': 'Person not found.',
            })

        if not person.is_active and (
            existing is None or existing.pk != person.pk
        ):
            raise ValidationError({
                'person_id': 'Person is inactive.',
            })

        return person

    if existing is not None:
        return existing

    return Person.objects.create(
        name=required_text(data.get('name'), 'name'),
        email=data.get('email', ''),
        organization_name=data.get('division_name', ''),
    )


def sync_rows(queryset, rows, save_row, can_remove=None):

    existing = {
        obj.pk: obj
        for obj in queryset.all()
    }

    retained = set()

    for position, row in enumerate(rows):

        data = dict(row)
        row_id = data.pop('id', None)

        if row_id is not None:

            if row_id not in existing:
                raise ValidationError({
                    'id': 'Invalid row ID for this meeting.',
                })

            if row_id in retained:
                raise ValidationError({
                    'id': 'Duplicate row ID.',
                })

        obj = save_row(
            existing.get(row_id),
            data,
            position,
        )

        retained.add(obj.pk)

    for row_id, obj in existing.items():

        if row_id not in retained:

            if can_remove:
                can_remove(obj)

            obj.delete()


def sync_attendees(meeting, rows):

    def save_row(obj, data, position):

        if obj is None:
            obj = MeetingAttendee(meeting=meeting)

        previous = obj.person if obj.pk else None

        person = resolve_person(data, previous)

        obj.person = person

        obj.name = required_text(
            data.get('name', obj.name or person.name),
            'name',
        )

        for field in (
            'email',
            'division_name',
            'attendance',
        ):
            if field in data:
                setattr(obj, field, data[field])

        obj.position = position

        if MeetingAttendee.objects.filter(
            meeting=meeting,
            person=person,
        ).exclude(pk=obj.pk).exists():
            raise ValidationError({
                'attendees': 'Duplicate attendee.',
            })

        obj.save()

        return obj

    sync_rows(
        meeting.attendees,
        rows,
        save_row,
    )


def sync_agenda(meeting, rows):

    def save_row(obj, data, position):

        if obj is None:
            obj = MeetingAgenda(meeting=meeting)

        obj.topic = required_text(
            data.get('topic', obj.topic),
            'topic',
        )

        obj.position = position
        obj.save()

        return obj

    sync_rows(
        meeting.agenda_items,
        rows,
        save_row,
    )


def sync_assignments(action, rows):

    retained = set()

    for row in rows:

        data = dict(row)

        previous = None

        if data.get('person_id'):

            assignment = action.assignments.filter(
                person_id=data['person_id'],
            ).select_related('person').first()

            if assignment:
                previous = assignment.person

        person = resolve_person(data, previous)

        if person.pk in retained:
            raise ValidationError({
                'assignments': 'Duplicate PIC.',
            })

        retained.add(person.pk)

        ActionAssignment.objects.update_or_create(
            action=action,
            person=person,
            defaults={
                'name': required_text(
                    data.get('name', person.name),
                    'name',
                ),
                'email': data.get('email', person.email),
            },
        )

    action.assignments.exclude(
        person_id__in=retained,
    ).delete()


def sync_actions(meeting, rows, actor):

    admin = is_cat_admin(actor)

    def save_row(obj, data, position):

        new = obj is None

        if new:
            obj = ActionItem(meeting=meeting)

        old_status = obj.status

        requested_status = data.get(
            'status',
            old_status,
        )

        if not new and not admin:
            if requested_status != old_status:
                raise PermissionDenied(
                    'Only admins can change action status.'
                )

        if (
            requested_status == ActionItem.Status.DONE
            and (new or old_status != ActionItem.Status.DONE)
        ):
            raise ValidationError({
                'status': (
                    'Use the completion endpoint '
                    'with valid evidence.'
                ),
            })

        assignments = data.pop('assignments', None)

        fields = (
            'discussion',
            'solution',
            'due_date',
            'pic_emails',
            'remarks',
            'status',
            'priority',
            'reminder_minutes',
        )

        for field in fields:

            if field in data:
                setattr(obj, field, data[field])

        if not obj.discussion.strip() and not obj.solution.strip():
            raise ValidationError({
                'action_items': (
                    'Discussion or solution is required.'
                ),
            })

        if (
            old_status == ActionItem.Status.DONE
            and obj.status != ActionItem.Status.DONE
        ):
            obj.completed_at = None
            obj.completed_by = None

        obj.position = position
        obj.save()

        if assignments is not None:
            sync_assignments(obj, assignments)

        return obj

    def can_remove(obj):

        if not admin and obj.status == ActionItem.Status.DONE:
            raise PermissionDenied(
                'Only admins can remove completed actions.'
            )

        if obj.evidence.exists():
            raise ValidationError({
                'action_items': (
                    'Actions containing evidence '
                    'cannot be removed here.'
                ),
            })

    sync_rows(
        meeting.action_items,
        rows,
        save_row,
        can_remove,
    )


def sync_meeting_children(meeting, data, actor):

    if 'attendees' in data:
        sync_attendees(
            meeting,
            data['attendees'],
        )

    if 'agenda_items' in data:
        sync_agenda(
            meeting,
            data['agenda_items'],
        )

    if 'action_items' in data:
        sync_actions(
            meeting,
            data['action_items'],
            actor,
        )


def nested_snapshot(meeting):

    attendees = list(
        meeting.attendees.order_by(
            'position', 'id',
        ).values(
            'id',
            'person_id',
            'name',
            'email',
            'division_name',
            'attendance',
            'position',
        )
    )

    agenda = list(
        meeting.agenda_items.order_by(
            'position', 'id',
        ).values(
            'id',
            'topic',
            'position',
        )
    )

    actions = []

    for action in meeting.action_items.order_by(
        'position', 'id',
    ):

        actions.append({
            'id': action.id,
            'discussion': action.discussion,
            'solution': action.solution,
            'due_date': action.due_date,
            'pic_emails': action.pic_emails,
            'remarks': action.remarks,
            'status': action.status,
            'priority': action.priority,
            'reminder_minutes': action.reminder_minutes,
            'position': action.position,

            'assignments': list(
                action.assignments.order_by(
                    'person_id',
                ).values(
                    'person_id',
                    'name',
                    'email',
                )
            ),
        })

    return {
        'attendees': attendees,
        'agenda_items': agenda,
        'action_items': actions,
    }
