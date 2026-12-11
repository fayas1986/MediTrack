from django import forms
from django.utils import timezone
from inventory.models import InventoryMedicine
from .models import PharmacyDispense


class PharmacyDispenseForm(forms.ModelForm):
    class Meta:
        model = PharmacyDispense
        fields = [
            'patient',
            'prescription',
            'medicine',
            'quantity_dispensed',
            'dispensed_date',
            'notes',
        ]
        widgets = {
            'patient': forms.Select(attrs={'class': 'form-control'}),
            'prescription': forms.Select(attrs={'class': 'form-control'}),
            'medicine': forms.Select(attrs={'class': 'form-control'}),
            'quantity_dispensed': forms.NumberInput(
                attrs={'class': 'form-control', 'min': 1, 'placeholder': 'Enter quantity'}
            ),
            'dispensed_date': forms.DateInput(
                attrs={'class': 'form-control', 'type': 'date'}
            ),
            'notes': forms.Textarea(
                attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Dosage or dispensing instructions'}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['prescription'].required = False
        self.fields['prescription'].empty_label = '— Walk-in / Without Prescription —'
        self.fields['medicine'].queryset = InventoryMedicine.objects.order_by('medicine_name')

    def clean_quantity_dispensed(self):
        qty = self.cleaned_data.get('quantity_dispensed')
        if qty is None or qty <= 0:
            raise forms.ValidationError('Quantity dispensed must be greater than zero.')
        return qty

    def clean(self):
        cleaned = super().clean()
        medicine = cleaned.get('medicine')
        qty = cleaned.get('quantity_dispensed')
        patient = cleaned.get('patient')
        prescription = cleaned.get('prescription')

        if prescription and patient and prescription.patient_id != patient.patient_id:
            self.add_error(
                'prescription',
                'Selected prescription belongs to a different patient.',
            )

        if medicine and qty:
            today = timezone.localdate()
            if medicine.expiry_date and medicine.expiry_date < today:
                self.add_error(
                    'medicine',
                    f'{medicine.medicine_name} expired on {medicine.expiry_date:%d-%m-%Y} and cannot be dispensed.',
                )
            else:
                available = medicine.quantity
                if self.instance and self.instance.pk and self.instance.medicine_id == medicine.pk:
                    available += self.instance.quantity_dispensed
                if qty > available:
                    self.add_error(
                        'quantity_dispensed',
                        f'Only {available} {medicine.unit} available in stock for {medicine.medicine_name}.',
                    )
        return cleaned


class QuickRestockForm(forms.Form):
    medicine = forms.ModelChoiceField(
        queryset=InventoryMedicine.objects.order_by('medicine_name'),
        widget=forms.Select(attrs={'class': 'form-control'}),
    )
    add_quantity = forms.IntegerField(
        min_value=1,
        widget=forms.NumberInput(
            attrs={'class': 'form-control', 'min': 1, 'placeholder': 'Units to add'}
        ),
    )
    expiry_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        help_text='Optional: update batch expiry date when restocking.',
    )

    def clean_expiry_date(self):
        exp = self.cleaned_data.get('expiry_date')
        if exp and exp < timezone.localdate():
            raise forms.ValidationError('Restocked batch expiry date cannot be in the past.')
        return exp
