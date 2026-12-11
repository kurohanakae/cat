from unittest.mock import patch
from django.test import TestCase
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from devices.models import Device
from meetings.models import Meeting
from meetings.exceptions import RevisionConflict
from meetings.services import update_meeting
from .models import AuditLog


User = get_user_model()


class AuditRevisionTests(TestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            username='test_user',
            password='TestPassword123!',
        )

        group, _ = Group.objects.get_or_create(name='User')
        self.user.groups.add(group)

        

        self.device = Device.objects.create(
            user=self.user,
            name='PC Engineering',
        )

        self.meeting = Meeting.objects.create(
            number='MoM-TEST-001',
            subject='Original Meeting',
            created_by=self.user,
            updated_by=self.user,
        )

    def update_subject(self, subject, revision):

        return update_meeting(
            meeting_id=self.meeting.id,
            expected_revision=revision,
            data={'subject': subject},
            actor=self.user,
            device=self.device,
        )

    def test_update_creates_audit(self):

        result = self.update_subject(
            'Updated Meeting',
            1,
        )

        self.assertEqual(result.revision, 2)

        log = AuditLog.objects.get(
            meeting=self.meeting,
        )

        self.assertEqual(log.event, 'edited')
        self.assertEqual(log.revision, 2)
        self.assertEqual(log.device_name, 'PC Engineering')

        self.assertEqual(log.changes, [
            {
                'field': 'subject',
                'before': 'Original Meeting',
                'after': 'Updated Meeting',
            }
        ])

    def test_stale_revision_is_rejected(self):

        self.update_subject('First Update', 1)

        with self.assertRaises(RevisionConflict):

            self.update_subject(
                'Second Update',
                1,
            )

        self.meeting.refresh_from_db()

        self.assertEqual(
            self.meeting.subject,
            'First Update',
        )

        self.assertEqual(
            self.meeting.revision,
            2,
        )

        self.assertEqual(
            AuditLog.objects.count(),
            1,
        )

    def test_no_change_has_no_audit(self):

        result = self.update_subject(
            'Original Meeting',
            1,
        )

        self.assertEqual(result.revision, 1)

        self.assertEqual(
            AuditLog.objects.count(),
            0,
        )

    def test_audit_failure_rolls_back_update(self):

        with patch(
            'meetings.services.record_audit',
            side_effect=RuntimeError('Audit failed'),
        ):

            with self.assertRaises(RuntimeError):

                self.update_subject(
                    'Failed Update',
                    1,
                )

        self.meeting.refresh_from_db()

        self.assertEqual(
            self.meeting.subject,
            'Original Meeting',
        )

        self.assertEqual(self.meeting.revision, 1)
        self.assertEqual(AuditLog.objects.count(), 0)

    def test_device_name_snapshot(self):

        self.update_subject(
            'Updated Meeting',
            1,
        )

        self.device.name = 'Renamed PC'
        self.device.save()

        log = AuditLog.objects.get(
            meeting=self.meeting,
        )

        self.assertEqual(
            log.device_name,
            'PC Engineering',
        )
