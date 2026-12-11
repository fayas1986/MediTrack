from django.db import models
from django.utils import timezone
from patients.models import Patient

BLOOD_GROUP_CHOICES = [
    ('A+', 'A+'),
    ('A-', 'A-'),
    ('B+', 'B+'),
    ('B-', 'B-'),
    ('AB+', 'AB+'),
    ('AB-', 'AB-'),
    ('O+', 'O+'),
    ('O-', 'O-'),
]

COMPONENT_CHOICES = [
    ('Whole Blood', 'Whole Blood'),
    ('Packed RBC', 'Packed RBC'),
    ('Fresh Frozen Plasma', 'Fresh Frozen Plasma'),
    ('Platelets', 'Platelets'),
]


class BloodDonor(models.Model):
    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Other', 'Other'),
    ]

    donor_id = models.AutoField(primary_key=True)
    donor_name = models.CharField(max_length=150)
    blood_group = models.CharField(max_length=5, choices=BLOOD_GROUP_CHOICES)
    age = models.PositiveSmallIntegerField()
    gender = models.CharField(max_length=20, choices=GENDER_CHOICES)
    phone = models.CharField(max_length=30)
    email = models.EmailField(blank=True)
    last_donation_date = models.DateField(null=True, blank=True)
    eligible = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['donor_name']

    @property
    def donor_code(self):
        return f'DNR{self.donor_id:03d}'

    def __str__(self):
        return f'{self.donor_name} ({self.blood_group})'


class BloodUnit(models.Model):
    STATUS_CHOICES = [
        ('Available', 'Available'),
        ('Reserved', 'Reserved'),
        ('Issued', 'Issued'),
        ('Expired', 'Expired'),
    ]

    unit_id = models.AutoField(primary_key=True)
    bag_code = models.CharField(max_length=40, unique=True)
    blood_group = models.CharField(max_length=5, choices=BLOOD_GROUP_CHOICES)
    component_type = models.CharField(
        max_length=40,
        choices=COMPONENT_CHOICES,
        default='Whole Blood',
    )
    donor = models.ForeignKey(
        BloodDonor,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='blood_units',
    )
    volume_ml = models.PositiveIntegerField(default=350)
    collection_date = models.DateField(default=timezone.localdate)
    expiry_date = models.DateField()
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Available',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['expiry_date', 'unit_id']

    @property
    def unit_code(self):
        return f'BU{self.unit_id:03d}'

    def __str__(self):
        return f'{self.bag_code} ({self.blood_group} - {self.component_type})'


class BloodRequest(models.Model):
    URGENCY_CHOICES = [
        ('Routine', 'Routine'),
        ('Urgent', 'Urgent'),
        ('Emergency', 'Emergency'),
    ]
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Issued', 'Issued'),
        ('Cancelled', 'Cancelled'),
    ]

    request_id = models.AutoField(primary_key=True)
    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name='blood_requests',
    )
    blood_group = models.CharField(max_length=5, choices=BLOOD_GROUP_CHOICES)
    component_type = models.CharField(
        max_length=40,
        choices=COMPONENT_CHOICES,
        default='Whole Blood',
    )
    units_requested = models.PositiveSmallIntegerField(default=1)
    urgency = models.CharField(
        max_length=20,
        choices=URGENCY_CHOICES,
        default='Routine',
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Pending',
    )
    request_date = models.DateField(default=timezone.localdate)
    issued_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['-request_date', '-request_id']

    @property
    def request_code(self):
        return f'BLR{self.request_id:03d}'

    def __str__(self):
        return f'{self.request_code} - {self.patient.patient_name} ({self.blood_group} x{self.units_requested})'
