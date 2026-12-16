from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.http import HttpResponse
from django.urls import include, path


def coming_soon(label):
    return lambda request: HttpResponse(f"<h3>{label} — Coming in Milestones 5–6</h3>")


urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('accounts.urls')),
    path('', include('schedules.urls')),
    # Remaining placeholders for Milestones 5 & 6
    path('resident/schedule/', coming_soon('Resident Schedule'), name='resident_home'),
    path('resident/complaints/new/', coming_soon('Submit Complaint'), name='submit_complaint'),
    path('resident/complaints/', coming_soon('My Complaints'), name='my_complaints'),
    path('collector/pickups/', coming_soon('Collector Pickups'), name='collector_home'),
    path('staff/complaints/', coming_soon('Staff Complaints'), name='staff_complaints'),
    path('management/dashboard/', coming_soon('Admin Dashboard'), name='admin_dashboard'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)