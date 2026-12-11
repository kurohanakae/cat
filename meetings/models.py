import uuid
from pathlib import Path

from django.conf import settings
from django.db import models
from django.utils import timezone

from organization.models import Division, Plant
from people.models import Person


class MeetingFolder(models.Model):

    name = models.CharField(
        max_length=100,
        unique=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Meeting(models.Model):

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    number = models.CharField(
        max_length=50,
        unique=True,
    )

    subject = models.CharField(max_length=255)

    date = models.DateField(
        default=timezone.localdate,
        db_index=True,
    )

    start_time = models.TimeField(
        null=True,
        blank=True,
    )

    end_time = models.TimeField(
        null=True,
        blank=True,
    )

    location = models.CharField(
        max_length=255,
        blank=True,
    )

    division = models.ForeignKey(
        Division,
        on_delete=models.PROTECT,
        related_name='meetings',
        null=True,
        blank=True,
    )

    plant = models.ForeignKey(
        Plant,
        on_delete=models.PROTECT,
        related_name='meetings',
        null=True,
        blank=True,
    )

    folder = models.ForeignKey(
        MeetingFolder,
        on_delete=models.SET_NULL,
        related_name='meetings',
        null=True,
        blank=True,
    )

    cc_emails = models.JSONField(
        default=list,
        blank=True,
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='created_meetings',
    )

    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='updated_meetings',
    )

    revision = models.PositiveIntegerField(
        default=1,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    deleted_at = models.DateTimeField(
        null=True,
        blank=True,
        db_index=True,
    )

    deleted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='deleted_meetings',
        null=True,
        blank=True,
    )

    class Meta:
        ordering = ['-date', '-created_at']

    def __str__(self):
        return f'{self.number} - {self.subject}'


class MeetingAttendee(models.Model):

    class Attendance(models.TextChoices):
        PRESENT = 'present', 'Present'
        EXCUSED = 'excused', 'Excused'
        ABSENT = 'absent', 'Absent'

    meeting = models.ForeignKey(
        Meeting,
        on_delete=models.CASCADE,
        related_name='attendees',
    )

    person = models.ForeignKey(
        Person,
        on_delete=models.PROTECT,
        related_name='meeting_attendances',
    )

    name = models.CharField(max_length=100)

    email = models.EmailField(blank=True)

    division_name = models.CharField(
        max_length=150,
        blank=True,
    )

    attendance = models.CharField(
        max_length=10,
        choices=Attendance.choices,
        default=Attendance.PRESENT,
    )

    position = models.PositiveIntegerField(
        default=0,
    )

    class Meta:
        ordering = ['position', 'id']

        constraints = [
            models.UniqueConstraint(
                fields=['meeting', 'person'],
                name='unique_meeting_attendee',
            ),
        ]

    def __str__(self):
        return self.name


class MeetingAgenda(models.Model):

    meeting = models.ForeignKey(
        Meeting,
        on_delete=models.CASCADE,
        related_name='agenda_items',
    )

    topic = models.TextField()

    position = models.PositiveIntegerField(
        default=0,
    )

    class Meta:
        ordering = ['position', 'id']

    def __str__(self):
        return self.topic[:80]


class ActionItem(models.Model):

    class Status(models.TextChoices):
        OPEN = 'open', 'Open'
        IN_PROGRESS = 'in_progress', 'In progress'
        DONE = 'done', 'Done'

    class Priority(models.TextChoices):
        LOW = 'low', 'Low'
        MEDIUM = 'medium', 'Medium'
        HIGH = 'high', 'High'

    class Reminder(models.IntegerChoices):
        AT_DUE = 0, 'At due time'
        MIN_15 = 15, '15 minutes before'
        HOUR_1 = 60, '1 hour before'
        DAY_1 = 1440, '1 day before'

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    meeting = models.ForeignKey(
        Meeting,
        on_delete=models.CASCADE,
        related_name='action_items',
    )

    discussion = models.TextField(blank=True)

    solution = models.TextField(blank=True)

    due_date = models.DateField(
        null=True,
        blank=True,
        db_index=True,
    )

    pics = models.ManyToManyField(
        Person,
        through='ActionAssignment',
        related_name='assigned_actions',
        blank=True,
    )

    pic_emails = models.JSONField(
        default=list,
        blank=True,
    )

    remarks = models.TextField(blank=True)

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.OPEN,
        db_index=True,
    )

    priority = models.CharField(
        max_length=10,
        choices=Priority.choices,
        default=Priority.MEDIUM,
    )

    reminder_minutes = models.PositiveIntegerField(
        choices=Reminder.choices,
        default=Reminder.AT_DUE,
    )

    position = models.PositiveIntegerField(
        default=0,
    )

    completed_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    completed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='completed_actions',
        null=True,
        blank=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ['position', 'id']

        indexes = [
            models.Index(
                fields=['status', 'due_date'],
            ),
        ]

    def __str__(self):
        return self.discussion[:80] or str(self.id)


class ActionAssignment(models.Model):

    action = models.ForeignKey(
        ActionItem,
        on_delete=models.CASCADE,
        related_name='assignments',
    )

    person = models.ForeignKey(
        Person,
        on_delete=models.PROTECT,
        related_name='action_assignments',
    )

    name = models.CharField(max_length=100)

    email = models.EmailField(blank=True)

    assigned_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['action', 'person'],
                name='unique_action_assignment',
            ),
        ]

    def __str__(self):
        return self.name


def evidence_upload_path(instance, filename):
    suffix = Path(filename).suffix.lower()
    meeting_id = instance.action.meeting_id
    action_id = instance.action_id

    return (
        f'evidence/{meeting_id}/{action_id}/'
        f'{uuid.uuid4().hex}{suffix}'
    )


class Evidence(models.Model):

    class Type(models.TextChoices):
        PHOTO = 'photo', 'Photo'
        VIDEO = 'video', 'Video'
        AUDIO = 'audio', 'Audio'
        FILE = 'file', 'File'
        NOTE = 'note', 'Note'

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    action = models.ForeignKey(
        ActionItem,
        on_delete=models.CASCADE,
        related_name='evidence',
    )

    evidence_type = models.CharField(
        max_length=10,
        choices=Type.choices,
    )

    file = models.FileField(
        upload_to=evidence_upload_path,
        max_length=500,
        blank=True,
    )

    original_name = models.CharField(
        max_length=255,
        blank=True,
    )

    mime_type = models.CharField(
        max_length=150,
        blank=True,
    )

    file_size = models.PositiveBigIntegerField(
        default=0,
    )

    note = models.TextField(blank=True)

    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='uploaded_evidence',
    )

    uploaded_device = models.ForeignKey(
        'devices.Device',
        on_delete=models.PROTECT,
        related_name='uploaded_evidence',
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        ordering = ['created_at', 'id']

    def __str__(self):
        return (
            self.original_name
            or self.note[:80]
            or str(self.id)
        )

class MeetingSequence(models.Model):

    key = models.CharField(
        max_length=50,
        primary_key=True,
    )

    last_number = models.PositiveBigIntegerField(
        default=0,
    )

    def __str__(self):
        return f'{self.key}: {self.last_number}'
