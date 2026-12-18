from django.core.management.base import BaseCommand
from accounts.models import User, Zone
from schedules.models import Assignment
from schedules.utils import ensure_rolling_schedules


class Command(BaseCommand):
    help = 'Seeds Pangani zones, fixed weekly days, zone collection managers, and 2-week rolling schedules'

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

        # 2. Zone Collection Managers (1 dedicated manager per zone)
        collectors_data = [
            ('collector_john', 'John', 'Kamau', 'john.kamau@takasafi-pangani.co.ke', '0712000002', 'Zone A - Pangani Shopping Centre & Juja Rd'),
            ('collector_mohamed', 'Mohamed', 'Yusuf', 'mohamed.yusuf@takasafi-pangani.co.ke', '0712000004', 'Zone B - Chai Road & Fairview Road'),
            ('collector_dennis', 'Dennis', 'Kioko', 'dennis.kioko@takasafi-pangani.co.ke', '0712000005', 'Zone C - Muratina Street & Hombe Road'),
            ('collector_josphat', 'Josphat', 'Nderitu', 'josphat.nderitu@takasafi-pangani.co.ke', '0712000006', 'Zone D - Pangani Girls & Northview Road'),
        ]

        for username, first_name, last_name, email, phone, zone_name in collectors_data:
            collector, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'email': email,
                    'first_name': first_name,
                    'last_name': last_name,
                    'phone_number': phone,
                    'role': User.Role.COLLECTOR,
                },
            )
            if created:
                collector.set_password('Collector@2026')
                collector.save()

            # Set this user as the Zone Collection Manager for their zone
            zone_obj = zones[zone_name]
            zone_obj.manager = collector
            zone_obj.save()

            # Keep active collector assignment aligned with their zone
            Assignment.objects.filter(collector=collector).exclude(zone=zone_obj).update(active=False)
            Assignment.objects.get_or_create(
                collector=collector,
                zone=zone_obj,
                defaults={'active': True},
            )
            Assignment.objects.filter(collector=collector, zone=zone_obj).update(active=True)

        # 3. Pangani Resident (Demo)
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

        self.stdout.write(self.style.SUCCESS('Seeded Mon/Tue/Thu/Fri schedules and all 4 zone collection managers!'))