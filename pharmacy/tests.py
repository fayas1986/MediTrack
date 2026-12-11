from datetime import date, timedelta
from decimal import Decimal
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import UserProfile
from departments.models import Department
from inventory.models import InventoryMedicine
from patients.models import Patient
from reports.models import ActivityLog
from .models import PharmacyDispense


class PharmacyModuleTests(TestCase):
    def setUp(self):
        self.admin_user = User.objects.create_user(username='pharm_admin', password='Password123!')
        UserProfile.objects.create(user=self.admin_user, role='Admin')

        self.doctor_user = User.objects.create_user(username='pharm_doc', password='Password123!')
        UserProfile.objects.create(user=self.doctor_user, role='Doctor')

        self.dept = Department.objects.create(department_name='General Medicine')
        self.patient = Patient.objects.create(
            patient_name='Ayesha Khan',
            dateofbirth=date(1998, 5, 10),
            age=28,
            gender='Female',
            department=self.dept,
            phone='9998887776',
        )
        self.today = timezone.localdate()
        self.med_para = InventoryMedicine.objects.create(
            medicine_name='Paracetamol 500mg',
            category='Analgesic',
            quantity=100,
            unit='Tablets',
            expiry_date=self.today + timedelta(days=180),
            unit_price=Decimal('2.50'),
        )
        self.med_amox = InventoryMedicine.objects.create(
            medicine_name='Amoxicillin 250mg',
            category='Antibiotic',
            quantity=40,
            unit='Capsules',
            expiry_date=self.today + timedelta(days=90),
            unit_price=Decimal('5.00'),
        )
        self.med_expired = InventoryMedicine.objects.create(
            medicine_name='Old Cough Syrup',
            category='Syrup',
            quantity=25,
            unit='Bottles',
            expiry_date=self.today - timedelta(days=5),
            unit_price=Decimal('4.00'),
        )

    def test_access_control_requires_admin(self):
        resp_anon = self.client.get(reverse('pharmacy_home'))
        self.assertEqual(resp_anon.status_code, 302)
        self.assertIn('/login/', resp_anon.url)

        self.client.force_login(self.doctor_user)
        for route in [
            reverse('pharmacy_home'),
            reverse('pharmacy_dispense'),
            reverse('pharmacy_restock'),
        ]:
            resp_doc = self.client.get(route)
            self.assertEqual(resp_doc.status_code, 403)

    def test_dispense_create_edit_delete_syncs_inventory_atomically(self):
        self.client.force_login(self.admin_user)

        # Create dispense of 10 Paracetamol
        resp = self.client.post(
            reverse('pharmacy_dispense'),
            {
                'patient': self.patient.pk,
                'prescription': '',
                'medicine': self.med_para.pk,
                'quantity_dispensed': 10,
                'dispensed_date': self.today.isoformat(),
                'notes': 'After meals',
            },
        )
        self.assertEqual(resp.status_code, 302)
        self.med_para.refresh_from_db()
        self.assertEqual(self.med_para.quantity, 90)

        dispense = PharmacyDispense.objects.get()
        self.assertEqual(dispense.total_amount, Decimal('25.00'))
        self.assertTrue(ActivityLog.objects.filter(event_type='pharmacy').exists())

        # Edit quantity from 10 -> 15 (same medicine: net -5)
        resp = self.client.post(
            reverse('pharmacy_dispense_edit', args=[dispense.pk]),
            {
                'patient': self.patient.pk,
                'prescription': '',
                'medicine': self.med_para.pk,
                'quantity_dispensed': 15,
                'dispensed_date': self.today.isoformat(),
                'notes': 'Updated dose',
            },
        )
        self.assertEqual(resp.status_code, 302)
        self.med_para.refresh_from_db()
        self.assertEqual(self.med_para.quantity, 85)

        # Edit and switch medicine to Amoxicillin x6 (restores 15 Paracetamol, deducts 6 Amox)
        resp = self.client.post(
            reverse('pharmacy_dispense_edit', args=[dispense.pk]),
            {
                'patient': self.patient.pk,
                'prescription': '',
                'medicine': self.med_amox.pk,
                'quantity_dispensed': 6,
                'dispensed_date': self.today.isoformat(),
                'notes': 'Switched antibiotic',
            },
        )
        self.assertEqual(resp.status_code, 302)
        self.med_para.refresh_from_db()
        self.med_amox.refresh_from_db()
        self.assertEqual(self.med_para.quantity, 100)
        self.assertEqual(self.med_amox.quantity, 34)

        # Reverse / delete dispense restores Amoxicillin stock back to 40
        resp = self.client.post(reverse('pharmacy_dispense_delete', args=[dispense.pk]))
        self.assertEqual(resp.status_code, 302)
        self.med_amox.refresh_from_db()
        self.assertEqual(self.med_amox.quantity, 40)
        self.assertEqual(PharmacyDispense.objects.count(), 0)

    def test_dispense_blocks_overstock_and_expired_medicine(self):
        self.client.force_login(self.admin_user)

        # Overstock attempt
        resp_over = self.client.post(
            reverse('pharmacy_dispense'),
            {
                'patient': self.patient.pk,
                'medicine': self.med_amox.pk,
                'quantity_dispensed': 99,
                'dispensed_date': self.today.isoformat(),
            },
        )
        self.assertEqual(resp_over.status_code, 200)
        self.assertContains(resp_over, 'Only 40 Capsules available')
        self.med_amox.refresh_from_db()
        self.assertEqual(self.med_amox.quantity, 40)

        # Expired attempt
        resp_exp = self.client.post(
            reverse('pharmacy_dispense'),
            {
                'patient': self.patient.pk,
                'medicine': self.med_expired.pk,
                'quantity_dispensed': 1,
                'dispensed_date': self.today.isoformat(),
            },
        )
        self.assertEqual(resp_exp.status_code, 200)
        self.assertContains(resp_exp, 'expired')

    def test_admin_pages_render_successfully(self):
        self.client.force_login(self.admin_user)
        for route in [
            reverse('pharmacy_home'),
            reverse('pharmacy_dispense'),
            reverse('pharmacy_restock'),
        ]:
            resp = self.client.get(route)
            self.assertEqual(resp.status_code, 200)

    def test_restock_and_pharmacy_csv_report_sanitization(self):
        self.client.force_login(self.admin_user)

        resp = self.client.post(
            reverse('pharmacy_restock'),
            {
                'medicine': self.med_amox.pk,
                'add_quantity': 25,
                'expiry_date': (self.today + timedelta(days=365)).isoformat(),
            },
        )
        self.assertEqual(resp.status_code, 302)
        self.med_amox.refresh_from_db()
        self.assertEqual(self.med_amox.quantity, 65)

        evil_patient = Patient.objects.create(
            patient_name='=CMD()',
            dateofbirth=date(1995, 1, 1),
            age=30,
            gender='Male',
            department=self.dept,
            phone='8887776665',
        )
        PharmacyDispense.objects.create(
            patient=evil_patient,
            medicine=self.med_para,
            quantity_dispensed=2,
            dispensed_date=self.today,
            dispensed_by='Admin',
        )
        csv_resp = self.client.get(
            reverse('reports_home'),
            {
                'report_type': 'pharmacy',
                'from_date': (self.today - timedelta(days=1)).isoformat(),
                'to_date': (self.today + timedelta(days=1)).isoformat(),
                'export': 'csv',
            },
        )
        self.assertEqual(csv_resp.status_code, 200)
        body = csv_resp.content.decode('utf-8')
        self.assertIn("'=CMD()", body)
