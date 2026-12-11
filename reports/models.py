from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class ActivityLog(models.Model):
    EVENT_TYPES = [
        ('patient', 'Patient'),
        ('appointment', 'Appointment'),
        ('report', 'Report'),
        ('admission', 'Admission'),
        ('billing', 'Billing'),
        ('staff', 'Staff'),
        ('pharmacy', 'Pharmacy'),
        ('bloodbank', 'Blood Bank'),
    ]

    event_type = models.CharField(max_length=30, choices=EVENT_TYPES, default='patient')
    title = models.CharField(max_length=200)
    description = models.CharField(max_length=255, blank=True, default='')
    actor = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = 'activity_logs'
        ordering = ['-created_at', '-id']

    def __str__(self):
        return self.title


class HospitalSettings(models.Model):
    hospital_name = models.CharField(max_length=200, default='Hospital Management')
    tagline = models.CharField(max_length=255, default='Better Care. Healthier Tomorrow.')
    contact_email = models.EmailField(blank=True, default='admin@hospitalmanagement.local')
    contact_phone = models.CharField(max_length=30, blank=True, default='+1 (555) 234-5678')
    address = models.TextField(blank=True, default='120 Medical Center Blvd, Health District')
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'hospital_settings'

    def __str__(self):
        return self.hospital_name

    @classmethod
    def get_solo(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj
