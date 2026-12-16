from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone
from accounts.models import Zone


class Assignment(models.Model):
    collector = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        limit_choices_to={'role': 'COLLECTOR'},
        related_name='zone_assignments',
    )
    zone = models.ForeignKey(
        Zone,
        on_delete=models.CASCADE,
        related_name='collector_assignments',
    )
    assigned_date = models.DateField(default=timezone.localdate)
    active = models.BooleanField(default=True)

    class Meta:
        db_table = 'assignments'
        unique_together = ('collector', 'zone', 'active')
        ordering = ['-assigned_date']

    def __str__(self):
        return f"{self.collector.get_full_name() or self.collector.username} -> {self.zone.name}"


class CollectionSchedule(models.Model):
    class Status(models.TextChoices):
        SCHEDULED = 'SCHEDULED', 'Scheduled'
        COMPLETED = 'COMPLETED', 'Completed'
        NOT_COMPLETED = 'NOT_COMPLETED', 'Not Completed'

    zone = models.ForeignKey(
        Zone,
        on_delete=models.CASCADE,
        related_name='schedules',
    )
    collection_date = models.DateField()
    time_window = models.CharField(
        max_length=50,
        default='08:00 AM - 12:00 PM',
        help_text='e.g., 08:00 AM - 12:00 PM',
    )
    notes = models.CharField(max_length=255, blank=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.SCHEDULED,
    )
    reason_if_not_completed = models.TextField(blank=True)
    confirmed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='confirmed_schedules',
    )
    confirmed_at = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_schedules',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'collection_schedules'
        ordering = ['-collection_date', 'zone__name']

    def clean(self):
        # Section 4.2 Business Rule: Cannot mark completed before scheduled date
        if self.status == self.Status.COMPLETED and self.collection_date > timezone.localdate():
            raise ValidationError(
                'A collection cannot be marked completed before its scheduled date.'
            )
        if self.status == self.Status.NOT_COMPLETED and not self.reason_if_not_completed.strip():
            raise ValidationError(
                'Please provide a reason when marking a collection as Not Completed.'
            )

    def __str__(self):
        return f"{self.zone.name} - {self.collection_date} ({self.get_status_display()})"