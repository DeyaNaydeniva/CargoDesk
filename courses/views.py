from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Customer, Vehicle, Driver, Course
from .serializers import (
    CustomerSerializer, VehicleSerializer,
    DriverSerializer, CourseListSerializer, CourseDetailSerializer
)


class CustomerViewSet(viewsets.ModelViewSet):
    serializer_class = CustomerSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Customer.objects.filter(is_active=True)


class VehicleViewSet(viewsets.ModelViewSet):
    serializer_class = VehicleSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Vehicle.objects.filter(is_active=True)


class DriverViewSet(viewsets.ModelViewSet):
    serializer_class = DriverSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Driver.objects.filter(is_active=True)


class CourseViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Course.objects.select_related(
            'customer', 'driver', 'vehicle'
        ).all()

    def get_serializer_class(self):
        if self.action == 'list':
            return CourseListSerializer
        return CourseDetailSerializer

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=True, methods=['post'])
    def change_status(self, request, pk=None):
        course = self.get_object()
        new_status = request.data.get('status')
        if new_status not in dict(Course.Status.choices):
            return Response(
                {'error': 'Невалиден статус'},
                status=status.HTTP_400_BAD_REQUEST
            )
        course.status = new_status
        course.save()
        return Response(CourseDetailSerializer(course).data)