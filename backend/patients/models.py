from django.db import models
from django.utils.translation import gettext_lazy as _
import uuid
from django.core.exceptions import ValidationError

from tenants.models import Tenant

# Consider adding choices for gender, marital status, etc. later

class Patient(models.Model):
    """Represents a patient registered in a specific clinic (tenant)."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name="patients",
        verbose_name=_("Clínica (Tenant)")
    )
    # Basic Demographics
    full_name = models.CharField(max_length=255, verbose_name=_("Nome Completo"))
    date_of_birth = models.DateField(verbose_name=_("Data de Nascimento"), null=True, blank=True)
    gender = models.CharField(max_length=20, verbose_name=_("Gênero"), blank=True, null=True) # Consider using choices
    cpf = models.CharField(max_length=14, verbose_name=_("CPF"), unique=True, blank=True, null=True) # CPF should be unique nationally, but maybe optional/nullable?
    rg = models.CharField(max_length=20, verbose_name=_("RG"), blank=True, null=True)
    
    # Contact Information
    email = models.EmailField(_("E-mail"), blank=True, null=True)
    phone_number = models.CharField(max_length=20, verbose_name=_("Telefone Principal"), blank=True, null=True)
    alternative_phone_number = models.CharField(max_length=20, verbose_name=_("Telefone Alternativo"), blank=True, null=True)
    
    # Address Information
    address_street = models.CharField(max_length=255, verbose_name=_("Logradouro"), blank=True, null=True)
    address_number = models.CharField(max_length=20, verbose_name=_("Número"), blank=True, null=True)
    address_complement = models.CharField(max_length=100, verbose_name=_("Complemento"), blank=True, null=True)
    address_neighborhood = models.CharField(max_length=100, verbose_name=_("Bairro"), blank=True, null=True)
    address_city = models.CharField(max_length=100, verbose_name=_("Cidade"), blank=True, null=True)
    address_state = models.CharField(max_length=50, verbose_name=_("Estado"), blank=True, null=True)
    address_zip_code = models.CharField(max_length=10, verbose_name=_("CEP"), blank=True, null=True)
    
    # Other Information
    marital_status = models.CharField(max_length=50, verbose_name=_("Estado Civil"), blank=True, null=True) # Consider choices
    occupation = models.CharField(max_length=100, verbose_name=_("Profissão"), blank=True, null=True)
    emergency_contact_name = models.CharField(max_length=255, verbose_name=_("Nome Contato Emergência"), blank=True, null=True)
    emergency_contact_phone = models.CharField(max_length=20, verbose_name=_("Telefone Contato Emergência"), blank=True, null=True)
    
    # Health Insurance
    insurance_provider = models.CharField(max_length=100, verbose_name=_("Convênio"), blank=True, null=True)
    insurance_id_number = models.CharField(max_length=100, verbose_name=_("Número Carteirinha Convênio"), blank=True, null=True)
    
    is_active = models.BooleanField(default=True, verbose_name=_("Ativo"))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("Paciente")
        verbose_name_plural = _("Pacientes")
        # Make CPF unique per tenant if not nationally unique? Or handle validation elsewhere.
        # unique_together = [("tenant", "cpf")] # If CPF is not unique nationally
        ordering = ["tenant", "full_name"]

    def __str__(self):
        return f"{self.full_name} ({self.tenant.name})"

    # Add clean methods for validation if needed (e.g., CPF format)

