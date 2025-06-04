from django.db import models
from django.utils.translation import gettext_lazy as _
import uuid
from django.conf import settings # To get AUTH_USER_MODEL
from django.core.exceptions import ValidationError

from tenants.models import Tenant
# User model is imported via settings.AUTH_USER_MODEL

class Room(models.Model):
    """Represents a physical room within a clinic (tenant)."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name="rooms",
        verbose_name=_("Clínica (Tenant)")
    )
    name = models.CharField(max_length=100, verbose_name=_("Nome da Sala"))
    description = models.TextField(blank=True, null=True, verbose_name=_("Descrição"))
    is_active = models.BooleanField(default=True, verbose_name=_("Ativa"))

    class Meta:
        verbose_name = _("Sala")
        verbose_name_plural = _("Salas")
        unique_together = [("tenant", "name")] # Room names must be unique within a tenant
        ordering = ["tenant", "name"]

    def __str__(self):
        return f"{self.name} ({self.tenant.name})"

class Appointment(models.Model):
    """Represents an appointment scheduled in the clinic."""
    STATUS_CHOICES = [
        ("scheduled", _("Agendado")),
        ("confirmed", _("Confirmado")),
        ("cancelled", _("Cancelado")),
        ("completed", _("Concluído")),
        ("no_show", _("Não Compareceu")),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name="appointments",
        verbose_name=_("Clínica (Tenant)")
    )
    professional = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT, # Prevent deleting professional if they have appointments
        related_name="professional_appointments",
        verbose_name=_("Profissional"),
        limit_choices_to={"is_staff": True} # Assuming professionals are staff users
    )
    patient = models.ForeignKey(
        settings.AUTH_USER_MODEL, # Assuming patients are also users for now
        on_delete=models.PROTECT, # Prevent deleting patient if they have appointments
        related_name="patient_appointments",
        verbose_name=_("Paciente"),
        # Consider limit_choices_to={\"is_staff\": False} if patients are distinct non-staff users
    )
    room = models.ForeignKey(
        Room,
        on_delete=models.PROTECT, # Protect appointment if room is deleted? Or SET_NULL?
        related_name="appointments",
        verbose_name=_("Sala"),
        null=False, # Made required based on prototype
        blank=False
    )
    start_time = models.DateTimeField(verbose_name=_("Horário de Início"))
    end_time = models.DateTimeField(verbose_name=_("Horário de Fim"))
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="scheduled",
        verbose_name=_("Status")
    )
    notes = models.TextField(blank=True, null=True, verbose_name=_("Observações"))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("Agendamento")
        verbose_name_plural = _("Agendamentos")
        # Add constraint to prevent overlapping appointments for the same professional or room
        # Consider using a custom validation method or a library for complex constraints
        ordering = ["tenant", "start_time"]

    def __str__(self):
        professional_name = self.professional.get_full_name() if self.professional else _("N/A")
        patient_name = self.patient.get_full_name() if self.patient else _("N/A")
        return f"Agendamento: {professional_name} com {patient_name} em {self.start_time.strftime('%d/%m/%Y %H:%M')}"

    def clean(self):
        # Validate start/end times
        if self.end_time <= self.start_time:
            raise ValidationError(_("O horário de fim deve ser posterior ao horário de início."))
        
        # Validate room belongs to the same tenant
        if self.room and self.room.tenant != self.tenant:
             raise ValidationError(_("A sala selecionada não pertence à clínica correta."))

        # Validate professional belongs to the same tenant
        if self.professional and self.professional.tenant != self.tenant:
             raise ValidationError(_("O profissional selecionado não pertence à clínica correta."))

        # Validate patient belongs to the same tenant (if patients are tenant-specific)
        if self.patient and hasattr(self.patient, 'tenant') and self.patient.tenant != self.tenant:
             raise ValidationError(_("O paciente selecionado não pertence à clínica correta."))

        # Basic overlap check for the professional
        overlapping_appointments_prof = Appointment.objects.filter(
            tenant=self.tenant,
            professional=self.professional,
            start_time__lt=self.end_time,
            end_time__gt=self.start_time
        ).exclude(pk=self.pk) # Exclude self if updating
        if overlapping_appointments_prof.exists():
            raise ValidationError(_("O profissional já possui um agendamento conflitante neste horário."))

        # Basic overlap check for the room
        overlapping_appointments_room = Appointment.objects.filter(
            tenant=self.tenant,
            room=self.room,
            start_time__lt=self.end_time,
            end_time__gt=self.start_time
        ).exclude(pk=self.pk) # Exclude self if updating
        if overlapping_appointments_room.exists():
            raise ValidationError(_("A sala já está ocupada por outro agendamento neste horário."))

class ProfessionalAvailability(models.Model):
    """Represents a time slot when a professional is available."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name="professional_availabilities",
        verbose_name=_("Clínica (Tenant)")
    )
    professional = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="availabilities",
        verbose_name=_("Profissional"),
        limit_choices_to={"is_staff": True} # Assuming professionals are staff users
    )
    start_time = models.DateTimeField(verbose_name=_("Início da Disponibilidade"))
    end_time = models.DateTimeField(verbose_name=_("Fim da Disponibilidade"))
    # Optional: Add recurrence rules later if needed

    class Meta:
        verbose_name = _("Disponibilidade do Profissional")
        verbose_name_plural = _("Disponibilidades dos Profissionais")
        unique_together = [("professional", "start_time", "end_time")] # Prevent duplicate slots
        ordering = ["tenant", "professional", "start_time"]

    def __str__(self):
        professional_name = self.professional.get_full_name() if self.professional else _("N/A")
        return f"{professional_name}: {self.start_time.strftime('%d/%m/%Y %H:%M')} - {self.end_time.strftime('%H:%M')}"

    def clean(self):
        if self.end_time <= self.start_time:
            raise ValidationError(_("O horário de fim deve ser posterior ao horário de início."))
            
        # Validate professional belongs to the same tenant
        if self.professional and self.professional.tenant != self.tenant:
             raise ValidationError(_("O profissional selecionado não pertence à clínica correta."))

        # Check for overlaps with other availability slots for the same professional
        overlapping_slots = ProfessionalAvailability.objects.filter(
            tenant=self.tenant,
            professional=self.professional,
            start_time__lt=self.end_time,
            end_time__gt=self.start_time
        ).exclude(pk=self.pk) # Exclude self if updating
        if overlapping_slots.exists():
            raise ValidationError(_("Este horário de disponibilidade conflita com outro já cadastrado para este profissional."))

