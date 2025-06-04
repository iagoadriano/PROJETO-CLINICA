from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import TenantViewSet, TenantThemeViewSet

# Criar router principal
router = DefaultRouter()
router.register(r'tenants', TenantViewSet)
router.register(r'themes', TenantThemeViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
