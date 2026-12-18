from django.contrib.auth.models import AbstractUser
from django.db import models


class Zone(models.Model):
    class Weekday(models.IntegerChoices):
        MONDAY = 0, 'Monday'
        TUESDAY = 1, 'Tuesday'
        WEDNESDAY = 2, 'Wednesday'
        THURSDAY = 3, 'Thursday'
        FRIDAY = 4, 'Friday'
        SATURDAY = 5, 'Saturday'
        SUNDAY = 6, 'Sunday'

    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    collection_day = models.IntegerField(
        choices=Weekday.choices,
        default=Weekday.MONDAY,
        help_text='Fixed weekly collection day for this zone',
    )
    default_time_window = models.CharField(
        max_length=50,
        default='08:00 AM - 12:00 PM',
    )
    manager = models.ForeignKey(
        'User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='managed_zones',
        help_text='Dedicated Zone Collection Manager overseeing this zone',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'zones'
        ordering = ['name']

    def __str__(self):
        return f"{self.name} (Every {self.get_collection_day_display()})"


class User(AbstractUser):
    class Role(models.TextChoices):
        RESIDENT = 'RESIDENT', 'Resident'
        COLLECTOR = 'COLLECTOR', 'Collector / Supervisor'
        ADMIN = 'ADMIN', 'Administrator'

    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=20)
    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.RESIDENT,
    )
    zone = models.ForeignKey(
        Zone,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='residents',
        help_text='Residential zone for residents',
    )

    class Meta:
        db_table = 'users'

    def __str__(self):
        full_name = self.get_full_name() or self.username
        return f"{full_name} ({self.get_role_display()})"