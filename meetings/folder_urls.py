
from django.urls import path

from .folder_views import (
    MeetingFolderListView,
    MeetingFolderDetailView,
)


urlpatterns = [

    path(
        'folders/',
        MeetingFolderListView.as_view(),
        name='meeting-folders',
    ),

    path(
        'folders/<int:folder_id>/',
        MeetingFolderDetailView.as_view(),
        name='meeting-folder-detail',
    ),

]
