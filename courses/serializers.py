from rest_framework import serializers
from .models import Customer, Vehicle, Driver, Course


class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = ['id', 'name', 'eik', 'phone', 'email', 'is_active']


class VehicleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vehicle
        fields = ['id', 'plate_number', 'vehicle_type', 'trailer_plate', 'is_active']


class DriverSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = Driver
        fields = ['id', 'first_name', 'last_name', 'full_name', 'phone', 'email', 'is_active']

    def get_full_name(self, obj):
        return f'{obj.first_name} {obj.last_name}'


class CourseListSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source='customer.name', read_only=True)
    driver_name = serializers.SerializerMethodField()
    vehicle_plate = serializers.CharField(source='vehicle.plate_number', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Course
        fields = ['id', 'number', 'status', 'status_display', 'customer_name',
                  'driver_name', 'vehicle_plate', 'loading_address',
                  'unloading_address', 'loading_date', 'price', 'currency']

    def get_driver_name(self, obj):
        return f'{obj.driver.first_name} {obj.driver.last_name}'


class CourseDetailSerializer(serializers.ModelSerializer):
    customer = CustomerSerializer(read_only=True)
    customer_id = serializers.PrimaryKeyRelatedField(
        queryset=Customer.objects.all(), source='customer', write_only=True
    )
    driver = DriverSerializer(read_only=True)
    driver_id = serializers.PrimaryKeyRelatedField(
        queryset=Driver.objects.all(), source='driver', write_only=True
    )
    vehicle = VehicleSerializer(read_only=True)
    vehicle_id = serializers.PrimaryKeyRelatedField(
        queryset=Vehicle.objects.all(), source='vehicle', write_only=True
    )
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Course
        fields = ['id', 'number', 'status', 'status_display',
                  'customer', 'customer_id', 'driver', 'driver_id',
                  'vehicle', 'vehicle_id', 'cargo_description', 'cargo_weight',
                  'loading_address', 'loading_date', 'unloading_address',
                  'unloading_date', 'price', 'currency', 'notes',
                  'created_at', 'updated_at']
        read_only_fields = ['id', 'number', 'created_at', 'updated_at']