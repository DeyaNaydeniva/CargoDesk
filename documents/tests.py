from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone

from rest_framework.test import APITestCase

from accounts.models import User
from courses.models import Customer, Vehicle, Driver, Course
from documents.models import Document


class DocumentTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='disp', password='pass12345', role=User.Role.DISPATCHER,
        )
        self.client.force_authenticate(self.user)
        customer = Customer.objects.create(name='Клиент', eik='1')
        vehicle = Vehicle.objects.create(plate_number='CB1AA')
        driver = Driver.objects.create(first_name='И', last_name='П', phone='1')
        self.course = Course.objects.create(
            customer=customer, driver=driver, vehicle=vehicle,
            cargo_description='c', loading_address='a', loading_date=timezone.now(),
            unloading_address='b', price='100.00',
        )

    def _pdf(self, name='cmr.pdf'):
        return SimpleUploadedFile(name, b'%PDF-1.4 fake', content_type='application/pdf')

    def test_upload_document(self):
        resp = self.client.post('/api/v1/documents/', {
            'course': self.course.id,
            'doc_type': 'cmr',
            'file': self._pdf(),
        }, format='multipart')
        self.assertEqual(resp.status_code, 201, resp.content)
        self.assertEqual(resp.data['doc_type'], 'cmr')
        self.assertEqual(resp.data['original_name'], 'cmr.pdf')
        self.assertGreater(resp.data['size'], 0)
        self.assertEqual(resp.data['uploaded_by'], self.user.id)

    def test_rejects_bad_extension(self):
        bad = SimpleUploadedFile('virus.exe', b'MZ', content_type='application/octet-stream')
        resp = self.client.post('/api/v1/documents/', {
            'course': self.course.id, 'doc_type': 'other', 'file': bad,
        }, format='multipart')
        self.assertEqual(resp.status_code, 400)

    def test_filter_by_course(self):
        Document.objects.create(course=self.course, doc_type='cmr', file=self._pdf())
        resp = self.client.get(f'/api/v1/documents/?course={self.course.id}')
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.data['count'], 1)

    def test_requires_auth(self):
        self.client.force_authenticate(None)
        resp = self.client.get('/api/v1/documents/')
        self.assertEqual(resp.status_code, 401)

    def tearDown(self):
        # Изчисти качените файлове от media по време на тестовете.
        for doc in Document.objects.all():
            doc.file.delete(save=False)
