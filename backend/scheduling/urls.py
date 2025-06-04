from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import RoomViewSet, AppointmentViewSet, ProfessionalAvailabilityViewSet

# Create a router and register our viewsets with it.
router = DefaultRouter()
router.register(r'rooms', RoomViewSet, basename='room')
router.register(r'appointments', AppointmentViewSet, basename='appointment')
router.register(r'availability', ProfessionalAvailabilityViewSet, basename='professionalavailability')

# The API URLs are now determined automatically by the router.
urlpatterns = [
    path('', include(router.urls)),
]

