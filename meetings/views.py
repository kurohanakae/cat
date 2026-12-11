
from django.shortcuts import get_object_or_404

from rest_framework import status
from rest_framework.views import APIView
from rest_framework.generics import ListAPIView
from rest_framework.filters import SearchFilter
from rest_framework.response import Response

from accounts.permissions import (
    IsCATUser,
    IsAdmin,
    is_cat_admin,
)

from devices.permissions import HasRegisteredDevice

from .models import Meeting

from .serializers import (
    MeetingSerializer,
    RevisionSerializer,
    AuditHistorySerializer,
)

from .services import (
    create_meeting,
    update_meeting,
    delete_meeting,
    restore_meeting,
)


def meeting_queryset():

    return Meeting.objects.select_related(
        'division',
        'plant',
        'folder',
        'created_by',
        'updated_by',
    ).prefetch_related(
        'attendees',
        'agenda_items',
        'action_items__assignments',
        'action_items__evidence',
    )


class MeetingListView(ListAPIView):

    permission_classes = [
        IsCATUser,
        HasRegisteredDevice,
    ]

    serializer_class = MeetingSerializer

    filter_backends = [SearchFilter]

    search_fields = [
        'number',
        'subject',
        'location',
        'division__name',
        'plant__name',
    ]

    def get_queryset(self):

        queryset = meeting_queryset().filter(
            deleted_at__isnull=True,
        )

        division = self.request.query_params.get(
            'division'
        )

        plant = self.request.query_params.get(
            'plant'
        )

        if division:

            if not division.isdecimal():
                return queryset.none()

            queryset = queryset.filter(
                division_id=division,
            )

        if plant:

            if not plant.isdecimal():
                return queryset.none()

            queryset = queryset.filter(
                plant_id=plant,
            )

        return queryset

    def post(self, request):

        serializer = MeetingSerializer(
            data=request.data,
        )

        serializer.is_valid(
            raise_exception=True,
        )

        meeting = create_meeting(
            data=serializer.validated_data,
            actor=request.user,
            device=request.cat_device,
            request=request,
        )

        return Response(
            MeetingSerializer(meeting).data,
            status=status.HTTP_201_CREATED,
        )


class MeetingDetailView(APIView):

    permission_classes = [
        IsCATUser,
        HasRegisteredDevice,
    ]

    def get_meeting(self, meeting_id):

        return get_object_or_404(
            meeting_queryset(),
            id=meeting_id,
            deleted_at__isnull=True,
        )

    def get(self, request, meeting_id):

        meeting = self.get_meeting(meeting_id)

        return Response(
            MeetingSerializer(meeting).data
        )

    def patch(self, request, meeting_id):

        meeting = self.get_meeting(meeting_id)

        revision = RevisionSerializer(
            data=request.data,
        )

        revision.is_valid(
            raise_exception=True,
        )

        serializer = MeetingSerializer(
            meeting,
            data=request.data,
            partial=True,
        )

        serializer.is_valid(
            raise_exception=True,
        )

        meeting = update_meeting(
            meeting_id=meeting_id,
            expected_revision=revision.validated_data[
                'revision'
            ],
            data=serializer.validated_data,
            actor=request.user,
            device=request.cat_device,
            request=request,
        )

        return Response(
            MeetingSerializer(meeting).data
        )

    def delete(self, request, meeting_id):

        revision = RevisionSerializer(
            data=request.data,
        )

        revision.is_valid(
            raise_exception=True,
        )

        deleted = delete_meeting(
            meeting_id=meeting_id,
            expected_revision=revision.validated_data[
                'revision'
            ],
            actor=request.user,
            device=request.cat_device,
            request=request,
        )

        if not deleted:

            return Response(
                {
                    'message': (
                        'Only admins can delete meetings.'
                    ),
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        return Response({
            'message': 'Meeting deleted successfully.',
        })


class DeletedMeetingListView(ListAPIView):

    permission_classes = [
        IsAdmin,
        HasRegisteredDevice,
    ]

    serializer_class = MeetingSerializer

    def get_queryset(self):

        return meeting_queryset().filter(
            deleted_at__isnull=False,
        ).order_by('-deleted_at')


class MeetingRestoreView(APIView):

    permission_classes = [
        IsAdmin,
        HasRegisteredDevice,
    ]

    def post(self, request, meeting_id):

        revision = RevisionSerializer(
            data=request.data,
        )

        revision.is_valid(
            raise_exception=True,
        )

        meeting = restore_meeting(
            meeting_id=meeting_id,
            expected_revision=revision.validated_data[
                'revision'
            ],
            actor=request.user,
            device=request.cat_device,
            request=request,
        )

        return Response(
            MeetingSerializer(meeting).data
        )


class MeetingHistoryView(ListAPIView):

    permission_classes = [
        IsCATUser,
        HasRegisteredDevice,
    ]

    serializer_class = AuditHistorySerializer

    def get_queryset(self):

        meetings = Meeting.objects.all()

        if not is_cat_admin(self.request.user):

            meetings = meetings.filter(
                deleted_at__isnull=True,
            )

        meeting = get_object_or_404(
            meetings,
            id=self.kwargs['meeting_id'],
        )

        return meeting.audit_logs.order_by(
            '-created_at',
            '-id',
        )
