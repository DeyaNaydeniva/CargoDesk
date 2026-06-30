from django.contrib import admin
from .models import Invoice


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ('number', 'buyer_name', 'net_amount', 'vat_amount', 'gross_amount', 'currency', 'status', 'issue_date')
    list_filter = ('status', 'issue_date', 'currency')
    search_fields = ('number', 'buyer_name', 'buyer_eik')
    readonly_fields = ('number', 'created_at')
