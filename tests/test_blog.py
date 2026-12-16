import io

import pytest
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image
from rest_framework.test import APIClient

from blog.models import Article, Category, DeletedArticle


@pytest.mark.django_db
def test_articles_search_permissions_and_archive(tmp_path, settings):
    settings.MEDIA_ROOT = tmp_path
    author = get_user_model().objects.create_user(
        username="author", email="author@example.com", password="password"
    )
    other = get_user_model().objects.create_user(
        username="other", email="other@example.com", password="password"
    )
    category = Category.objects.create(name="Товары")
    image = io.BytesIO()
    Image.new("RGB", (1, 1)).save(image, format="PNG")
    client = APIClient()
    assert client.post("/api/categories/", {"name": "Тест"}).status_code in (401, 403)
    client.force_authenticate(author)
    response = client.post(
        "/api/articles/",
        {
            "title": "Покупка товаров",
            "text": "Выбор качественного товара",
            "category": category.pk,
            "image": SimpleUploadedFile("test.png", image.getvalue(), content_type="image/png"),
        },
        format="multipart",
    )
    assert response.status_code == 201
    article_id = response.data["id"]
    client.force_authenticate(None)
    assert client.get("/api/articles/", {"search": "товар"}).data["count"] == 1
    assert (
        client.get("/api/articles/", {"category_id": category.pk, "page_size": 1}).data["count"]
        == 1
    )
    client.force_authenticate(other)
    assert client.delete(f"/api/articles/{article_id}/").status_code == 403
    client.force_authenticate(author)
    assert client.delete(f"/api/articles/{article_id}/").status_code == 204
    assert not Article.objects.filter(pk=article_id).exists()
    assert DeletedArticle.objects.filter(original_id=article_id).exists()
