from django.conf import settings
from django.db import models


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
