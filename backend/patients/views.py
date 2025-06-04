from rest_framework import viewsets

# Import the base viewset that handles tenant filtering
from utils.viewsets import BaseTenantViewSet 
from .models import Patient
from .serializers import PatientSerializer

class PatientViewSet(BaseTenantViewSet):
    """API endpoint for managing Patients within the user\s tenant."""
    queryset = Patient.objects.all()
    serializer_class = PatientSerializer
    # BaseTenantViewSet handles tenant filtering, permissions, and setting tenant on save

    # Optional: Add specific filtering capabilities if needed beyond tenant
    # filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    # filterset_fields = [\is_active\
    # search_fields = [\full_name\
[\'full_name\', \'cpf\', \'email\'] # Example

