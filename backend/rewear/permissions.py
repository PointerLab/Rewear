from rest_framework import permissions


class IsOwnerOrReadOnly(permissions.BasePermission):
    """Allow anyone to read, and only the owner (or staff) to change an object."""

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS or request.user.is_staff:
            return True
        profile = getattr(obj, 'owner', obj)
        return profile is not None and profile.user_id == request.user.id
