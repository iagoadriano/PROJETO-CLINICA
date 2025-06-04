from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core import exceptions
from tenants.models import Tenant

User = get_user_model()

class UserRegistrationSerializer(serializers.ModelSerializer):
    """Serializer for user registration."""
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True, required=True, label="Confirm Password")
    tenant_id = serializers.UUIDField(write_only=True, required=True, help_text="ID da Clínica (Tenant) à qual o usuário pertence.")

    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "password",
            "password2",
            "tenant_id",
        )
        read_only_fields = ("id",)
        extra_kwargs = {
            "first_name": {"required": True},
            "last_name": {"required": True},
        }

    def validate_tenant_id(self, value):
        """Check if the tenant exists."""
        if not Tenant.objects.filter(id=value, is_active=True).exists():
            raise serializers.ValidationError("Clínica (Tenant) inválida ou inativa.")
        return value

    def validate(self, attrs):
        """Check that the two password entries match."""
        if attrs["password"] != attrs["password2"]:
            raise serializers.ValidationError({"password2": "As senhas não coincidem."}) 
        # Check if email already exists (since it's the USERNAME_FIELD)
        if User.objects.filter(email=attrs["email"]).exists():
             raise serializers.ValidationError({"email": "Este e-mail já está em uso."}) 
        return attrs

    def create(self, validated_data):
        """Create and return a new user."""
        tenant = Tenant.objects.get(id=validated_data["tenant_id"])
        user = User.objects.create_user(
            username=validated_data["username"],
            email=validated_data["email"],
            password=validated_data["password"],
            first_name=validated_data.get("first_name", ""),
            last_name=validated_data.get("last_name", ""),
            tenant=tenant # Associate user with the tenant
        )
        return user

class UserSerializer(serializers.ModelSerializer):
    """Serializer for retrieving user details (excluding sensitive info)."""
    tenant_name = serializers.CharField(source='tenant.name', read_only=True)

    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "tenant",
            "tenant_name",
            "is_active",
            "is_staff",
            "date_joined"
        )
        read_only_fields = ("id", "tenant_name", "date_joined", "is_active", "is_staff")

