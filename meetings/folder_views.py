
from django.db import (
    connection,
    transaction,
)

from django.db.models import Count, Q

from django.shortcuts import get_object_or_404

from rest_framework import status

from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsCATUser

from devices.permissions import HasRegisteredDevice

from .models import MeetingFolder, Meeting

from .folder_serializers import (
    MeetingFolderSerializer,
)


FOLDER_LOCK = 824016025


def lock_folder_operations():

    with connection.cursor() as cursor:

        cursor.execute(
            'SELECT pg_advisory_xact_lock(%s)',
            [FOLDER_LOCK],
        )


def folder_queryset():

    return MeetingFolder.objects.annotate(

        meeting_count=Count(
            'meetings',
            filter=Q(
                meetings__deleted_at__isnull=True,
            ),
        ),

    ).order_by('name')


class MeetingFolderListView(APIView):

    permission_classes = [
        IsCATUser,
        HasRegisteredDevice,
    ]

    def get(self, request):

        folders = folder_queryset()

        serializer = MeetingFolderSerializer(
            folders,
            many=True,
        )

        return Response(serializer.data)

    @transaction.atomic
    def post(self, request):

        lock_folder_operations()

        serializer = MeetingFolderSerializer(
            data=request.data,
        )

        serializer.is_valid(
            raise_exception=True,
        )

        folder = serializer.save()

        result = folder_queryset().get(
            pk=folder.pk,
        )

        return Response(

            MeetingFolderSerializer(result).data,

            status=status.HTTP_201_CREATED,

        )


class MeetingFolderDetailView(APIView):

    permission_classes = [
        IsCATUser,
        HasRegisteredDevice,
    ]

    @transaction.atomic
    def patch(self, request, folder_id):

        lock_folder_operations()

        folder = get_object_or_404(

            MeetingFolder.objects.select_for_update(),

            pk=folder_id,

        )

        serializer = MeetingFolderSerializer(

            folder,

            data=request.data,

            partial=True,

        )

        serializer.is_valid(
            raise_exception=True,
        )

        serializer.save()

        result = folder_queryset().get(
            pk=folder.pk,
        )

        return Response(
            MeetingFolderSerializer(result).data,
        )

    @transaction.atomic
    def delete(self, request, folder_id):

        lock_folder_operations()

        folder = get_object_or_404(

            MeetingFolder.objects.select_for_update(),

            pk=folder_id,

        )

        if Meeting.objects.filter(
            folder_id=folder.pk,
        ).exists():

            return Response(

                {
                    'detail': (
                        'This folder contains meeting records. '
                        'Move the meetings before deleting it.'
                    ),
                },

                status=status.HTTP_409_CONFLICT,

            )

        table_name = connection.ops.quote_name(
            MeetingFolder._meta.db_table,
        )

        # Delete only the folder itself.
        # Do not invoke Django's SET_NULL cascade.

        with connection.cursor() as cursor:

            cursor.execute(

                f'DELETE FROM {table_name} WHERE id = %s',

                [folder.pk],

            )

        return Response(
            status=status.HTTP_204_NO_CONTENT,
        )
