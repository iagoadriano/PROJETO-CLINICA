from django.db import models
from django.utils.translation import gettext_lazy as _
import uuid
from django.conf import settings

from tenants.models import Tenant
from patients.models import Patient
from accounts.models import User

class PaymentMethod(models.Model):
    """Representa um método de pagamento salvo."""
    PAYMENT_TYPE_CHOICES = (
        ('credit_card', _('Cartão de Crédito')),
        ('debit_card', _('Cartão de Débito')),
        ('bank_slip', _('Boleto Bancário')),
        ('pix', _('PIX')),
        ('bank_transfer', _('Transferência Bancária')),
        ('digital_wallet', _('Carteira Digital')),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name="payment_methods",
        verbose_name=_("Clínica (Tenant)")
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="payment_methods",
        verbose_name=_("Usuário")
    )
    payment_type = models.CharField(
        max_length=20,
        choices=PAYMENT_TYPE_CHOICES,
        verbose_name=_("Tipo de Pagamento")
    )
    name = models.CharField(max_length=100, verbose_name=_("Nome do Método"))
    is_default = models.BooleanField(default=False, verbose_name=_("Método Padrão"))
    
    # Campos para cartões
    card_brand = models.CharField(max_length=50, blank=True, null=True, verbose_name=_("Bandeira do Cartão"))
    card_last_digits = models.CharField(max_length=4, blank=True, null=True, verbose_name=_("Últimos 4 Dígitos"))
    card_expiry_month = models.CharField(max_length=2, blank=True, null=True, verbose_name=_("Mês de Expiração"))
    card_expiry_year = models.CharField(max_length=4, blank=True, null=True, verbose_name=_("Ano de Expiração"))
    
    # Campos para PIX
    pix_key_type = models.CharField(max_length=20, blank=True, null=True, verbose_name=_("Tipo de Chave PIX"))
    pix_key = models.CharField(max_length=100, blank=True, null=True, verbose_name=_("Chave PIX"))
    
    # Campos para integração com gateway
    gateway_id = models.CharField(max_length=100, blank=True, null=True, verbose_name=_("ID no Gateway"))
    gateway_name = models.CharField(max_length=50, blank=True, null=True, verbose_name=_("Nome do Gateway"))
    token = models.CharField(max_length=255, blank=True, null=True, verbose_name=_("Token"))
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Data de Criação"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("Data de Atualização"))
    
    class Meta:
        verbose_name = _("Método de Pagamento")
        verbose_name_plural = _("Métodos de Pagamento")
        ordering = ["-is_default", "-created_at"]
        unique_together = [["user", "payment_type", "card_last_digits"]]
    
    def __str__(self):
        if self.payment_type in ['credit_card', 'debit_card']:
            return f"{self.get_payment_type_display()} - {self.card_brand} **** {self.card_last_digits}"
        return f"{self.get_payment_type_display()} - {self.name}"
    
    def save(self, *args, **kwargs):
        # Se este método está sendo definido como padrão, desativar outros métodos padrão do mesmo usuário
        if self.is_default:
            PaymentMethod.objects.filter(user=self.user, is_default=True).exclude(pk=self.pk).update(is_default=False)
        
        super().save(*args, **kwargs)

