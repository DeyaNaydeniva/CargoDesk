from rest_framework import serializers
from .models import Driver


class DriverSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = Driver
        fields = ['id', 'first_name', 'last_name', 'full_name',
                  'phone', 'email', 'is_active']

    def get_full_name(self, obj):
        return f'{obj.first_name} {obj.last_name}'