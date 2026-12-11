from decimal import Decimal
from django.db import models
from django.utils import timezone
from patients.models import Patient
from consultations.models import Prescription
from inventory.models import InventoryMedicine


class PharmacyDispense(models.Model):
    dispense_id = models.AutoField(primary_key=True)
    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name='pharmacy_dispenses',
    )
    prescription = models.ForeignKey(
        Prescription,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='pharmacy_dispenses',
    )
    medicine = models.ForeignKey(
        InventoryMedicine,
        on_delete=models.PROTECT,
        related_name='pharmacy_dispenses',
    )
    quantity_dispensed = models.PositiveIntegerField()
    unit_price_at_dispense = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00'),
    )
    total_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal('0.00'),
    )
    dispensed_by = models.CharField(max_length=150, blank=True)
    dispensed_date = models.DateField(default=timezone.localdate)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-dispensed_date', '-dispense_id']

    @property
    def dispense_code(self):
        return f'RXD{self.dispense_id:03d}'

    def save(self, *args, **kwargs):
        if self.medicine_id and (self.unit_price_at_dispense is None or self.unit_price_at_dispense == Decimal('0.00')):
            self.unit_price_at_dispense = self.medicine.unit_price
        self.total_amount = Decimal(self.quantity_dispensed) * Decimal(self.unit_price_at_dispense)
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.dispense_code} - {self.medicine.medicine_name} ({self.quantity_dispensed})'
