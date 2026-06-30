from django.core.mail import EmailMessage
from django.db.models import Count, Sum, Q
from django.http import HttpResponse

from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response

from .models import Customer, Vehicle, Driver, Course
from .serializers import (
    CustomerSerializer, VehicleSerializer,
    DriverSerializer, CourseListSerializer, CourseDetailSerializer
)
from .services import build_order_pdf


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
        qs = Course.objects.select_related('customer', 'driver', 'vehicle').all()
        status_param = self.request.query_params.get('status')
        if status_param:
            qs = qs.filter(status=status_param)
        return qs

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

    @action(detail=True, methods=['get'])
    def order_pdf(self, request, pk=None):
        """Сваля PDF нареждане за шофьора (тех. док. 2.5)."""
        course = self.get_object()
        pdf_bytes = build_order_pdf(course)
        response = HttpResponse(pdf_bytes, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="narejdane-{course.number}.pdf"'
        return response

    @action(detail=True, methods=['post'])
    def email_order(self, request, pk=None):
        """Изпраща нареждането като PDF на имейла на шофьора."""
        course = self.get_object()
        to_email = course.driver.email
        if not to_email:
            return Response(
                {'error': 'Шофьорът няма имейл адрес.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        pdf_bytes = build_order_pdf(course)
        msg = EmailMessage(
            subject=f'Нареждане за транспорт № {course.number}',
            body=(
                f'Здравейте,\n\nПрикачено е нареждане за транспорт № {course.number}.\n'
                f'Маршрут: {course.loading_address} → {course.unloading_address}\n\n'
                f'Поздрави,\nCargoDesk'
            ),
            to=[to_email],
        )
        msg.attach(f'narejdane-{course.number}.pdf', pdf_bytes, 'application/pdf')
        msg.send()
        return Response({'sent_to': to_email})


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def dashboard_stats(request):
    """KPI данни за dashboard (тех. док. endpoint /dashboard/stats/)."""
    courses = Course.objects.all()
    by_status = {row['status']: row['count'] for row in
                 courses.values('status').annotate(count=Count('id'))}

    revenue = courses.filter(
        status__in=[Course.Status.DONE, Course.Status.INVOICED, Course.Status.CLOSED]
    ).aggregate(total=Sum('price'))['total'] or 0

    recent = CourseListSerializer(
        courses.select_related('customer', 'driver', 'vehicle')[:5], many=True
    ).data

    return Response({
        'totals': {
            'courses': courses.count(),
            'active': by_status.get(Course.Status.IN_PROGRESS, 0),
            'done': by_status.get(Course.Status.DONE, 0),
            'drivers': Driver.objects.filter(is_active=True).count(),
            'customers': Customer.objects.filter(is_active=True).count(),
            'vehicles': Vehicle.objects.filter(is_active=True).count(),
        },
        'revenue': float(revenue),
        'by_status': {s: by_status.get(s, 0) for s, _ in Course.Status.choices},
        'recent_courses': recent,
    })
