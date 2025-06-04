from django.db import models
from django.utils.translation import gettext_lazy as _
import uuid
from django.conf import settings

from tenants.models import Tenant
from accounts.models import User

class NotificationTemplate(models.Model):
    """Modelo para templates de notificações."""
    TYPE_CHOICES = (
        ('appointment_reminder', _('Lembrete de Consulta')),
        ('appointment_confirmation', _('Confirmação de Consulta')),
        ('appointment_cancellation', _('Cancelamento de Consulta')),
        ('exam_result', _('Resultado de Exame')),
        ('prescription', _('Prescrição')),
        ('invoice', _('Fatura')),
        ('payment_confirmation', _('Confirmação de Pagamento')),
        ('system_alert', _('Alerta do Sistema')),
    )
    
    CHANNEL_CHOICES = (
        ('email', _('E-mail')),
        ('sms', _('SMS')),
        ('whatsapp', _('WhatsApp')),
        ('push', _('Notificação Push')),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name="notification_templates",
        verbose_name=_("Clínica (Tenant)")
    )
    name = models.CharField(max_length=100, verbose_name=_("Nome do Template"))
    notification_type = models.CharField(
        max_length=30,
        choices=TYPE_CHOICES,
        verbose_name=_("Tipo de Notificação")
    )
    channel = models.CharField(
        max_length=20,
        choices=CHANNEL_CHOICES,
        verbose_name=_("Canal")
    )
    subject = models.CharField(max_length=255, verbose_name=_("Assunto"), blank=True, null=True)
    content = models.TextField(verbose_name=_("Conteúdo"))
    is_active = models.BooleanField(default=True, verbose_name=_("Ativo"))
    is_default = models.BooleanField(default=False, verbose_name=_("Template Padrão"))
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Data de Criação"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("Data de Atualização"))
    
    class Meta:
        verbose_name = _("Template de Notificação")
        verbose_name_plural = _("Templates de Notificação")
        ordering = ["notification_type", "channel", "-is_default"]
        unique_together = [["tenant", "notification_type", "channel", "is_default"]]
    
    def __str__(self):
        return f"{self.name} ({self.get_notification_type_display()} - {self.get_channel_display()})"
    
    def save(self, *args, **kwargs):
        # Se este template está sendo definido como padrão, desativar outros templates padrão do mesmo tipo e canal
        if self.is_default:
            NotificationTemplate.objects.filter(
                tenant=self.tenant,
                notification_type=self.notification_type,
                channel=self.channel,
                is_default=True
            ).exclude(pk=self.pk).update(is_default=False)
        
        super().save(*args, **kwargs)

