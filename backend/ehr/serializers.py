from rest_framework import serializers
from .models import (
    ClinicalNote, DocumentCategory, DocumentTag, Document,
    Prescription, PrescriptionItem, Referral,
    PrescriptionTemplate, ReferralTemplate
)
from patients.serializers import PatientSerializer
from accounts.serializers import UserSerializer

class DocumentCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = DocumentCategory
        fields = ['id', 'name', 'description', 'icon', 'color', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']

    def create(self, validated_data):
        # Garantir que o tenant seja definido a partir do contexto da requisição
        validated_data['tenant'] = self.context['request'].user.tenant
        return super().create(validated_data)

class DocumentTagSerializer(serializers.ModelSerializer):
    class Meta:
        model = DocumentTag
        fields = ['id', 'name', 'color', 'created_at']
        read_only_fields = ['id', 'created_at']

    def create(self, validated_data):
        # Garantir que o tenant seja definido a partir do contexto da requisição
        validated_data['tenant'] = self.context['request'].user.tenant
        return super().create(validated_data)

class DocumentSerializer(serializers.ModelSerializer):
    category_details = DocumentCategorySerializer(source='category', read_only=True)
    tags_details = DocumentTagSerializer(source='tags', many=True, read_only=True)
    patient_details = PatientSerializer(source='patient', read_only=True)
    uploaded_by_details = UserSerializer(source='uploaded_by', read_only=True)
    file_url = serializers.SerializerMethodField()
    thumbnail_url = serializers.SerializerMethodField()
    file_extension = serializers.SerializerMethodField()
    
    class Meta:
        model = Document
        fields = [
            'id', 'title', 'description', 'category', 'category_details',
            'tags', 'tags_details', 'patient', 'patient_details',
            'uploaded_by', 'uploaded_by_details', 'file', 'file_url',
            'file_type', 'file_size', 'thumbnail', 'thumbnail_url',
            'file_extension', 'created_at', 'updated_at', 'is_archived'
        ]
        read_only_fields = [
            'id', 'file_url', 'thumbnail_url', 'file_extension',
            'uploaded_by', 'file_type', 'file_size', 'created_at', 'updated_at'
        ]
        extra_kwargs = {
            'file': {'write_only': True},
            'thumbnail': {'write_only': True},
            'patient': {'write_only': True},
            'category': {'write_only': True},
            'tags': {'write_only': True},
        }

    def get_file_url(self, obj):
        request = self.context.get('request')
        if obj.file and hasattr(obj.file, 'url') and request:
            return request.build_absolute_uri(obj.file.url)
        return None

    def get_thumbnail_url(self, obj):
        request = self.context.get('request')
        if obj.thumbnail and hasattr(obj.thumbnail, 'url') and request:
            return request.build_absolute_uri(obj.thumbnail.url)
        return None

    def get_file_extension(self, obj):
        return obj.get_file_extension()

    def create(self, validated_data):
        # Garantir que o tenant seja definido a partir do contexto da requisição
        validated_data['tenant'] = self.context['request'].user.tenant
        validated_data['uploaded_by'] = self.context['request'].user
        
        # Extrair tags para associação posterior
        tags = validated_data.pop('tags', [])
        
        # Determinar o tipo e tamanho do arquivo
        file = validated_data.get('file')
        if file:
            validated_data['file_type'] = file.content_type
            validated_data['file_size'] = file.size
        
        # Criar o documento
        document = super().create(validated_data)
        
        # Associar tags
        if tags:
            document.tags.set(tags)
        
        return document

    def update(self, instance, validated_data):
        # Extrair tags para associação posterior
        tags = validated_data.pop('tags', None)
        
        # Atualizar o documento
        document = super().update(instance, validated_data)
        
        # Associar tags se fornecidas
        if tags is not None:
            document.tags.set(tags)
        
        return document

class ClinicalNoteSerializer(serializers.ModelSerializer):
    author_details = UserSerializer(source='author', read_only=True)
    patient_details = PatientSerializer(source='patient', read_only=True)
    
    class Meta:
        model = ClinicalNote
        fields = [
            'id', 'patient', 'patient_details', 'author', 'author_details',
            'note_type', 'content', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'author', 'created_at', 'updated_at']
        extra_kwargs = {
            'patient': {'write_only': True},
        }
    
    def create(self, validated_data):
        # Garantir que o tenant e o autor sejam definidos a partir do contexto da requisição
        validated_data['tenant'] = self.context['request'].user.tenant
        validated_data['author'] = self.context['request'].user
        return super().create(validated_data)

class PrescriptionItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = PrescriptionItem
        fields = [
            'id', 'medication_name', 'dosage', 'frequency', 'duration',
            'instructions', 'is_controlled'
        ]
        read_only_fields = ['id']

class PrescriptionSerializer(serializers.ModelSerializer):
    items = PrescriptionItemSerializer(many=True, required=False)
    author_details = UserSerializer(source='author', read_only=True)
    patient_details = PatientSerializer(source='patient', read_only=True)
    status_display = serializers.SerializerMethodField()
    
    class Meta:
        model = Prescription
        fields = [
            'id', 'title', 'description', 'patient', 'patient_details',
            'author', 'author_details', 'status', 'status_display',
            'created_at', 'updated_at', 'valid_until', 'is_controlled_substance',
            'items'
        ]
        read_only_fields = [
            'id', 'author', 'created_at', 'updated_at', 'status_display',
            'is_controlled_substance'
        ]
        extra_kwargs = {
            'patient': {'write_only': True},
        }
    
    def get_status_display(self, obj):
        return obj.get_status_display()
    
    def create(self, validated_data):
        # Extrair itens para criação posterior
        items_data = validated_data.pop('items', [])
        
        # Garantir que o tenant e o autor sejam definidos a partir do contexto da requisição
        validated_data['tenant'] = self.context['request'].user.tenant
        validated_data['author'] = self.context['request'].user
        
        # Criar a prescrição
        prescription = super().create(validated_data)
        
        # Criar os itens da prescrição
        for item_data in items_data:
            PrescriptionItem.objects.create(prescription=prescription, **item_data)
        
        return prescription
    
    def update(self, instance, validated_data):
        # Extrair itens para atualização posterior
        items_data = validated_data.pop('items', None)
        
        # Atualizar a prescrição
        prescription = super().update(instance, validated_data)
        
        # Atualizar os itens da prescrição se fornecidos
        if items_data is not None:
            # Remover itens existentes
            prescription.items.all().delete()
            
            # Criar novos itens
            for item_data in items_data:
                PrescriptionItem.objects.create(prescription=prescription, **item_data)
        
        return prescription

class ReferralSerializer(serializers.ModelSerializer):
    author_details = UserSerializer(source='author', read_only=True)
    patient_details = PatientSerializer(source='patient', read_only=True)
    status_display = serializers.SerializerMethodField()
    urgency_display = serializers.SerializerMethodField()
    
    class Meta:
        model = Referral
        fields = [
            'id', 'title', 'specialty', 'patient', 'patient_details',
            'author', 'author_details', 'urgency', 'urgency_display',
            'reason', 'clinical_history', 'instructions', 'status',
            'status_display', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'author', 'created_at', 'updated_at',
            'status_display', 'urgency_display'
        ]
        extra_kwargs = {
            'patient': {'write_only': True},
        }
    
    def get_status_display(self, obj):
        return obj.get_status_display()
    
    def get_urgency_display(self, obj):
        return obj.get_urgency_display()
    
    def create(self, validated_data):
        # Garantir que o tenant e o autor sejam definidos a partir do contexto da requisição
        validated_data['tenant'] = self.context['request'].user.tenant
        validated_data['author'] = self.context['request'].user
        
        # Criar o encaminhamento
        return super().create(validated_data)

class PrescriptionTemplateSerializer(serializers.ModelSerializer):
    author_details = UserSerializer(source='author', read_only=True)
    
    class Meta:
        model = PrescriptionTemplate
        fields = [
            'id', 'name', 'description', 'content', 'is_public',
            'author', 'author_details', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'author', 'created_at', 'updated_at']
    
    def create(self, validated_data):
        # Garantir que o tenant e o autor sejam definidos a partir do contexto da requisição
        validated_data['tenant'] = self.context['request'].user.tenant
        validated_data['author'] = self.context['request'].user
        
        # Criar o modelo de prescrição
        return super().create(validated_data)

class ReferralTemplateSerializer(serializers.ModelSerializer):
    author_details = UserSerializer(source='author', read_only=True)
    
    class Meta:
        model = ReferralTemplate
        fields = [
            'id', 'name', 'specialty', 'content', 'is_public',
            'author', 'author_details', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'author', 'created_at', 'updated_at']
    
    def create(self, validated_data):
        # Garantir que o tenant e o autor sejam definidos a partir do contexto da requisição
        validated_data['tenant'] = self.context['request'].user.tenant
        validated_data['author'] = self.context['request'].user
        
        # Criar o modelo de encaminhamento
        return super().create(validated_data)
