from rest_framework.permissions import BasePermission


class IsAdmin(BasePermission):
    """Only the shop admin (Rəhbər). Mechanics get 403."""

    message = "Bu əməliyyat yalnız rəhbər üçündür."

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_admin)
