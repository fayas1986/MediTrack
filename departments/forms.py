from django import forms
from .models import Department, Room


class DepartmentForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = ['department_name', 'status']
        widgets = {
            'status': forms.Select(choices=[('Active', 'Active'), ('Inactive', 'Inactive')]),
        }


class RoomForm(forms.ModelForm):
    class Meta:
        model = Room
        fields = ['department', 'room_number', 'room_type', 'status', 'bed_capacity', 'daily_rate']
