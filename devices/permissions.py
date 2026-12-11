
from rest_framework.permissions import BasePermission

from .services import get_current_device


class HasRegisteredDevice(BasePermission):

    message = 'Device registration is required.'

    def has_permission(self, request, view):

        if not request.user.is_authenticated:
            return False

        device = get_current_device(request)

        if device is None:
            return False

        request.cat_device = device

        return True
