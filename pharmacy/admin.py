from django.contrib import admin
from .models import PharmacyDispense


@admin.register(PharmacyDispense)
class PharmacyDispenseAdmin(admin.ModelAdmin):
    list_display = (
        'dispense_id',
        'patient',
        'medicine',
        'quantity_dispensed',
        'total_amount',
        'dispensed_date',
    )
    list_filter = ('dispensed_date',)
    search_fields = ('patient__patient_name', 'medicine__medicine_name', 'dispensed_by')
