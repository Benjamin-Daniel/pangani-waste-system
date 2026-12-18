from datetime import timedelta
from django.utils import timezone
from accounts.models import Zone
from .models import CollectionSchedule


def ensure_rolling_schedules(zones=None, days_back=14, days_ahead=14, created_by=None):
    """
    Automatically populates 2-week rolling collection dates for each zone
    based on its fixed weekly collection_day.
    """
    if zones is None:
        zones = Zone.objects.all()

    today = timezone.localdate()
    start_date = today - timedelta(days=days_back)
    end_date = today + timedelta(days=days_ahead)

    total_days = (end_date - start_date).days + 1
    for zone in zones:
        for offset in range(total_days):
            current_date = start_date + timedelta(days=offset)
            if current_date.weekday() == zone.collection_day:
                CollectionSchedule.objects.get_or_create(
                    zone=zone,
                    collection_date=current_date,
                    defaults={
                        'time_window': zone.default_time_window,
                        'notes': f'Scheduled {zone.get_collection_day_display()} collection',
                        'status': CollectionSchedule.Status.SCHEDULED,
                        'created_by': created_by,
                    },
                )