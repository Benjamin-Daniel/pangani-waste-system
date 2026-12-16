from django.urls import path
from . import views

urlpatterns = [
    path('resident/complaints/new/', views.submit_complaint_view, name='submit_complaint'),
    path('resident/complaints/', views.my_complaints_view, name='my_complaints'),
    path('staff/complaints/', views.staff_complaints_view, name='staff_complaints'),
]