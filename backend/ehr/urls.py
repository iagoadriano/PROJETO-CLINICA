from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_nested.routers import NestedSimpleRouter

from .views import (
    DocumentCategoryViewSet, DocumentTagViewSet, DocumentViewSet,
    ClinicalNoteViewSet, PrescriptionViewSet, ReferralViewSet,
    PrescriptionTemplateViewSet, ReferralTemplateViewSet
)

# Criar router principal
router = DefaultRouter()
router.register(r'document-categories', DocumentCategoryViewSet)
router.register(r'document-tags', DocumentTagViewSet)
router.register(r'documents', DocumentViewSet)
router.register(r'clinical-notes', ClinicalNoteViewSet)
router.register(r'prescription-templates', PrescriptionTemplateViewSet)
router.register(r'referral-templates', ReferralTemplateViewSet)

# Criar router aninhado para documentos de pacientes
from patients.urls import router as patients_router
documents_router = NestedSimpleRouter(patients_router, r'patients', lookup='patient')
documents_router.register(r'documents', DocumentViewSet, basename='patient-documents')
documents_router.register(r'clinical-notes', ClinicalNoteViewSet, basename='patient-clinical-notes')
documents_router.register(r'prescriptions', PrescriptionViewSet, basename='patient-prescriptions')
documents_router.register(r'referrals', ReferralViewSet, basename='patient-referrals')

urlpatterns = [
    path('', include(router.urls)),
    path('', include(documents_router.urls)),
]
