from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    NotificationTemplateViewSet, NotificationPreferenceViewSet,
    NotificationChannelViewSet, NotificationViewSet
)

# Criar router principal
router = DefaultRouter()
router.register(r'templates', NotificationTemplateViewSet)
router.register(r'preferences', NotificationPreferenceViewSet)
router.register(r'channels', NotificationChannelViewSet)
router.register(r'notifications', NotificationViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
