from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.http import HttpResponse
from django.urls import include, path


def coming_soon(label):
    return lambda request: HttpResponse(f"<h3>{label} — Coming in Milestones 4–6</h3>")


urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('accounts.urls')),
    # Temporary placeholders so base.html navigation works immediately during Milestone 3 testing
    path('resident/schedule/', coming_soon('Resident Schedule'), name='resident_home'),
    path('resident/complaints/new/', coming_soon('Submit Complaint'), name='submit_complaint'),
    path('resident/complaints/', coming_soon('My Complaints'), name='my_complaints'),
    path('collector/pickups/', coming_soon('Collector Pickups'), name='collector_home'),
    path('staff/complaints/', coming_soon('Staff Complaints'), name='staff_complaints'),
    path('management/dashboard/', coming_soon('Admin Dashboard'), name='admin_dashboard'),
    path('management/schedules/', coming_soon('Manage Schedules'), name='manage_schedules'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)