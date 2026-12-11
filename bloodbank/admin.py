from django.contrib import admin
from .models import BloodDonor, BloodRequest, BloodUnit


@admin.register(BloodDonor)
class BloodDonorAdmin(admin.ModelAdmin):
    list_display = ('donor_id', 'donor_name', 'blood_group', 'age', 'phone', 'eligible')
    list_filter = ('blood_group', 'eligible')
    search_fields = ('donor_name', 'phone', 'email')


@admin.register(BloodUnit)
class BloodUnitAdmin(admin.ModelAdmin):
    list_display = ('bag_code', 'blood_group', 'component_type', 'volume_ml', 'expiry_date', 'status')
    list_filter = ('blood_group', 'component_type', 'status')
    search_fields = ('bag_code', 'donor__donor_name')


@admin.register(BloodRequest)
class BloodRequestAdmin(admin.ModelAdmin):
    list_display = ('request_id', 'patient', 'blood_group', 'component_type', 'units_requested', 'urgency', 'status', 'request_date')
    list_filter = ('blood_group', 'urgency', 'status')
    search_fields = ('patient__patient_name', 'notes')
