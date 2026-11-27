from datetime import date
from django import forms
from .models import Patient
from departments.models import Department


class PatientForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = [
            'patient_name',
            'dateofbirth',
            'age',
            'gender',
            'department',
            'phone',
            'email',
            'registration_date',
            'status',
        ]
        widgets = {
            'patient_name': forms.TextInput(attrs={'placeholder': 'Full patient name'}),
            'dateofbirth': forms.DateInput(attrs={'type': 'date'}),
            'registration_date': forms.DateInput(attrs={'type': 'date'}),
            'phone': forms.TextInput(attrs={'placeholder': 'e.g. +91 9876543210'}),
            'email': forms.EmailInput(attrs={'placeholder': 'patient@example.com'}),
            'status': forms.Select(choices=[
                ('Active', 'Active'),
                ('Discharged', 'Discharged'),
                ('Inactive', 'Inactive'),
            ]),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['age'].required = False
        self.fields['age'].widget.attrs['readonly'] = True
        self.fields['department'].queryset = Department.objects.filter(status='Active').order_by('department_name')
        self.fields['department'].empty_label = 'Select Department'

        if self.instance and self.instance.pk:
            self.fields['age'].initial = self.instance.age
        else:
            self.fields['age'].initial = 0

        for field in self.fields.values():
            existing = field.widget.attrs.get('class', '')
            if isinstance(field.widget, forms.Select):
                field.widget.attrs['class'] = f'{existing} form-select'.strip()
            else:
                field.widget.attrs['class'] = f'{existing} form-control'.strip()

    def clean_age(self):
        dateofbirth = self.cleaned_data.get('dateofbirth')

        if not dateofbirth:
            return 0

        today = date.today()
        age = today.year - dateofbirth.year
        if (today.month, today.day) < (dateofbirth.month, dateofbirth.day):
            age -= 1

        return age

    def clean(self):
        cleaned_data = super().clean()
        dateofbirth = cleaned_data.get('dateofbirth')

        if dateofbirth:
            today = date.today()
            age = today.year - dateofbirth.year
            if (today.month, today.day) < (dateofbirth.month, dateofbirth.day):
                age -= 1
            cleaned_data['age'] = age

        return cleaned_data
