from django.db import models
from django.utils.translation import gettext_lazy as _
import uuid
from django.conf import settings

from tenants.models import Tenant
from patients.models import Patient

class ClinicalNote(models.Model):
    """Represents a clinical note or evolution entry in the patient's EHR."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name="clinical_notes",
        verbose_name=_("Clínica (Tenant)")
    )
    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE, # If patient is deleted, notes are deleted
        related_name="clinical_notes",
        verbose_name=_("Paciente")
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT, # Protect note if author is deleted
        related_name="authored_clinical_notes",
        verbose_name=_("Autor (Profissional)"),
        limit_choices_to={"is_staff": True} # Only staff can write notes
    )
    note_type = models.CharField(max_length=50, blank=True, null=True, verbose_name=_("Tipo de Nota")) # e.g., Evolução, Anamnese, Sumário
    content = models.TextField(verbose_name=_("Conteúdo da Nota"))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Data de Criação"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("Data de Atualização"))

    class Meta:
        verbose_name = _("Nota Clínica / Evolução")
        verbose_name_plural = _("Notas Clínicas / Evoluções")
        ordering = ["tenant", "patient", "-created_at"] # Order by patient, then newest first

    def __str__(self):
        author_name = self.author.get_full_name() if self.author else _("N/A")
        return f"Nota para {self.patient.full_name} por {author_name} em {self.created_at.strftime('%d/%m/%Y %H:%M')}"

    def clean(self):
        # Ensure author and patient belong to the same tenant as the note
        if self.author and self.author.tenant != self.tenant:
            raise ValidationError(_("O autor da nota não pertence à clínica correta."))
        if self.patient and self.patient.tenant != self.tenant:
            raise ValidationError(_("O paciente não pertence à clínica correta."))

class DocumentCategory(models.Model):
    """Representa uma categoria de documento no prontuário eletrônico."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name="document_categories",
        verbose_name=_("Clínica (Tenant)")
    )
    name = models.CharField(max_length=100, verbose_name=_("Nome da Categoria"))
    description = models.TextField(blank=True, null=True, verbose_name=_("Descrição"))
    icon = models.CharField(max_length=50, blank=True, null=True, verbose_name=_("Ícone"))
    color = models.CharField(max_length=20, blank=True, null=True, verbose_name=_("Cor"))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Data de Criação"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("Data de Atualização"))

    class Meta:
        verbose_name = _("Categoria de Documento")
        verbose_name_plural = _("Categorias de Documentos")
        ordering = ["tenant", "name"]
        unique_together = [["tenant", "name"]]

    def __str__(self):
        return f"{self.name} ({self.tenant.name})"

