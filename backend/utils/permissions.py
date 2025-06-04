from rest_framework import permissions

class IsOwnerTenantObject(permissions.BasePermission):
    """Allow access only if the user belongs to the same tenant as the object."""
    def has_object_permission(self, request, view, obj):
        # Assumes the user has a \'tenant\' attribute and the object has a \'tenant\' attribute
        if request.user and hasattr(request.user, \'tenant\') and request.user.tenant:
            # Check if the object itself has a tenant attribute
            if hasattr(obj, \'tenant\') and obj.tenant:
                return obj.tenant == request.user.tenant
            # Handle cases where the object might be the tenant itself (e.g., TenantViewSet)
            elif isinstance(obj, request.user.tenant.__class__):
                 return obj == request.user.tenant
        return False # Deny access if user has no tenant or object has no tenant

