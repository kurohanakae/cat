from django.urls import path

from .evidence_views import (
    ActionEvidenceView,
    EvidenceDetailView,
    EvidenceDownloadView,
    ActionCompleteView,
    ActionReopenView,
)


urlpatterns = [

    path(
        'actions/<uuid:action_id>/evidence/',
        ActionEvidenceView.as_view(),
        name='action-evidence',
    ),

    path(
        'actions/<uuid:action_id>/complete/',
        ActionCompleteView.as_view(),
        name='action-complete',
    ),

    path(
        'actions/<uuid:action_id>/reopen/',
        ActionReopenView.as_view(),
        name='action-reopen',
    ),

    path(
        'evidence/<uuid:evidence_id>/',
        EvidenceDetailView.as_view(),
        name='evidence-detail',
    ),

    path(
        'evidence/<uuid:evidence_id>/download/',
        EvidenceDownloadView.as_view(),
        name='evidence-download',
    ),

]
