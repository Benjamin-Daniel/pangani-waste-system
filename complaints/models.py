from datetime import timedelta
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone
from accounts.models import Zone
from schedules.models import CollectionSchedule


def validate_photo_size(value):
    max_bytes = 20 * 1024 * 1024  # 20 MB limit (Section 4.2)
    if value.size > max_bytes:
        raise ValidationError('Photo size must not exceed 20 MB.')


class Complaint(models.Model):
    class Category(models.TextChoices):
        MISSED = 'MISSED', 'Missed Collection'
        INCOMPLETE = 'INCOMPLETE', 'Incomplete Collection'
        ILLEGAL_DUMPING = 'ILLEGAL_DUMPING', 'Illegal Dumping'

    class Status(models.TextChoices):
        SUBMITTED = 'SUBMITTED', 'Submitted'
        UNDER_REVIEW = 'UNDER_REVIEW', 'Under Review'
        ASSIGNED = 'ASSIGNED', 'Assigned'
        IN_PROGRESS = 'IN_PROGRESS', 'In Progress'
        RESOLVED = 'RESOLVED', 'Resolved'

    resident = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='complaints',
    )
    zone = models.ForeignKey(
        Zone,
        on_delete=models.CASCADE,
        related_name='complaints',
    )
    schedule = models.ForeignKey(
        CollectionSchedule,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='complaints',
        help_text='Linked scheduled collection (required for duplicate check on missed/incomplete)',
    )
    category = models.CharField(max_length=25, choices=Category.choices)
    location_details = models.CharField(
        max_length=200,
        help_text='Street, apartment name, or landmark in Pangani',
    )
    description = models.TextField()
    photo = models.ImageField(
        upload_to='complaint_photos/%Y/%m/',
        blank=True,
        null=True,
        validators=[validate_photo_size],
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.SUBMITTED,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'complaints'
        ordering = ['-created_at']

    @property
    def is_overdue(self):
        """Section 4.2 Requirement: Flag complaints unresolved after 48 hours."""
        if self.status == self.Status.RESOLVED:
            return False
        return timezone.now() - self.created_at > timedelta(hours=48)

    def __str__(self):
        return f"#{self.id} - {self.get_category_display()} ({self.zone.name})"


class ComplaintUpdate(models.Model):
    complaint = models.ForeignKey(
        Complaint,
        on_delete=models.CASCADE,
        related_name='updates',
    )
    status = models.CharField(max_length=20, choices=Complaint.Status.choices)
    note = models.TextField()
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='complaint_status_updates',
    )
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'complaint_updates'
        ordering = ['updated_at']

    def __str__(self):
        return f"Complaint #{self.complaint.id} -> {self.get_status_display()}"