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
            'age': forms.NumberInput(attrs={'min': 0, 'max': 150, 'placeholder': 'Enter age or pick Date of Birth'}),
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

        self.fields['dateofbirth'].required = False
        self.fields['age'].required = False
        self.fields['department'].queryset = Department.objects.filter(status='Active').order_by('department_name')
        self.fields['department'].empty_label = 'Select Department'

        if self.instance and self.instance.pk:
            self.fields['age'].initial = self.instance.age
        else:
            self.fields['age'].initial = None

        for field in self.fields.values():
            existing = field.widget.attrs.get('class', '')
            if isinstance(field.widget, forms.Select):
                field.widget.attrs['class'] = f'{existing} form-select'.strip()
            else:
                field.widget.attrs['class'] = f'{existing} form-control'.strip()

    def clean_age(self):
        age = self.cleaned_data.get('age')
        if age is not None and (age < 0 or age > 150):
            raise forms.ValidationError('Please enter a valid age between 0 and 150.')
        return age

    def clean(self):
        cleaned_data = super().clean()
        dateofbirth = cleaned_data.get('dateofbirth')
        age = cleaned_data.get('age')
        today = date.today()

        if dateofbirth and age is None:
            calc_age = today.year - dateofbirth.year
            if (today.month, today.day) < (dateofbirth.month, dateofbirth.day):
                calc_age -= 1
            cleaned_data['age'] = max(calc_age, 0)
        elif age is not None and not dateofbirth:
            birth_year = max(1900, today.year - age)
            birth_day = min(today.day, 28)
            cleaned_data['dateofbirth'] = date(birth_year, today.month, birth_day)
        elif age is None and not dateofbirth:
            self.add_error('age', 'Please enter an age or select a date of birth.')

        return cleaned_data
