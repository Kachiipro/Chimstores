from rest_framework.permissions import BasePermission, SAFE_METHODS

class IsAdminOrReadOnly(BasePermission):
    """
    Everyone can read.
    Only superusers can write (create, update, delete).
    """
    def has_permission(self, request, view):
        # Allow all safe (read-only) requests
        if request.method in SAFE_METHODS:
            return True

        # Allow write only if user is superuser
        return request.user and request.user.is_superuser
