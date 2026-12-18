from django.core.management.base import BaseCommand
from accounts.models import User, Zone
from schedules.models import Assignment
from schedules.utils import ensure_rolling_schedules


class Command(BaseCommand):
    help = 'Seeds Pangani zones with exact weekly collection days and 2-week rolling schedules'

    def handle(self, *args, **options):
        zones_data = [
            ('Zone A - Pangani Shopping Centre & Juja Rd', 'Apartments and businesses along Juja Road & Pangani Centre', Zone.Weekday.MONDAY),
            ('Zone B - Chai Road & Fairview Road', 'Residential flats and courts along Chai & Fairview Roads', Zone.Weekday.TUESDAY),
            ('Zone C - Muratina Street & Hombe Road', 'High-density residential blocks near Muratina Street', Zone.Weekday.THURSDAY),
            ('Zone D - Pangani Girls & Northview Road', 'Estates bordering Northview Road and Pangani Girls', Zone.Weekday.FRIDAY),
        ]

        zones = {}
        for name, desc, weekday in zones_data:
            zone, created = Zone.objects.get_or_create(
                name=name,
                defaults={'description': desc, 'collection_day': weekday},
            )
            if not created and zone.collection_day != weekday:
                zone.collection_day = weekday
                zone.save()
            zones[name] = zone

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

        for z_key in list(zones.keys())[:2]:
            Assignment.objects.get_or_create(
                collector=collector_user,
                zone=zones[z_key],
                active=True,
            )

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

        ensure_rolling_schedules(zones.values(), days_back=14, days_ahead=14, created_by=admin_user)

        self.stdout.write(self.style.SUCCESS('Seeded Mon/Tue/Thu/Fri schedules and 2-week rolling dates!'))