class Invoice(models.Model):
    """Representa uma fatura para pagamento."""
    STATUS_CHOICES = (
        ('pending', _('Pendente')),
        ('paid', _('Paga')),
        ('overdue', _('Vencida')),
        ('canceled', _('Cancelada')),
        ('refunded', _('Reembolsada')),
        ('partially_refunded', _('Parcialmente Reembolsada')),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name="invoices",
        verbose_name=_("Clínica (Tenant)")
    )
    patient = models.ForeignKey(
        Patient,
        on_delete=models.PROTECT,
        related_name="invoices",
        verbose_name=_("Paciente")
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_invoices",
        verbose_name=_("Criado por")
    )
    
    invoice_number = models.CharField(max_length=50, unique=True, verbose_name=_("Número da Fatura"))
    description = models.TextField(verbose_name=_("Descrição"))
    amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name=_("Valor Total"))
    tax_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name=_("Valor de Impostos"))
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name=_("Valor de Desconto"))
    net_amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name=_("Valor Líquido"))
    
    issue_date = models.DateField(verbose_name=_("Data de Emissão"))
    due_date = models.DateField(verbose_name=_("Data de Vencimento"))
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name=_("Status"))
    
    payment_method = models.ForeignKey(
        PaymentMethod,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="invoices",
        verbose_name=_("Método de Pagamento")
    )
    payment_date = models.DateTimeField(null=True, blank=True, verbose_name=_("Data de Pagamento"))
    
    notes = models.TextField(blank=True, null=True, verbose_name=_("Observações"))
    terms = models.TextField(blank=True, null=True, verbose_name=_("Termos e Condições"))
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Data de Criação"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("Data de Atualização"))
    
    class Meta:
        verbose_name = _("Fatura")
        verbose_name_plural = _("Faturas")
        ordering = ["-issue_date", "-created_at"]
    
    def __str__(self):
        return f"Fatura #{self.invoice_number} - {self.patient.full_name} ({self.get_status_display()})"
    
    def save(self, *args, **kwargs):
        # Calcular valor líquido se não fornecido
        if not self.net_amount:
            self.net_amount = self.amount - self.discount_amount + self.tax_amount
        
        super().save(*args, **kwargs)

