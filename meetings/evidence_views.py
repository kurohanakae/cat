
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404

from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.parsers import (
    JSONParser,
    MultiPartParser,
    FormParser,
)

from accounts.permissions import IsCATUser
from devices.permissions import HasRegisteredDevice

from .models import ActionItem, Evidence

from .serializers import RevisionSerializer
from .nested_serializers import ActionItemSerializer

from .evidence_serializers import (
    EvidenceSerializer,
    EvidenceUploadSerializer,
)

from .evidence_services import (
    add_evidence,
    remove_evidence,
    complete_action,
    reopen_action,
)


class ActionEvidenceView(APIView):

    permission_classes = [
        IsCATUser,
        HasRegisteredDevice,
    ]

    parser_classes = [
        JSONParser,
        MultiPartParser,
        FormParser,
    ]

    def get(self, request, action_id):

        action = get_object_or_404(
            ActionItem.objects.select_related('meeting'),
            pk=action_id,
            meeting__deleted_at__isnull=True,
        )

        evidence = action.evidence.select_related(
            'uploaded_by',
            'uploaded_device',
        ).all()

        return Response({
            'revision': action.meeting.revision,
            'results': EvidenceSerializer(
                evidence,
                many=True,
            ).data,
        })

    def post(self, request, action_id):

        serializer = EvidenceUploadSerializer(
            data=request.data,
        )

        serializer.is_valid(
            raise_exception=True,
        )

        data = serializer.validated_data

        evidence, meeting = add_evidence(
            action_id=action_id,
            expected_revision=data['revision'],
            data=data,
            actor=request.user,
            device=request.cat_device,
            request=request,
        )

        return Response(
            {
                'revision': meeting.revision,
                'evidence': EvidenceSerializer(
                    evidence
                ).data,
            },
            status=status.HTTP_201_CREATED,
        )


class EvidenceDetailView(APIView):

    permission_classes = [
        IsCATUser,
        HasRegisteredDevice,
    ]

    def delete(self, request, evidence_id):

        serializer = RevisionSerializer(
            data=request.data,
        )

        serializer.is_valid(
            raise_exception=True,
        )

        meeting = remove_evidence(
            evidence_id=evidence_id,
            expected_revision=serializer.validated_data[
                'revision'
            ],
            actor=request.user,
            device=request.cat_device,
            request=request,
        )

        return Response({
            'message': 'Evidence removed successfully.',
            'revision': meeting.revision,
        })


class EvidenceDownloadView(APIView):

    permission_classes = [
        IsCATUser,
        HasRegisteredDevice,
    ]

    def get(self, request, evidence_id):

        evidence = get_object_or_404(
            Evidence,
            pk=evidence_id,
            action__meeting__deleted_at__isnull=True,
        )

        if not evidence.file:
            raise Http404('Evidence file not found.')

        try:

            file = evidence.file.open('rb')

        except FileNotFoundError:

            raise Http404('Evidence file not found.')

        response = FileResponse(
            file,
            as_attachment=True,
            filename=(
                evidence.original_name
                or 'evidence'
            ),
            content_type='application/octet-stream',
        )

        response['X-Content-Type-Options'] = 'nosniff'
        response['Cache-Control'] = 'private, no-store'

        return response


class ActionCompleteView(APIView):

    permission_classes = [
        IsCATUser,
        HasRegisteredDevice,
    ]

    def post(self, request, action_id):

        serializer = RevisionSerializer(
            data=request.data,
        )

        serializer.is_valid(
            raise_exception=True,
        )

        action, meeting = complete_action(
            action_id=action_id,
            expected_revision=serializer.validated_data[
                'revision'
            ],
            actor=request.user,
            device=request.cat_device,
            request=request,
        )

        return Response({
            'message': 'Action completed successfully.',
            'revision': meeting.revision,
            'action': ActionItemSerializer(
                action
            ).data,
        })


class ActionReopenView(APIView):

    permission_classes = [
        IsCATUser,
        HasRegisteredDevice,
    ]

    def post(self, request, action_id):

        serializer = RevisionSerializer(
            data=request.data,
        )

        serializer.is_valid(
            raise_exception=True,
        )

        action, meeting = reopen_action(
            action_id=action_id,
            expected_revision=serializer.validated_data[
                'revision'
            ],
            actor=request.user,
            device=request.cat_device,
            request=request,
        )

        return Response({
            'message': 'Action reopened successfully.',
            'revision': meeting.revision,
            'action': ActionItemSerializer(
                action
            ).data,
        })
