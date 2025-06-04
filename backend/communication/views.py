from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils.translation import gettext_lazy as _
from datetime import datetime
import json
import requests

from .models import NotificationTemplate, NotificationPreference, NotificationChannel, Notification
from .serializers import (
    NotificationTemplateSerializer, NotificationPreferenceSerializer,
    NotificationChannelSerializer, NotificationSerializer
)
from utils.permissions import IsTenantUser, IsTenantAdmin
from utils.viewsets import TenantModelViewSet

class NotificationTemplateViewSet(TenantModelViewSet):
    """
    API endpoint para gerenciar templates de notificação.
    """
    queryset = NotificationTemplate.objects.all()
    serializer_class = NotificationTemplateSerializer
    permission_classes = [permissions.IsAuthenticated, IsTenantAdmin]
    
    def get_queryset(self):
        # Filtrar por tenant do usuário logado
        queryset = super().get_queryset().filter(tenant=self.request.user.tenant)
        
        # Filtrar por tipo de notificação se o parâmetro estiver presente
        notification_type = self.request.query_params.get('notification_type')
        if notification_type:
            queryset = queryset.filter(notification_type=notification_type)
        
        # Filtrar por canal se o parâmetro estiver presente
        channel = self.request.query_params.get('channel')
        if channel:
            queryset = queryset.filter(channel=channel)
        
        # Filtrar por status ativo se o parâmetro estiver presente
        is_active = self.request.query_params.get('is_active')
        if is_active is not None:
            is_active = is_active.lower() == 'true'
            queryset = queryset.filter(is_active=is_active)
        
        return queryset
    
    @action(detail=True, methods=['post'])
    def set_default(self, request, pk=None):
        """
        Endpoint para definir um template como padrão.
        """
        template = self.get_object()
        
        # Verificar se o template já é o padrão
        if template.is_default:
            return Response(
                {"detail": _("Este template já é o padrão.")},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Definir como padrão
        template.is_default = True
        template.save()
        
        serializer = self.get_serializer(template)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def test(self, request, pk=None):
        """
        Endpoint para testar um template de notificação.
        """
        template = self.get_object()
        
        # Obter destinatário de teste
        recipient_id = request.data.get('recipient')
        if not recipient_id:
            return Response(
                {"detail": _("É necessário fornecer um destinatário para o teste.")},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Obter dados de teste
        test_data = request.data.get('test_data', {})
        
        # Implementação do envio de teste
        # Por enquanto, simular envio bem-sucedido
        
        return Response({
            "detail": _("Template de notificação testado com sucesso."),
            "preview": {
                "subject": template.subject,
                "content": template.content,
                # Aqui seria aplicado o template com os dados de teste
            }
        })

class NotificationPreferenceViewSet(viewsets.ModelViewSet):
    """
    API endpoint para gerenciar preferências de notificação.
    """
    queryset = NotificationPreference.objects.all()
    serializer_class = NotificationPreferenceSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        # Usuários só podem ver suas próprias preferências, exceto administradores
        if self.request.user.is_staff or self.request.user.is_superuser:
            return NotificationPreference.objects.all()
        return NotificationPreference.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        # Verificar se o usuário tem permissão para criar preferências para outros usuários
        user_id = serializer.validated_data.get('user').id
        if user_id != self.request.user.id and not (self.request.user.is_staff or self.request.user.is_superuser):
            raise permissions.PermissionDenied(_("Você não tem permissão para criar preferências para outros usuários."))
        
        serializer.save()
    
    def perform_update(self, serializer):
        # Verificar se o usuário tem permissão para atualizar preferências de outros usuários
        instance = self.get_object()
        if instance.user.id != self.request.user.id and not (self.request.user.is_staff or self.request.user.is_superuser):
            raise permissions.PermissionDenied(_("Você não tem permissão para atualizar preferências de outros usuários."))
        
        serializer.save()
    
    @action(detail=False, methods=['get'])
    def my_preferences(self, request):
        """
        Endpoint para obter todas as preferências do usuário logado.
        """
        preferences = NotificationPreference.objects.filter(user=request.user)
        serializer = self.get_serializer(preferences, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'])
    def update_all(self, request):
        """
        Endpoint para atualizar todas as preferências do usuário logado de uma vez.
        """
        preferences_data = request.data.get('preferences', [])
        
        updated_preferences = []
        for pref_data in preferences_data:
            notification_type = pref_data.get('notification_type')
            if not notification_type:
                continue
            
            # Buscar preferência existente ou criar nova
            try:
                preference = NotificationPreference.objects.get(
                    user=request.user,
                    notification_type=notification_type
                )
            except NotificationPreference.DoesNotExist:
                preference = NotificationPreference(
                    user=request.user,
                    notification_type=notification_type
                )
            
            # Atualizar campos
            for channel in ['email', 'sms', 'whatsapp', 'push']:
                enabled_field = f"{channel}_enabled"
                if enabled_field in pref_data:
                    setattr(preference, enabled_field, pref_data[enabled_field])
            
            preference.save()
            updated_preferences.append(preference)
        
        serializer = self.get_serializer(updated_preferences, many=True)
        return Response(serializer.data)

class NotificationChannelViewSet(TenantModelViewSet):
    """
    API endpoint para gerenciar canais de notificação.
    """
    queryset = NotificationChannel.objects.all()
    serializer_class = NotificationChannelSerializer
    permission_classes = [permissions.IsAuthenticated, IsTenantAdmin]
    
    def get_queryset(self):
        # Filtrar por tenant do usuário logado
        queryset = super().get_queryset().filter(tenant=self.request.user.tenant)
        
        # Filtrar por canal se o parâmetro estiver presente
        channel = self.request.query_params.get('channel')
        if channel:
            queryset = queryset.filter(channel=channel)
        
        # Filtrar por provedor se o parâmetro estiver presente
        provider = self.request.query_params.get('provider')
        if provider:
            queryset = queryset.filter(provider=provider)
        
        # Filtrar por status ativo se o parâmetro estiver presente
        is_active = self.request.query_params.get('is_active')
        if is_active is not None:
            is_active = is_active.lower() == 'true'
            queryset = queryset.filter(is_active=is_active)
        
        return queryset
    
    @action(detail=True, methods=['post'])
    def set_default(self, request, pk=None):
        """
        Endpoint para definir um canal como padrão.
        """
        channel = self.get_object()
        
        # Verificar se o canal já é o padrão
        if channel.is_default:
            return Response(
                {"detail": _("Este canal já é o padrão.")},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Definir como padrão
        channel.is_default = True
        channel.save()
        
        serializer = self.get_serializer(channel)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def test(self, request, pk=None):
        """
        Endpoint para testar um canal de notificação.
        """
        channel_config = self.get_object()
        
        # Obter destinatário de teste
        test_recipient = request.data.get('test_recipient')
        if not test_recipient:
            return Response(
                {"detail": _("É necessário fornecer um destinatário para o teste.")},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Obter conteúdo de teste
        test_subject = request.data.get('test_subject', 'Teste de notificação')
        test_content = request.data.get('test_content', 'Este é um teste de notificação.')
        
        # Implementação do envio de teste
        # Por enquanto, simular envio bem-sucedido
        
        return Response({
            "detail": _("Canal de notificação testado com sucesso."),
            "test_info": {
                "channel": channel_config.get_channel_display(),
                "provider": channel_config.get_provider_display(),
                "recipient": test_recipient,
                "subject": test_subject,
                "content": test_content
            }
        })

class NotificationViewSet(TenantModelViewSet):
    """
    API endpoint para gerenciar notificações.
    """
    queryset = Notification.objects.all()
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated, IsTenantUser]
    
    def get_queryset(self):
        # Filtrar por tenant do usuário logado
        queryset = super().get_queryset().filter(tenant=self.request.user.tenant)
        
        # Usuários normais só podem ver suas próprias notificações
        if not (self.request.user.is_staff or self.request.user.is_superuser or hasattr(self.request.user, 'is_tenant_admin') and self.request.user.is_tenant_admin):
            queryset = queryset.filter(recipient=self.request.user)
        
        # Filtrar por tipo de notificação se o parâmetro estiver presente
        notification_type = self.request.query_params.get('notification_type')
        if notification_type:
            queryset = queryset.filter(notification_type=notification_type)
        
        # Filtrar por canal se o parâmetro estiver presente
        channel = self.request.query_params.get('channel')
        if channel:
            queryset = queryset.filter(channel=channel)
        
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
    
    @action(detail=False, methods=['get'])
    def my_notifications(self, request):
        """
        Endpoint para obter notificações do usuário logado.
        """
        notifications = Notification.objects.filter(
            tenant=request.user.tenant,
            recipient=request.user
        ).order_by('-created_at')
        
        # Filtrar por lidas/não lidas se o parâmetro estiver presente
        read = request.query_params.get('read')
        if read is not None:
            read = read.lower() == 'true'
            if read:
                notifications = notifications.exclude(read_at=None)
            else:
                notifications = notifications.filter(read_at=None)
        
        # Paginação
        page = self.paginate_queryset(notifications)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(notifications, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def mark_as_read(self, request, pk=None):
        """
        Endpoint para marcar uma notificação como lida.
        """
        notification = self.get_object()
        
        # Verificar se o usuário é o destinatário
        if notification.recipient != request.user and not (request.user.is_staff or request.user.is_superuser):
            return Response(
                {"detail": _("Você não tem permissão para marcar esta notificação como lida.")},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Verificar se a notificação já está marcada como lida
        if notification.read_at:
            return Response(
                {"detail": _("Esta notificação já está marcada como lida.")},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Marcar como lida
        notification.read_at = datetime.now()
        notification.save()
        
        serializer = self.get_serializer(notification)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'])
    def mark_all_as_read(self, request):
        """
        Endpoint para marcar todas as notificações do usuário como lidas.
        """
        # Marcar todas as notificações não lidas do usuário como lidas
        now = datetime.now()
        count = Notification.objects.filter(
            tenant=request.user.tenant,
            recipient=request.user,
            read_at=None
        ).update(read_at=now)
        
        return Response({
            "detail": _("{} notificações marcadas como lidas.").format(count),
            "count": count
        })
    
    @action(detail=False, methods=['post'])
    def send(self, request):
        """
        Endpoint para enviar uma notificação.
        """
        # Validar dados de entrada
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Obter dados validados
        validated_data = serializer.validated_data
        recipient = validated_data.get('recipient')
        notification_type = validated_data.get('notification_type')
        channel = validated_data.get('channel')
        subject = validated_data.get('subject')
        content = validated_data.get('content')
        
        # Verificar se o destinatário pertence ao tenant do usuário
        if hasattr(recipient, 'tenant') and recipient.tenant != request.user.tenant:
            return Response(
                {"detail": _("O destinatário não pertence à sua clínica.")},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Verificar preferências de notificação do destinatário
        try:
            preference = NotificationPreference.objects.get(
                user=recipient,
                notification_type=notification_type
            )
            
            # Verificar se o canal está habilitado
            channel_enabled = getattr(preference, f"{channel}_enabled", True)
            if not channel_enabled:
                return Response(
                    {"detail": _("O destinatário desabilitou notificações deste tipo por este canal.")},
                    status=status.HTTP_400_BAD_REQUEST
                )
        except NotificationPreference.DoesNotExist:
            # Se não houver preferência, assumir que está habilitado
            pass
        
        # Obter configuração de canal padrão
        try:
            channel_config = NotificationChannel.objects.get(
                tenant=request.user.tenant,
                channel=channel,
                is_default=True,
                is_active=True
            )
        except NotificationChannel.DoesNotExist:
            return Response(
                {"detail": _("Não há configuração de canal padrão ativa para este tipo de notificação.")},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Criar notificação
        notification = serializer.save(
            tenant=request.user.tenant,
            status='sending',
            channel_config=channel_config
        )
        
        # Implementação do envio de notificação
        # Por enquanto, simular envio bem-sucedido
        notification.status = 'sent'
        notification.sent_at = datetime.now()
        notification.save()
        
        # Retornar dados da notificação
        serializer = self.get_serializer(notification)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def resend(self, request, pk=None):
        """
        Endpoint para reenviar uma notificação.
        """
        notification = self.get_object()
        
        # Verificar se a notificação pode ser reenviada
        if notification.status not in ['failed', 'canceled']:
            return Response(
                {"detail": _("Apenas notificações com falha ou canceladas podem ser reenviadas.")},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Implementação do reenvio de notificação
        # Por enquanto, simular reenvio bem-sucedido
        notification.status = 'sending'
        notification.retry_count += 1
        notification.save()
        
        # Simular envio bem-sucedido
        notification.status = 'sent'
        notification.sent_at = datetime.now()
        notification.save()
        
        # Retornar dados da notificação
        serializer = self.get_serializer(notification)
        return Response(serializer.data)
