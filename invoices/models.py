from datetime import timedelta
from decimal import Decimal

from django.db import models
from django.utils import timezone

from accounts.models import User
from courses.models import Course


class Invoice(models.Model):
    class Status(models.TextChoices):
        DRAFT = 'draft', 'Чернова'
        ISSUED = 'issued', 'Издадена'
        PAID = 'paid', 'Платена'

    # One invoice per course (guards against double invoicing).
    course = models.OneToOneField(
        Course, on_delete=models.PROTECT, related_name='invoice'
    )

    # Sequential, gap-free number per ЗДДС (10 digits, e.g. 0000000001).
    number = models.CharField(max_length=20, blank=True, unique=True)

    # Immutable snapshot of the buyer at the moment of issuing.
    buyer_name = models.CharField(max_length=200)
    buyer_eik = models.CharField(max_length=20, blank=True)
    buyer_vat = models.CharField(max_length=20, blank=True)
    buyer_address = models.TextField(blank=True)

    # Service / route description.
    description = models.CharField(max_length=255)
    route_from = models.TextField(blank=True)
    route_to = models.TextField(blank=True)

    # Amounts.
    net_amount = models.DecimalField(max_digits=12, decimal_places=2)
    vat_rate = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal('20.00'))
    vat_amount = models.DecimalField(max_digits=12, decimal_places=2)
    gross_amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=3, default='EUR')

    # Meta.
    issue_date = models.DateField(default=timezone.localdate)
    due_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ISSUED)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Фактура'
        verbose_name_plural = 'Фактури'
        ordering = ['-number']

    def __str__(self):
        return f'Фактура {self.number} — {self.buyer_name}'

    def save(self, *args, **kwargs):
        if not self.number:
            self.number = self._next_number()
        if not self.due_date:
            self.due_date = self.issue_date + timedelta(days=14)
        super().save(*args, **kwargs)

    @staticmethod
    def _next_number():
        last = Invoice.objects.order_by('-number').first()
        seq = (int(last.number) + 1) if last and last.number.isdigit() else 1
        return f'{seq:010d}'
