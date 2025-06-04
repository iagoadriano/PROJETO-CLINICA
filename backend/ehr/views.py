from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.http import FileResponse, HttpResponse
from django.conf import settings
from django.utils.translation import gettext_lazy as _
import os
import mimetypes
import magic
from PIL import Image
import io
import json
from weasyprint import HTML, CSS
from django.template.loader import render_to_string
from datetime import datetime

from .models import (
    DocumentCategory, DocumentTag, Document,
    Prescription, PrescriptionItem, Referral,
    PrescriptionTemplate, ReferralTemplate, ClinicalNote
)
from .serializers import (
    DocumentCategorySerializer, DocumentTagSerializer, DocumentSerializer,
    PrescriptionSerializer, ReferralSerializer,
    PrescriptionTemplateSerializer, ReferralTemplateSerializer, ClinicalNoteSerializer
)
from utils.permissions import IsTenantUser, IsOwnerOrReadOnly
from utils.viewsets import TenantModelViewSet
from .services import DocumentStorageService

class DocumentCategoryViewSet(TenantModelViewSet):
    """
    API endpoint para gerenciar categorias de documentos.
    """
    queryset = DocumentCategory.objects.all()
    serializer_class = DocumentCategorySerializer
    permission_classes = [permissions.IsAuthenticated, IsTenantUser]
    
    def get_queryset(self):
        # Filtrar por tenant do usuário logado
        return super().get_queryset().filter(tenant=self.request.user.tenant)

class DocumentTagViewSet(TenantModelViewSet):
    """
    API endpoint para gerenciar tags de documentos.
    """
    queryset = DocumentTag.objects.all()
    serializer_class = DocumentTagSerializer
    permission_classes = [permissions.IsAuthenticated, IsTenantUser]
    
    def get_queryset(self):
        # Filtrar por tenant do usuário logado
        return super().get_queryset().filter(tenant=self.request.user.tenant)

