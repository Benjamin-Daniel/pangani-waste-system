from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from .models import User, Zone


class ResidentRegistrationForm(UserCreationForm):
    first_name = forms.CharField(max_length=50, required=True)
    last_name = forms.CharField(max_length=50, required=True)
    email = forms.EmailField(required=True)
    phone_number = forms.CharField(max_length=20, required=True, help_text='e.g., 0712345678')
    zone = forms.ModelChoiceField(
        queryset=Zone.objects.all(),
        required=True,
        empty_label='-- Select Your Pangani Residential Zone --',
    )

    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'phone_number', 'zone')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'
        self.fields['zone'].widget.attrs['class'] = 'form-select'

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = User.Role.RESIDENT
        if commit:
            user.save()
        return user


class StyledLoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'