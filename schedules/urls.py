from django.urls import path
from . import views

urlpatterns = [
    path('management/schedules/', views.manage_schedules_view, name='manage_schedules'),
    path('management/schedules/<int:schedule_id>/delete/', views.delete_schedule_view, name='delete_schedule'),
    path('management/assignments/<int:assignment_id>/remove/', views.remove_assignment_view, name='remove_assignment'),
    path('management/zones/<int:zone_id>/remove-manager/', views.remove_manager_view, name='remove_manager'),
    path('resident/schedule/', views.resident_home_view, name='resident_home'),
    path('collector/pickups/', views.collector_home_view, name='collector_home'),
]