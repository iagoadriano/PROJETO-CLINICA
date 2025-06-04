from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    PaymentMethodViewSet, InvoiceViewSet, PaymentViewSet,
    SubscriptionViewSet, TransactionViewSet
)

# Criar router principal
router = DefaultRouter()
router.register(r'payment-methods', PaymentMethodViewSet)
router.register(r'invoices', InvoiceViewSet)
router.register(r'payments', PaymentViewSet)
router.register(r'subscriptions', SubscriptionViewSet)
router.register(r'transactions', TransactionViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
