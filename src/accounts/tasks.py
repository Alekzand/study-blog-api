from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail


@shared_task(autoretry_for=(OSError,), retry_backoff=True, retry_kwargs={"max_retries": 5})
def send_registration_email(email):
    # Воркер забирает адрес из очереди и отправляет письмо отдельно от запроса.
    send_mail(
        "Регистрация в блоге",
        "Вы успешно зарегистрировались!",
        settings.DEFAULT_FROM_EMAIL,
        [email],
    )
