from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from accounts.models import User, Zone
from schedules.models import Assignment, CollectionSchedule


class Command(BaseCommand):
    help = 'Seeds Pangani zones, demo accounts (Admin, Collector, Resident), and multiple collection schedules'

    def handle(self, *args, **options):
        zones_data = [
            ('Zone A - Pangani Shopping Centre & Juja Rd', 'Apartments and businesses along Juja Road & Pangani Centre'),
            ('Zone B - Chai Road & Fairview Road', 'Residential flats and courts along Chai & Fairview Roads'),
            ('Zone C - Muratina Street & Hombe Road', 'High-density residential blocks near Muratina Street'),
            ('Zone D - Pangani Girls & Northview Road', 'Estates bordering Northview Road and Pangani Girls'),
        ]

        zones = {}
        for name, desc in zones_data:
            zone, _ = Zone.objects.get_or_create(name=name, defaults={'description': desc})
            zones[name] = zone

        # 1. Taka Safi Administrator
        admin_user, created = User.objects.get_or_create(
            username='admin_takasafi',
            defaults={
                'email': 'admin@takasafi-pangani.co.ke',
                'first_name': 'Daniel',
                'last_name': 'Mutinda',
                'phone_number': '0712000001',
                'role': User.Role.ADMIN,
                'is_staff': True,
                'is_superuser': True,
            },
        )
        if created:
            admin_user.set_password('Admin@2026')
            admin_user.save()

        # 2. Taka Safi Collector
        collector_user, created = User.objects.get_or_create(
            username='collector_john',
            defaults={
                'email': 'john.collector@takasafi-pangani.co.ke',
                'first_name': 'John',
                'last_name': 'Kamau',
                'phone_number': '0712000002',
                'role': User.Role.COLLECTOR,
            },
        )
        if created:
            collector_user.set_password('Collector@2026')
            collector_user.save()

        # Assign collector to Zone A and Zone B
        for z_key in list(zones.keys())[:2]:
            Assignment.objects.get_or_create(
                collector=collector_user,
                zone=zones[z_key],
                active=True,
            )

        # 3. Pangani Resident
        resident_user, created = User.objects.get_or_create(
            username='resident_amina',
            defaults={
                'email': 'amina.resident@gmail.com',
                'first_name': 'Amina',
                'last_name': 'Hassan',
                'phone_number': '0712000003',
                'role': User.Role.RESIDENT,
                'zone': zones['Zone A - Pangani Shopping Centre & Juja Rd'],
            },
        )
        if created:
            resident_user.set_password('Resident@2026')
            resident_user.save()

        # Seed multiple collection dates per zone: past 14 days through next 7 days (Mon, Wed, Fri)
        today = timezone.localdate()
        for zone in zones.values():
            for offset in range(-14, 8):
                schedule_date = today + timedelta(days=offset)
                # Monday (0), Wednesday (2), Friday (4)
                if schedule_date.weekday() in (0, 2, 4):
                    if schedule_date < today:
                        default_status = CollectionSchedule.Status.COMPLETED
                        confirmed_by = collector_user
                        confirmed_at = timezone.now()
                    else:
                        default_status = CollectionSchedule.Status.SCHEDULED
                        confirmed_by = None
                        confirmed_at = None

                    CollectionSchedule.objects.get_or_create(
                        zone=zone,
                        collection_date=schedule_date,
                        defaults={
                            'time_window': '08:00 AM - 12:00 PM',
                            'notes': 'Regular household waste pickup',
                            'status': default_status,
                            'confirmed_by': confirmed_by,
                            'confirmed_at': confirmed_at,
                            'created_by': admin_user,
                        },
                    )

        self.stdout.write(self.style.SUCCESS('Successfully seeded Pangani zones, users, and multiple schedules!'))