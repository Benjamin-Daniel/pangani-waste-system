from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from accounts.models import User, Zone
from schedules.models import Assignment, CollectionSchedule


class Command(BaseCommand):
    help = 'Seeds Pangani zones, demo accounts (Admin, Collector, Resident), and sample schedules'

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

        # Sample Collection Schedules (Today, Yesterday, and +2 Days)
        today = timezone.localdate()
        for idx, zone in enumerate(zones.values()):
            CollectionSchedule.objects.get_or_create(
                zone=zone,
                collection_date=today + timedelta(days=idx - 1),
                defaults={
                    'time_window': '08:00 AM - 12:00 PM',
                    'notes': 'Regular household waste pickup',
                    'created_by': admin_user,
                },
            )

        self.stdout.write(self.style.SUCCESS('Successfully seeded Pangani zones, users, and schedules!'))