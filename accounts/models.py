from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = 'admin', 'Администратор'
        DISPATCHER = 'dispatcher', 'Диспечер'
        ACCOUNTANT = 'accountant', 'Счетоводител'
        DRIVER = 'driver', 'Шофьор'

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.DISPATCHER
    )
    phone = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return f'{self.get_full_name() or self.username} ({self.get_role_display()})'