class InvoiceItem(models.Model):
    """Representa um item em uma fatura."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    invoice = models.ForeignKey(
        Invoice,
        on_delete=models.CASCADE,
        related_name="items",
        verbose_name=_("Fatura")
    )
    description = models.CharField(max_length=255, verbose_name=_("Descrição"))
    quantity = models.DecimalField(max_digits=10, decimal_places=2, default=1, verbose_name=_("Quantidade"))
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name=_("Preço Unitário"))
    total_price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name=_("Preço Total"))
    
    # Campos opcionais para referência
    service_code = models.CharField(max_length=50, blank=True, null=True, verbose_name=_("Código do Serviço"))
    tax_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name=_("Taxa de Imposto (%)"))
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name=_("Valor de Desconto"))
    
    class Meta:
        verbose_name = _("Item de Fatura")
        verbose_name_plural = _("Itens de Fatura")
        ordering = ["invoice", "id"]
    
    def __str__(self):
        return f"{self.description} - {self.quantity} x {self.unit_price}"
    
    def save(self, *args, **kwargs):
        # Calcular preço total se não fornecido
        if not self.total_price:
            self.total_price = self.quantity * self.unit_price - self.discount_amount
        
        super().save(*args, **kwargs)

class Payment(models.Model):
    """Representa um pagamento realizado."""
    STATUS_CHOICES = (
        ('pending', _('Pendente')),
        ('processing', _('Processando')),
        ('completed', _('Concluído')),
        ('failed', _('Falhou')),
        ('refunded', _('Reembolsado')),
        ('partially_refunded', _('Parcialmente Reembolsado')),
        ('canceled', _('Cancelado')),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name="payments",
        verbose_name=_("Clínica (Tenant)")
    )
    invoice = models.ForeignKey(
        Invoice,
        on_delete=models.PROTECT,
        related_name="payments",
        verbose_name=_("Fatura")
    )
    payment_method = models.ForeignKey(
        PaymentMethod,
        on_delete=models.PROTECT,
        related_name="payments",
        verbose_name=_("Método de Pagamento")
    )
    
    amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name=_("Valor"))
    currency = models.CharField(max_length=3, default='BRL', verbose_name=_("Moeda"))
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name=_("Status"))
    
    # Campos para integração com gateway
    gateway_id = models.CharField(max_length=100, blank=True, null=True, verbose_name=_("ID no Gateway"))
    gateway_name = models.CharField(max_length=50, blank=True, null=True, verbose_name=_("Nome do Gateway"))
    transaction_id = models.CharField(max_length=100, blank=True, null=True, verbose_name=_("ID da Transação"))
    authorization_code = models.CharField(max_length=100, blank=True, null=True, verbose_name=_("Código de Autorização"))
    
    payment_date = models.DateTimeField(null=True, blank=True, verbose_name=_("Data de Pagamento"))
    error_message = models.TextField(blank=True, null=True, verbose_name=_("Mensagem de Erro"))
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Data de Criação"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("Data de Atualização"))
    
    class Meta:
        verbose_name = _("Pagamento")
        verbose_name_plural = _("Pagamentos")
        ordering = ["-created_at"]
    
    def __str__(self):
        return f"Pagamento {self.id} - {self.amount} {self.currency} ({self.get_status_display()})"

class Subscription(models.Model):
    """Representa uma assinatura de plano."""
    STATUS_CHOICES = (
        ('active', _('Ativa')),
        ('past_due', _('Pagamento Atrasado')),
        ('canceled', _('Cancelada')),
        ('paused', _('Pausada')),
        ('trial', _('Em Teste')),
        ('expired', _('Expirada')),
    )
    
    PLAN_CHOICES = (
        ('free', _('Gratuito')),
        ('basic', _('Básico')),
        ('premium', _('Premium')),
        ('enterprise', _('Empresarial')),
    )
    
    BILLING_CYCLE_CHOICES = (
        ('monthly', _('Mensal')),
        ('quarterly', _('Trimestral')),
        ('semiannual', _('Semestral')),
        ('annual', _('Anual')),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name="subscriptions",
        verbose_name=_("Clínica (Tenant)")
    )
    
    plan = models.CharField(max_length=20, choices=PLAN_CHOICES, verbose_name=_("Plano"))
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active', verbose_name=_("Status"))
    billing_cycle = models.CharField(max_length=20, choices=BILLING_CYCLE_CHOICES, default='monthly', verbose_name=_("Ciclo de Cobrança"))
    
    start_date = models.DateField(verbose_name=_("Data de Início"))
    end_date = models.DateField(null=True, blank=True, verbose_name=_("Data de Término"))
    trial_end_date = models.DateField(null=True, blank=True, verbose_name=_("Fim do Período de Teste"))
    
    amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name=_("Valor"))
    currency = models.CharField(max_length=3, default='BRL', verbose_name=_("Moeda"))
    
    payment_method = models.ForeignKey(
        PaymentMethod,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="subscriptions",
        verbose_name=_("Método de Pagamento")
    )
    
    # Campos para integração com gateway
    gateway_id = models.CharField(max_length=100, blank=True, null=True, verbose_name=_("ID no Gateway"))
    gateway_name = models.CharField(max_length=50, blank=True, null=True, verbose_name=_("Nome do Gateway"))
    subscription_id = models.CharField(max_length=100, blank=True, null=True, verbose_name=_("ID da Assinatura"))
    
    next_billing_date = models.DateField(null=True, blank=True, verbose_name=_("Próxima Data de Cobrança"))
    canceled_at = models.DateTimeField(null=True, blank=True, verbose_name=_("Data de Cancelamento"))
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Data de Criação"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("Data de Atualização"))
    
    class Meta:
        verbose_name = _("Assinatura")
        verbose_name_plural = _("Assinaturas")
        ordering = ["-created_at"]
    
    def __str__(self):
        return f"Assinatura {self.plan} - {self.tenant.name} ({self.get_status_display()})"

class Transaction(models.Model):
    """Representa uma transação financeira."""
    TYPE_CHOICES = (
        ('payment', _('Pagamento')),
        ('refund', _('Reembolso')),
        ('chargeback', _('Estorno')),
        ('fee', _('Taxa')),
        ('adjustment', _('Ajuste')),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name="transactions",
        verbose_name=_("Clínica (Tenant)")
    )
    
    transaction_type = models.CharField(max_length=20, choices=TYPE_CHOICES, verbose_name=_("Tipo de Transação"))
    amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name=_("Valor"))
    currency = models.CharField(max_length=3, default='BRL', verbose_name=_("Moeda"))
    
    payment = models.ForeignKey(
        Payment,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="transactions",
        verbose_name=_("Pagamento")
    )
    subscription = models.ForeignKey(
        Subscription,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="transactions",
        verbose_name=_("Assinatura")
    )
    
    description = models.CharField(max_length=255, verbose_name=_("Descrição"))
    reference_id = models.CharField(max_length=100, blank=True, null=True, verbose_name=_("ID de Referência"))
    
    transaction_date = models.DateTimeField(verbose_name=_("Data da Transação"))
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Data de Criação"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("Data de Atualização"))
    
    class Meta:
        verbose_name = _("Transação")
        verbose_name_plural = _("Transações")
        ordering = ["-transaction_date"]
    
    def __str__(self):
        return f"{self.get_transaction_type_display()} - {self.amount} {self.currency} ({self.transaction_date})"
