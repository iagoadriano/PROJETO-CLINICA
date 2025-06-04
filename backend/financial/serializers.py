from rest_framework import serializers
from .models import PaymentMethod, Invoice, InvoiceItem, Payment, Subscription, Transaction
from patients.serializers import PatientSerializer
from accounts.serializers import UserSerializer

class PaymentMethodSerializer(serializers.ModelSerializer):
    class Meta:
        model = PaymentMethod
        fields = [
            'id', 'payment_type', 'name', 'is_default',
            'card_brand', 'card_last_digits', 'card_expiry_month', 'card_expiry_year',
            'pix_key_type', 'pix_key', 'gateway_id', 'gateway_name',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'tenant', 'user', 'gateway_id', 'gateway_name', 'created_at', 'updated_at']
    
    def create(self, validated_data):
        # Garantir que o tenant e o usuário sejam definidos a partir do contexto da requisição
        validated_data['tenant'] = self.context['request'].user.tenant
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)

class InvoiceItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = InvoiceItem
        fields = [
            'id', 'description', 'quantity', 'unit_price', 'total_price',
            'service_code', 'tax_rate', 'discount_amount'
        ]
        read_only_fields = ['id', 'total_price']

class InvoiceSerializer(serializers.ModelSerializer):
    items = InvoiceItemSerializer(many=True, required=False)
    patient_details = PatientSerializer(source='patient', read_only=True)
    created_by_details = UserSerializer(source='created_by', read_only=True)
    payment_method_details = PaymentMethodSerializer(source='payment_method', read_only=True)
    status_display = serializers.SerializerMethodField()
    
    class Meta:
        model = Invoice
        fields = [
            'id', 'invoice_number', 'description', 'amount', 'tax_amount',
            'discount_amount', 'net_amount', 'issue_date', 'due_date',
            'status', 'status_display', 'payment_method', 'payment_method_details',
            'payment_date', 'notes', 'terms', 'patient', 'patient_details',
            'created_by', 'created_by_details', 'items',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'invoice_number', 'tenant', 'created_by', 'net_amount',
            'status_display', 'created_at', 'updated_at'
        ]
        extra_kwargs = {
            'patient': {'write_only': True},
            'payment_method': {'write_only': True},
        }
    
    def get_status_display(self, obj):
        return obj.get_status_display()
    
    def create(self, validated_data):
        # Extrair itens para criação posterior
        items_data = validated_data.pop('items', [])
        
        # Garantir que o tenant e o criador sejam definidos a partir do contexto da requisição
        validated_data['tenant'] = self.context['request'].user.tenant
        validated_data['created_by'] = self.context['request'].user
        
        # Gerar número da fatura
        # Formato: ANO + MÊS + SEQUENCIAL (ex: 202506001)
        from datetime import datetime
        year_month = datetime.now().strftime('%Y%m')
        last_invoice = Invoice.objects.filter(
            tenant=validated_data['tenant'],
            invoice_number__startswith=year_month
        ).order_by('invoice_number').last()
        
        if last_invoice:
            last_number = int(last_invoice.invoice_number[6:])
            invoice_number = f"{year_month}{last_number + 1:03d}"
        else:
            invoice_number = f"{year_month}001"
        
        validated_data['invoice_number'] = invoice_number
        
        # Calcular valor líquido
        validated_data['net_amount'] = validated_data['amount'] - validated_data.get('discount_amount', 0) + validated_data.get('tax_amount', 0)
        
        # Criar a fatura
        invoice = super().create(validated_data)
        
        # Criar os itens da fatura
        for item_data in items_data:
            # Calcular preço total do item
            if 'total_price' not in item_data:
                item_data['total_price'] = item_data['quantity'] * item_data['unit_price'] - item_data.get('discount_amount', 0)
            
            InvoiceItem.objects.create(invoice=invoice, **item_data)
        
        return invoice
    
    def update(self, instance, validated_data):
        # Extrair itens para atualização posterior
        items_data = validated_data.pop('items', None)
        
        # Atualizar a fatura
        invoice = super().update(instance, validated_data)
        
        # Atualizar os itens da fatura se fornecidos
        if items_data is not None:
            # Remover itens existentes
            invoice.items.all().delete()
            
            # Criar novos itens
            for item_data in items_data:
                # Calcular preço total do item
                if 'total_price' not in item_data:
                    item_data['total_price'] = item_data['quantity'] * item_data['unit_price'] - item_data.get('discount_amount', 0)
                
                InvoiceItem.objects.create(invoice=invoice, **item_data)
        
        return invoice

