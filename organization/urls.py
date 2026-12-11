from django.urls import path

from .views import (
    DivisionListView,
    PlantListView,
)


urlpatterns = [
    path(
        'divisions/',
        DivisionListView.as_view(),
        name='division-list',
    ),

    path(
        'plants/',
        PlantListView.as_view(),
        name='plant-list',
    ),
]
