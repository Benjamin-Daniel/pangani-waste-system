from django.contrib import admin
from .models import Assignment, CollectionSchedule


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ('id', 'collector', 'zone', 'assigned_date', 'active')
    list_filter = ('active', 'zone')


@admin.register(CollectionSchedule)
class CollectionScheduleAdmin(admin.ModelAdmin):
    list_display = ('id', 'zone', 'collection_date', 'time_window', 'status', 'confirmed_by')
    list_filter = ('status', 'zone', 'collection_date')