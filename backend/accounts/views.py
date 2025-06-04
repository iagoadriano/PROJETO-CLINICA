from rest_framework import generics, permissions
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from .serializers import UserRegistrationSerializer, UserSerializer

User = get_user_model()

class UserRegistrationView(generics.CreateAPIView):
    """API view for user registration."""
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny] # Anyone can register initially

    def perform_create(self, serializer):
        # The serializer already handles user creation and tenant association
        serializer.save()

# We will use SimpleJWT's built-in views for token generation (login)
# We might add a view to retrieve the current user's details later

class CurrentUserView(generics.RetrieveAPIView):
    """API view to retrieve the current authenticated user's details."""
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user

