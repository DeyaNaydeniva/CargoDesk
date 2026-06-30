from rest_framework import serializers
from .models import Invoice


class InvoiceSerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    course_number = serializers.CharField(source='course.number', read_only=True)

    class Meta:
        model = Invoice
        fields = [
            'id', 'number', 'course', 'course_number',
            'buyer_name', 'buyer_eik', 'buyer_vat', 'buyer_address',
            'description', 'route_from', 'route_to',
            'net_amount', 'vat_rate', 'vat_amount', 'gross_amount', 'currency',
            'issue_date', 'due_date', 'status', 'status_display', 'created_at',
        ]
        read_only_fields = fields
