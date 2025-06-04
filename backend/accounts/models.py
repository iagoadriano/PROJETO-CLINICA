from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _
import uuid

from tenants.models import Tenant # Import Tenant model

class User(AbstractUser):
    """Custom User model linked to a Tenant (Clinic)."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name="users",
        verbose_name=_("Clínica (Tenant)"),
        null=True, # Allow null for superusers or initial setup
        blank=True
    )
    # Add any other custom fields needed for users here
    # Example: phone_number = models.CharField(max_length=20, blank=True, null=True)

    # Make email unique and required for login
    email = models.EmailField(_("email address"), unique=True)

    USERNAME_FIELD = "email" # Use email for login
    REQUIRED_FIELDS = ["username"] # Keep username required for createsuperuser, but email is login field

    class Meta:
        verbose_name = _("Usuário")
        verbose_name_plural = _("Usuários")
        ordering = ["email"]

    def __str__(self):
        return self.email

