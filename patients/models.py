from datetime import date
from django.db import models
from django.utils import timezone


class Patient(models.Model):
    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Other', 'Other'),
    ]

    patient_id = models.AutoField(primary_key=True)
    patient_name = models.CharField(max_length=200)
    dateofbirth = models.DateField()
    age = models.IntegerField(default=0)
    gender = models.CharField(max_length=15, choices=GENDER_CHOICES, default='Other')
    department = models.ForeignKey(
        'departments.Department',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='patients',
    )
    phone = models.CharField(max_length=20, blank=True, default='')
    email = models.EmailField(blank=True, default='')
    registration_date = models.DateField(default=timezone.localdate)
    status = models.CharField(max_length=100, default='Active')

    def __str__(self):
        return self.patient_name

    class Meta:
        db_table = 'patients'

    @property
    def patient_code(self):
        return f"P{self.patient_id:03d}" if self.patient_id else "P000"

    def calculate_age(self):
        today = date.today()
        age = today.year - self.dateofbirth.year
        if (today.month, today.day) < (self.dateofbirth.month, self.dateofbirth.day):
            age -= 1
        return age

    def save(self, *args, **kwargs):
        if self.dateofbirth and (self.age is None or self.age <= 0):
            self.age = self.calculate_age()
        super().save(*args, **kwargs)