class DocumentTag(models.Model):
    """Representa uma tag para classificação de documentos."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name="document_tags",
        verbose_name=_("Clínica (Tenant)")
    )
    name = models.CharField(max_length=50, verbose_name=_("Nome da Tag"))
    color = models.CharField(max_length=20, blank=True, null=True, verbose_name=_("Cor"))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Data de Criação"))

    class Meta:
        verbose_name = _("Tag de Documento")
        verbose_name_plural = _("Tags de Documentos")
        ordering = ["tenant", "name"]
        unique_together = [["tenant", "name"]]

    def __str__(self):
        return f"{self.name} ({self.tenant.name})"

class Document(models.Model):
    """Representa um documento anexado ao prontuário do paciente."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name="documents",
        verbose_name=_("Clínica (Tenant)")
    )
    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name="documents",
        verbose_name=_("Paciente")
    )
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="uploaded_documents",
        verbose_name=_("Enviado por")
    )
    title = models.CharField(max_length=255, verbose_name=_("Título"))
    description = models.TextField(blank=True, null=True, verbose_name=_("Descrição"))
    category = models.ForeignKey(
        DocumentCategory,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="documents",
        verbose_name=_("Categoria")
    )
    tags = models.ManyToManyField(
        DocumentTag,
        related_name="documents",
        blank=True,
        verbose_name=_("Tags")
    )
    file = models.FileField(upload_to='patient_documents/%Y/%m/%d/', verbose_name=_("Arquivo"))
    file_type = models.CharField(max_length=100, verbose_name=_("Tipo de Arquivo"))
    file_size = models.PositiveIntegerField(verbose_name=_("Tamanho do Arquivo (bytes)"))
    thumbnail = models.ImageField(
        upload_to='patient_documents/thumbnails/%Y/%m/%d/',
        blank=True,
        null=True,
        verbose_name=_("Miniatura")
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Data de Upload"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("Data de Atualização"))
    is_archived = models.BooleanField(default=False, verbose_name=_("Arquivado"))

    class Meta:
        verbose_name = _("Documento")
        verbose_name_plural = _("Documentos")
        ordering = ["tenant", "patient", "-created_at"]

    def __str__(self):
        return f"{self.title} - {self.patient.full_name} ({self.created_at.strftime('%d/%m/%Y')})"

    def clean(self):
        # Garantir que o paciente e o usuário que fez upload pertencem ao mesmo tenant
        if self.patient and self.patient.tenant != self.tenant:
            raise ValidationError(_("O paciente não pertence à clínica correta."))
        if self.uploaded_by and self.uploaded_by.tenant != self.tenant:
            raise ValidationError(_("O usuário não pertence à clínica correta."))
        if self.category and self.category.tenant != self.tenant:
            raise ValidationError(_("A categoria não pertence à clínica correta."))

    def get_file_extension(self):
        """Retorna a extensão do arquivo."""
        return self.file.name.split('.')[-1].lower() if '.' in self.file.name else ''

    def is_image(self):
        """Verifica se o documento é uma imagem."""
        image_extensions = ['jpg', 'jpeg', 'png', 'gif', 'bmp', 'tiff', 'webp']
        return self.get_file_extension() in image_extensions

    def is_pdf(self):
        """Verifica se o documento é um PDF."""
        return self.get_file_extension() == 'pdf'

    def is_text(self):
        """Verifica se o documento é um arquivo de texto."""
        text_extensions = ['txt', 'doc', 'docx', 'rtf', 'odt']
        return self.get_file_extension() in text_extensions

    def is_spreadsheet(self):
        """Verifica se o documento é uma planilha."""
        spreadsheet_extensions = ['xls', 'xlsx', 'csv', 'ods']
        return self.get_file_extension() in spreadsheet_extensions

    def is_medical_image(self):
        """Verifica se o documento é uma imagem médica (DICOM)."""
        return self.get_file_extension() == 'dcm'

class Prescription(models.Model):
    """Representa uma prescrição médica no prontuário do paciente."""
    STATUS_CHOICES = (
        ('draft', _('Rascunho')),
        ('finalized', _('Finalizada')),
        ('canceled', _('Cancelada')),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name="prescriptions",
        verbose_name=_("Clínica (Tenant)")
    )
    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name="prescriptions",
        verbose_name=_("Paciente")
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="authored_prescriptions",
        verbose_name=_("Autor (Profissional)"),
        limit_choices_to={"is_staff": True}
    )
    title = models.CharField(max_length=255, verbose_name=_("Título"))
    description = models.TextField(blank=True, null=True, verbose_name=_("Descrição/Observações"))
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='draft',
        verbose_name=_("Status")
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Data de Criação"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("Data de Atualização"))
    valid_until = models.DateField(blank=True, null=True, verbose_name=_("Válida até"))
    is_controlled_substance = models.BooleanField(default=False, verbose_name=_("Contém Medicamentos Controlados"))
    
    class Meta:
        verbose_name = _("Prescrição")
        verbose_name_plural = _("Prescrições")
        ordering = ["tenant", "patient", "-created_at"]
    
    def __str__(self):
        return f"Prescrição para {self.patient.full_name} por {self.author.get_full_name()} em {self.created_at.strftime('%d/%m/%Y')}"
    
    def clean(self):
        # Garantir que o paciente e o autor pertencem ao mesmo tenant
        if self.patient and self.patient.tenant != self.tenant:
            raise ValidationError(_("O paciente não pertence à clínica correta."))
        if self.author and self.author.tenant != self.tenant:
            raise ValidationError(_("O autor não pertence à clínica correta."))

