from django import forms
from accounts.models import User, Zone
from .models import Assignment, CollectionSchedule


class ZoneForm(forms.ModelForm):
    class Meta:
        model = Zone
        fields = ('name', 'collection_day', 'default_time_window', 'manager', 'description')
        widgets = {
            'description': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['manager'].queryset = User.objects.filter(role=User.Role.COLLECTOR)
        for name, field in self.fields.items():
            field.widget.attrs['class'] = (
                'form-select' if name in ('collection_day', 'manager') else 'form-control'
            )


class ManagerAssignmentForm(forms.Form):
    manager = forms.ModelChoiceField(
        queryset=User.objects.filter(role=User.Role.COLLECTOR),
        label='Zone Manager',
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    zone = forms.ModelChoiceField(
        queryset=Zone.objects.all(),
        label='Zone',
        widget=forms.Select(attrs={'class': 'form-select'}),
    )


class CollectionScheduleForm(forms.ModelForm):
    class Meta:
        model = CollectionSchedule
        fields = ('zone', 'collection_date', 'time_window', 'notes')
        widgets = {
            'collection_date': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-select' if name == 'zone' else 'form-control'


class CollectorAssignmentForm(forms.ModelForm):
    class Meta:
        model = Assignment
        fields = ('collector', 'zone')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Only show field collectors (exclude users who are currently Zone Managers)
        manager_ids = Zone.objects.exclude(manager__isnull=True).values_list('manager_id', flat=True)
        self.fields['collector'].queryset = User.objects.filter(
            role=User.Role.COLLECTOR
        ).exclude(id__in=manager_ids)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-select'


class StaffCreateForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(), min_length=8)

    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'phone_number', 'role', 'password')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['role'].choices = [
            (User.Role.COLLECTOR, 'Collector / Supervisor'),
            (User.Role.ADMIN, 'Administrator'),
        ]
        for name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-select' if name == 'role' else 'form-control'

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        if user.role == User.Role.ADMIN:
            user.is_staff = True
        if commit:
            user.save()
        return user