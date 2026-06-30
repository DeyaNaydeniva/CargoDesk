from django.utils import timezone

from rest_framework.test import APITestCase

from accounts.models import User
from courses.models import Customer, Vehicle, Driver, Course
from courses.services import build_order_pdf


class CourseTestBase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='disp', password='pass12345', role=User.Role.DISPATCHER,
        )
        self.client.force_authenticate(self.user)
        self.customer = Customer.objects.create(name='Тест Клиент ООД', eik='123', email='c@x.bg')
        self.vehicle = Vehicle.objects.create(plate_number='CB1234XX')
        self.driver = Driver.objects.create(
            first_name='Иван', last_name='Петров', phone='+359', email='d@x.bg',
        )

    def make_course(self, status=Course.Status.NEW, price='500.00'):
        return Course.objects.create(
            customer=self.customer, driver=self.driver, vehicle=self.vehicle,
            cargo_description='Палети', loading_address='София',
            loading_date=timezone.now(), unloading_address='Виена',
            price=price, currency='EUR', status=status,
        )


class CourseNumberTests(CourseTestBase):
    def test_auto_number_sequential(self):
        c1 = self.make_course()
        c2 = self.make_course()
        year = timezone.now().year
        self.assertTrue(c1.number.startswith(str(year)))
        self.assertNotEqual(c1.number, c2.number)
        self.assertGreater(int(c2.number.split('-')[1]), int(c1.number.split('-')[1]))

    def test_non_numeric_numbers_do_not_poison_sequence(self):
        # Демо/ръчни номера (напр. 2026-DEMO01) не трябва да чупят генератора:
        # числовата серия продължава и не се връща на 0001 (което би дало дубликат).
        year = timezone.now().year
        c1 = self.make_course()
        seq1 = int(c1.number.split('-')[1])
        Course.objects.create(
            number=f'{year}-DEMO99', customer=self.customer, driver=self.driver,
            vehicle=self.vehicle, cargo_description='x', loading_address='a',
            loading_date=timezone.now(), unloading_address='b', price='1.00',
        )
        c2 = self.make_course()
        self.assertEqual(int(c2.number.split('-')[1]), seq1 + 1)


class CourseApiTests(CourseTestBase):
    def test_requires_auth(self):
        self.client.force_authenticate(None)
        resp = self.client.get('/api/v1/courses/')
        self.assertEqual(resp.status_code, 401)

    def test_create_course(self):
        payload = {
            'customer_id': self.customer.id,
            'driver_id': self.driver.id,
            'vehicle_id': self.vehicle.id,
            'cargo_description': 'Стока',
            'loading_address': 'София',
            'loading_date': timezone.now().isoformat(),
            'unloading_address': 'Букурещ',
            'price': '750.00',
        }
        resp = self.client.post('/api/v1/courses/', payload, format='json')
        self.assertEqual(resp.status_code, 201, resp.content)
        self.assertEqual(resp.data['status'], 'new')
        self.assertTrue(resp.data['number'])

    def test_list_is_paginated(self):
        self.make_course()
        resp = self.client.get('/api/v1/courses/')
        self.assertEqual(resp.status_code, 200)
        self.assertIn('results', resp.data)
        self.assertGreaterEqual(resp.data['count'], 1)

    def test_change_status(self):
        course = self.make_course()
        resp = self.client.post(
            f'/api/v1/courses/{course.id}/change_status/',
            {'status': 'in_progress'}, format='json',
        )
        self.assertEqual(resp.status_code, 200)
        course.refresh_from_db()
        self.assertEqual(course.status, 'in_progress')

    def test_change_status_rejects_invalid(self):
        course = self.make_course()
        resp = self.client.post(
            f'/api/v1/courses/{course.id}/change_status/',
            {'status': 'bogus'}, format='json',
        )
        self.assertEqual(resp.status_code, 400)

    def test_filter_by_status(self):
        self.make_course(status=Course.Status.NEW)
        self.make_course(status=Course.Status.DONE)
        resp = self.client.get('/api/v1/courses/?status=done')
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(all(c['status'] == 'done' for c in resp.data['results']))


class OrderPdfTests(CourseTestBase):
    def test_build_order_pdf_bytes(self):
        course = self.make_course()
        pdf = build_order_pdf(course)
        self.assertTrue(pdf.startswith(b'%PDF'))
        self.assertGreater(len(pdf), 1000)

    def test_order_pdf_endpoint(self):
        course = self.make_course()
        resp = self.client.get(f'/api/v1/courses/{course.id}/order_pdf/')
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp['Content-Type'], 'application/pdf')

    def test_email_order(self):
        from django.core import mail
        course = self.make_course()
        resp = self.client.post(f'/api/v1/courses/{course.id}/email_order/')
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn(self.driver.email, mail.outbox[0].to)

    def test_email_order_without_driver_email(self):
        self.driver.email = ''
        self.driver.save()
        course = self.make_course()
        resp = self.client.post(f'/api/v1/courses/{course.id}/email_order/')
        self.assertEqual(resp.status_code, 400)


class DashboardTests(CourseTestBase):
    def test_dashboard_stats(self):
        self.make_course(status=Course.Status.IN_PROGRESS)
        self.make_course(status=Course.Status.DONE, price='1000.00')
        resp = self.client.get('/api/v1/dashboard/stats/')
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.data['totals']['courses'], 2)
        self.assertEqual(resp.data['totals']['active'], 1)
        self.assertEqual(resp.data['revenue'], 1000.0)
        self.assertIn('by_status', resp.data)
