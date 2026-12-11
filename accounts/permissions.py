
from rest_framework.permissions import (
    BasePermission,
    SAFE_METHODS,
)


def is_cat_admin(user):
    return bool(
        user.is_authenticated
        and user.is_active
        and (
            user.is_superuser
            or user.groups.filter(name='Admin').exists()
        )
    )


def is_cat_user(user):
    return bool(
        user.is_authenticated
        and user.is_active
        and (
            is_cat_admin(user)
            or user.groups.filter(name='User').exists()
        )
    )


class IsSuperUser(BasePermission):

    def has_permission(self, request, view):
        return bool(
            request.user.is_authenticated
            and request.user.is_active
            and request.user.is_superuser
        )


class IsAdmin(BasePermission):

    def has_permission(self, request, view):
        return is_cat_admin(request.user)


class IsCATUser(BasePermission):

    def has_permission(self, request, view):
        return is_cat_user(request.user)


class IsAdminOrReadOnly(BasePermission):

    def has_permission(self, request, view):
        if not is_cat_user(request.user):
            return False

        if request.method in SAFE_METHODS:
            return True

        return is_cat_admin(request.user)


class CanManageMoM(BasePermission):

    def has_permission(self, request, view):
        if not is_cat_user(request.user):
            return False

        if request.method == 'DELETE':
            return is_cat_admin(request.user)

        return request.method in (
            'GET',
            'HEAD',
            'OPTIONS',
            'POST',
            'PUT',
            'PATCH',
        )


class CanCompleteAction(IsAdmin):
    pass
