from django.urls import path

from .views import (
    MeetingListView,
    MeetingDetailView,
    DeletedMeetingListView,
    MeetingRestoreView,
    MeetingHistoryView,
)


urlpatterns = [
    path(
        '',
        MeetingListView.as_view(),
        name='meeting-list',
    ),

    path(
        'deleted/',
        DeletedMeetingListView.as_view(),
        name='meeting-deleted-list',
    ),

    path(
        '<uuid:meeting_id>/',
        MeetingDetailView.as_view(),
        name='meeting-detail',
    ),

    path(
        '<uuid:meeting_id>/restore/',
        MeetingRestoreView.as_view(),
        name='meeting-restore',
    ),

    path(
        '<uuid:meeting_id>/history/',
        MeetingHistoryView.as_view(),
        name='meeting-history',
    ),
]
