from django import forms
from schedules.models import CollectionSchedule
from .models import Complaint


class ComplaintSubmissionForm(forms.ModelForm):
    class Meta:
        model = Complaint
        fields = ('category', 'schedule', 'location_details', 'description', 'photo')
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Describe the issue clearly...'}),
            'location_details': forms.TextInput(attrs={'placeholder': 'e.g., Block B, Fairview Road near junction'}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user
        if user and user.zone:
            # No [:15] slice — Django ModelChoiceField cannot validate sliced querysets!
            self.fields['schedule'].queryset = CollectionSchedule.objects.filter(
                zone=user.zone
            ).order_by('-collection_date')
        else:
            self.fields['schedule'].queryset = CollectionSchedule.objects.none()

        self.fields['schedule'].required = False
        self.fields['schedule'].empty_label = '-- Select Related Scheduled Pickup (if applicable) --'
        self.fields['schedule'].label_from_instance = (
            lambda obj: f"{obj.collection_date} | {obj.time_window} ({obj.get_status_display()})"
        )

        for name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-select' if name in ('category', 'schedule') else 'form-control'

    def clean(self):
        cleaned_data = super().clean()
        category = cleaned_data.get('category')
        schedule = cleaned_data.get('schedule')

        if category in (Complaint.Category.MISSED, Complaint.Category.INCOMPLETE) and not schedule:
            raise forms.ValidationError(
                'Please select the scheduled collection date for a missed or incomplete collection report.'
            )

        # Section 4.2 Business Rule: One complaint per scheduled collection and complaint type
        if self.user and schedule and category:
            duplicate_exists = Complaint.objects.filter(
                resident=self.user,
                schedule=schedule,
                category=category,
            ).exists()
            if duplicate_exists:
                raise forms.ValidationError(
                    'You have already submitted a complaint of this type for that scheduled collection.'
                )
        return cleaned_data


class ComplaintStatusUpdateForm(forms.Form):
    status = forms.ChoiceField(
        choices=Complaint.Status.choices,
        widget=forms.Select(attrs={'class': 'form-select form-select-sm'}),
    )
    note = forms.CharField(
        required=True,
        widget=forms.Textarea(
            attrs={
                'rows': 2,
                'class': 'form-control form-control-sm',
                'placeholder': 'Mandatory status / resolution note...',
            }
        ),
    )