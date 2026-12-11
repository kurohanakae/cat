
import tempfile

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings

from rest_framework.test import APITransactionTestCase

from audit.models import AuditLog
from devices.models import Device

from .models import (
    Meeting,
    ActionItem,
    Evidence,
)


User = get_user_model()


class EvidenceAPITests(APITransactionTestCase):

    def setUp(self):

        super().setUp()

        temporary_media = tempfile.TemporaryDirectory()

        self.addCleanup(
            temporary_media.cleanup
        )

        media_settings = override_settings(
            MEDIA_ROOT=temporary_media.name,
        )

        media_settings.enable()

        self.addCleanup(
            media_settings.disable
        )

        admin_group, _ = Group.objects.get_or_create(
            name='Admin',
        )

        user_group, _ = Group.objects.get_or_create(
            name='User',
        )

        self.admin = User.objects.create_user(
            username='evidence_admin',
            password='TestPassword123!',
        )

        self.user = User.objects.create_user(
            username='evidence_user',
            password='TestPassword123!',
        )

        self.admin.groups.add(admin_group)
        self.user.groups.add(user_group)

        self.admin_device = Device.objects.create(
            user=self.admin,
            name='Admin PC',
        )

        self.user_device = Device.objects.create(
            user=self.user,
            name='User PC',
        )

        self.meeting = Meeting.objects.create(
            number='MoM-EVIDENCE-TEST',
            subject='Evidence Test Meeting',
            created_by=self.admin,
            updated_by=self.admin,
        )

        self.action = ActionItem.objects.create(
            meeting=self.meeting,
            discussion='Inspect machine condition',
        )

        self.action_url = (
            f'/api/v1/actions/{self.action.id}/'
        )

        self.evidence_url = (
            self.action_url + 'evidence/'
        )

    def authenticate(self, user, device):

        self.client.force_login(user)

        session = self.client.session

        session['device_id'] = str(device.id)

        session.save()

    def create_note(self):

        return Evidence.objects.create(
            action=self.action,
            evidence_type='note',
            note='Inspection completed.',
            uploaded_by=self.admin,
            uploaded_device=self.admin_device,
        )

    def test_user_can_add_note(self):

        self.authenticate(
            self.user,
            self.user_device,
        )

        response = self.client.post(
            self.evidence_url,
            {
                'revision': 1,
                'evidence_type': 'note',
                'note': 'Inspection completed.',
            },
            format='json',
        )

        self.assertEqual(
            response.status_code,
            201,
            response.data,
        )

        self.meeting.refresh_from_db()

        self.assertEqual(
            self.meeting.revision,
            2,
        )

        self.assertEqual(
            self.action.evidence.count(),
            1,
        )

        self.assertTrue(
            AuditLog.objects.filter(
                event='evidence_added',
                meeting=self.meeting,
            ).exists()
        )

    def test_user_cannot_complete_action(self):

        self.create_note()

        self.authenticate(
            self.user,
            self.user_device,
        )

        response = self.client.post(
            self.action_url + 'complete/',
            {'revision': 1},
            format='json',
        )

        self.assertEqual(
            response.status_code,
            403,
        )

        self.action.refresh_from_db()

        self.assertEqual(
            self.action.status,
            'open',
        )

    def test_admin_cannot_complete_without_evidence(self):

        self.authenticate(
            self.admin,
            self.admin_device,
        )

        response = self.client.post(
            self.action_url + 'complete/',
            {'revision': 1},
            format='json',
        )

        self.assertEqual(
            response.status_code,
            400,
        )

        self.action.refresh_from_db()

        self.assertEqual(
            self.action.status,
            'open',
        )

    def test_admin_can_complete_action(self):

        self.create_note()

        self.authenticate(
            self.admin,
            self.admin_device,
        )

        response = self.client.post(
            self.action_url + 'complete/',
            {'revision': 1},
            format='json',
        )

        self.assertEqual(
            response.status_code,
            200,
            response.data,
        )

        self.action.refresh_from_db()
        self.meeting.refresh_from_db()

        self.assertEqual(
            self.action.status,
            'done',
        )

        self.assertIsNotNone(
            self.action.completed_at,
        )

        self.assertEqual(
            self.action.completed_by,
            self.admin,
        )

        self.assertEqual(
            self.meeting.revision,
            2,
        )

        self.assertTrue(
            AuditLog.objects.filter(
                event='action_completed',
                meeting=self.meeting,
            ).exists()
        )

    def test_admin_can_reopen_action(self):

        self.create_note()

        self.authenticate(
            self.admin,
            self.admin_device,
        )

        completed = self.client.post(
            self.action_url + 'complete/',
            {'revision': 1},
            format='json',
        )

        self.assertEqual(
            completed.status_code,
            200,
        )

        response = self.client.post(
            self.action_url + 'reopen/',
            {'revision': 2},
            format='json',
        )

        self.assertEqual(
            response.status_code,
            200,
        )

        self.action.refresh_from_db()

        self.assertEqual(
            self.action.status,
            'open',
        )

        self.assertIsNone(
            self.action.completed_at,
        )

        self.assertIsNone(
            self.action.completed_by,
        )

    def test_user_cannot_remove_done_evidence(self):

        evidence = self.create_note()

        self.action.status = 'done'
        self.action.save()

        self.authenticate(
            self.user,
            self.user_device,
        )

        response = self.client.delete(
            f'/api/v1/evidence/{evidence.id}/',
            {'revision': 1},
            format='json',
        )

        self.assertEqual(
            response.status_code,
            403,
        )

        self.assertTrue(
            Evidence.objects.filter(
                pk=evidence.id,
            ).exists()
        )

    def test_admin_cannot_remove_last_done_evidence(self):

        evidence = self.create_note()

        self.action.status = 'done'
        self.action.save()

        self.authenticate(
            self.admin,
            self.admin_device,
        )

        response = self.client.delete(
            f'/api/v1/evidence/{evidence.id}/',
            {'revision': 1},
            format='json',
        )

        self.assertEqual(
            response.status_code,
            400,
        )

        self.assertTrue(
            Evidence.objects.filter(
                pk=evidence.id,
            ).exists()
        )

    def test_invalid_file_extension(self):

        self.authenticate(
            self.user,
            self.user_device,
        )

        file = SimpleUploadedFile(
            'example.exe',
            b'test file',
        )

        response = self.client.post(
            self.evidence_url,
            {
                'revision': 1,
                'evidence_type': 'file',
                'file': file,
            },
            format='multipart',
        )

        self.assertEqual(
            response.status_code,
            400,
        )

        self.assertEqual(
            self.action.evidence.count(),
            0,
        )

    def test_stale_evidence_revision(self):

        self.authenticate(
            self.user,
            self.user_device,
        )

        self.meeting.revision = 2
        self.meeting.save()

        response = self.client.post(
            self.evidence_url,
            {
                'revision': 1,
                'evidence_type': 'note',
                'note': 'Outdated edit',
            },
            format='json',
        )

        self.assertEqual(
            response.status_code,
            409,
        )

        self.assertEqual(
            self.action.evidence.count(),
            0,
        )

    def test_evidence_requires_registered_device(self):

        self.client.force_login(
            self.user
        )

        response = self.client.get(
            self.evidence_url,
        )

        self.assertEqual(
            response.status_code,
            403,
        )

    def test_upload_and_download_file(self):

        self.authenticate(
            self.user,
            self.user_device,
        )

        file = SimpleUploadedFile(
            'inspection.txt',
            b'Inspection completed.',
            content_type='text/plain',
        )

        response = self.client.post(
            self.evidence_url,
            {
                'revision': 1,
                'evidence_type': 'file',
                'file': file,
            },
            format='multipart',
        )

        self.assertEqual(
            response.status_code,
            201,
            response.data,
        )

        download_url = response.data[
            'evidence'
        ]['download_url']

        download = self.client.get(
            download_url
        )

        try:

            self.assertEqual(
                download.status_code,
                200,
            )

            self.assertEqual(
                b''.join(
                    download.streaming_content
                ),
                b'Inspection completed.',
            )

        finally:

            download.close()

    def test_anonymous_cannot_download_file(self):

        evidence = Evidence.objects.create(
            action=self.action,
            evidence_type='file',
            file=SimpleUploadedFile(
                'private.txt',
                b'Private meeting document',
            ),
            original_name='private.txt',
            uploaded_by=self.admin,
            uploaded_device=self.admin_device,
        )

        response = self.client.get(
            f'/api/v1/evidence/{evidence.id}/download/',
        )

        self.assertEqual(
            response.status_code,
            403,
        )
