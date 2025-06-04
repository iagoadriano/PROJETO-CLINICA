from rest_framework import serializers
from .models import NotificationTemplate, NotificationPreference, NotificationChannel, Notification
from accounts.serializers import UserSerializer

class NotificationTemplateSerializer(serializers.ModelSerializer):
    notification_type_display = serializers.SerializerMethodField()
    channel_display = serializers.SerializerMethodField()
    
    class Meta:
        model = NotificationTemplate
        fields = [
            'id', 'name', 'notification_type', 'notification_type_display',
            'channel', 'channel_display', 'subject', 'content',
            'is_active', 'is_default', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'tenant', 'notification_type_display', 'channel_display', 'created_at', 'updated_at']
    
    def get_notification_type_display(self, obj):
        return obj.get_notification_type_display()
    
    def get_channel_display(self, obj):
        return obj.get_channel_display()
    
    def create(self, validated_data):
        # Garantir que o tenant seja definido a partir do contexto da requisição
        validated_data['tenant'] = self.context['request'].user.tenant
        return super().create(validated_data)

class NotificationPreferenceSerializer(serializers.ModelSerializer):
    notification_type_display = serializers.SerializerMethodField()
    user_details = UserSerializer(source='user', read_only=True)
    
    class Meta:
        model = NotificationPreference
        fields = [
            'id', 'user', 'user_details', 'notification_type', 'notification_type_display',
            'email_enabled', 'sms_enabled', 'whatsapp_enabled', 'push_enabled',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'notification_type_display', 'created_at', 'updated_at']
        extra_kwargs = {
            'user': {'write_only': True},
        }
    
    def get_notification_type_display(self, obj):
        return obj.get_notification_type_display()

class NotificationChannelSerializer(serializers.ModelSerializer):
    channel_display = serializers.SerializerMethodField()
    provider_display = serializers.SerializerMethodField()
    
    class Meta:
        model = NotificationChannel
        fields = [
            'id', 'channel', 'channel_display', 'provider', 'provider_display',
            'name', 'is_active', 'is_default', 'from_name', 'from_email', 'from_phone',
            'config', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'tenant', 'channel_display', 'provider_display', 'created_at', 'updated_at']
    
    def get_channel_display(self, obj):
        return obj.get_channel_display()
    
    def get_provider_display(self, obj):
        return obj.get_provider_display()
    
    def create(self, validated_data):
        # Garantir que o tenant seja definido a partir do contexto da requisição
        validated_data['tenant'] = self.context['request'].user.tenant
        return super().create(validated_data)

class NotificationSerializer(serializers.ModelSerializer):
    notification_type_display = serializers.SerializerMethodField()
    channel_display = serializers.SerializerMethodField()
    status_display = serializers.SerializerMethodField()
    recipient_details = UserSerializer(source='recipient', read_only=True)
    
    class Meta:
        model = Notification
        fields = [
            'id', 'recipient', 'recipient_details', 'notification_type', 'notification_type_display',
            'channel', 'channel_display', 'subject', 'content', 'status', 'status_display',
            'sent_at', 'delivered_at', 'read_at', 'template', 'channel_config',
            'reference_model', 'reference_id', 'error_message', 'retry_count',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'tenant', 'notification_type_display', 'channel_display', 'status_display',
            'sent_at', 'delivered_at', 'read_at', 'error_message', 'retry_count',
            'created_at', 'updated_at'
        ]
        extra_kwargs = {
            'recipient': {'write_only': True},
            'template': {'write_only': True},
            'channel_config': {'write_only': True},
        }
    
    def get_notification_type_display(self, obj):
        return obj.get_notification_type_display()
    
    def get_channel_display(self, obj):
        return obj.get_channel_display()
    
    def get_status_display(self, obj):
        return obj.get_status_display()
    
    def create(self, validated_data):
        # Garantir que o tenant seja definido a partir do contexto da requisição
        validated_data['tenant'] = self.context['request'].user.tenant
        return super().create(validated_data)
