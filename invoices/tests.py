from decimal import Decimal

from django.core.exceptions import ValidationError
from django.utils import timezone

from rest_framework.test import APITestCase

from accounts.models import User
from courses.models import Customer, Vehicle, Driver, Course
from invoices.models import Invoice
from invoices.services import generate_invoice_for_course, build_invoice_pdf


class InvoiceTestBase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='acc', password='pass12345', role=User.Role.ACCOUNTANT,
        )
        self.client.force_authenticate(self.user)
        self.customer = Customer.objects.create(
            name='Клиент ЕООД', eik='999', vat_number='BG999',
            address='София', email='buyer@x.bg',
        )
        self.vehicle = Vehicle.objects.create(plate_number='PB1111AA')
        self.driver = Driver.objects.create(first_name='Стоян', last_name='Колев', phone='+359')

    def make_course(self, status=Course.Status.DONE, price='1000.00'):
        return Course.objects.create(
            customer=self.customer, driver=self.driver, vehicle=self.vehicle,
            cargo_description='Стока', loading_address='София',
            loading_date=timezone.now(), unloading_address='Виена',
            price=price, currency='EUR', status=status,
        )


class InvoiceServiceTests(InvoiceTestBase):
    def test_vat_calculation(self):
        course = self.make_course(price='1000.00')
        invoice = generate_invoice_for_course(course, self.user)
        self.assertEqual(invoice.net_amount, Decimal('1000.00'))
        self.assertEqual(invoice.vat_amount, Decimal('200.00'))
        self.assertEqual(invoice.gross_amount, Decimal('1200.00'))

    def test_status_moves_to_invoiced(self):
        course = self.make_course()
        generate_invoice_for_course(course, self.user)
        course.refresh_from_db()
        self.assertEqual(course.status, Course.Status.INVOICED)

    def test_sequential_numbering(self):
        c1 = self.make_course()
        c2 = self.make_course()
        i1 = generate_invoice_for_course(c1, self.user)
        i2 = generate_invoice_for_course(c2, self.user)
        self.assertEqual(len(i1.number), 10)
        self.assertEqual(int(i2.number), int(i1.number) + 1)

    def test_cannot_invoice_non_done_course(self):
        course = self.make_course(status=Course.Status.NEW)
        with self.assertRaises(ValidationError):
            generate_invoice_for_course(course, self.user)

    def test_cannot_double_invoice(self):
        course = self.make_course()
        generate_invoice_for_course(course, self.user)
        with self.assertRaises(ValidationError):
            generate_invoice_for_course(course, self.user)

    def test_buyer_snapshot(self):
        course = self.make_course()
        invoice = generate_invoice_for_course(course, self.user)
        self.assertEqual(invoice.buyer_name, self.customer.name)
        self.assertEqual(invoice.buyer_vat, self.customer.vat_number)

    def test_pdf_render(self):
        course = self.make_course()
        invoice = generate_invoice_for_course(course, self.user)
        pdf = build_invoice_pdf(invoice)
        self.assertTrue(pdf.startswith(b'%PDF'))


class InvoiceApiTests(InvoiceTestBase):
    def test_generate_endpoint(self):
        course = self.make_course()
        resp = self.client.post('/api/v1/invoices/generate/', {'course_id': course.id}, format='json')
        self.assertEqual(resp.status_code, 201, resp.content)
        self.assertEqual(resp.data['gross_amount'], '1200.00')

    def test_generate_rejects_new_course(self):
        course = self.make_course(status=Course.Status.NEW)
        resp = self.client.post('/api/v1/invoices/generate/', {'course_id': course.id}, format='json')
        self.assertEqual(resp.status_code, 400)

    def test_generate_missing_course(self):
        resp = self.client.post('/api/v1/invoices/generate/', {'course_id': 999999}, format='json')
        self.assertEqual(resp.status_code, 404)

    def test_pdf_endpoint(self):
        course = self.make_course()
        invoice = generate_invoice_for_course(course, self.user)
        resp = self.client.get(f'/api/v1/invoices/{invoice.id}/pdf/')
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp['Content-Type'], 'application/pdf')

    def test_email_endpoint(self):
        from django.core import mail
        course = self.make_course()
        invoice = generate_invoice_for_course(course, self.user)
        resp = self.client.post(f'/api/v1/invoices/{invoice.id}/email/')
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn(self.customer.email, mail.outbox[0].to)

    def test_list_paginated(self):
        course = self.make_course()
        generate_invoice_for_course(course, self.user)
        resp = self.client.get('/api/v1/invoices/')
        self.assertEqual(resp.status_code, 200)
        self.assertIn('results', resp.data)
