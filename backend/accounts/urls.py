from django.urls import path
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenVerifyView,
)

from accounts.views import UserCreateView, UserDetails

app_name = 'accounts'

urlpatterns = [
    path("auth/register", UserCreateView.as_view(), name='user-create'),
    path("auth/me", UserDetails.as_view(), name='user-detail'),
    path("auth/token", TokenObtainPairView.as_view(), name='auth'),
    path("auth/token/refresh", TokenRefreshView.as_view(), name='refresh'),
    path("auth/token/verify", TokenVerifyView.as_view(), name='verify'),
]