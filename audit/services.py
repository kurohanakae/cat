import json

from django.core.serializers.json import DjangoJSONEncoder

from devices.services import get_client_ip

from .models import AuditLog


def normalize_data(value):
    return json.loads(
        json.dumps(
            value,
            cls=DjangoJSONEncoder,
        )
    )


def compare_changes(before, after):

    before = normalize_data(before)
    after = normalize_data(after)

    changes = []

    keys = sorted(
        set(before.keys()) | set(after.keys())
    )

    for field in keys:

        old_value = before.get(field)
        new_value = after.get(field)

        if old_value != new_value:

            changes.append({
                'field': field,
                'before': old_value,
                'after': new_value,
            })

    return changes


def record_audit(
    *,
    meeting,
    event,
    actor,
    device,
    changes=None,
    request=None,
):

    if device.user_id != actor.pk:
        raise ValueError(
            'Device does not belong to the actor.'
        )

    ip = None
    user_agent = ''

    if request is not None:
        ip = get_client_ip(request)

        user_agent = request.META.get(
            'HTTP_USER_AGENT',
            '',
        )[:1000]

    return AuditLog.objects.create(
        meeting=meeting,
        event=event,
        actor=actor,
        device=device,
        actor_name=actor.username,
        device_name=device.name,
        meeting_number=meeting.number,
        meeting_subject=meeting.subject,
        revision=meeting.revision,
        changes=normalize_data(changes or []),
        ip_address=ip,
        user_agent=user_agent,
    )
