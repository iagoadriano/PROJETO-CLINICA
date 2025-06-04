from rest_framework import serializers
from django.utils.translation import gettext_lazy as _
from django.contrib.auth import get_user_model

from .models import Room, Appointment, ProfessionalAvailability
from accounts.serializers import UserSerializer # For embedding user details
from tenants.models import Tenant

User = get_user_model()

class RoomSerializer(serializers.ModelSerializer):
    """Serializer for the Room model."""
    tenant = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = Room
        fields = ["id", "tenant", "name", "description", "is_active"]
        read_only_fields = ["id", "tenant"]

    def validate_name(self, value):
        """Check that the room name is unique within the tenant."""
        # Assumes tenant is implicitly set based on authenticated user
        request = self.context.get("request")
        if request and hasattr(request, "user") and hasattr(request.user, "tenant"):
            tenant = request.user.tenant
            query = Room.objects.filter(tenant=tenant, name=value)
            # If updating, exclude self
            if self.instance:
                query = query.exclude(pk=self.instance.pk)
            if query.exists():
                raise serializers.ValidationError(_("Já existe uma sala com este nome nesta clínica."))
        # If tenant context is not available (e.g., during testing without request), skip validation
        return value

class ProfessionalAvailabilitySerializer(serializers.ModelSerializer):
    """Serializer for the ProfessionalAvailability model."""
    tenant = serializers.PrimaryKeyRelatedField(read_only=True)
    professional = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.filter(is_staff=True), # Ensure only staff can be selected
        help_text=_("ID do profissional (usuário staff).")
    )
    professional_details = UserSerializer(source="professional", read_only=True)

    class Meta:
        model = ProfessionalAvailability
        fields = [
            "id", 
            "tenant", 
            "professional", 
            "professional_details",
            "start_time", 
            "end_time"
        ]
        read_only_fields = ["id", "tenant", "professional_details"]

    def validate(self, attrs):
        """Perform model's clean method validation and tenant checks."""
        # Get tenant from context (assuming it's set in the view)
        request = self.context.get("request")
        tenant = None
        if request and hasattr(request, "user") and hasattr(request.user, "tenant"):
            tenant = request.user.tenant
        else:
            # Handle cases where tenant context might be missing (e.g., tests)
            # Or raise an error if tenant context is strictly required
            pass 

        # Check if professional belongs to the same tenant
        professional = attrs.get("professional")
        if tenant and professional and professional.tenant != tenant:
            raise serializers.ValidationError({"professional": _("O profissional selecionado não pertence a esta clínica.")})

        # Instantiate the model to run its clean method for overlap checks etc.
        instance = ProfessionalAvailability(**attrs)
        # Manually set tenant if not already in attrs for clean() validation
        if tenant and not attrs.get("tenant"):
             instance.tenant = tenant
        try:
            instance.clean()
        except ValidationError as e:
            raise serializers.ValidationError(e.message_dict)
        return attrs

class AppointmentSerializer(serializers.ModelSerializer):
    """Serializer for the Appointment model."""
    tenant = serializers.PrimaryKeyRelatedField(read_only=True)
    professional = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.filter(is_staff=True),
        help_text=_("ID do profissional (usuário staff).")
    )
    patient = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(), # Adjust queryset if patients are specific user types
        help_text=_("ID do paciente (usuário).")
    )
    room = serializers.PrimaryKeyRelatedField(
        queryset=Room.objects.filter(is_active=True),
        help_text=_("ID da sala ativa.")
    )
    
    # Read-only fields for displaying details
    professional_details = UserSerializer(source="professional", read_only=True)
    patient_details = UserSerializer(source="patient", read_only=True)
    room_details = RoomSerializer(source="room", read_only=True)

    class Meta:
        model = Appointment
        fields = [
            "id", 
            "tenant", 
            "professional", 
            "professional_details",
            "patient", 
            "patient_details",
            "room", 
            "room_details",
            "start_time", 
            "end_time", 
            "status", 
            "notes",
            "created_at",
            "updated_at"
        ]
        read_only_fields = [
            "id", 
            "tenant", 
            "professional_details", 
            "patient_details", 
            "room_details",
            "created_at", 
            "updated_at"
        ]

    def validate(self, attrs):
        """Perform model's clean method validation and tenant checks."""
        request = self.context.get("request")
        tenant = None
        if request and hasattr(request, "user") and hasattr(request.user, "tenant"):
            tenant = request.user.tenant
        else:
            pass # Handle missing tenant context if needed

        # Check if related objects belong to the same tenant
        professional = attrs.get("professional")
        patient = attrs.get("patient")
        room = attrs.get("room")

        if tenant:
            if professional and professional.tenant != tenant:
                raise serializers.ValidationError({"professional": _("O profissional selecionado não pertence a esta clínica.")})
            if patient and hasattr(patient, 'tenant') and patient.tenant != tenant:
                 raise serializers.ValidationError({"patient": _("O paciente selecionado não pertence a esta clínica.")})
            if room and room.tenant != tenant:
                raise serializers.ValidationError({"room": _("A sala selecionada não pertence a esta clínica.")})

        # Instantiate the model to run its clean method for overlap checks etc.
        instance = Appointment(**attrs)
        if tenant and not attrs.get("tenant"):
             instance.tenant = tenant
        try:
            instance.clean()
        except ValidationError as e:
            # Convert model validation error to DRF validation error
            raise serializers.ValidationError(e.message_dict if hasattr(e, 'message_dict') else e.messages)
        return attrs

