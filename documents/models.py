import os

from django.db import models

from accounts.models import User
from courses.models import Course


def course_document_path(instance, filename):
    """Файлове се пазят по структура /company/course/<id>/<filename> (виж тех. док. 3.3)."""
    return f'documents/course_{instance.course_id}/{filename}'


class Document(models.Model):
    class Type(models.TextChoices):
        CMR = 'cmr', 'CMR (товарителница)'
        INVOICE = 'invoice', 'Фактура'
        WEIGHT_NOTE = 'weight_note', 'Кантарна бележка'
        PHOTO = 'photo', 'Снимка'
        CONTRACT = 'contract', 'Договор'
        CUSTOMS = 'customs', 'Митнически документ'
        OTHER = 'other', 'Друго'

    course = models.ForeignKey(
        Course, on_delete=models.CASCADE, related_name='documents'
    )
    doc_type = models.CharField(
        max_length=20, choices=Type.choices, default=Type.OTHER
    )
    file = models.FileField(upload_to=course_document_path)
    original_name = models.CharField(max_length=255, blank=True)
    size = models.PositiveIntegerField(default=0)
    uploaded_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Документ'
        verbose_name_plural = 'Документи'
        ordering = ['-uploaded_at']

    def __str__(self):
        return f'{self.get_doc_type_display()} — {self.original_name or self.file.name}'

    def save(self, *args, **kwargs):
        if self.file and not self.original_name:
            self.original_name = os.path.basename(self.file.name)
        if self.file and not self.size:
            try:
                self.size = self.file.size
            except (ValueError, OSError):
                self.size = 0
        super().save(*args, **kwargs)
