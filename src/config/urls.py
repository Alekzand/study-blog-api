from django.contrib import admin
from django.urls import include, path
from django.views.generic import TemplateView

urlpatterns = [
    path("", TemplateView.as_view(template_name="auth_demo.html")),
    path("admin/", admin.site.urls),
    path("api/auth/", include("accounts.urls")),
]
