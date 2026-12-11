
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.utils import timezone

from rest_framework.test import APITestCase

from devices.models import Device

from .models import Meeting


User = get_user_model()


class MeetingPrintTests(APITestCase):

    def setUp(self):

        group, _ = Group.objects.get_or_create(
            name='User',
        )

        self.user = User.objects.create_user(
            username='print_user',
            password='TestPassword123!',
        )

        self.user.groups.add(group)

        self.device = Device.objects.create(
            user=self.user,
            name='Print Test Device',
        )

        self.meeting = Meeting.objects.create(
            number='MoM-PRINT-TEST',
            subject='Print Test Meeting',
            created_by=self.user,
            updated_by=self.user,
        )

        self.url = (
            f'/api/v1/meetings/'
            f'{self.meeting.id}/print/'
        )

    def authenticate(self):

        self.client.force_login(
            self.user
        )

        session = self.client.session

        session['device_id'] = str(
            self.device.id
        )

        session.save()

    def test_registered_user_can_view_meeting(self):

        self.authenticate()

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            200,
        )

        self.assertContains(
            response,
            'PT. ADHI CHANDRA JAYA',
        )

        self.assertContains(
            response,
            'AF-TMJ-024',
        )

        self.assertContains(
            response,
            'Print Test Meeting',
        )

    def test_anonymous_cannot_view_meeting(self):

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            403,
        )

    def test_unregistered_device_is_denied(self):

        self.client.force_login(
            self.user
        )

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            403,
        )

    def test_deleted_meeting_cannot_be_printed(self):

        self.authenticate()

        self.meeting.deleted_at = timezone.now()

        self.meeting.deleted_by = self.user

        self.meeting.save()

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            404,
        )

    def test_html_is_escaped(self):

        self.authenticate()

        self.meeting.subject = (
            '<script>alert("CAT")</script>'
        )

        self.meeting.save()

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            200,
        )

        self.assertNotContains(
            response,
            '<script>alert("CAT")</script>',
        )

        self.assertContains(
            response,
            '&lt;script&gt;',
        )

    def test_print_security_headers(self):

        self.authenticate()

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            200,
        )

        self.assertIn(
            "frame-ancestors 'none'",
            response['Content-Security-Policy'],
        )

        self.assertEqual(
            response['X-Frame-Options'],
            'DENY',
        )

        self.assertIn(
            'no-store',
            response['Cache-Control'],
        )

    def test_print_endpoint_is_read_only(self):

        self.authenticate()

        response = self.client.post(
            self.url,
            {
                'subject': 'Unauthorized change',
            },
            format='json',
        )

        self.assertEqual(
            response.status_code,
            405,
        )

        self.meeting.refresh_from_db()

        self.assertEqual(
            self.meeting.subject,
            'Print Test Meeting',
        )
