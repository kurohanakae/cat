
from django.urls import path

from .print_views import (
    MeetingPrintView,
    EvidenceThumbnailView,
)


urlpatterns = [

    path(
        'meetings/<uuid:meeting_id>/print/',
        MeetingPrintView.as_view(),
        name='meeting-print',
    ),

    path(
        'evidence/<uuid:evidence_id>/thumbnail/',
        EvidenceThumbnailView.as_view(),
        name='evidence-thumbnail',
    ),

]