class PaymentSerializer(serializers.ModelSerializer):
    invoice_details = InvoiceSerializer(source='invoice', read_only=True)
    payment_method_details = PaymentMethodSerializer(source='payment_method', read_only=True)
    status_display = serializers.SerializerMethodField()
    
    class Meta:
        model = Payment
        fields = [
            'id', 'invoice', 'invoice_details', 'payment_method', 'payment_method_details',
            'amount', 'currency', 'status', 'status_display', 'gateway_id', 'gateway_name',
            'transaction_id', 'authorization_code', 'payment_date', 'error_message',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'tenant', 'gateway_id', 'gateway_name', 'transaction_id',
            'authorization_code', 'payment_date', 'error_message', 'status_display',
            'created_at', 'updated_at'
        ]
        extra_kwargs = {
            'invoice': {'write_only': True},
            'payment_method': {'write_only': True},
        }
    
    def get_status_display(self, obj):
        return obj.get_status_display()
    
    def create(self, validated_data):
        # Garantir que o tenant seja definido a partir do contexto da requisição
        validated_data['tenant'] = self.context['request'].user.tenant
        
        # Criar o pagamento
        return super().create(validated_data)

class SubscriptionSerializer(serializers.ModelSerializer):
    payment_method_details = PaymentMethodSerializer(source='payment_method', read_only=True)
    status_display = serializers.SerializerMethodField()
    plan_display = serializers.SerializerMethodField()
    billing_cycle_display = serializers.SerializerMethodField()
    
    class Meta:
        model = Subscription
        fields = [
            'id', 'plan', 'plan_display', 'status', 'status_display',
            'billing_cycle', 'billing_cycle_display', 'start_date', 'end_date',
            'trial_end_date', 'amount', 'currency', 'payment_method', 'payment_method_details',
            'gateway_id', 'gateway_name', 'subscription_id', 'next_billing_date',
            'canceled_at', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'tenant', 'gateway_id', 'gateway_name', 'subscription_id',
            'next_billing_date', 'canceled_at', 'status_display', 'plan_display',
            'billing_cycle_display', 'created_at', 'updated_at'
        ]
        extra_kwargs = {
            'payment_method': {'write_only': True},
        }
    
    def get_status_display(self, obj):
        return obj.get_status_display()
    
    def get_plan_display(self, obj):
        return obj.get_plan_display()
    
    def get_billing_cycle_display(self, obj):
        return obj.get_billing_cycle_display()
    
    def create(self, validated_data):
        # Garantir que o tenant seja definido a partir do contexto da requisição
        validated_data['tenant'] = self.context['request'].user.tenant
        
        # Criar a assinatura
        return super().create(validated_data)

class TransactionSerializer(serializers.ModelSerializer):
    payment_details = PaymentSerializer(source='payment', read_only=True)
    subscription_details = SubscriptionSerializer(source='subscription', read_only=True)
    transaction_type_display = serializers.SerializerMethodField()
    
    class Meta:
        model = Transaction
        fields = [
            'id', 'transaction_type', 'transaction_type_display', 'amount', 'currency',
            'payment', 'payment_details', 'subscription', 'subscription_details',
            'description', 'reference_id', 'transaction_date',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'tenant', 'transaction_type_display', 'created_at', 'updated_at'
        ]
        extra_kwargs = {
            'payment': {'write_only': True},
            'subscription': {'write_only': True},
        }
    
    def get_transaction_type_display(self, obj):
        return obj.get_transaction_type_display()
    
    def create(self, validated_data):
        # Garantir que o tenant seja definido a partir do contexto da requisição
        validated_data['tenant'] = self.context['request'].user.tenant
        
        # Criar a transação
        return super().create(validated_data)
