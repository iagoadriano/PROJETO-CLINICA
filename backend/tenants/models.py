from django.db import models
from django.utils.translation import gettext_lazy as _
import uuid
from django.core.validators import RegexValidator

class Tenant(models.Model):
    """Representa uma clínica/tenant no sistema multi-tenant."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, verbose_name=_("Nome da Clínica"))
    slug = models.SlugField(
        max_length=100, 
        unique=True, 
        verbose_name=_("Slug"),
        help_text=_("Identificador único para URLs e subdomínios")
    )
    domain = models.CharField(
        max_length=100, 
        unique=True, 
        null=True, 
        blank=True,
        verbose_name=_("Domínio"),
        help_text=_("Domínio personalizado (opcional)")
    )
    is_active = models.BooleanField(default=True, verbose_name=_("Ativo"))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Data de Criação"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("Data de Atualização"))
    
    # Informações de contato
    email = models.EmailField(verbose_name=_("E-mail de Contato"))
    phone = models.CharField(
        max_length=20, 
        blank=True, 
        null=True,
        verbose_name=_("Telefone")
    )
    address = models.TextField(blank=True, null=True, verbose_name=_("Endereço"))
    
    # Configurações de plano
    plan = models.CharField(
        max_length=20,
        choices=[
            ('free', _('Gratuito')),
            ('basic', _('Básico')),
            ('premium', _('Premium')),
            ('enterprise', _('Empresarial')),
        ],
        default='basic',
        verbose_name=_("Plano")
    )
    max_users = models.PositiveIntegerField(
        default=5, 
        verbose_name=_("Máximo de Usuários")
    )
    
    class Meta:
        verbose_name = _("Clínica (Tenant)")
        verbose_name_plural = _("Clínicas (Tenants)")
        ordering = ["name"]
    
    def __str__(self):
        return self.name

class TenantTheme(models.Model):
    """Representa um tema personalizado para uma clínica/tenant."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name="themes",
        verbose_name=_("Clínica (Tenant)")
    )
    name = models.CharField(max_length=100, verbose_name=_("Nome do Tema"))
    is_active = models.BooleanField(default=False, verbose_name=_("Ativo"))
    
    # Cores principais
    hex_color_validator = RegexValidator(
        regex=r'^#([A-Fa-f0-9]{6}|[A-Fa-f0-9]{3})$',
        message=_('Insira um código de cor hexadecimal válido (ex: #FF5733)')
    )
    
    primary_color = models.CharField(
        max_length=7,
        validators=[hex_color_validator],
        default="#3498db",
        verbose_name=_("Cor Primária")
    )
    secondary_color = models.CharField(
        max_length=7,
        validators=[hex_color_validator],
        default="#2ecc71",
        verbose_name=_("Cor Secundária")
    )
    accent_color = models.CharField(
        max_length=7,
        validators=[hex_color_validator],
        default="#e74c3c",
        verbose_name=_("Cor de Destaque")
    )
    text_color = models.CharField(
        max_length=7,
        validators=[hex_color_validator],
        default="#333333",
        verbose_name=_("Cor do Texto")
    )
    background_color = models.CharField(
        max_length=7,
        validators=[hex_color_validator],
        default="#ffffff",
        verbose_name=_("Cor de Fundo")
    )
    
    # Elementos visuais
    logo = models.ImageField(
        upload_to='tenant_themes/logos/',
        blank=True,
        null=True,
        verbose_name=_("Logo")
    )
    favicon = models.ImageField(
        upload_to='tenant_themes/favicons/',
        blank=True,
        null=True,
        verbose_name=_("Favicon")
    )
    
    # Tipografia
    font_family = models.CharField(
        max_length=100,
        default="'Roboto', sans-serif",
        verbose_name=_("Família de Fonte")
    )
    
    # Estilos avançados
    header_style = models.JSONField(
        default=dict,
        blank=True,
        verbose_name=_("Estilo do Cabeçalho")
    )
    sidebar_style = models.JSONField(
        default=dict,
        blank=True,
        verbose_name=_("Estilo da Barra Lateral")
    )
    button_style = models.JSONField(
        default=dict,
        blank=True,
        verbose_name=_("Estilo dos Botões")
    )
    card_style = models.JSONField(
        default=dict,
        blank=True,
        verbose_name=_("Estilo dos Cards")
    )
    
    # CSS personalizado
    custom_css = models.TextField(
        blank=True,
        null=True,
        verbose_name=_("CSS Personalizado")
    )
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Data de Criação"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("Data de Atualização"))
    
    class Meta:
        verbose_name = _("Tema")
        verbose_name_plural = _("Temas")
        ordering = ["tenant", "-is_active", "name"]
        unique_together = [["tenant", "name"]]
    
    def __str__(self):
        return f"{self.name} ({self.tenant.name})"
    
    def save(self, *args, **kwargs):
        # Se este tema está sendo ativado, desativar outros temas do mesmo tenant
        if self.is_active:
            TenantTheme.objects.filter(tenant=self.tenant, is_active=True).exclude(pk=self.pk).update(is_active=False)
        
        super().save(*args, **kwargs)
        
        # Se não houver nenhum tema ativo para este tenant, ativar este
        if not TenantTheme.objects.filter(tenant=self.tenant, is_active=True).exists():
            self.is_active = True
            super().save(update_fields=['is_active'])
