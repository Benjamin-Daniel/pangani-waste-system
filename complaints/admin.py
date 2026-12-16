from django.contrib import admin
from .models import Complaint, ComplaintUpdate


class ComplaintUpdateInline(admin.TabularInline):
    model = ComplaintUpdate
    extra = 0
    readonly_fields = ('updated_at',)


@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):
    list_display = ('id', 'category', 'zone', 'resident', 'status', 'is_overdue', 'created_at')
    list_filter = ('status', 'category', 'zone')
    inlines = [ComplaintUpdateInline]