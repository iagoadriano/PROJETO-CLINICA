from rest_framework import serializers
from .models import Tenant, TenantTheme

class TenantSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tenant
        fields = [
            'id', 'name', 'slug', 'domain', 'is_active',
            'email', 'phone', 'address',
            'plan', 'max_users',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

class TenantThemeSerializer(serializers.ModelSerializer):
    logo_url = serializers.SerializerMethodField()
    favicon_url = serializers.SerializerMethodField()
    css_variables = serializers.SerializerMethodField()
    
    class Meta:
        model = TenantTheme
        fields = [
            'id', 'tenant', 'name', 'is_active',
            'primary_color', 'secondary_color', 'accent_color',
            'text_color', 'background_color',
            'logo', 'logo_url', 'favicon', 'favicon_url',
            'font_family', 'header_style', 'sidebar_style',
            'button_style', 'card_style', 'custom_css',
            'css_variables', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'tenant', 'created_at', 'updated_at', 'logo_url', 'favicon_url', 'css_variables']
        extra_kwargs = {
            'logo': {'write_only': True},
            'favicon': {'write_only': True},
        }
    
    def get_logo_url(self, obj):
        request = self.context.get('request')
        if obj.logo and hasattr(obj.logo, 'url') and request:
            return request.build_absolute_uri(obj.logo.url)
        return None
    
    def get_favicon_url(self, obj):
        request = self.context.get('request')
        if obj.favicon and hasattr(obj.favicon, 'url') and request:
            return request.build_absolute_uri(obj.favicon.url)
        return None
    
    def get_css_variables(self, obj):
        """Gera as variáveis CSS com base nas configurações do tema."""
        return {
            '--primary-color': obj.primary_color,
            '--secondary-color': obj.secondary_color,
            '--accent-color': obj.accent_color,
            '--text-color': obj.text_color,
            '--background-color': obj.background_color,
            '--font-family': obj.font_family,
        }
    
    def create(self, validated_data):
        # Garantir que o tenant seja definido a partir do contexto da requisição
        validated_data['tenant'] = self.context['request'].user.tenant
        return super().create(validated_data)
