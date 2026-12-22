import re

from django import forms

from .models import Registration, Workshop

REGISTRATION_ID_PATTERN = re.compile(r'^REG-[0-9A-F]{8}$')


class RegistrationForm(forms.ModelForm):
    """Public form for submitting a workshop registration."""

    class Meta:
        model = Registration
        fields = ['full_name', 'email', 'phone', 'workshop', 'message']
        widgets = {
            'full_name': forms.TextInput(attrs={'placeholder': 'Your full name'}),
            'email': forms.EmailInput(attrs={'placeholder': 'you@example.com'}),
            'phone': forms.TextInput(attrs={'placeholder': '+1 555 0100'}),
            'message': forms.Textarea(
                attrs={'rows': 4, 'placeholder': 'Optional note or questions'}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['workshop'].queryset = Workshop.objects.filter(
            registration_open=True
        )
        self.fields['workshop'].empty_label = 'Select an open workshop'

    def clean_workshop(self):
        workshop = self.cleaned_data.get('workshop')
        if workshop and not workshop.registration_open:
            raise forms.ValidationError(
                'Registration for this workshop is currently closed.'
            )
        return workshop


class StatusLookupForm(forms.Form):
    """Public form for checking registration status by reference ID."""

    registration_id = forms.CharField(
        max_length=20,
        required=False,
        label='Registration ID',
        widget=forms.TextInput(attrs={'placeholder': 'e.g. REG-A7C9D2F1'}),
    )

    def clean_registration_id(self):
        value = self.cleaned_data.get('registration_id', '').strip().upper()
        if not value:
            raise forms.ValidationError('Please enter a registration ID.')
        if not REGISTRATION_ID_PATTERN.match(value):
            raise forms.ValidationError(
                'Invalid registration ID format. Expected format: REG-XXXXXXXX.'
            )
        return value
