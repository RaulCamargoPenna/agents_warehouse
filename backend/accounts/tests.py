import pytest
from django.conf import settings
from django.contrib.auth import get_user_model
from rest_framework import status


def test_database_engine():
    database = settings.DATABASES["default"]

    assert database["ENGINE"] == "django.db.backends.sqlite3"
    
@pytest.mark.django_db
def test_create_user(user_data):
    user_class = get_user_model()
    user_class.objects.create_user(**user_data)
    
    instancia = user_class.objects.get(username=user_data['username'])
    
    assert instancia.username == user_data['username']
    assert instancia.check_password(user_data['password'])
    assert instancia.is_staff is False
    assert instancia.is_superuser is False
    
@pytest.mark.django_db
def test_database_isolation():
    User = get_user_model()

    assert not User.objects.filter(username="maria").exists()
    
@pytest.mark.django_db
def test_login_success(login_url, api_client, user, user_data):
    response = api_client.post(
        path=login_url,
        data={
            'username': user.username,
            'password': user_data['password']    
        },
        format='json'
    )
    access = response.data.get("access")
    refresh = response.data.get("refresh")
    
    assert response.status_code == status.HTTP_200_OK
    assert isinstance(access, str)
    assert isinstance(refresh, str)
    assert access
    assert refresh
    
@pytest.mark.django_db
def test_login_invalid_password(login_url, api_client, user):
    response = api_client.post(
        path=login_url,
        data={
            'username': user.username,
            'password': 'wrong'
        },
        format='json'
    )
    
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert "access" not in response.data
    assert "refresh" not in response.data
    
@pytest.mark.django_db
def test_login_nonexistent_user(login_url, api_client):
    response = api_client.post(
        path=login_url,
        data={
            'username': 'maria',
            'password': 'wrong'
        },
        format='json'
    )
    
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert "access" not in response.data
    assert "refresh" not in response.data
    
@pytest.mark.django_db
@pytest.mark.parametrize(
    'payload, expected',
    [
        pytest.param({}, {"username": 'required', 'password': 'required'}, id='missing-credentials'),
        pytest.param({'username': 'maria'}, {'password': 'required'}, id='missing-password'),
        pytest.param({'password': 'wrong'}, {'username': 'required'}, id='missing-username'),
        pytest.param({'username': '', 'password': 'wrong'}, {'username': 'blank'}, id='blank-username'),
        pytest.param({'username': 'maria', 'password': ''}, {'password': 'blank'}, id='blank-password'),
    ]
)
def test_login_invalid_payload(api_client, login_url, payload, expected):
    response = api_client.post(
        path=login_url,
        data=payload,
        format='json'
    )
    
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.data.keys() == expected.keys()
    
    for key, expected_code in expected.items():
        assert response.data[key][0].code == expected_code
        
def test_me_authenticated(authenticated_client, user_detail_url, user):
    response = authenticated_client.get(path=user_detail_url)
    
    assert response.status_code == status.HTTP_200_OK
    
    expected = {
        "id": user.id,
        "username": user.username,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "email": user.email,
    }

    assert response.data == expected
    
def test_me_unauthenticated(api_client, user_detail_url):
    response = api_client.get(path=user_detail_url)
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert 'id' not in response.data
    assert 'username' not in response.data
    assert 'first_name' not in response.data
    assert 'last_name' not in response.data
    assert 'email' not in response.data
    
def test_me_with_refresh_token(api_client, tokens, user_detail_url):
    refresh_token = tokens["refresh"]
    api_client.credentials(
        HTTP_AUTHORIZATION=f"Bearer {refresh_token}"
    )
    response = api_client.get(path=user_detail_url)
    
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert 'id' not in response.data
    assert 'username' not in response.data
    assert 'first_name' not in response.data
    assert 'last_name' not in response.data
    assert 'email' not in response.data
    
def test_me_query_count(authenticated_client, user_detail_url, django_assert_num_queries):
    with django_assert_num_queries(1):
        response = authenticated_client.get(path=user_detail_url)
    assert response.status_code == status.HTTP_200_OK

@pytest.mark.django_db
def test_register_unauthenticated(api_client, register_url, register_payload):
    response = api_client.post(
        path=register_url,
        data=register_payload,
        format='json'
    )
    
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert 'id' not in response.data
    assert 'username' not in response.data
    assert 'first_name' not in response.data
    assert 'last_name' not in response.data
    assert 'email' not in response.data
    assert get_user_model().objects.count() == 0

@pytest.mark.django_db 
def test_register_without_permission(api_client, user, register_url, register_payload):
    api_client.force_authenticate(user=user)
    response = api_client.post(
        path=register_url,
        data=register_payload,
        format='json'
    )
    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert get_user_model().objects.filter(username=register_payload['username']).count() == 0
    
