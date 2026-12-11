from datetime import datetime, timedelta, timezone as utc
from unittest.mock import patch
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.utils import timezone
from rest_framework.test import APITestCase
from devices.models import Device
from people.models import Person
from .models import Meeting, ActionItem, ActionAssignment
from .workspace_views import deadline_conditions

class WorkspaceTests(APITestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='workspace_test', password='TestOnly1234!')
        self.user.groups.add(Group.objects.get_or_create(name='User')[0])
        self.device = Device.objects.create(user=self.user, name='Test PC')
        self.meeting = Meeting.objects.create(number='MoM-WORKSPACE-TEST',subject='Workspace',created_by=self.user,updated_by=self.user)
        self.person = Person.objects.create(name='PIC A')
        self.other = Person.objects.create(name='PIC B')
        self.a = ActionItem.objects.create(meeting=self.meeting,discussion='One',due_date=timezone.localdate()-timedelta(days=2))
        self.b = ActionItem.objects.create(meeting=self.meeting,discussion='Two',status='done')
        ActionAssignment.objects.create(action=self.a,person=self.person,name=self.person.name)
        ActionAssignment.objects.create(action=self.a,person=self.other,name=self.other.name)
        ActionAssignment.objects.create(action=self.b,person=self.other,name=self.other.name)
    def login(self):
        self.client.force_login(self.user)
        s=self.client.session; s['device_id']=str(self.device.pk); s.save()
    def test_dashboard_no_duplicate_counts(self):
        self.login(); r=self.client.get('/api/v1/workspace/dashboard/')
        self.assertEqual(r.status_code,200,r.data); self.assertEqual(r.data['totals']['total'],2);self.assertEqual(r.data['totals']['overdue'],1)
    def test_pic_counts_only_assigned_actions(self):
        self.login();r=self.client.get('/api/v1/workspace/dashboard/',{'pic':self.person.pk})
        self.assertEqual(r.status_code,200,r.data);self.assertEqual(r.data['totals']['total'],1);self.assertEqual(r.data['totals']['done'],0)
    def test_action_filter(self):
        self.login();r=self.client.get('/api/v1/workspace/actions/',{'pic':self.person.pk})
        self.assertEqual(r.status_code,200,r.data);self.assertEqual(r.data['count'],1)
    def test_meeting_filter(self):
        self.login();r=self.client.get('/api/v1/meetings/',{'pic':self.person.pk});self.assertEqual(r.status_code,200);self.assertEqual(r.data['count'],1)
    def test_people_filter(self):
        self.login();r=self.client.get('/api/v1/workspace/people/',{'pic':self.person.pk});self.assertEqual(r.status_code,200,r.data);self.assertEqual(r.data['count'],1)
    def test_deleted_excluded(self):
        self.login();self.meeting.deleted_at=timezone.now();self.meeting.save();r=self.client.get('/api/v1/workspace/dashboard/');self.assertEqual(r.data['totals']['total'],0)
    def test_unauthenticated(self):
        self.assertEqual(self.client.get('/api/v1/workspace/dashboard/').status_code,403)
    def test_ai_user_denied(self):
        self.login();self.assertEqual(self.client.post('/api/v1/workspace/ask/',{'question':'test','approved':True},format='json').status_code,403)
    def test_invalid_filter(self):
        self.login();self.assertEqual(self.client.get('/api/v1/workspace/actions/',{'pic':'bad'}).status_code,400)
    def test_graph(self):
        self.login();r=self.client.get('/api/v1/workspace/graph/');self.assertEqual(r.status_code,200,r.data);self.assertTrue(any(n['kind']=='meeting' for n in r.data['nodes']))
    def test_dashboard_monthly_and_division_counts(self):
        self.login()
        self.meeting.date = timezone.localdate()
        self.meeting.save(update_fields=['date'])
        r = self.client.get('/api/v1/workspace/dashboard/')
        self.assertEqual(r.status_code, 200, r.data)
        self.assertEqual(len(r.data['months']), 6)
        self.assertEqual(r.data['months'][-1]['count'], 1)
        self.assertEqual(sum(x['count'] for x in r.data['meeting_divisions']), 1)
        self.assertEqual(r.data['divisions'][0]['due_soon'], 0)
