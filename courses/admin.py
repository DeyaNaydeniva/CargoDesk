from django.contrib import admin
from .models import Customer, Vehicle, Driver, Course


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ['name', 'phone', 'email', 'is_active']
    search_fields = ['name', 'eik', 'email']


@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = ['plate_number', 'vehicle_type', 'trailer_plate', 'is_active']


@admin.register(Driver)
class DriverAdmin(admin.ModelAdmin):
    list_display = ['first_name', 'last_name', 'phone', 'email', 'is_active']
    search_fields = ['first_name', 'last_name', 'phone']


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ['number', 'customer', 'driver', 'vehicle', 'status', 'price', 'currency', 'loading_date']
    list_filter = ['status', 'currency']
    search_fields = ['number', 'customer__name', 'driver__first_name', 'driver__last_name']
    readonly_fields = ['number', 'created_at', 'updated_at']