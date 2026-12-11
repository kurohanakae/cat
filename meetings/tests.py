from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from rest_framework.test import APITestCase
from devices.models import Device
from audit.models import AuditLog
from .models import Meeting


User = get_user_model()


class MeetingAPITests(APITestCase):

    def setUp(self):

        admin_group, _ = Group.objects.get_or_create(
            name='Admin',
        )

        user_group, _ = Group.objects.get_or_create(
            name='User',
        )

        self.admin = User.objects.create_user(
            username='test_admin',
            password='TestPassword123!',
        )

        self.user = User.objects.create_user(
            username='test_user',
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
            number='MoM-TEST-001',
            subject='Original Meeting',
            created_by=self.admin,
            updated_by=self.admin,
        )

        self.url = (
            f'/api/v1/meetings/{self.meeting.id}/'
        )

    def authenticate(self, user, device):

        self.client.force_login(user)

        session = self.client.session
        session['device_id'] = str(device.id)
        session.save()

    def test_user_can_create_meeting(self):

        self.authenticate(
            self.user,
            self.user_device,
        )

        response = self.client.post(
            '/api/v1/meetings/',
            {'subject': 'New Meeting'},
            format='json',
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['revision'], 1)

        self.assertTrue(
            AuditLog.objects.filter(
                event='created',
                meeting_id=response.data['id'],
            ).exists()
        )

    def test_user_can_edit_other_meeting(self):

        self.authenticate(
            self.user,
            self.user_device,
        )

        response = self.client.patch(
            self.url,
            {
                'subject': 'Edited by User',
                'revision': 1,
            },
            format='json',
        )

        self.assertEqual(response.status_code, 200)

        self.meeting.refresh_from_db()

        self.assertEqual(
            self.meeting.subject,
            'Edited by User',
        )

        self.assertEqual(self.meeting.revision, 2)
        self.assertEqual(
            self.meeting.created_by,
            self.admin,
        )

    def test_user_cannot_delete_meeting(self):

        self.authenticate(
            self.user,
            self.user_device,
        )

        response = self.client.delete(
            self.url,
            {'revision': 1},
            format='json',
        )

        self.assertEqual(response.status_code, 403)

        self.meeting.refresh_from_db()

        self.assertIsNone(self.meeting.deleted_at)

        self.assertTrue(
            AuditLog.objects.filter(
                meeting=self.meeting,
                event='delete_denied',
            ).exists()
        )

    def test_admin_can_delete_and_restore(self):

        self.authenticate(
            self.admin,
            self.admin_device,
        )

        response = self.client.delete(
            self.url,
            {'revision': 1},
            format='json',
        )

        self.assertEqual(response.status_code, 200)

        self.meeting.refresh_from_db()

        self.assertIsNotNone(self.meeting.deleted_at)

        response = self.client.post(
            self.url + 'restore/',
            {'revision': 2},
            format='json',
        )

        self.assertEqual(response.status_code, 200)

        self.meeting.refresh_from_db()

        self.assertIsNone(self.meeting.deleted_at)
        self.assertEqual(self.meeting.revision, 3)

    def test_stale_revision_is_rejected(self):

        self.authenticate(
            self.user,
            self.user_device,
        )

        response = self.client.patch(
            self.url,
            {
                'subject': 'First Edit',
                'revision': 1,
            },
            format='json',
        )

        self.assertEqual(response.status_code, 200)

        response = self.client.patch(
            self.url,
            {
                'subject': 'Stale Edit',
                'revision': 1,
            },
            format='json',
        )

        self.assertEqual(response.status_code, 409)

    def test_unregistered_device_is_blocked(self):

        self.client.force_login(self.user)

        response = self.client.get(
            '/api/v1/meetings/',
        )

        self.assertEqual(response.status_code, 403)

    def test_meeting_requires_authentication(self):

        response = self.client.get(
            '/api/v1/meetings/',
        )

        self.assertEqual(response.status_code, 403)
