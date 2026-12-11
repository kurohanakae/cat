
import io
import secrets
import warnings

from PIL import Image, ImageOps

from django.db import transaction
from django.http import (
    HttpResponse,
    Http404,
)
from django.shortcuts import (
    get_object_or_404,
    render,
)

from rest_framework.views import APIView

from accounts.permissions import IsCATUser
from devices.permissions import HasRegisteredDevice

from .models import Meeting, Evidence


class MeetingPrintView(APIView):

    permission_classes = [
        IsCATUser,
        HasRegisteredDevice,
    ]

    @transaction.atomic
    def get(self, request, meeting_id):

        meeting = get_object_or_404(
            Meeting.objects.select_for_update(),
            pk=meeting_id,
            deleted_at__isnull=True,
        )

        attendees = list(
            meeting.attendees.order_by(
                'position',
                'id',
            )
        )

        count = max(
            7,
            (len(attendees) + 1) // 2,
        )

        attendee_rows = []

        for index in range(count):

            left = (
                attendees[index]
                if index < len(attendees)
                else None
            )

            right_index = index + count

            right = (
                attendees[right_index]
                if right_index < len(attendees)
                else None
            )

            attendee_rows.append({
                'left': left,
                'left_number': index + 1,
                'right': right,
                'right_number': right_index + 1,
            })

        actions = list(
            meeting.action_items.prefetch_related(
                'assignments',
                'evidence',
            ).order_by(
                'position',
                'id',
            )
        )

        blank_rows = range(
            max(3, len(actions) + 2) - len(actions)
        )

        nonce = secrets.token_urlsafe(24)

        response = render(
            request,
            'meetings/print_meeting.html',
            {
                'meeting': meeting,
                'attendee_rows': attendee_rows,
                'agenda': meeting.agenda_items.all(),
                'actions': actions,
                'blank_rows': blank_rows,
                'nonce': nonce,
            },
        )

        response['Content-Security-Policy'] = (
            "default-src 'none'; "
            "img-src 'self'; "
            "style-src 'unsafe-inline'; "
            f"script-src 'nonce-{nonce}'; "
            "base-uri 'none'; "
            "form-action 'none'; "
            "frame-ancestors 'none'; "
            "object-src 'none'"
        )

        response['Cache-Control'] = (
            'private, no-store'
        )

        response['X-Frame-Options'] = 'DENY'

        response['X-Content-Type-Options'] = (
            'nosniff'
        )

        return response


class EvidenceThumbnailView(APIView):

    permission_classes = [
        IsCATUser,
        HasRegisteredDevice,
    ]

    def get(self, request, evidence_id):

        evidence = get_object_or_404(
            Evidence,
            pk=evidence_id,
            evidence_type='photo',
            action__meeting__deleted_at__isnull=True,
        )

        if not evidence.file:
            raise Http404('Photo not available.')

        try:

            if evidence.file.size > 50 * 1024 * 1024:
                raise Http404('Photo is too large.')

            with evidence.file.open('rb') as source:

                with warnings.catch_warnings():

                    warnings.simplefilter(
                        'error',
                        Image.DecompressionBombWarning,
                    )

                    with Image.open(source) as image:

                        allowed_formats = {
                            'JPEG',
                            'PNG',
                            'WEBP',
                            'GIF',
                        }

                        if image.format not in allowed_formats:
                            raise Http404(
                                'Unsupported photo format.'
                            )

                        if image.width * image.height > 16000000:
                            raise Http404(
                                'Photo resolution is too large.'
                            )

                        image = ImageOps.exif_transpose(
                            image
                        )

                        image.thumbnail(
                            (1200, 1200)
                        )

                        image = image.convert('RGB')

                        output = io.BytesIO()

                        image.save(
                            output,
                            format='JPEG',
                            quality=85,
                            optimize=True,
                        )

            response = HttpResponse(
                output.getvalue(),
                content_type='image/jpeg',
            )

        except (
            OSError,
            ValueError,
            Image.DecompressionBombError,
            Image.DecompressionBombWarning,
        ) as error:

            raise Http404(
                'Unable to preview photo.'
            ) from error

        response['Cache-Control'] = (
            'private, no-store'
        )

        response['X-Content-Type-Options'] = (
            'nosniff'
        )

        return response
