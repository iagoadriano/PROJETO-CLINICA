from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from django.utils.translation import gettext_lazy as _

from .models import Room, Appointment, ProfessionalAvailability
from .serializers import RoomSerializer, AppointmentSerializer, ProfessionalAvailabilitySerializer
# Import base viewset and permission from utils app
from utils.viewsets import BaseTenantViewSet
from utils.permissions import IsOwnerTenantObject

# --- Specific ViewSets --- #

class RoomViewSet(BaseTenantViewSet):
    """API endpoint for managing Rooms within the user\s tenant."""
    queryset = Room.objects.all()
    serializer_class = RoomSerializer
    # BaseTenantViewSet handles tenant filtering and permissions

class AppointmentViewSet(BaseTenantViewSet):
    """API endpoint for managing Appointments within the user\s tenant."""
    queryset = Appointment.objects.select_related(
        'professional' # Corrected: Removed backslash, used quotes
    ).all()
    serializer_class = AppointmentSerializer
    # BaseTenantViewSet handles tenant filtering and permissions

    # Optional: Add filtering capabilities (e.g., by date range, professional, patient)
    # filter_backends = [DjangoFilterBackend]
    # filterset_fields = [\professional\

class ProfessionalAvailabilityViewSet(BaseTenantViewSet):
    """API endpoint for managing Professional Availability within the user's tenant."""
    # Corrected: Added select_related argument and fixed indentation/comments
    queryset = ProfessionalAvailability.objects.select_related(
        'professional' # Assuming 'professional' is the ForeignKey field name
    ).all()
    serializer_class = ProfessionalAvailabilitySerializer
    # BaseTenantViewSet handles tenant filtering and permissions

    # Optional: Add filtering by professional or date range
    # filter_backends = [DjangoFilterBackend]
    # filterset_fields = ['professional', 'start_time', 'end_time']

