"""Попълва базата с демонстрационни данни за бърз преглед и тестване.

Употреба:
    python manage.py seed_demo            # създава демо данни (idempotent)
    python manage.py seed_demo --reset    # първо изтрива съществуващите демо данни
"""
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from accounts.models import User
from courses.models import Customer, Vehicle, Driver, Course
from documents.models import Document
from invoices.models import Invoice


class Command(BaseCommand):
    help = 'Създава демонстрационни данни (клиенти, шофьори, превозни средства, курсове).'

    def add_arguments(self, parser):
        parser.add_argument('--reset', action='store_true', help='Изтрий демо данните преди създаване.')

    def handle(self, *args, **options):
        if options['reset']:
            # Редът е важен: документи и фактури реферират курсове (Invoice.course е PROTECT).
            Document.objects.all().delete()
            Invoice.objects.all().delete()
            Course.objects.all().delete()
            Customer.objects.all().delete()
            Driver.objects.all().delete()
            Vehicle.objects.all().delete()
            self.stdout.write(self.style.WARNING('Изтрити съществуващи фактури/документи/курсове/клиенти/шофьори/ПС.'))

        # --- Демо потребители за всяка роля ---
        users = {
            'admin': User.Role.ADMIN,
            'dispatcher': User.Role.DISPATCHER,
            'accountant': User.Role.ACCOUNTANT,
        }
        for username, role in users.items():
            user, created = User.objects.get_or_create(
                username=username,
                defaults={'role': role, 'email': f'{username}@cargodesk.bg'},
            )
            if created:
                user.set_password('demo1234')
                if username == 'admin':
                    user.is_staff = True
                    user.is_superuser = True
                user.save()
                self.stdout.write(f'  + потребител {username} / demo1234 ({role})')

        dispatcher = User.objects.filter(role=User.Role.DISPATCHER).first()

        # --- Клиенти ---
        customers_data = [
            dict(name='Логистик Експрес ООД', eik='121000111', vat_number='BG121000111',
                 address='гр. София, ул. Индустриална 5', phone='+359888100100', email='office@logexpress.bg'),
            dict(name='Балкан Карго АД', eik='131222333', vat_number='BG131222333',
                 address='гр. Пловдив, бул. Кукленско шосе 12', phone='+359888200200', email='info@balkancargo.bg'),
            dict(name='Евро Транс ЕООД', eik='201333444', vat_number='BG201333444',
                 address='гр. Варна, ул. Девня 8', phone='+359888300300', email='dispatch@eurotrans.bg'),
        ]
        customers = [Customer.objects.get_or_create(name=c['name'], defaults=c)[0] for c in customers_data]

        # --- Превозни средства ---
        vehicles_data = [
            dict(plate_number='CB 1234 KH', vehicle_type='Влекач', trailer_plate='CB 5678 EE'),
            dict(plate_number='PB 4455 MM', vehicle_type='Бордови камион', trailer_plate=''),
            dict(plate_number='B 9090 PA', vehicle_type='Хладилен', trailer_plate='B 9091 PB'),
        ]
        vehicles = [Vehicle.objects.get_or_create(plate_number=v['plate_number'], defaults=v)[0] for v in vehicles_data]

        # --- Шофьори ---
        drivers_data = [
            dict(first_name='Георги', last_name='Иванов', phone='+359877111111', email='g.ivanov@cargodesk.bg'),
            dict(first_name='Петър', last_name='Колев', phone='+359877222222', email='p.kolev@cargodesk.bg'),
            dict(first_name='Стоян', last_name='Димитров', phone='+359877333333', email='s.dimitrov@cargodesk.bg'),
        ]
        drivers = []
        for d in drivers_data:
            obj, _ = Driver.objects.get_or_create(
                first_name=d['first_name'], last_name=d['last_name'], defaults=d
            )
            drivers.append(obj)

        # --- Курсове в различни статуси ---
        now = timezone.now()
        course_specs = [
            ('София → Мюнхен', 'Палетизирани стоки, 18 т', 18000, 'София, Складова база 5',
             'Мюнхен, Logistikzentrum Nord', 3200, Course.Status.NEW, 0),
            ('Пловдив → Виена', 'Текстил, 12 т', 12000, 'Пловдив, Тракия',
             'Виена, Hafen Freudenau', 2450, Course.Status.IN_PROGRESS, 1),
            ('Варна → Букурещ', 'Хранителни стоки (хладилен)', 9000, 'Варна, Пристанище',
             'Букурещ, Depozit Vest', 1100, Course.Status.DONE, 2),
            ('София → Солун', 'Машинни части', 6500, 'София, Гара Искър',
             'Солун, Industrial Area', 1350, Course.Status.IN_PROGRESS, 0),
            ('Пловдив → Будапеща', 'Керамика, чупливо', 15000, 'Пловдив, Северна индустриална',
             'Будапеща, Logisztikai Park', 2800, Course.Status.NEW, 1),
        ]
        created_courses = 0
        for i, (route, cargo, weight, load, unload, price, st, idx) in enumerate(course_specs):
            number = f'{now.year}-DEMO{i + 1:02d}'
            if Course.objects.filter(number=number).exists():
                continue
            Course.objects.create(
                number=number,
                customer=customers[idx % len(customers)],
                driver=drivers[idx % len(drivers)],
                vehicle=vehicles[idx % len(vehicles)],
                cargo_description=cargo,
                cargo_weight=weight,
                loading_address=load,
                loading_date=now + timedelta(days=i),
                unloading_address=unload,
                unloading_date=now + timedelta(days=i + 2),
                price=price,
                currency='EUR',
                status=st,
                notes=f'Демо курс: {route}',
                created_by=dispatcher,
            )
            created_courses += 1

        self.stdout.write(self.style.SUCCESS(
            f'Готово: {Customer.objects.count()} клиента, {Driver.objects.count()} шофьора, '
            f'{Vehicle.objects.count()} ПС, +{created_courses} нови демо курса '
            f'(общо {Course.objects.count()}).'
        ))
