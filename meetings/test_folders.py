
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.utils import timezone

from rest_framework.test import APITestCase

from devices.models import Device

from .models import Meeting, MeetingFolder

from audit.models import AuditLog


User = get_user_model()


class MeetingFolderTests(APITestCase):

    def setUp(self):

        group, _ = Group.objects.get_or_create(
            name='User',
        )

        self.user = User.objects.create_user(
            username='folder_user',
            password='TestPassword123!',
        )

        self.user.groups.add(group)

        self.device = Device.objects.create(
            user=self.user,
            name='Folder Test Device',
        )

        self.url = '/api/v1/folders/'

    def authenticate(self):

        self.client.force_login(self.user)

        session = self.client.session

        session['device_id'] = str(
            self.device.id,
        )

        session.save()

    def create_meeting(self, folder=None):

        return Meeting.objects.create(

            number='MoM-FOLDER-TEST',

            subject='Folder Test Meeting',

            folder=folder,

            created_by=self.user,

            updated_by=self.user,

        )

    def test_user_can_create_folder(self):

        self.authenticate()

        response = self.client.post(

            self.url,

            {'name': 'Engineering Weekly'},

            format='json',

        )

        self.assertEqual(
            response.status_code,
            201,
            response.data,
        )

        self.assertTrue(
            MeetingFolder.objects.filter(
                name='Engineering Weekly',
            ).exists(),
        )

    def test_duplicate_folder_is_rejected(self):

        self.authenticate()

        MeetingFolder.objects.create(
            name='Engineering',
        )

        response = self.client.post(

            self.url,

            {'name': 'engineering'},

            format='json',

        )

        self.assertEqual(
            response.status_code,
            400,
        )

    def test_user_can_rename_folder(self):

        self.authenticate()

        folder = MeetingFolder.objects.create(
            name='Old Folder',
        )

        response = self.client.patch(

            f'{self.url}{folder.pk}/',

            {'name': 'New Folder'},

            format='json',

        )

        self.assertEqual(
            response.status_code,
            200,
        )

        folder.refresh_from_db()

        self.assertEqual(
            folder.name,
            'New Folder',
        )

    def test_empty_folder_can_be_deleted(self):

        self.authenticate()

        folder = MeetingFolder.objects.create(
            name='Empty Folder',
        )

        response = self.client.delete(
            f'{self.url}{folder.pk}/',
        )

        self.assertEqual(
            response.status_code,
            204,
        )

        self.assertFalse(
            MeetingFolder.objects.filter(
                pk=folder.pk,
            ).exists(),
        )

    def test_nonempty_folder_cannot_be_deleted(self):

        self.authenticate()

        folder = MeetingFolder.objects.create(
            name='Protected Folder',
        )

        meeting = self.create_meeting(folder)

        response = self.client.delete(
            f'{self.url}{folder.pk}/',
        )

        self.assertEqual(
            response.status_code,
            409,
        )

        meeting.refresh_from_db()

        self.assertEqual(
            meeting.folder_id,
            folder.pk,
        )

    def test_folder_with_deleted_meeting_is_protected(self):

        self.authenticate()

        folder = MeetingFolder.objects.create(
            name='Trash Protected Folder',
        )

        meeting = self.create_meeting(folder)

        meeting.deleted_at = timezone.now()
        meeting.deleted_by = self.user
        meeting.save()

        response = self.client.delete(
            f'{self.url}{folder.pk}/',
        )

        self.assertEqual(
            response.status_code,
            409,
        )

    def test_move_meeting_creates_audit(self):

        self.authenticate()

        folder = MeetingFolder.objects.create(
            name='Engineering',
        )

        meeting = self.create_meeting()

        response = self.client.patch(

            f'/api/v1/meetings/{meeting.id}/',

            {
                'revision': 1,
                'folder': folder.pk,
            },

            format='json',

        )

        self.assertEqual(
            response.status_code,
            200,
            response.data,
        )

        meeting.refresh_from_db()

        self.assertEqual(
            meeting.folder_id,
            folder.pk,
        )

        self.assertEqual(
            meeting.revision,
            2,
        )

        self.assertTrue(
            AuditLog.objects.filter(
                meeting=meeting,
                event=AuditLog.Event.EDITED,
            ).exists(),
        )

    def test_anonymous_cannot_read_folders(self):

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            403,
        )

    def test_device_registration_is_required(self):

        self.client.force_login(self.user)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            403,
        )
