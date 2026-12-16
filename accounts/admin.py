from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Zone


@admin.register(Zone)
class ZoneAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'description', 'created_at')
    search_fields = ('name',)


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'zone', 'is_staff')
    list_filter = ('role', 'zone')
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Taka Safi Profile', {'fields': ('phone_number', 'role', 'zone')}),
    )