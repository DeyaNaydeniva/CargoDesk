from django.contrib import admin

from .models import Document


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ('original_name', 'course', 'doc_type', 'size', 'uploaded_by', 'uploaded_at')
    list_filter = ('doc_type', 'uploaded_at')
    search_fields = ('original_name', 'course__number')
    readonly_fields = ('original_name', 'size', 'uploaded_at')