@pytest.mark.django_db
def test_register_with_permission(api_client, user_with_add_permission, register_url, register_payload):
    api_client.force_authenticate(user=user_with_add_permission)
    response = api_client.post(
        path=register_url,
        data=register_payload,
        format='json'
    )
    
    assert response.status_code == status.HTTP_201_CREATED
    
    new_user = get_user_model().objects.get(username=register_payload['username'])
    
    assert new_user.check_password(register_payload['password']) 
    assert response.data['username'] == register_payload['username']
    assert response.data['first_name'] == register_payload['first_name']
    assert response.data['last_name'] == register_payload['last_name']
    assert response.data['email'] == register_payload['email']
    assert 'password' not in response.data
    assert 'password_confirmation' not in response.data

    
@pytest.mark.django_db
def test_register_privilege_escalation(api_client, user_with_add_permission, register_url, register_payload, add_user_permission):
    register_payload['is_superuser'] = True
    register_payload['is_staff'] = True
    register_payload['user_permissions'] = [
        add_user_permission.pk
    ]
    api_client.force_authenticate(user=user_with_add_permission)
    response = api_client.post(
        path=register_url,
        data=register_payload,
        format='json'
    )
    
    assert response.status_code == status.HTTP_201_CREATED
    
    new_user = get_user_model().objects.get(username=register_payload['username'])
    
    assert new_user.is_staff is False
    assert new_user.is_superuser is False
    assert not new_user.has_perm("auth.add_user")
    assert not new_user.user_permissions.exists()
    
def test_register_with_group_permission(
    authenticated_client, register_payload, register_url, user_with_group_permission
    ):
    response = authenticated_client.post(
        path=register_url,
        data=register_payload,
        format='json'
    )
    
    assert user_with_group_permission.groups.filter(name='TestGroup').exists()
    assert "auth.add_user" not in user_with_group_permission.get_user_permissions()
    assert response.status_code == status.HTTP_201_CREATED
    assert get_user_model().objects.filter(username=register_payload['username']).exists()
    assert not user_with_group_permission.user_permissions.exists()
    assert "auth.add_user" in user_with_group_permission.get_group_permissions()
    assert user_with_group_permission.has_perm("auth.add_user")
    
def test_register_after_group_removal(
    authenticated_client, register_payload, register_url, user_with_group_permission, group_with_add_permission
    ):
    response = authenticated_client.post(
        path=register_url,
        data=register_payload,
        format='json'
    )
    User = get_user_model()
    
    assert response.status_code == status.HTTP_201_CREATED
    assert User.objects.filter(username=register_payload['username'])

    user_with_group_permission.groups.remove(group_with_add_permission)
    second_payload = {
        **register_payload,
        "username": "pedro",
        "email": "pedro@example.com",
    }
    
    response = authenticated_client.post(
        path=register_url,
        data=second_payload,
        format='json'
    )
    
    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert not User.objects.filter(username="pedro").exists()
    

def test_register_after_group_permission_removal(
    authenticated_client, register_payload, register_url, user_with_group_permission, 
    group_with_add_permission, add_user_permission
    ):
    response = authenticated_client.post(
        path=register_url,
        data=register_payload,
        format='json'
    )
    User = get_user_model()
    
    assert response.status_code == status.HTTP_201_CREATED
    assert User.objects.filter(username=register_payload['username'])
    assert user_with_group_permission.groups.filter(name='TestGroup').exists()

    group_with_add_permission.permissions.remove(add_user_permission)
    second_payload = {
        **register_payload,
        "username": "pedro",
        "email": "pedro@example.com",
    }
    
    response = authenticated_client.post(
        path=register_url,
        data=second_payload,
        format='json'
    )
    
    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert not User.objects.filter(username="pedro").exists()
    assert user_with_group_permission.groups.filter(pk=group_with_add_permission.pk).exists()
    
def test_register_with_direct_permission_after_group_removal(
    authenticated_client, register_payload, register_url, user_with_group_permission, 
    user_with_add_permission, group_with_add_permission
    ):
    response = authenticated_client.post(
        path=register_url,
        data=register_payload,
        format='json'
    )
    User = get_user_model()
    
    assert response.status_code == status.HTTP_201_CREATED
    assert User.objects.filter(username=register_payload['username'])
    assert user_with_group_permission.groups.filter(pk=group_with_add_permission.pk).exists()

    user_with_add_permission.groups.remove(group_with_add_permission)
    second_payload = {
        **register_payload,
        "username": "pedro",
        "email": "pedro@example.com",
    }
    
    response = authenticated_client.post(
        path=register_url,
        data=second_payload,
        format='json'
    )
    
    assert response.status_code == status.HTTP_201_CREATED
    assert User.objects.filter(username="pedro").exists()