from django.urls import path
from .views import UserRegistrationView, CurrentUserView
from rest_framework_simplejwt.views import (
    TokenObtainPairView, # For login and getting tokens
    TokenRefreshView,    # For refreshing access tokens
)

app_name = "accounts"

urlpatterns = [
    path("register/", UserRegistrationView.as_view(), name="register"),
    path("login/", TokenObtainPairView.as_view(), name="token_obtain_pair"), # Login endpoint
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"), # Refresh token endpoint
    path("me/", CurrentUserView.as_view(), name="current_user"), # Get current user details
]

