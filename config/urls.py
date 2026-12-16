from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.http import HttpResponse
from django.urls import include, path


def coming_soon(label):
    return lambda request: HttpResponse(f"<h3>{label} — Coming in Milestone 6</h3>")


urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('accounts.urls')),
    path('', include('schedules.urls')),
    path('', include('complaints.urls')),
    path('management/dashboard/', coming_soon('Admin Dashboard'), name='admin_dashboard'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)