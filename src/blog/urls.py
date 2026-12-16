from django.urls import path

from .views import ArticleDetail, ArticleListCreate, CategoryListCreate

urlpatterns = [
    path("categories/", CategoryListCreate.as_view()),
    path("articles/", ArticleListCreate.as_view()),
    path("articles/<int:pk>/", ArticleDetail.as_view()),
]
