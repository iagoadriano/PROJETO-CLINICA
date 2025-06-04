from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils.translation import gettext_lazy as _

from .models import Tenant, TenantTheme
from .serializers import TenantSerializer, TenantThemeSerializer
from utils.permissions import IsTenantUser, IsTenantAdmin

class TenantViewSet(viewsets.ModelViewSet):
    """
    API endpoint para gerenciar clínicas (tenants).
    """
    queryset = Tenant.objects.all()
    serializer_class = TenantSerializer
    permission_classes = [permissions.IsAuthenticated, IsTenantAdmin]
    
    def get_queryset(self):
        # Usuários só podem ver seu próprio tenant, exceto superusuários
        if self.request.user.is_superuser:
            return Tenant.objects.all()
        return Tenant.objects.filter(id=self.request.user.tenant.id)

class TenantThemeViewSet(viewsets.ModelViewSet):
    """
    API endpoint para gerenciar temas personalizados de clínicas.
    """
    queryset = TenantTheme.objects.all()
    serializer_class = TenantThemeSerializer
    permission_classes = [permissions.IsAuthenticated, IsTenantUser]
    
    def get_queryset(self):
        # Filtrar por tenant do usuário logado
        return TenantTheme.objects.filter(tenant=self.request.user.tenant)
    
    def perform_create(self, serializer):
        # Garantir que o tenant seja definido a partir do contexto da requisição
        serializer.save(tenant=self.request.user.tenant)
    
    @action(detail=True, methods=['post'])
    def activate(self, request, pk=None):
        """
        Endpoint para ativar um tema.
        """
        theme = self.get_object()
        
        # Verificar se o tema já está ativo
        if theme.is_active:
            return Response(
                {"detail": _("Este tema já está ativo.")},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Desativar outros temas e ativar este
        TenantTheme.objects.filter(tenant=request.user.tenant, is_active=True).update(is_active=False)
        theme.is_active = True
        theme.save()
        
        serializer = self.get_serializer(theme)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def active(self, request):
        """
        Endpoint para obter o tema ativo da clínica.
        """
        try:
            theme = TenantTheme.objects.get(tenant=request.user.tenant, is_active=True)
            serializer = self.get_serializer(theme)
            return Response(serializer.data)
        except TenantTheme.DoesNotExist:
            # Se não houver tema ativo, criar um tema padrão
            default_theme = TenantTheme.objects.create(
                tenant=request.user.tenant,
                name="Tema Padrão",
                is_active=True
            )
            serializer = self.get_serializer(default_theme)
            return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def css(self, request):
        """
        Endpoint para obter o CSS gerado a partir do tema ativo.
        """
        try:
            theme = TenantTheme.objects.get(tenant=request.user.tenant, is_active=True)
        except TenantTheme.DoesNotExist:
            # Se não houver tema ativo, criar um tema padrão
            theme = TenantTheme.objects.create(
                tenant=request.user.tenant,
                name="Tema Padrão",
                is_active=True
            )
        
        # Gerar CSS a partir das configurações do tema
        css = f"""
        :root {{
            --primary-color: {theme.primary_color};
            --secondary-color: {theme.secondary_color};
            --accent-color: {theme.accent_color};
            --text-color: {theme.text_color};
            --background-color: {theme.background_color};
            --font-family: {theme.font_family};
        }}
        
        body {{
            font-family: var(--font-family);
            color: var(--text-color);
            background-color: var(--background-color);
        }}
        
        .btn-primary {{
            background-color: var(--primary-color);
            border-color: var(--primary-color);
        }}
        
        .btn-secondary {{
            background-color: var(--secondary-color);
            border-color: var(--secondary-color);
        }}
        
        .accent {{
            color: var(--accent-color);
        }}
        
        /* Estilos personalizados adicionais */
        {theme.custom_css or ''}
        """
        
        return Response({"css": css}, content_type="text/css")
