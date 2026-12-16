import csv
from datetime import timedelta
from django.db.models import Count, Q
from django.http import HttpResponse
from django.shortcuts import render
from django.utils import timezone
from accounts.decorators import role_required
from accounts.models import User, Zone
from complaints.models import Complaint
from schedules.models import CollectionSchedule


@role_required(User.Role.ADMIN)
def admin_dashboard_view(request):
    zone_id = request.GET.get('zone', '')
    days = request.GET.get('days', '')

    complaints = Complaint.objects.select_related('zone', 'resident').all()
    schedules = CollectionSchedule.objects.select_related('zone').all()

    if zone_id:
        complaints = complaints.filter(zone_id=zone_id)
        schedules = schedules.filter(zone_id=zone_id)

    if days.isdigit():
        cutoff = timezone.now() - timedelta(days=int(days))
        complaints = complaints.filter(created_at__gte=cutoff)
        schedules = schedules.filter(collection_date__gte=cutoff.date())

    overdue_cutoff = timezone.now() - timedelta(hours=48)

    total_complaints = complaints.count()
    resolved_count = complaints.filter(status=Complaint.Status.RESOLVED).count()
    open_count = complaints.exclude(status=Complaint.Status.RESOLVED).count()
    overdue_count = complaints.exclude(status=Complaint.Status.RESOLVED).filter(
        created_at__lt=overdue_cutoff
    ).count()

    total_schedules = schedules.count()
    completed_schedules = schedules.filter(status=CollectionSchedule.Status.COMPLETED).count()
    missed_schedules = schedules.filter(status=CollectionSchedule.Status.NOT_COMPLETED).count()
    adherence_rate = round((completed_schedules / total_schedules) * 100, 1) if total_schedules else 0

    # Breakdown by Pangani Zone
    zone_summary = Zone.objects.annotate(
        total_complaints=Count(
            'complaints',
            filter=Q(complaints__in=complaints),
            distinct=True,
        ),
        open_complaints=Count(
            'complaints',
            filter=Q(complaints__in=complaints) & ~Q(complaints__status=Complaint.Status.RESOLVED),
            distinct=True,
        ),
        completed_pickups=Count(
            'schedules',
            filter=Q(schedules__in=schedules, schedules__status=CollectionSchedule.Status.COMPLETED),
            distinct=True,
        ),
        missed_pickups=Count(
            'schedules',
            filter=Q(schedules__in=schedules, schedules__status=CollectionSchedule.Status.NOT_COMPLETED),
            distinct=True,
        ),
    )

    # Breakdown by Category
    category_counts = {
        label: complaints.filter(category=val).count()
        for val, label in Complaint.Category.choices
    }

    overdue_list = complaints.exclude(status=Complaint.Status.RESOLVED).filter(
        created_at__lt=overdue_cutoff
    )[:10]

    context = {
        'zones': Zone.objects.all(),
        'selected_zone': zone_id,
        'selected_days': days,
        'total_complaints': total_complaints,
        'resolved_count': resolved_count,
        'open_count': open_count,
        'overdue_count': overdue_count,
        'total_schedules': total_schedules,
        'completed_schedules': completed_schedules,
        'missed_schedules': missed_schedules,
        'adherence_rate': adherence_rate,
        'zone_summary': zone_summary,
        'category_counts': category_counts,
        'overdue_list': overdue_list,
    }
    return render(request, 'dashboard/admin_dashboard.html', context)


@role_required(User.Role.ADMIN)
def export_complaints_csv_view(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="taka_safi_pangani_report.csv"'

    writer = csv.writer(response)
    writer.writerow([
        'Complaint ID',
        'Date Submitted',
        'Pangani Zone',
        'Category',
        'Location Details',
        'Resident Name',
        'Resident Phone',
        'Current Status',
        'Overdue (>48h)',
        'Description',
    ])

    complaints = Complaint.objects.select_related('zone', 'resident').all()
    for c in complaints:
        writer.writerow([
            c.id,
            c.created_at.strftime('%Y-%m-%d %H:%M'),
            c.zone.name,
            c.get_category_display(),
            c.location_details,
            c.resident.get_full_name() or c.resident.username,
            c.resident.phone_number,
            c.get_status_display(),
            'YES' if c.is_overdue else 'NO',
            c.description,
        ])

    return response