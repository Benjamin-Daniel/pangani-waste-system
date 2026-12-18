from django.contrib import messages
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from accounts.decorators import role_required
from accounts.models import User, Zone
from .forms import (
    CollectionScheduleForm,
    CollectorAssignmentForm,
    ManagerAssignmentForm,
    StaffCreateForm,
    ZoneForm,
)
from .models import Assignment, CollectionSchedule
from .utils import ensure_rolling_schedules


@role_required(User.Role.ADMIN)
def manage_schedules_view(request):
    ensure_rolling_schedules()
    schedule_form = CollectionScheduleForm()
    zone_form = ZoneForm()
    manager_form = ManagerAssignmentForm()
    assignment_form = CollectorAssignmentForm()
    staff_form = StaffCreateForm()

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'create_schedule':
            schedule_form = CollectionScheduleForm(request.POST)
            if schedule_form.is_valid():
                schedule = schedule_form.save(commit=False)
                schedule.created_by = request.user
                schedule.save()
                messages.success(request, f'Schedule published for {schedule.zone.name} on {schedule.collection_date}.')
                return redirect('manage_schedules')

        elif action == 'create_zone':
            zone_form = ZoneForm(request.POST)
            if zone_form.is_valid():
                zone = zone_form.save()
                messages.success(request, f'Added Pangani zone: {zone.name}.')
                return redirect('manage_schedules')

        elif action == 'assign_manager':
            manager_form = ManagerAssignmentForm(request.POST)
            if manager_form.is_valid():
                manager = manager_form.cleaned_data['manager']
                zone = manager_form.cleaned_data['zone']
                zone.manager = manager
                zone.save()
                messages.success(request, f'Assigned {manager.get_full_name() or manager.username} as Manager of {zone.name}.')
                return redirect('manage_schedules')

        elif action == 'assign_collector':
            assignment_form = CollectorAssignmentForm(request.POST)
            if assignment_form.is_valid():
                collector = assignment_form.cleaned_data['collector']
                zone = assignment_form.cleaned_data['zone']
                assignment, created = Assignment.objects.get_or_create(
                    collector=collector,
                    zone=zone,
                    active=True,
                )
                if created:
                    messages.success(request, f'Assigned {collector.get_full_name() or collector.username} to {zone.name}.')
                else:
                    messages.info(request, 'That collector is already actively assigned to this zone.')
                return redirect('manage_schedules')

        elif action == 'create_staff':
            staff_form = StaffCreateForm(request.POST)
            if staff_form.is_valid():
                new_staff = staff_form.save()
                messages.success(request, f'Created {new_staff.get_role_display()} account: {new_staff.username}.')
                return redirect('manage_schedules')

    manager_ids = Zone.objects.exclude(manager__isnull=True).values_list('manager_id', flat=True)
    context = {
        'schedule_form': schedule_form,
        'zone_form': zone_form,
        'manager_form': manager_form,
        'assignment_form': assignment_form,
        'staff_form': staff_form,
        'schedules': CollectionSchedule.objects.select_related('zone', 'confirmed_by').all()[:40],
        # Separate collectors table excludes zone managers
        'assignments': Assignment.objects.select_related('collector', 'zone').filter(
            active=True
        ).exclude(collector_id__in=manager_ids),
        'zones': Zone.objects.select_related('manager').all(),
        'users': User.objects.select_related('zone').order_by('role', 'username'),
    }
    return render(request, 'schedules/manage_schedules.html', context)


@role_required(User.Role.ADMIN)
def delete_schedule_view(request, schedule_id):
    if request.method == 'POST':
        schedule = get_object_or_404(CollectionSchedule, id=schedule_id)
        schedule.delete()
        messages.success(request, 'Schedule removed.')
    return redirect('manage_schedules')


@role_required(User.Role.ADMIN)
def remove_assignment_view(request, assignment_id):
    if request.method == 'POST':
        assignment = get_object_or_404(Assignment, id=assignment_id)
        assignment.active = False
        assignment.save()
        messages.success(request, 'Collector assignment deactivated.')
    return redirect('manage_schedules')


@role_required(User.Role.ADMIN)
def remove_manager_view(request, zone_id):
    if request.method == 'POST':
        zone = get_object_or_404(Zone, id=zone_id)
        zone.manager = None
        zone.save()
        messages.success(request, f'Removed manager from {zone.name}.')
    return redirect('manage_schedules')


@role_required(User.Role.RESIDENT)
def resident_home_view(request):
    zone = request.user.zone
    if zone:
        ensure_rolling_schedules([zone])
    schedules = (
        CollectionSchedule.objects.filter(zone=zone).order_by('-collection_date')
        if zone
        else CollectionSchedule.objects.none()
    )
    today = timezone.localdate()
    upcoming = [s for s in schedules if s.collection_date >= today]
    upcoming.reverse()
    past = [s for s in schedules if s.collection_date < today][:10]

    return render(
        request,
        'schedules/resident_home.html',
        {
            'zone': zone,
            'upcoming_schedules': upcoming,
            'past_schedules': past,
            'today': today,
        },
    )


@role_required(User.Role.COLLECTOR)
def collector_home_view(request):
    assigned_zone_ids = list(
        Assignment.objects.filter(collector=request.user, active=True).values_list('zone_id', flat=True)
    )
    managed_zone_ids = list(
        Zone.objects.filter(manager=request.user).values_list('id', flat=True)
    )
    all_zone_ids = list(set(assigned_zone_ids + managed_zone_ids))
    assigned_zones = Zone.objects.filter(id__in=all_zone_ids)
    ensure_rolling_schedules(assigned_zones)

    if request.method == 'POST':
        schedule_id = request.POST.get('schedule_id')
        new_status = request.POST.get('status')
        reason = request.POST.get('reason', '').strip()

        schedule = get_object_or_404(
            CollectionSchedule, id=schedule_id, zone_id__in=all_zone_ids
        )
        schedule.status = new_status
        schedule.reason_if_not_completed = (
            reason if new_status == CollectionSchedule.Status.NOT_COMPLETED else ''
        )
        schedule.confirmed_by = request.user
        schedule.confirmed_at = timezone.now()

        try:
            schedule.full_clean()
            schedule.save()
            messages.success(
                request,
                f'Updated {schedule.zone.name} ({schedule.collection_date}) to {schedule.get_status_display()}.',
            )
        except ValidationError as exc:
            for err in exc.messages:
                messages.error(request, err)

        return redirect('collector_home')

    schedules = CollectionSchedule.objects.filter(
        zone_id__in=all_zone_ids
    ).select_related('zone', 'confirmed_by').order_by('-collection_date')

    return render(
        request,
        'schedules/collector_home.html',
        {
            'assigned_zones': assigned_zones,
            'schedules': schedules,
            'today': timezone.localdate(),
        },
    )