class DocumentViewSet(TenantModelViewSet):
    """
    API endpoint para gerenciar documentos de pacientes.
    """
    queryset = Document.objects.all()
    serializer_class = DocumentSerializer
    permission_classes = [permissions.IsAuthenticated, IsTenantUser, IsOwnerOrReadOnly]
    
    def get_queryset(self):
        # Filtrar por tenant do usuário logado
        queryset = super().get_queryset().filter(tenant=self.request.user.tenant)
        
        # Filtrar por paciente se o parâmetro estiver presente
        patient_id = self.kwargs.get('patient_pk')
        if patient_id:
            queryset = queryset.filter(patient_id=patient_id)
        
        # Filtrar por categoria se o parâmetro estiver presente
        category = self.request.query_params.get('category')
        if category:
            queryset = queryset.filter(category_id=category)
        
        # Filtrar por tag se o parâmetro estiver presente
        tag = self.request.query_params.get('tag')
        if tag:
            queryset = queryset.filter(tags__id=tag)
        
        # Filtrar por tipo de arquivo se o parâmetro estiver presente
        file_type = self.request.query_params.get('file_type')
        if file_type:
            queryset = queryset.filter(file_type__startswith=file_type)
        
        # Incluir ou excluir arquivados
        archived = self.request.query_params.get('archived')
        if archived is not None:
            is_archived = archived.lower() == 'true'
            queryset = queryset.filter(is_archived=is_archived)
        else:
            # Por padrão, excluir arquivados
            queryset = queryset.filter(is_archived=False)
        
        return queryset
    
    def perform_create(self, serializer):
        # Processar o arquivo enviado
        file = self.request.FILES.get('file')
        if not file:
            raise serializers.ValidationError({"file": _("Nenhum arquivo foi enviado.")})
        
        # Verificar o tipo MIME real do arquivo
        file_content = file.read()
        file.seek(0)  # Resetar o ponteiro do arquivo
        mime = magic.Magic(mime=True)
        detected_mime = mime.from_buffer(file_content)
        
        # Validar tipos de arquivo permitidos
        allowed_mimes = [
            'application/pdf',
            'image/jpeg', 'image/png', 'image/gif', 'image/tiff',
            'application/msword', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            'application/vnd.ms-excel', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            'text/plain',
            'application/zip',
            'audio/mpeg', 'audio/wav',
            'video/mp4',
            'application/dicom'
        ]
        
        if detected_mime not in allowed_mimes:
            raise serializers.ValidationError({"file": _("Tipo de arquivo não permitido.")})
        
        # Gerar thumbnail para imagens
        thumbnail = None
        if detected_mime.startswith('image/'):
            try:
                img = Image.open(file)
                img.thumbnail((200, 200))
                thumb_io = io.BytesIO()
                img.save(thumb_io, format='JPEG')
                thumbnail = thumb_io.getvalue()
                file.seek(0)  # Resetar o ponteiro do arquivo
            except Exception as e:
                # Se falhar ao gerar thumbnail, apenas continuar sem ele
                pass
        
        # Salvar o documento
        serializer.save(
            tenant=self.request.user.tenant,
            uploaded_by=self.request.user,
            file_type=detected_mime,
            file_size=file.size,
            thumbnail=thumbnail
        )
    
    @action(detail=True, methods=['get'])
    def download(self, request, pk=None, patient_pk=None):
        """
        Endpoint para download do documento.
        """
        document = self.get_object()
        file_path = document.file.path
        
        if not os.path.exists(file_path):
            return Response(
                {"detail": _("Arquivo não encontrado.")},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Determinar o tipo MIME
        content_type, _ = mimetypes.guess_type(file_path)
        if not content_type:
            content_type = 'application/octet-stream'
        
        # Retornar o arquivo como resposta
        response = FileResponse(open(file_path, 'rb'), content_type=content_type)
        response['Content-Disposition'] = f'attachment; filename="{os.path.basename(file_path)}"'
        return response
    
    @action(detail=True, methods=['post'])
    def archive(self, request, pk=None, patient_pk=None):
        """
        Endpoint para arquivar/desarquivar um documento.
        """
        document = self.get_object()
        is_archived = request.data.get('is_archived', True)
        
        document.is_archived = is_archived
        document.save()
        
        serializer = self.get_serializer(document)
        return Response(serializer.data)

class ClinicalNoteViewSet(TenantModelViewSet):
    """
    API endpoint para gerenciar notas clínicas.
    """
    queryset = ClinicalNote.objects.all()
    serializer_class = ClinicalNoteSerializer
    permission_classes = [permissions.IsAuthenticated, IsTenantUser]
    
    def get_queryset(self):
        # Filtrar por tenant do usuário logado
        queryset = super().get_queryset().filter(tenant=self.request.user.tenant)
        
        # Filtrar por paciente se o parâmetro estiver presente
        patient_id = self.kwargs.get('patient_pk')
        if patient_id:
            queryset = queryset.filter(patient_id=patient_id)
        
        # Filtrar por tipo de nota se o parâmetro estiver presente
        note_type = self.request.query_params.get('note_type')
        if note_type:
            queryset = queryset.filter(note_type=note_type)
        
        return queryset

class PrescriptionViewSet(TenantModelViewSet):
    """
    API endpoint para gerenciar prescrições médicas.
    """
    queryset = Prescription.objects.all()
    serializer_class = PrescriptionSerializer
    permission_classes = [permissions.IsAuthenticated, IsTenantUser]
    
    def get_queryset(self):
        # Filtrar por tenant do usuário logado
        queryset = super().get_queryset().filter(tenant=self.request.user.tenant)
        
        # Filtrar por paciente se o parâmetro estiver presente
        patient_id = self.kwargs.get('patient_pk')
        if patient_id:
            queryset = queryset.filter(patient_id=patient_id)
        
        # Filtrar por status se o parâmetro estiver presente
        status_param = self.request.query_params.get('status')
        if status_param:
            queryset = queryset.filter(status=status_param)
        
        # Filtrar por medicamentos controlados se o parâmetro estiver presente
        controlled = self.request.query_params.get('controlled')
        if controlled is not None:
            is_controlled = controlled.lower() == 'true'
            queryset = queryset.filter(is_controlled_substance=is_controlled)
        
        return queryset
    
    @action(detail=True, methods=['post'])
    def finalize(self, request, pk=None, patient_pk=None):
        """
        Endpoint para finalizar uma prescrição.
        """
        prescription = self.get_object()
        
        # Verificar se a prescrição já está finalizada
        if prescription.status == 'finalized':
            return Response(
                {"detail": _("Esta prescrição já está finalizada.")},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Verificar se a prescrição tem pelo menos um item
        if prescription.items.count() == 0:
            return Response(
                {"detail": _("A prescrição deve ter pelo menos um medicamento.")},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Finalizar a prescrição
        prescription.status = 'finalized'
        prescription.save()
        
        serializer = self.get_serializer(prescription)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def pdf(self, request, pk=None, patient_pk=None):
        """
        Endpoint para gerar PDF da prescrição.
        """
        prescription = self.get_object()
        
        # Verificar se a prescrição está finalizada
        if prescription.status != 'finalized':
            return Response(
                {"detail": _("Apenas prescrições finalizadas podem ser exportadas para PDF.")},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Preparar contexto para o template
        context = {
            'prescription': prescription,
            'items': prescription.items.all(),
            'patient': prescription.patient,
            'author': prescription.author,
            'tenant': prescription.tenant,
            'date': datetime.now().strftime('%d/%m/%Y'),
        }
        
        # Renderizar o HTML
        html_string = render_to_string('ehr/prescription_pdf.html', context)
        
        # Gerar o PDF
        html = HTML(string=html_string)
        css = CSS(string='''
            @page {
                size: A4;
                margin: 2cm;
            }
            body {
                font-family: Arial, sans-serif;
            }
            .header {
                text-align: center;
                margin-bottom: 20px;
            }
            .patient-info {
                margin-bottom: 20px;
            }
            .prescription-items {
                width: 100%;
                border-collapse: collapse;
                margin-bottom: 20px;
            }
            .prescription-items th, .prescription-items td {
                border: 1px solid #ddd;
                padding: 8px;
                text-align: left;
            }
            .footer {
                margin-top: 40px;
                text-align: center;
            }
            .signature {
                margin-top: 60px;
                border-top: 1px solid #000;
                width: 200px;
                text-align: center;
                margin-left: auto;
                margin-right: auto;
            }
        ''')
        pdf = html.write_pdf(stylesheets=[css])
        
        # Retornar o PDF como resposta
        response = HttpResponse(pdf, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="prescricao_{prescription.id}.pdf"'
        return response

class ReferralViewSet(TenantModelViewSet):
    """
    API endpoint para gerenciar encaminhamentos médicos.
    """
    queryset = Referral.objects.all()
    serializer_class = ReferralSerializer
    permission_classes = [permissions.IsAuthenticated, IsTenantUser]
    
    def get_queryset(self):
        # Filtrar por tenant do usuário logado
        queryset = super().get_queryset().filter(tenant=self.request.user.tenant)
        
        # Filtrar por paciente se o parâmetro estiver presente
        patient_id = self.kwargs.get('patient_pk')
        if patient_id:
            queryset = queryset.filter(patient_id=patient_id)
        
        # Filtrar por status se o parâmetro estiver presente
        status_param = self.request.query_params.get('status')
        if status_param:
            queryset = queryset.filter(status=status_param)
        
        # Filtrar por especialidade se o parâmetro estiver presente
        specialty = self.request.query_params.get('specialty')
        if specialty:
            queryset = queryset.filter(specialty=specialty)
        
        # Filtrar por urgência se o parâmetro estiver presente
        urgency = self.request.query_params.get('urgency')
        if urgency:
            queryset = queryset.filter(urgency=urgency)
        
        return queryset
    
    @action(detail=True, methods=['post'])
    def finalize(self, request, pk=None, patient_pk=None):
        """
        Endpoint para finalizar um encaminhamento.
        """
        referral = self.get_object()
        
        # Verificar se o encaminhamento já está finalizado
        if referral.status == 'finalized':
            return Response(
                {"detail": _("Este encaminhamento já está finalizado.")},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Verificar se o encaminhamento tem os campos obrigatórios preenchidos
        if not referral.reason or not referral.specialty:
            return Response(
                {"detail": _("O encaminhamento deve ter motivo e especialidade preenchidos.")},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Finalizar o encaminhamento
        referral.status = 'finalized'
        referral.save()
        
        serializer = self.get_serializer(referral)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def pdf(self, request, pk=None, patient_pk=None):
        """
        Endpoint para gerar PDF do encaminhamento.
        """
        referral = self.get_object()
        
        # Verificar se o encaminhamento está finalizado
        if referral.status != 'finalized':
            return Response(
                {"detail": _("Apenas encaminhamentos finalizados podem ser exportados para PDF.")},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Preparar contexto para o template
        context = {
            'referral': referral,
            'patient': referral.patient,
            'author': referral.author,
            'tenant': referral.tenant,
            'date': datetime.now().strftime('%d/%m/%Y'),
        }
        
        # Renderizar o HTML
        html_string = render_to_string('ehr/referral_pdf.html', context)
        
        # Gerar o PDF
        html = HTML(string=html_string)
        css = CSS(string='''
            @page {
                size: A4;
                margin: 2cm;
            }
            body {
                font-family: Arial, sans-serif;
            }
            .header {
                text-align: center;
                margin-bottom: 20px;
            }
            .patient-info {
                margin-bottom: 20px;
            }
            .referral-info {
                margin-bottom: 20px;
            }
            .clinical-history {
                margin-bottom: 20px;
            }
            .footer {
                margin-top: 40px;
                text-align: center;
            }
            .signature {
                margin-top: 60px;
                border-top: 1px solid #000;
                width: 200px;
                text-align: center;
                margin-left: auto;
                margin-right: auto;
            }
        ''')
        pdf = html.write_pdf(stylesheets=[css])
        
        # Retornar o PDF como resposta
        response = HttpResponse(pdf, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="encaminhamento_{referral.id}.pdf"'
        return response

class PrescriptionTemplateViewSet(TenantModelViewSet):
    """
    API endpoint para gerenciar modelos de prescrição.
    """
    queryset = PrescriptionTemplate.objects.all()
    serializer_class = PrescriptionTemplateSerializer
    permission_classes = [permissions.IsAuthenticated, IsTenantUser]
    
    def get_queryset(self):
        # Filtrar por tenant do usuário logado
        queryset = super().get_queryset().filter(tenant=self.request.user.tenant)
        
        # Filtrar por modelos públicos ou do próprio usuário
        return queryset.filter(is_public=True) | queryset.filter(author=self.request.user)

class ReferralTemplateViewSet(TenantModelViewSet):
    """
    API endpoint para gerenciar modelos de encaminhamento.
    """
    queryset = ReferralTemplate.objects.all()
    serializer_class = ReferralTemplateSerializer
    permission_classes = [permissions.IsAuthenticated, IsTenantUser]
    
    def get_queryset(self):
        # Filtrar por tenant do usuário logado
        queryset = super().get_queryset().filter(tenant=self.request.user.tenant)
        
        # Filtrar por especialidade se o parâmetro estiver presente
        specialty = self.request.query_params.get('specialty')
        if specialty:
            queryset = queryset.filter(specialty=specialty)
        
        # Filtrar por modelos públicos ou do próprio usuário
        return queryset.filter(is_public=True) | queryset.filter(author=self.request.user)