class NotificationPreference(models.Model):
    """Modelo para preferências de notificação dos usuários."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notification_preferences",
        verbose_name=_("Usuário")
    )
    notification_type = models.CharField(
        max_length=30,
        choices=NotificationTemplate.TYPE_CHOICES,
        verbose_name=_("Tipo de Notificação")
    )
    
    email_enabled = models.BooleanField(default=True, verbose_name=_("E-mail Habilitado"))
    sms_enabled = models.BooleanField(default=True, verbose_name=_("SMS Habilitado"))
    whatsapp_enabled = models.BooleanField(default=True, verbose_name=_("WhatsApp Habilitado"))
    push_enabled = models.BooleanField(default=True, verbose_name=_("Notificação Push Habilitada"))
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Data de Criação"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("Data de Atualização"))
    
    class Meta:
        verbose_name = _("Preferência de Notificação")
        verbose_name_plural = _("Preferências de Notificação")
        unique_together = [["user", "notification_type"]]
    
    def __str__(self):
        return f"{self.user.email} - {self.get_notification_type_display()}"

class NotificationChannel(models.Model):
    """Modelo para configurações de canais de notificação."""
    PROVIDER_CHOICES = (
        # E-mail
        ('smtp', _('SMTP')),
        ('sendgrid', _('SendGrid')),
        ('ses', _('Amazon SES')),
        
        # SMS
        ('twilio', _('Twilio')),
        ('zenvia', _('Zenvia')),
        ('totalvoice', _('TotalVoice')),
        
        # WhatsApp
        ('twilio_whatsapp', _('Twilio WhatsApp')),
        ('zenvia_whatsapp', _('Zenvia WhatsApp')),
        ('whatsapp_business', _('WhatsApp Business API')),
        
        # Push
        ('firebase', _('Firebase Cloud Messaging')),
        ('onesignal', _('OneSignal')),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name="notification_channels",
        verbose_name=_("Clínica (Tenant)")
    )
    channel = models.CharField(
        max_length=20,
        choices=NotificationTemplate.CHANNEL_CHOICES,
        verbose_name=_("Canal")
    )
    provider = models.CharField(
        max_length=30,
        choices=PROVIDER_CHOICES,
        verbose_name=_("Provedor")
    )
    name = models.CharField(max_length=100, verbose_name=_("Nome da Configuração"))
    is_active = models.BooleanField(default=True, verbose_name=_("Ativo"))
    is_default = models.BooleanField(default=False, verbose_name=_("Configuração Padrão"))
    
    # Configurações comuns
    from_name = models.CharField(max_length=100, verbose_name=_("Nome de Origem"), blank=True, null=True)
    from_email = models.EmailField(verbose_name=_("E-mail de Origem"), blank=True, null=True)
    from_phone = models.CharField(max_length=20, verbose_name=_("Telefone de Origem"), blank=True, null=True)
    
    # Configurações específicas (armazenadas como JSON)
    config = models.JSONField(verbose_name=_("Configurações"), default=dict)
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Data de Criação"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("Data de Atualização"))
    
    class Meta:
        verbose_name = _("Canal de Notificação")
        verbose_name_plural = _("Canais de Notificação")
        ordering = ["channel", "-is_default"]
        unique_together = [["tenant", "channel", "is_default"]]
    
    def __str__(self):
        return f"{self.name} ({self.get_channel_display()} - {self.get_provider_display()})"
    
    def save(self, *args, **kwargs):
        # Se este canal está sendo definido como padrão, desativar outros canais padrão do mesmo tipo
        if self.is_default:
            NotificationChannel.objects.filter(
                tenant=self.tenant,
                channel=self.channel,
                is_default=True
            ).exclude(pk=self.pk).update(is_default=False)
        
        super().save(*args, **kwargs)

class Notification(models.Model):
    """Modelo para notificações enviadas."""
    STATUS_CHOICES = (
        ('pending', _('Pendente')),
        ('sending', _('Enviando')),
        ('sent', _('Enviada')),
        ('delivered', _('Entregue')),
        ('read', _('Lida')),
        ('failed', _('Falhou')),
        ('canceled', _('Cancelada')),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name="notifications",
        verbose_name=_("Clínica (Tenant)")
    )
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications",
        verbose_name=_("Destinatário")
    )
    notification_type = models.CharField(
        max_length=30,
        choices=NotificationTemplate.TYPE_CHOICES,
        verbose_name=_("Tipo de Notificação")
    )
    channel = models.CharField(
        max_length=20,
        choices=NotificationTemplate.CHANNEL_CHOICES,
        verbose_name=_("Canal")
    )
    
    subject = models.CharField(max_length=255, verbose_name=_("Assunto"), blank=True, null=True)
    content = models.TextField(verbose_name=_("Conteúdo"))
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name=_("Status"))
    sent_at = models.DateTimeField(null=True, blank=True, verbose_name=_("Data de Envio"))
    delivered_at = models.DateTimeField(null=True, blank=True, verbose_name=_("Data de Entrega"))
    read_at = models.DateTimeField(null=True, blank=True, verbose_name=_("Data de Leitura"))
    
    # Campos para rastreamento
    template = models.ForeignKey(
        NotificationTemplate,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="notifications",
        verbose_name=_("Template")
    )
    channel_config = models.ForeignKey(
        NotificationChannel,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="notifications",
        verbose_name=_("Configuração de Canal")
    )
    
    # Campos para referência
    reference_model = models.CharField(max_length=100, blank=True, null=True, verbose_name=_("Modelo de Referência"))
    reference_id = models.CharField(max_length=100, blank=True, null=True, verbose_name=_("ID de Referência"))
    
    # Campos para rastreamento de erros
    error_message = models.TextField(blank=True, null=True, verbose_name=_("Mensagem de Erro"))
    retry_count = models.IntegerField(default=0, verbose_name=_("Contagem de Tentativas"))
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Data de Criação"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("Data de Atualização"))
    
    class Meta:
        verbose_name = _("Notificação")
        verbose_name_plural = _("Notificações")
        ordering = ["-created_at"]
    
    def __str__(self):
        return f"{self.get_notification_type_display()} para {self.recipient.email} via {self.get_channel_display()} ({self.get_status_display()})"
