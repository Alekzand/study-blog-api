import pytest
from django.test import Client


@pytest.mark.django_db
def test_registration_login_and_cookie_authentication():
    client = Client(enforce_csrf_checks=True)
    assert client.post("/api/auth/register/", {}).status_code == 403
    csrf = client.get("/api/auth/csrf/").json()["csrfToken"]
    headers = {"HTTP_X_CSRFTOKEN": csrf}
    response = client.post(
        "/api/auth/register/",
        {"username": "alex", "email": "alex@example.com", "password": "LongPass-12345"},
        content_type="application/json",
        **headers,
    )
    assert response.status_code == 201
    assert "password" not in response.json()
    assert client.get("/api/auth/me/").status_code in (401, 403)
    response = client.post(
        "/api/auth/login/",
        {"username": "alex", "password": "LongPass-12345"},
        content_type="application/json",
        **headers,
    )
    assert response.status_code == 200
    assert response.cookies["access_token"]["httponly"]
    assert client.get("/api/auth/me/").json()["username"] == "alex"
    assert client.post("/api/auth/logout/", **headers).status_code == 204
    assert client.get("/api/auth/me/").status_code in (401, 403)


@pytest.mark.django_db
def test_invalid_token_does_not_authenticate():
    client = Client()
    client.cookies["access_token"] = "invalid"
    assert client.get("/api/auth/me/").status_code in (401, 403)
