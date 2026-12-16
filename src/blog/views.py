from django.contrib.postgres.search import SearchQuery, SearchVector
from django.db import transaction
from rest_framework import generics, permissions
from rest_framework.exceptions import ValidationError
from rest_framework.pagination import PageNumberPagination

from .models import Article, Category, DeletedArticle
from .serializers import ArticleSerializer, CategorySerializer


class Pagination(PageNumberPagination):
    page_size = 10
    page_query_param = "page_number"
    page_size_query_param = "page_size"
    max_page_size = 100


class CategoryListCreate(generics.ListCreateAPIView):
    queryset = Category.objects.all().order_by("name")
    serializer_class = CategorySerializer

    def get_permissions(self):
        return [
            permissions.AllowAny()
            if self.request.method == "GET"
            else permissions.IsAuthenticated()
        ]


class ArticleListCreate(generics.ListCreateAPIView):
    serializer_class = ArticleSerializer
    pagination_class = Pagination

    def get_permissions(self):
        return [
            permissions.AllowAny()
            if self.request.method == "GET"
            else permissions.IsAuthenticated()
        ]

    def get_queryset(self):
        articles = Article.objects.select_related("category", "author").order_by(
            "-created_at", "-id"
        )
        category = self.request.query_params.get("category_id")
        if category:
            if not category.isdigit():
                raise ValidationError({"category_id": "Укажите числовой идентификатор."})
            articles = articles.filter(category_id=category)
        search = self.request.query_params.get("search")
        if search:
            # Поиск выполняет PostgreSQL, а не Python: учитываются формы русских слов.
            articles = articles.annotate(
                search_vector=SearchVector("title", "text", config="russian")
            ).filter(search_vector=SearchQuery(search, config="russian"))
        return articles

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)


class IsAuthorOrReadOnly(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        return (
            request.method in permissions.SAFE_METHODS
            or obj.author_id == request.user.id
            or request.user.is_staff
        )


class ArticleDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Article.objects.select_related("author", "category")
    serializer_class = ArticleSerializer
    permission_classes = [IsAuthorOrReadOnly]

    @transaction.atomic
    def perform_destroy(self, instance):
        # Перенос и удаление происходят вместе: при ошибке база отменит оба действия.
        DeletedArticle.objects.create(
            original_id=instance.id,
            title=instance.title,
            text=instance.text,
            category=instance.category,
            author=instance.author,
            image=instance.image.name,
            created_at=instance.created_at,
            updated_at=instance.updated_at,
        )
        instance.delete()
