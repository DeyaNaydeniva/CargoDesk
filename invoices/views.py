from django.core.exceptions import ValidationError
from django.core.mail import EmailMessage
from django.http import HttpResponse

from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response

from courses.models import Course
from .models import Invoice
from .serializers import InvoiceSerializer
from .services import generate_invoice_for_course, build_invoice_pdf


class InvoiceViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = InvoiceSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Invoice.objects.select_related('course', 'course__customer').all()

    @action(detail=False, methods=['post'])
    def generate(self, request):
        course_id = request.data.get('course_id')
        try:
            course = Course.objects.get(pk=course_id)
        except Course.DoesNotExist:
            return Response({'error': 'Курсът не е намерен.'}, status=status.HTTP_404_NOT_FOUND)

        try:
            invoice = generate_invoice_for_course(course, request.user)
        except ValidationError as exc:
            return Response({'error': exc.messages[0]}, status=status.HTTP_400_BAD_REQUEST)

        return Response(InvoiceSerializer(invoice).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['get'])
    def pdf(self, request, pk=None):
        invoice = self.get_object()
        pdf_bytes = build_invoice_pdf(invoice)
        response = HttpResponse(pdf_bytes, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="faktura-{invoice.number}.pdf"'
        return response

    @action(detail=True, methods=['post'])
    def email(self, request, pk=None):
        invoice = self.get_object()
        to_email = invoice.course.customer.email
        if not to_email:
            return Response(
                {'error': 'Клиентът няма имейл адрес.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        pdf_bytes = build_invoice_pdf(invoice)
        msg = EmailMessage(
            subject=f'Фактура № {invoice.number}',
            body=(
                f'Здравейте,\n\nПрикачена е фактура № {invoice.number} '
                f'на стойност {invoice.gross_amount} {invoice.currency}.\n\n'
                f'Поздрави,\nCargoDesk'
            ),
            to=[to_email],
        )
        msg.attach(f'faktura-{invoice.number}.pdf', pdf_bytes, 'application/pdf')
        msg.send()
        return Response({'sent_to': to_email})
