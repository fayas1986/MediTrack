from django import forms
from .models import BloodDonor, BloodRequest, BloodUnit


class BloodDonorForm(forms.ModelForm):
    class Meta:
        model = BloodDonor
        fields = [
            'donor_name',
            'blood_group',
            'age',
            'gender',
            'phone',
            'email',
            'last_donation_date',
            'eligible',
        ]
        widgets = {
            'donor_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Donor full name'}),
            'blood_group': forms.Select(attrs={'class': 'form-control'}),
            'age': forms.NumberInput(attrs={'class': 'form-control', 'min': 18, 'max': 65, 'placeholder': '18 - 65'}),
            'gender': forms.Select(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Phone number'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email (optional)'}),
            'last_donation_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'eligible': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def clean_age(self):
        age = self.cleaned_data.get('age')
        if age is None or age < 18 or age > 65:
            raise forms.ValidationError('Blood donors must be between 18 and 65 years old.')
        return age


class BloodUnitForm(forms.ModelForm):
    class Meta:
        model = BloodUnit
        fields = [
            'bag_code',
            'blood_group',
            'component_type',
            'donor',
            'volume_ml',
            'collection_date',
            'expiry_date',
            'status',
        ]
        widgets = {
            'bag_code': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., BAG-2026-001'}),
            'blood_group': forms.Select(attrs={'class': 'form-control'}),
            'component_type': forms.Select(attrs={'class': 'form-control'}),
            'donor': forms.Select(attrs={'class': 'form-control'}),
            'volume_ml': forms.NumberInput(attrs={'class': 'form-control', 'min': 100, 'max': 600}),
            'collection_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'expiry_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['donor'].required = False
        self.fields['donor'].empty_label = '— External / Registry Transfer —'

    def clean_volume_ml(self):
        volume = self.cleaned_data.get('volume_ml')
        if volume is None or volume < 100 or volume > 600:
            raise forms.ValidationError('Blood bag volume must be between 100 ml and 600 ml.')
        return volume

    def clean(self):
        cleaned = super().clean()
        collection = cleaned.get('collection_date')
        expiry = cleaned.get('expiry_date')
        donor = cleaned.get('donor')
        blood_group = cleaned.get('blood_group')

        if collection and expiry and expiry < collection:
            self.add_error('expiry_date', 'Expiry date cannot be earlier than collection date.')

        if donor and blood_group and donor.blood_group != blood_group:
            self.add_error(
                'blood_group',
                f'Selected donor has blood group {donor.blood_group}, which does not match {blood_group}.',
            )
        return cleaned


class BloodRequestForm(forms.ModelForm):
    class Meta:
        model = BloodRequest
        fields = [
            'patient',
            'blood_group',
            'component_type',
            'units_requested',
            'urgency',
            'request_date',
            'notes',
        ]
        widgets = {
            'patient': forms.Select(attrs={'class': 'form-control'}),
            'blood_group': forms.Select(attrs={'class': 'form-control'}),
            'component_type': forms.Select(attrs={'class': 'form-control'}),
            'units_requested': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 20}),
            'urgency': forms.Select(attrs={'class': 'form-control'}),
            'request_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Crossmatch / clinical indication'}),
        }

    def clean_units_requested(self):
        units = self.cleaned_data.get('units_requested')
        if units is None or units <= 0:
            raise forms.ValidationError('Units requested must be at least 1.')
        return units
