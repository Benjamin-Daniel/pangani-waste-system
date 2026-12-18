from django.core.management.base import BaseCommand
from accounts.models import User, Zone
from schedules.models import Assignment
from schedules.utils import ensure_rolling_schedules


class Command(BaseCommand):
    help = 'Seeds Pangani zones, 1 manager per zone, 2 dedicated collectors per zone, and 2-week rolling schedules'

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
        managers_data = [
            ('collector_john', 'John', 'Kamau', 'john.kamau@takasafi-pangani.co.ke', '0712000002', 'Zone A - Pangani Shopping Centre & Juja Rd'),
            ('collector_mohamed', 'Mohamed', 'Yusuf', 'mohamed.yusuf@takasafi-pangani.co.ke', '0712000004', 'Zone B - Chai Road & Fairview Road'),
            ('collector_dennis', 'Dennis', 'Kioko', 'dennis.kioko@takasafi-pangani.co.ke', '0712000005', 'Zone C - Muratina Street & Hombe Road'),
            ('collector_josphat', 'Josphat', 'Nderitu', 'josphat.nderitu@takasafi-pangani.co.ke', '0712000006', 'Zone D - Pangani Girls & Northview Road'),
        ]

        for username, first_name, last_name, email, phone, zone_name in managers_data:
            manager, created = User.objects.get_or_create(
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
                manager.set_password('Collector@2026')
                manager.save()

            zone_obj = zones[zone_name]
            zone_obj.manager = manager
            zone_obj.save()
            # Keep managers out of the field collector assignments table
            Assignment.objects.filter(collector=manager).update(active=False)

        # 3. Field Collectors (2 dedicated collectors per zone)
        collectors_data = [
            ('collector_peter', 'Peter', 'Mwangi', 'peter.mwangi@takasafi-pangani.co.ke', '0712000011', 'Zone A - Pangani Shopping Centre & Juja Rd'),
            ('collector_samuel', 'Samuel', 'Otieno', 'samuel.otieno@takasafi-pangani.co.ke', '0712000012', 'Zone A - Pangani Shopping Centre & Juja Rd'),
            ('collector_ali', 'Ali', 'Hassan', 'ali.hassan@takasafi-pangani.co.ke', '0712000013', 'Zone B - Chai Road & Fairview Road'),
            ('collector_james', 'James', 'Waweru', 'james.waweru@takasafi-pangani.co.ke', '0712000014', 'Zone B - Chai Road & Fairview Road'),
            ('collector_brian', 'Brian', 'Kiptoo', 'brian.kiptoo@takasafi-pangani.co.ke', '0712000015', 'Zone C - Muratina Street & Hombe Road'),
            ('collector_kevin', 'Kevin', 'Mutua', 'kevin.mutua@takasafi-pangani.co.ke', '0712000016', 'Zone C - Muratina Street & Hombe Road'),
            ('collector_david', 'David', 'Kariuki', 'david.kariuki@takasafi-pangani.co.ke', '0712000017', 'Zone D - Pangani Girls & Northview Road'),
            ('collector_moses', 'Moses', 'Ochieng', 'moses.ochieng@takasafi-pangani.co.ke', '0712000018', 'Zone D - Pangani Girls & Northview Road'),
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

            zone_obj = zones[zone_name]
            Assignment.objects.get_or_create(
                collector=collector,
                zone=zone_obj,
                defaults={'active': True},
            )
            Assignment.objects.filter(collector=collector, zone=zone_obj).update(active=True)

        # 4. Pangani Resident (Demo)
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

        self.stdout.write(self.style.SUCCESS('Seeded 4 Zone Managers, 8 Field Collectors (2 per zone), and 2-week rolling schedules!'))