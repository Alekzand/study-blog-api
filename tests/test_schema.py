import json

import pytest
from django.contrib.auth import get_user_model
from django.test import Client


@pytest.mark.django_db
def test_schema_and_cookie_csrf_flow():
    client = Client(enforce_csrf_checks=True)
    schema = client.get("/api/schema/", HTTP_ACCEPT="application/vnd.oai.openapi+json").json()
    assert schema["components"]["securitySchemes"]["cookieAuth"]["name"] == "access_token"
    assert "requestBody" in schema["paths"]["/api/auth/login/"]["post"]
    assert {"search", "category_id", "page_number", "page_size"} <= {
        item["name"] for item in schema["paths"]["/api/articles/"]["get"]["parameters"]
    }
    get_user_model().objects.create_user(
        username="reader", email="reader@example.com", password="pass-12345"
    )
    csrf = client.get("/api/auth/csrf/").json()["csrfToken"]
    response = client.post(
        "/api/auth/login/",
        data=json.dumps({"username": "reader", "password": "pass-12345"}),
        content_type="application/json",
        HTTP_X_CSRFTOKEN=csrf,
    )
    assert response.status_code == 200
    assert (
        client.post(
            "/api/categories/", data=json.dumps({"name": "Тест"}), content_type="application/json"
        ).status_code
        == 403
    )
    assert (
        client.post(
            "/api/categories/",
            data=json.dumps({"name": "Тест"}),
            content_type="application/json",
            HTTP_X_CSRFTOKEN=csrf,
        ).status_code
        == 201
    )
