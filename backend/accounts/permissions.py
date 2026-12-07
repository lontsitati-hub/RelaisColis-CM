from rest_framework.permissions import BasePermission

from .models import UserRole


class IsAuthenticatedUser(BasePermission):
    """Autorise tout utilisateur connecté, quel que soit son rôle."""

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated)


class HasRole(BasePermission):
    """Permission générique qui vérifie un ou plusieurs rôles métier."""

    allowed_roles = ()

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role in self.allowed_roles
        )


class IsAdministrator(HasRole):
    allowed_roles = (UserRole.ADMIN,)


class IsManager(HasRole):
    allowed_roles = (UserRole.ADMIN, UserRole.MANAGER)


class IsRelayManager(HasRole):
    allowed_roles = (UserRole.ADMIN, UserRole.RELAY_MANAGER)


class IsClient(HasRole):
    allowed_roles = (UserRole.CLIENT,)


class IsCourier(HasRole):
    allowed_roles = (UserRole.ADMIN, UserRole.COURIER)
