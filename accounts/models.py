from django.contrib.auth.models import AbstractUser
from django.db import models


class Zone(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'zones'
        ordering = ['name']

    def __str__(self):
        return self.name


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