import logging
from datetime import UTC, datetime, timedelta

import jwt
from django.conf import settings
from django.contrib.auth import authenticate
from django.middleware.csrf import get_token
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import (
    CsrfResponseSerializer,
    ErrorResponseSerializer,
    LoginResponseSerializer,
    LoginSerializer,
    RegistrationSerializer,
    UserResponseSerializer,
)
from .tasks import send_registration_email

logger = logging.getLogger(__name__)
CSRF_HEADER = OpenApiParameter(
    name="X-CSRFToken",
    location=OpenApiParameter.HEADER,
    required=True,
    type=str,
    description="Токен из GET /api/auth/csrf/. Браузер также сохраняет CSRF cookie.",
)


class CsrfView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(
        tags=["Аутентификация"],
        summary="Получить CSRF-токен",
        auth=[],
        responses=CsrfResponseSerializer,
    )
    def get(self, request):
        return Response({"csrfToken": get_token(request)})


@method_decorator(csrf_protect, name="dispatch")
class RegisterView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(
        tags=["Аутентификация"],
        summary="Регистрация",
        auth=[],
        parameters=[CSRF_HEADER],
        request=RegistrationSerializer,
        responses={201: RegistrationSerializer, 400: None, 403: None},
    )
    def post(self, request):
        serializer = RegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        # После сохранения пользователя передаём задачу воркеру через RabbitMQ.
        try:
            send_registration_email.delay(serializer.validated_data["email"])
        except Exception:
            # Учетная запись уже сохранена: не сообщаем клиенту об ошибке регистрации.
            # Недоставленное задание пока не восстанавливается автоматически.
            logger.exception("Не удалось поставить письмо в очередь")
        return Response(serializer.data, status=status.HTTP_201_CREATED)


@method_decorator(csrf_protect, name="dispatch")
class LoginView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(
        tags=["Аутентификация"],
        summary="Вход и получение cookie",
        auth=[],
        parameters=[CSRF_HEADER],
        request=LoginSerializer,
        responses={200: LoginResponseSerializer, 401: ErrorResponseSerializer, 403: None},
        description="После входа браузер сохраняет HttpOnly cookie с JWT автоматически.",
    )
    def post(self, request):
        user = authenticate(
            request, username=request.data.get("username"), password=request.data.get("password")
        )
        if user is None:
            return Response({"detail": "Неверный логин или пароль"}, status=401)
        token = jwt.encode(
            {"sub": str(user.pk), "exp": datetime.now(UTC) + timedelta(hours=1)},
            settings.SECRET_KEY,
            algorithm="HS256",
        )
        response = Response({"id": user.pk, "username": user.username})
        response.set_cookie(
            "access_token",
            token,
            max_age=3600,
            httponly=True,
            secure=settings.JWT_COOKIE_SECURE,
            samesite="Lax",
        )
        return response


@method_decorator(csrf_protect, name="dispatch")
class LogoutView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(
        tags=["Аутентификация"],
        summary="Выйти",
        auth=[],
        parameters=[CSRF_HEADER],
        request=None,
        responses={204: None, 403: None},
    )
    def post(self, request):
        response = Response(status=204)
        response.delete_cookie("access_token", samesite="Lax")
        return response


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=["Аутентификация"],
        summary="Текущий пользователь",
        auth=[{"cookieAuth": []}],
        responses={200: UserResponseSerializer, 403: ErrorResponseSerializer},
    )
    def get(self, request):
        return Response(
            {"id": request.user.pk, "username": request.user.username, "email": request.user.email}
        )