class PrescriptionItem(models.Model):
    """Representa um item (medicamento) em uma prescrição."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    prescription = models.ForeignKey(
        Prescription,
        on_delete=models.CASCADE,
        related_name="items",
        verbose_name=_("Prescrição")
    )
    medication_name = models.CharField(max_length=255, verbose_name=_("Nome do Medicamento"))
    dosage = models.CharField(max_length=100, verbose_name=_("Dosagem"))
    frequency = models.CharField(max_length=100, verbose_name=_("Frequência"))
    duration = models.CharField(max_length=100, blank=True, null=True, verbose_name=_("Duração"))
    instructions = models.TextField(blank=True, null=True, verbose_name=_("Instruções Especiais"))
    is_controlled = models.BooleanField(default=False, verbose_name=_("Medicamento Controlado"))
    
    class Meta:
        verbose_name = _("Item de Prescrição")
        verbose_name_plural = _("Itens de Prescrição")
        ordering = ["prescription", "id"]
    
    def __str__(self):
        return f"{self.medication_name} - {self.dosage}"
    
    def save(self, *args, **kwargs):
        # Atualizar flag de medicamento controlado na prescrição
        super().save(*args, **kwargs)
        if self.is_controlled and not self.prescription.is_controlled_substance:
            self.prescription.is_controlled_substance = True
            self.prescription.save(update_fields=['is_controlled_substance'])

class Referral(models.Model):
    """Representa um encaminhamento médico no prontuário do paciente."""
    URGENCY_CHOICES = (
        ('routine', _('Rotina')),
        ('priority', _('Prioridade')),
        ('urgent', _('Urgente')),
        ('emergency', _('Emergência')),
    )
    
    STATUS_CHOICES = (
        ('draft', _('Rascunho')),
        ('finalized', _('Finalizado')),
        ('scheduled', _('Agendado')),
        ('completed', _('Concluído')),
        ('canceled', _('Cancelado')),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name="referrals",
        verbose_name=_("Clínica (Tenant)")
    )
    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name="referrals",
        verbose_name=_("Paciente")
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="authored_referrals",
        verbose_name=_("Autor (Profissional)"),
        limit_choices_to={"is_staff": True}
    )
    title = models.CharField(max_length=255, verbose_name=_("Título"))
    specialty = models.CharField(max_length=100, verbose_name=_("Especialidade"))
    urgency = models.CharField(
        max_length=20,
        choices=URGENCY_CHOICES,
        default='routine',
        verbose_name=_("Urgência")
    )
    reason = models.TextField(verbose_name=_("Motivo do Encaminhamento"))
    clinical_history = models.TextField(blank=True, null=True, verbose_name=_("Histórico Clínico Relevante"))
    instructions = models.TextField(blank=True, null=True, verbose_name=_("Instruções Especiais"))
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='draft',
        verbose_name=_("Status")
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Data de Criação"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("Data de Atualização"))
    
    class Meta:
        verbose_name = _("Encaminhamento")
        verbose_name_plural = _("Encaminhamentos")
        ordering = ["tenant", "patient", "-created_at"]
    
    def __str__(self):
        return f"Encaminhamento para {self.specialty} - {self.patient.full_name} ({self.created_at.strftime('%d/%m/%Y')})"
    
    def clean(self):
        # Garantir que o paciente e o autor pertencem ao mesmo tenant
        if self.patient and self.patient.tenant != self.tenant:
            raise ValidationError(_("O paciente não pertence à clínica correta."))
        if self.author and self.author.tenant != self.tenant:
            raise ValidationError(_("O autor não pertence à clínica correta."))

class PrescriptionTemplate(models.Model):
    """Representa um modelo de prescrição para reutilização."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name="prescription_templates",
        verbose_name=_("Clínica (Tenant)")
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="prescription_templates",
        verbose_name=_("Autor"),
        limit_choices_to={"is_staff": True}
    )
    name = models.CharField(max_length=255, verbose_name=_("Nome do Modelo"))
    description = models.TextField(blank=True, null=True, verbose_name=_("Descrição"))
    content = models.JSONField(verbose_name=_("Conteúdo do Modelo"))
    is_public = models.BooleanField(default=False, verbose_name=_("Público para a Clínica"))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Data de Criação"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("Data de Atualização"))
    
    class Meta:
        verbose_name = _("Modelo de Prescrição")
        verbose_name_plural = _("Modelos de Prescrição")
        ordering = ["tenant", "name"]
    
    def __str__(self):
        return f"{self.name} ({self.tenant.name})"
    
    def clean(self):
        # Garantir que o autor pertence ao mesmo tenant
        if self.author and self.author.tenant != self.tenant:
            raise ValidationError(_("O autor não pertence à clínica correta."))

class ReferralTemplate(models.Model):
    """Representa um modelo de encaminhamento para reutilização."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name="referral_templates",
        verbose_name=_("Clínica (Tenant)")
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="referral_templates",
        verbose_name=_("Autor"),
        limit_choices_to={"is_staff": True}
    )
    name = models.CharField(max_length=255, verbose_name=_("Nome do Modelo"))
    specialty = models.CharField(max_length=100, verbose_name=_("Especialidade"))
    content = models.JSONField(verbose_name=_("Conteúdo do Modelo"))
    is_public = models.BooleanField(default=False, verbose_name=_("Público para a Clínica"))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Data de Criação"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("Data de Atualização"))
    
    class Meta:
        verbose_name = _("Modelo de Encaminhamento")
        verbose_name_plural = _("Modelos de Encaminhamento")
        ordering = ["tenant", "specialty", "name"]
    
    def __str__(self):
        return f"{self.name} - {self.specialty} ({self.tenant.name})"
    
    def clean(self):
        # Garantir que o autor pertence ao mesmo tenant
        if self.author and self.author.tenant != self.tenant:
            raise ValidationError(_("O autor não pertence à clínica correta."))
