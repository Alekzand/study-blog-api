import jwt
from django.conf import settings
from django.contrib.auth import get_user_model


class JWTAuthenticationMiddleware:
    """Проверяет cookie до передачи запроса в представление."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        token = request.COOKIES.get("access_token")
        if token:
            try:
                payload = jwt.decode(
                    token,
                    settings.SECRET_KEY,
                    algorithms=["HS256"],
                    options={"require": ["exp", "sub"]},
                )
                user = get_user_model().objects.filter(pk=payload["sub"], is_active=True).first()
                if user:
                    request.user = user
            except (jwt.InvalidTokenError, ValueError, TypeError):
                pass
        return self.get_response(request)
