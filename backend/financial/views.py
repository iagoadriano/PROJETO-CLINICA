from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils.translation import gettext_lazy as _
import json
import requests
from datetime import datetime

from .models import PaymentMethod, Invoice, InvoiceItem, Payment, Subscription, Transaction
from .serializers import (
    PaymentMethodSerializer, InvoiceSerializer, InvoiceItemSerializer,
    PaymentSerializer, SubscriptionSerializer, TransactionSerializer
)
from utils.permissions import IsTenantUser, IsTenantAdmin
from utils.viewsets import TenantModelViewSet

class PaymentMethodViewSet(TenantModelViewSet):
    """
    API endpoint para gerenciar métodos de pagamento.
    """
    queryset = PaymentMethod.objects.all()
    serializer_class = PaymentMethodSerializer
    permission_classes = [permissions.IsAuthenticated, IsTenantUser]
    
    def get_queryset(self):
        # Filtrar por tenant do usuário logado e pelo próprio usuário
        return super().get_queryset().filter(
            tenant=self.request.user.tenant,
            user=self.request.user
        )
    
    @action(detail=True, methods=['post'])
    def set_default(self, request, pk=None):
        """
        Endpoint para definir um método de pagamento como padrão.
        """
        payment_method = self.get_object()
        
        # Verificar se o método já é o padrão
        if payment_method.is_default:
            return Response(
                {"detail": _("Este método de pagamento já é o padrão.")},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Definir como padrão
        payment_method.is_default = True
        payment_method.save()
        
        serializer = self.get_serializer(payment_method)
        return Response(serializer.data)

class InvoiceViewSet(TenantModelViewSet):
    """
    API endpoint para gerenciar faturas.
    """
    queryset = Invoice.objects.all()
    serializer_class = InvoiceSerializer
    permission_classes = [permissions.IsAuthenticated, IsTenantUser]
    
    def get_queryset(self):
        # Filtrar por tenant do usuário logado
        queryset = super().get_queryset().filter(tenant=self.request.user.tenant)
        
        # Filtrar por paciente se o parâmetro estiver presente
        patient_id = self.request.query_params.get('patient')
        if patient_id:
            queryset = queryset.filter(patient_id=patient_id)
        
        # Filtrar por status se o parâmetro estiver presente
        status_param = self.request.query_params.get('status')
        if status_param:
            queryset = queryset.filter(status=status_param)
        
        # Filtrar por período se os parâmetros estiverem presentes
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')
        if start_date and end_date:
            queryset = queryset.filter(issue_date__range=[start_date, end_date])
        elif start_date:
            queryset = queryset.filter(issue_date__gte=start_date)
        elif end_date:
            queryset = queryset.filter(issue_date__lte=end_date)
        
        return queryset
    
    @action(detail=True, methods=['post'])
    def mark_as_paid(self, request, pk=None):
        """
        Endpoint para marcar uma fatura como paga manualmente.
        """
        invoice = self.get_object()
        
        # Verificar se a fatura já está paga
        if invoice.status == 'paid':
            return Response(
                {"detail": _("Esta fatura já está paga.")},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Verificar se a fatura está cancelada
        if invoice.status == 'canceled':
            return Response(
                {"detail": _("Não é possível marcar como paga uma fatura cancelada.")},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Marcar como paga
        invoice.status = 'paid'
        invoice.payment_date = datetime.now()
        invoice.save()
        
        # Criar registro de pagamento
        payment_method_id = request.data.get('payment_method')
        payment_method = None
        if payment_method_id:
            try:
                payment_method = PaymentMethod.objects.get(id=payment_method_id, tenant=request.user.tenant)
            except PaymentMethod.DoesNotExist:
                pass
        
        Payment.objects.create(
            tenant=request.user.tenant,
            invoice=invoice,
            payment_method=payment_method,
            amount=invoice.net_amount,
            status='completed',
            payment_date=invoice.payment_date
        )
        
        serializer = self.get_serializer(invoice)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """
        Endpoint para cancelar uma fatura.
        """
        invoice = self.get_object()
        
        # Verificar se a fatura já está cancelada
        if invoice.status == 'canceled':
            return Response(
                {"detail": _("Esta fatura já está cancelada.")},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Verificar se a fatura está paga
        if invoice.status == 'paid':
            return Response(
                {"detail": _("Não é possível cancelar uma fatura paga. Faça um reembolso.")},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Cancelar a fatura
        invoice.status = 'canceled'
        invoice.save()
        
        serializer = self.get_serializer(invoice)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def pdf(self, request, pk=None):
        """
        Endpoint para gerar PDF da fatura.
        """
        invoice = self.get_object()
        
        # Implementação da geração de PDF será adicionada aqui
        # Por enquanto, retornar mensagem de não implementado
        return Response(
            {"detail": _("Geração de PDF de fatura ainda não implementada.")},
            status=status.HTTP_501_NOT_IMPLEMENTED
        )

class PaymentViewSet(TenantModelViewSet):
    """
    API endpoint para gerenciar pagamentos.
    """
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    permission_classes = [permissions.IsAuthenticated, IsTenantUser]
    
    def get_queryset(self):
        # Filtrar por tenant do usuário logado
        queryset = super().get_queryset().filter(tenant=self.request.user.tenant)
        
        # Filtrar por fatura se o parâmetro estiver presente
        invoice_id = self.request.query_params.get('invoice')
        if invoice_id:
            queryset = queryset.filter(invoice_id=invoice_id)
        
        # Filtrar por status se o parâmetro estiver presente
        status_param = self.request.query_params.get('status')
        if status_param:
            queryset = queryset.filter(status=status_param)
        
        # Filtrar por período se os parâmetros estiverem presentes
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')
        if start_date and end_date:
            queryset = queryset.filter(created_at__range=[start_date, end_date])
        elif start_date:
            queryset = queryset.filter(created_at__gte=start_date)
        elif end_date:
            queryset = queryset.filter(created_at__lte=end_date)
        
        return queryset
    
    @action(detail=False, methods=['post'])
    def process(self, request):
        """
        Endpoint para processar um pagamento.
        """
        # Validar dados de entrada
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Obter dados validados
        validated_data = serializer.validated_data
        invoice = validated_data.get('invoice')
        payment_method = validated_data.get('payment_method')
        amount = validated_data.get('amount')
        
        # Verificar se a fatura pertence ao tenant do usuário
        if invoice.tenant != request.user.tenant:
            return Response(
                {"detail": _("A fatura não pertence à sua clínica.")},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Verificar se o método de pagamento pertence ao tenant do usuário
        if payment_method.tenant != request.user.tenant:
            return Response(
                {"detail": _("O método de pagamento não pertence à sua clínica.")},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Verificar se a fatura já está paga
        if invoice.status == 'paid':
            return Response(
                {"detail": _("Esta fatura já está paga.")},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Verificar se a fatura está cancelada
        if invoice.status == 'canceled':
            return Response(
                {"detail": _("Não é possível pagar uma fatura cancelada.")},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Implementação do processamento de pagamento com gateway
        # Por enquanto, simular processamento bem-sucedido
        payment = serializer.save(
            tenant=request.user.tenant,
            status='processing',
            gateway_name='mock_gateway',
            gateway_id='mock_payment_123',
        )
        
        # Simular processamento bem-sucedido
        payment.status = 'completed'
        payment.payment_date = datetime.now()
        payment.transaction_id = f"mock_tx_{payment.id}"
        payment.authorization_code = "123456"
        payment.save()
        
        # Atualizar status da fatura
        invoice.status = 'paid'
        invoice.payment_date = payment.payment_date
        invoice.payment_method = payment_method
        invoice.save()
        
        # Registrar transação
        Transaction.objects.create(
            tenant=request.user.tenant,
            transaction_type='payment',
            amount=amount,
            currency=payment.currency,
            payment=payment,
            description=f"Pagamento da fatura #{invoice.invoice_number}",
            reference_id=payment.transaction_id,
            transaction_date=payment.payment_date
        )
        
        # Retornar dados do pagamento
        serializer = self.get_serializer(payment)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def refund(self, request, pk=None):
        """
        Endpoint para reembolsar um pagamento.
        """
        payment = self.get_object()
        
        # Verificar se o pagamento está concluído
        if payment.status != 'completed':
            return Response(
                {"detail": _("Apenas pagamentos concluídos podem ser reembolsados.")},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Verificar se o pagamento já foi reembolsado
        if payment.status in ['refunded', 'partially_refunded']:
            return Response(
                {"detail": _("Este pagamento já foi reembolsado.")},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Obter valor do reembolso
        amount = request.data.get('amount')
        if not amount:
            amount = payment.amount
        else:
            amount = float(amount)
            if amount > payment.amount:
                return Response(
                    {"detail": _("O valor do reembolso não pode ser maior que o valor do pagamento.")},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        # Implementação do reembolso com gateway
        # Por enquanto, simular reembolso bem-sucedido
        is_partial = amount < payment.amount
        
        # Atualizar status do pagamento
        payment.status = 'partially_refunded' if is_partial else 'refunded'
        payment.save()
        
        # Atualizar status da fatura
        invoice = payment.invoice
        if not is_partial:
            invoice.status = 'refunded'
        else:
            invoice.status = 'partially_refunded'
        invoice.save()
        
        # Registrar transação de reembolso
        Transaction.objects.create(
            tenant=request.user.tenant,
            transaction_type='refund',
            amount=amount,
            currency=payment.currency,
            payment=payment,
            description=f"Reembolso do pagamento {payment.id}",
            reference_id=f"refund_{payment.transaction_id}",
            transaction_date=datetime.now()
        )
        
        # Retornar dados do pagamento
        serializer = self.get_serializer(payment)
        return Response(serializer.data)

class SubscriptionViewSet(TenantModelViewSet):
    """
    API endpoint para gerenciar assinaturas.
    """
    queryset = Subscription.objects.all()
    serializer_class = SubscriptionSerializer
    permission_classes = [permissions.IsAuthenticated, IsTenantAdmin]
    
    def get_queryset(self):
        # Filtrar por tenant do usuário logado
        return super().get_queryset().filter(tenant=self.request.user.tenant)
    
    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """
        Endpoint para cancelar uma assinatura.
        """
        subscription = self.get_object()
        
        # Verificar se a assinatura já está cancelada
        if subscription.status == 'canceled':
            return Response(
                {"detail": _("Esta assinatura já está cancelada.")},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Implementação do cancelamento com gateway
        # Por enquanto, simular cancelamento bem-sucedido
        
        # Atualizar status da assinatura
        subscription.status = 'canceled'
        subscription.canceled_at = datetime.now()
        subscription.save()
        
        serializer = self.get_serializer(subscription)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def pause(self, request, pk=None):
        """
        Endpoint para pausar uma assinatura.
        """
        subscription = self.get_object()
        
        # Verificar se a assinatura está ativa
        if subscription.status != 'active':
            return Response(
                {"detail": _("Apenas assinaturas ativas podem ser pausadas.")},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Implementação da pausa com gateway
        # Por enquanto, simular pausa bem-sucedida
        
        # Atualizar status da assinatura
        subscription.status = 'paused'
        subscription.save()
        
        serializer = self.get_serializer(subscription)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def resume(self, request, pk=None):
        """
        Endpoint para retomar uma assinatura pausada.
        """
        subscription = self.get_object()
        
        # Verificar se a assinatura está pausada
        if subscription.status != 'paused':
            return Response(
                {"detail": _("Apenas assinaturas pausadas podem ser retomadas.")},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Implementação da retomada com gateway
        # Por enquanto, simular retomada bem-sucedida
        
        # Atualizar status da assinatura
        subscription.status = 'active'
        subscription.save()
        
        serializer = self.get_serializer(subscription)
        return Response(serializer.data)

class TransactionViewSet(TenantModelViewSet):
    """
    API endpoint para visualizar transações financeiras.
    """
    queryset = Transaction.objects.all()
    serializer_class = TransactionSerializer
    permission_classes = [permissions.IsAuthenticated, IsTenantAdmin]
    
    def get_queryset(self):
        # Filtrar por tenant do usuário logado
        queryset = super().get_queryset().filter(tenant=self.request.user.tenant)
        
        # Filtrar por tipo de transação se o parâmetro estiver presente
        transaction_type = self.request.query_params.get('transaction_type')
        if transaction_type:
            queryset = queryset.filter(transaction_type=transaction_type)
        
        # Filtrar por período se os parâmetros estiverem presentes
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')
        if start_date and end_date:
            queryset = queryset.filter(transaction_date__range=[start_date, end_date])
        elif start_date:
            queryset = queryset.filter(transaction_date__gte=start_date)
        elif end_date:
            queryset = queryset.filter(transaction_date__lte=end_date)
        
        return queryset
    
    @action(detail=False, methods=['get'])
    def summary(self, request):
        """
        Endpoint para obter resumo financeiro.
        """
        # Filtrar por tenant do usuário logado
        transactions = Transaction.objects.filter(tenant=request.user.tenant)
        
        # Filtrar por período se os parâmetros estiverem presentes
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        if start_date and end_date:
            transactions = transactions.filter(transaction_date__range=[start_date, end_date])
        elif start_date:
            transactions = transactions.filter(transaction_date__gte=start_date)
        elif end_date:
            transactions = transactions.filter(transaction_date__lte=end_date)
        
        # Calcular totais por tipo de transação
        summary = {}
        for transaction_type, _ in Transaction.TYPE_CHOICES:
            type_transactions = transactions.filter(transaction_type=transaction_type)
            summary[transaction_type] = {
                'count': type_transactions.count(),
                'total': sum(t.amount for t in type_transactions),
            }
        
        # Calcular saldo
        income = sum(t.amount for t in transactions.filter(transaction_type__in=['payment']))
        outgoing = sum(t.amount for t in transactions.filter(transaction_type__in=['refund', 'chargeback', 'fee']))
        balance = income - outgoing
        
        return Response({
            'summary': summary,
            'income': income,
            'outgoing': outgoing,
            'balance': balance,
        })
