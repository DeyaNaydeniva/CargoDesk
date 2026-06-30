from rest_framework import serializers

from .models import Document

# Допустими формати и размер по тех. документация (раздел 2.3).
ALLOWED_EXTENSIONS = {'pdf', 'jpg', 'jpeg', 'png', 'tiff', 'tif'}
MAX_SIZE = 20 * 1024 * 1024  # 20 MB


class DocumentSerializer(serializers.ModelSerializer):
    doc_type_display = serializers.CharField(source='get_doc_type_display', read_only=True)
    file_url = serializers.SerializerMethodField()
    uploaded_by_name = serializers.SerializerMethodField()

    class Meta:
        model = Document
        fields = [
            'id', 'course', 'doc_type', 'doc_type_display',
            'file', 'file_url', 'original_name', 'size',
            'uploaded_by', 'uploaded_by_name', 'uploaded_at',
        ]
        read_only_fields = ['id', 'original_name', 'size', 'uploaded_by', 'uploaded_at']

    def get_file_url(self, obj):
        if not obj.file:
            return None
        request = self.context.get('request')
        url = obj.file.url
        return request.build_absolute_uri(url) if request else url

    def get_uploaded_by_name(self, obj):
        if not obj.uploaded_by:
            return None
        return obj.uploaded_by.get_full_name() or obj.uploaded_by.username

    def validate_file(self, value):
        ext = value.name.rsplit('.', 1)[-1].lower() if '.' in value.name else ''
        if ext not in ALLOWED_EXTENSIONS:
            raise serializers.ValidationError(
                'Неподдържан формат. Разрешени: PDF, JPG, PNG, TIFF.'
            )
        if value.size > MAX_SIZE:
            raise serializers.ValidationError('Файлът надвишава 20 MB.')
        return value
