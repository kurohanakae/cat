from django.contrib import admin
from django.urls import path, include
from meetings.workspace_views import (ScopedMeetingListView, PicListView, WorkspaceActionsView,
                                      DashboardView, GraphView, AskView, WorkspacePeopleView)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/v1/', include('core.urls')),
    path('api/v1/auth/', include('accounts.urls')),
    path('api/v1/devices/', include('devices.urls')),
    path('api/v1/organization/', include('organization.urls')),
    path('api/v1/people/', include('people.urls')),
    path('api/v1/meetings/', ScopedMeetingListView.as_view()),
    path('api/v1/meetings/', include('meetings.urls')),
    path('api/v1/', include('meetings.evidence_urls')),
    path('api/v1/', include('meetings.print_urls')),
    path('api/v1/', include('meetings.folder_urls')),
    path('api/v1/workspace/pics/', PicListView.as_view()),
    path("api/v1/workspace/people/", WorkspacePeopleView.as_view()),
    path('api/v1/workspace/actions/', WorkspaceActionsView.as_view()),
    path('api/v1/workspace/dashboard/', DashboardView.as_view()),
    path('api/v1/workspace/graph/', GraphView.as_view()),
    path('api/v1/workspace/ask/', AskView.as_view()),
]
