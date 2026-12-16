from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from accounts.decorators import role_required
from accounts.models import User, Zone
from schedules.models import Assignment
from .forms import ComplaintStatusUpdateForm, ComplaintSubmissionForm
from .models import Complaint, ComplaintUpdate


@role_required(User.Role.RESIDENT)
def submit_complaint_view(request):
    if not request.user.zone:
        messages.error(request, 'Your account has no residential zone assigned.')
        return redirect('resident_home')

    if request.method == 'POST':
        form = ComplaintSubmissionForm(request.POST, request.FILES, user=request.user)
        if form.is_valid():
            complaint = form.save(commit=False)
            complaint.resident = request.user
            complaint.zone = request.user.zone
            complaint.status = Complaint.Status.SUBMITTED
            complaint.save()

            ComplaintUpdate.objects.create(
                complaint=complaint,
                status=Complaint.Status.SUBMITTED,
                note='Complaint submitted by resident.',
                updated_by=request.user,
            )
            messages.success(request, f'Complaint #{complaint.id} submitted successfully!')
            return redirect('my_complaints')
    else:
        form = ComplaintSubmissionForm(user=request.user)

    return render(request, 'complaints/submit_complaint.html', {'form': form})


@role_required(User.Role.RESIDENT)
def my_complaints_view(request):
    complaints = Complaint.objects.filter(resident=request.user).prefetch_related('updates__updated_by')
    return render(request, 'complaints/my_complaints.html', {'complaints': complaints})


@role_required(User.Role.COLLECTOR, User.Role.ADMIN)
def staff_complaints_view(request):
    if request.user.role == User.Role.COLLECTOR:
        assigned_zone_ids = Assignment.objects.filter(
            collector=request.user, active=True
        ).values_list('zone_id', flat=True)
        complaints = Complaint.objects.filter(zone_id__in=assigned_zone_ids)
        zones = Zone.objects.filter(id__in=assigned_zone_ids)
    else:
        complaints = Complaint.objects.all()
        zones = Zone.objects.all()

    complaints = complaints.select_related('resident', 'zone', 'schedule').prefetch_related('updates__updated_by')

    # Optional filters by zone and status
    zone_filter = request.GET.get('zone')
    status_filter = request.GET.get('status')
    if zone_filter:
        complaints = complaints.filter(zone_id=zone_filter)
    if status_filter:
        complaints = complaints.filter(status=status_filter)

    if request.method == 'POST':
        complaint_id = request.POST.get('complaint_id')
        complaint = get_object_or_404(complaints.model, id=complaint_id)

        # Enforce Section 4.9 Collector Zone Restriction
        if request.user.role == User.Role.COLLECTOR and complaint.zone_id not in assigned_zone_ids:
            messages.error(request, 'Access denied: Complaint is outside your assigned zones.')
            return redirect('staff_complaints')

        form = ComplaintStatusUpdateForm(request.POST)
        if form.is_valid():
            new_status = form.cleaned_data['status']
            note = form.cleaned_data['note'].strip()
            complaint.status = new_status
            complaint.save()

            ComplaintUpdate.objects.create(
                complaint=complaint,
                status=new_status,
                note=note,
                updated_by=request.user,
            )
            messages.success(request, f'Complaint #{complaint.id} updated to {complaint.get_status_display()}.')
            return redirect('staff_complaints')
        else:
            messages.error(request, 'A status note is required when updating a complaint.')

    return render(
        request,
        'complaints/staff_complaints.html',
        {
            'complaints': complaints,
            'zones': zones,
            'status_choices': Complaint.Status.choices,
            'selected_zone': zone_filter,
            'selected_status': status_filter,
        },
    )