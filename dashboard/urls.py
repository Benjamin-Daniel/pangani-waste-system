from django.urls import path
from . import views

urlpatterns = [
    path('management/dashboard/', views.admin_dashboard_view, name='admin_dashboard'),
    path('management/dashboard/export/', views.export_complaints_csv_view, name='export_complaints_csv'),
]