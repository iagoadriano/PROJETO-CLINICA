from rest_framework import serializers
from django.utils.translation import gettext_lazy as _

from .models import Patient
from tenants.models import Tenant

class PatientSerializer(serializers.ModelSerializer):
    """Serializer for the Patient model."""
    tenant = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = Patient
        # Include all relevant fields from the model
        fields = [
            "id", "tenant", "full_name", "date_of_birth", "gender", "cpf", "rg",
            "email", "phone_number", "alternative_phone_number",
            "address_street", "address_number", "address_complement", 
            "address_neighborhood", "address_city", "address_state", "address_zip_code",
            "marital_status", "occupation", "emergency_contact_name", 
            "emergency_contact_phone", "insurance_provider", "insurance_id_number",
            "is_active", "created_at", "updated_at"
        ]
        read_only_fields = ["id", "tenant", "created_at", "updated_at"]

    # Add validation if needed (e.g., CPF format, unique constraints per tenant if not global)
    # Example for CPF uniqueness per tenant (if not globally unique in model):
    # def validate_cpf(self, value):
    #     request = self.context.get("request")
    #     if request and hasattr(request, "user") and hasattr(request.user, "tenant"):
    #         tenant = request.user.tenant
    #         query = Patient.objects.filter(tenant=tenant, cpf=value)
    #         if self.instance:
    #             query = query.exclude(pk=self.instance.pk)
    #         if query.exists():
    #             raise serializers.ValidationError(_("Já existe um paciente com este CPF nesta clínica."))
    #     return value

