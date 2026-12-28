import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken


@pytest.fixture
def user_data():
    """Return the data required to create a user."""
    return {
        "username": "maria",
        "first_name": "Maria",
        "last_name": "Silva",
        "email": "maria@example.com",
        "password": "senha-ficticia",
    }
    
@pytest.fixture
def user(db, user_data):
    """Return a persisted user instance."""
    return get_user_model().objects.create_user(**user_data)

@pytest.fixture
def api_client():
    """Return an APIClient instance."""
    return APIClient()

@pytest.fixture
def login_url():
    """ Return the login url."""
    return reverse("accounts:auth")

@pytest.fixture
def tokens(user):
    """Return the data with tokens"""
    refresh = RefreshToken.for_user(user=user)
    return {
        "access": str(refresh.access_token),
        "refresh": str(refresh),
    }
    
@pytest.fixture
def authenticated_client(tokens, api_client):
    """Inject access token on APICliente instance"""
    access_token = tokens["access"]
    api_client.credentials(
        HTTP_AUTHORIZATION=f"Bearer {access_token}"
    )
    return api_client
    
@pytest.fixture
def user_detail_url():
    """Return user detail url."""
    return reverse("accounts:user-detail")