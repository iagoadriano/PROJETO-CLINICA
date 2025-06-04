from rest_framework import viewsets, permissions, serializers
from django.utils.translation import gettext_lazy as _

from .permissions import IsOwnerTenantObject

class BaseTenantViewSet(viewsets.ModelViewSet):
    """Base ViewSet that filters queryset by the user\s tenant and sets tenant on save."""
    # Default permissions: Must be authenticated and belong to the object\s tenant
    permission_classes = [permissions.IsAuthenticated, IsOwnerTenantObject]

    def get_queryset(self):
        """Filter queryset to only include objects belonging to the user\s tenant."""
        user = self.request.user
        # Ensure the viewset has a queryset defined
        if not hasattr(self, \"queryset\"):
             # Handle error or return empty queryset
             # In a real scenario, might raise ImproperlyConfigured
             return self.model.objects.none() if hasattr(self, \"model\") else None 

        if user and hasattr(user, \"tenant\") and user.tenant:
            # Use the model associated with the viewset to filter by tenant
            # Ensure queryset is not None before filtering
            if self.queryset is not None:
                return self.queryset.filter(tenant=user.tenant)
            else:
                 # Fallback if queryset is None but model exists
                 if hasattr(self, \"model\") and self.model is not None:
                     return self.model.objects.filter(tenant=user.tenant)
                 else:
                     return None # Or raise error
        # Return an empty queryset if the user has no tenant
        return self.queryset.none() if self.queryset is not None else None

    def perform_create(self, serializer):
        """Automatically set the tenant based on the authenticated user."""
        user = self.request.user
        if user and hasattr(user, \"tenant\") and user.tenant:
            # Pass tenant to the serializer\s save method
            serializer.save(tenant=user.tenant)
        else:
            # This should ideally be caught by IsAuthenticated/tenant checks earlier
            raise serializers.ValidationError({"detail": _(\"Usuário não autenticado ou não associado a nenhuma clínica (tenant).\")})

    def get_serializer_context(self):
        """Pass request to serializer context."""
        context = super().get_serializer_context()
        context.update({\"request\": self.request})
        return context

