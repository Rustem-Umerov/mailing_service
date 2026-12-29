from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class Recipient(models.Model):
    """
    Модель 'Получатель рассылки'. Описывает объект, которому будут отправляться рассылки.
    """

    email = models.EmailField(verbose_name="Email")
    full_name = models.CharField(max_length=250, verbose_name="Ф. И. О.", blank=True)
    comment = models.TextField(verbose_name="Комментарий", blank=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="recipients",
        verbose_name="Владелец",
    )

    class Meta:
        verbose_name = "Получатель"
        verbose_name_plural = "Получатели"
        constraints = [
            models.UniqueConstraint(
                fields=["owner", "email"],
                name="unique_recipient_email_per_owner",
            ),
        ]


class Message(models.Model):
    """
    Модель 'Сообщение'. Описывает объект сообщения.
    """

    subject = models.CharField(max_length=250, verbose_name="Тема письма")
    body = models.TextField(verbose_name="Текст письма")
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="messages",
        verbose_name="Владелец",
    )

    class Meta:
        verbose_name = "Сообщение"
        verbose_name_plural = "Сообщения"


class Mailing(models.Model):
    """
    Модель 'Рассылка'. Определяет, кому и в какой период отправлять конкретное сообщение.
    """

    class Status(models.TextChoices):
        CREATED = "created", "Создана"
        STARTED = "started", "Запущена"
        COMPLETED = "completed", "Завершена"

    start_time = models.DateTimeField(verbose_name="Дата и время начала")
    end_time = models.DateTimeField(verbose_name="Дата и время окончания")
    message = models.ForeignKey(
        Message,
        on_delete=models.CASCADE,
        related_name="mailings",
        verbose_name="Сообщение",
    )
    recipients = models.ManyToManyField(
        Recipient, related_name="mailings", verbose_name="Получатели"
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="mailings",
        verbose_name="Владелец",
    )
    is_active = models.BooleanField(default=True, verbose_name="Активна")

    class Meta:
        verbose_name = "Рассылка"
        verbose_name_plural = "Рассылки"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(start_time__lt=models.F("end_time")),
                name="mailing_start_before_end",
            ),
        ]

    def clean(self) -> None:
        """
        Проверяет корректность времени начала и окончания рассылки.
        """

        super().clean()

        if self.start_time and self.start_time < timezone.now():
            raise ValidationError(
                {"start_time": "Дата и время начала не могут быть в прошлом."}
            )

        if self.start_time and self.end_time and self.start_time >= self.end_time:
            raise ValidationError(
                {"end_time": "Дата окончания должна быть позже даты начала."}
            )

    @property
    def status(self) -> str:
        """
        Динамически определяет статус рассылки.

        :return: Актуальный статус.
        """

        now = timezone.now()

        if now < self.start_time:
            return self.Status.CREATED

        if now < self.end_time:
            return self.Status.STARTED

        return self.Status.COMPLETED


class MailingAttempt(models.Model):
    """
    Модель 'Попытка рассылки'. Регистрирует попытку отправки письма
    конкретному получателю в рамках определённой рассылки.
    """

    class Status(models.TextChoices):
        SUCCESS = "success", "Успешно"
        FAILED = "failed", "Не успешно"

    attempt_time = models.DateTimeField(
        default=timezone.now, verbose_name="Дата и время попытки"
    )
    status = models.CharField(
        max_length=10, choices=Status.choices, verbose_name="Статус"
    )
    server_response = models.TextField(
        blank=True, verbose_name="Ответ почтового сервера"
    )
    mailing = models.ForeignKey(
        Mailing,
        on_delete=models.CASCADE,
        related_name="attempts",
        verbose_name="Рассылка",
    )
    recipient = models.ForeignKey(
        Recipient,
        on_delete=models.CASCADE,
        related_name="mailing_attempts",
        verbose_name="Получатель",
    )

    class Meta:
        verbose_name = "Попытка отправки письма"
        verbose_name_plural = "Попытки отправки писем"
