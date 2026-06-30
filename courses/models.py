from django.db import models
from accounts.models import User


class Customer(models.Model):
    name = models.CharField(max_length=200)
    eik = models.CharField(max_length=20, blank=True)
    vat_number = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Клиент'
        verbose_name_plural = 'Клиенти'

    def __str__(self):
        return self.name


class Vehicle(models.Model):
    plate_number = models.CharField(max_length=20)
    vehicle_type = models.CharField(max_length=50, blank=True)
    trailer_plate = models.CharField(max_length=20, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Превозно средство'
        verbose_name_plural = 'Превозни средства'

    def __str__(self):
        return self.plate_number


class Driver(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Шофьор'
        verbose_name_plural = 'Шофьори'

    def __str__(self):
        return f'{self.first_name} {self.last_name}'


class Course(models.Model):
    class Status(models.TextChoices):
        NEW = 'new', 'Нов'
        IN_PROGRESS = 'in_progress', 'В процес'
        DONE = 'done', 'Изпълнен'
        INVOICED = 'invoiced', 'Фактуриран'
        CLOSED = 'closed', 'Приключен'

    number = models.CharField(max_length=20, blank=True)
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name='courses')
    driver = models.ForeignKey(Driver, on_delete=models.PROTECT, related_name='courses')
    vehicle = models.ForeignKey(Vehicle, on_delete=models.PROTECT, related_name='courses')
    cargo_description = models.TextField()
    cargo_weight = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    loading_address = models.TextField()
    loading_date = models.DateTimeField()
    unloading_address = models.TextField()
    unloading_date = models.DateTimeField(null=True, blank=True)
    price = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=3, default='EUR')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.NEW)
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Курс'
        verbose_name_plural = 'Курсове'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.number} — {self.customer}'

    def save(self, *args, **kwargs):
        if not self.number:
            self.number = self._next_number()
        super().save(*args, **kwargs)

    @staticmethod
    def _next_number():
        """Връща следващия номер `YYYY-NNNN`, гап-фрий за текущата година.

        Разглежда само номера в строгия формат `YYYY-<число>`, за да не се
        повлияе от ръчни/демо номера (напр. `2026-DEMO01`)."""
        from django.utils import timezone
        year = timezone.now().year
        prefix = f'{year}-'
        max_seq = 0
        for number in Course.objects.filter(
            number__startswith=prefix
        ).values_list('number', flat=True):
            suffix = number[len(prefix):]
            if suffix.isdigit():
                max_seq = max(max_seq, int(suffix))
        return f'{year}-{max_seq + 1:04d}'
