
from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import RequestFactory

from rest_framework.test import APITestCase

from devices.models import Device

from meetings.models import Meeting

from audit.models import AuditLog

from audit.services import record_audit


User = get_user_model()


class AuditSecurityTests(APITestCase):

    def setUp(self):

        admin_group, _ = Group.objects.get_or_create(
            name='Admin',
        )

        user_group, _ = Group.objects.get_or_create(
            name='User',
        )

        self.admin = User.objects.create_user(
            username='audit_admin',
            password='TestPassword123!',
            is_staff=True,
        )

        self.user = User.objects.create_user(
            username='audit_user',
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
            number='MoM-AUDIT-SECURITY',
            subject='Audit Security Test',
            created_by=self.admin,
            updated_by=self.admin,
        )

        self.log = record_audit(
            meeting=self.meeting,
            event=AuditLog.Event.CREATED,
            actor=self.admin,
            device=self.admin_device,
            changes=[
                {
                    'field': 'subject',
                    'before': None,
                    'after': 'Audit Security Test',
                }
            ],
        )

        self.history_url = (
            f'/api/v1/meetings/'
            f'{self.meeting.id}/history/'
        )


    def authenticate(self, user, device):

        self.client.force_login(user)

        session = self.client.session

        session['device_id'] = str(device.id)

        session.save()


    def test_admin_can_read_history(self):

        self.authenticate(
            self.admin,
            self.admin_device,
        )

        response = self.client.get(
            self.history_url,
        )

        self.assertEqual(
            response.status_code,
            200,
        )

        self.assertEqual(
            response.data['count'],
            1,
        )


    def test_user_can_read_history(self):

        self.authenticate(
            self.user,
            self.user_device,
        )

        response = self.client.get(
            self.history_url,
        )

        self.assertEqual(
            response.status_code,
            200,
        )


    def test_admin_cannot_create_history_via_api(self):

        self.authenticate(
            self.admin,
            self.admin_device,
        )

        response = self.client.post(
            self.history_url,
            {'event': 'edited'},
            format='json',
        )

        self.assertEqual(
            response.status_code,
            405,
        )

        self.assertEqual(
            AuditLog.objects.count(),
            1,
        )


    def test_admin_cannot_patch_history(self):

        self.authenticate(
            self.admin,
            self.admin_device,
        )

        response = self.client.patch(
            self.history_url,
            {
                'actor_name': 'Changed Actor',
            },
            format='json',
        )

        self.assertEqual(
            response.status_code,
            405,
        )

        self.log.refresh_from_db()

        self.assertEqual(
            self.log.actor_name,
            self.admin.username,
        )


    def test_admin_cannot_delete_history(self):

        self.authenticate(
            self.admin,
            self.admin_device,
        )

        response = self.client.delete(
            self.history_url,
        )

        self.assertEqual(
            response.status_code,
            405,
        )

        self.assertTrue(
            AuditLog.objects.filter(
                pk=self.log.pk,
            ).exists()
        )


    def test_user_cannot_modify_history(self):

        self.authenticate(
            self.user,
            self.user_device,
        )

        response = self.client.put(
            self.history_url,
            {'event': 'restored'},
            format='json',
        )

        self.assertEqual(
            response.status_code,
            405,
        )


    def test_anonymous_cannot_read_history(self):

        response = self.client.get(
            self.history_url,
        )

        self.assertEqual(
            response.status_code,
            403,
        )


    def test_admin_interface_is_read_only(self):

        superuser = User.objects.create_superuser(
            username='audit_superuser',
            email='audit@example.com',
            password='TestPassword123!',
        )

        request = RequestFactory().get('/admin/')

        request.user = superuser

        model_admin = admin.site._registry[
            AuditLog
        ]

        self.assertFalse(
            model_admin.has_add_permission(
                request,
            )
        )

        self.assertFalse(
            model_admin.has_change_permission(
                request,
                self.log,
            )
        )

        self.assertFalse(
            model_admin.has_delete_permission(
                request,
                self.log,
            )
        )

        self.assertTrue(
            model_admin.has_view_permission(
                request,
                self.log,
            )
        )


    def test_meeting_edit_preserves_old_history(self):

        self.authenticate(
            self.user,
            self.user_device,
        )

        response = self.client.patch(
            f'/api/v1/meetings/{self.meeting.id}/',
            {
                'revision': 1,
                'subject': 'Updated Meeting',
            },
            format='json',
        )

        self.assertEqual(
            response.status_code,
            200,
            response.data,
        )

        self.log.refresh_from_db()

        self.assertEqual(
            self.log.changes[0]['after'],
            'Audit Security Test',
        )

        self.assertEqual(
            self.meeting.audit_logs.count(),
            2,
        )


    def test_user_cannot_access_deleted_history(self):

        from django.utils import timezone

        self.meeting.deleted_at = timezone.now()

        self.meeting.deleted_by = self.admin

        self.meeting.save()

        self.authenticate(
            self.user,
            self.user_device,
        )

        response = self.client.get(
            self.history_url,
        )

        self.assertEqual(
            response.status_code,
            404,
        )


    def test_admin_can_access_deleted_history(self):

        from django.utils import timezone

        self.meeting.deleted_at = timezone.now()

        self.meeting.deleted_by = self.admin

        self.meeting.save()

        self.authenticate(
            self.admin,
            self.admin_device,
        )

        response = self.client.get(
            self.history_url,
        )

        self.assertEqual(
            response.status_code,
            200,
        )
