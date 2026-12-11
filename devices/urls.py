
from django.urls import path

from . import views


urlpatterns = [
    path(
        '',
        views.list_view,
        name='device-list',
    ),
    path(
        'register/',
        views.register_view,
        name='device-register',
    ),
    path(
        'current/',
        views.current_view,
        name='device-current',
    ),
]
