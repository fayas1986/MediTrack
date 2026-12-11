from datetime import date, timedelta
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import UserProfile
from departments.models import Department
from patients.models import Patient
from reports.models import ActivityLog
from .models import BloodDonor, BloodRequest, BloodUnit


class BloodBankModuleTests(TestCase):
    def setUp(self):
        self.admin_user = User.objects.create_user(username='bb_admin', password='Password123!')
        UserProfile.objects.create(user=self.admin_user, role='Admin')

        self.nurse_user = User.objects.create_user(username='bb_nurse', password='Password123!')
        UserProfile.objects.create(user=self.nurse_user, role='Nurse')

        self.dept = Department.objects.create(department_name='Emergency')
        self.patient = Patient.objects.create(
            patient_name='Rahul Sharma',
            dateofbirth=date(1990, 3, 15),
            age=35,
            gender='Male',
            department=self.dept,
            phone='9876543210',
        )
        self.today = timezone.localdate()
        self.donor = BloodDonor.objects.create(
            donor_name='Karan Malhotra',
            blood_group='O+',
            age=29,
            gender='Male',
            phone='9811001122',
            eligible=True,
        )

    def test_access_control_requires_admin(self):
        resp_anon = self.client.get(reverse('bloodbank_home'))
        self.assertEqual(resp_anon.status_code, 302)
        self.assertIn('/login/', resp_anon.url)

        self.client.force_login(self.nurse_user)
        for route in [
            reverse('bloodbank_home'),
            reverse('bloodbank_donor_list'),
            reverse('bloodbank_unit_list'),
            reverse('bloodbank_request_create'),
        ]:
            resp = self.client.get(route)
            self.assertEqual(resp.status_code, 403)

    def test_donor_and_unit_validation(self):
        self.client.force_login(self.admin_user)

        # Underage donor rejected
        resp_young = self.client.post(
            reverse('bloodbank_donor_create'),
            {
                'donor_name': 'Young Donor',
                'blood_group': 'A+',
                'age': 16,
                'gender': 'Male',
                'phone': '9000000001',
                'eligible': True,
            },
        )
        self.assertEqual(resp_young.status_code, 200)
        self.assertContains(resp_young, 'between 18 and 65')

        # Mismatched donor blood group on blood unit rejected
        resp_mismatch = self.client.post(
            reverse('bloodbank_unit_create'),
            {
                'bag_code': 'BAG-TEST-MISMATCH',
                'blood_group': 'A-',
                'component_type': 'Whole Blood',
                'donor': self.donor.pk,
                'volume_ml': 350,
                'collection_date': self.today.isoformat(),
                'expiry_date': (self.today + timedelta(days=20)).isoformat(),
                'status': 'Available',
            },
        )
        self.assertEqual(resp_mismatch.status_code, 200)
        self.assertContains(resp_mismatch, 'does not match')

    def test_admin_pages_render_successfully(self):
        self.client.force_login(self.admin_user)
        for route in [
            reverse('bloodbank_home'),
            reverse('bloodbank_donor_list'),
            reverse('bloodbank_donor_create'),
            reverse('bloodbank_unit_list'),
            reverse('bloodbank_unit_create'),
            reverse('bloodbank_request_create'),
        ]:
            resp = self.client.get(route)
            self.assertEqual(resp.status_code, 200)

    def test_fifo_blood_request_issue_and_insufficient_stock_guard(self):
        self.client.force_login(self.admin_user)

        # Create 3 units: one expired (must be skipped), one newer, one older (FIFO first!)
        expired_bag = BloodUnit.objects.create(
            bag_code='BAG-EXPIRED',
            blood_group='O+',
            component_type='Whole Blood',
            donor=self.donor,
            volume_ml=350,
            collection_date=self.today - timedelta(days=40),
            expiry_date=self.today - timedelta(days=1),
            status='Available',
        )
        later_bag = BloodUnit.objects.create(
            bag_code='BAG-LATER',
            blood_group='O+',
            component_type='Whole Blood',
            donor=self.donor,
            volume_ml=350,
            collection_date=self.today,
            expiry_date=self.today + timedelta(days=25),
            status='Available',
        )
        earliest_valid_bag = BloodUnit.objects.create(
            bag_code='BAG-FIFO-FIRST',
            blood_group='O+',
            component_type='Whole Blood',
            donor=self.donor,
            volume_ml=350,
            collection_date=self.today - timedelta(days=10),
            expiry_date=self.today + timedelta(days=5),
            status='Available',
        )

        # Request needing 3 valid units -> must fail cleanly without issuing anything
        req_too_many = BloodRequest.objects.create(
            patient=self.patient,
            blood_group='O+',
            component_type='Whole Blood',
            units_requested=3,
            urgency='Emergency',
            request_date=self.today,
        )
        resp_fail = self.client.post(
            reverse('bloodbank_request_issue', args=[req_too_many.pk]),
            follow=True,
        )
        self.assertEqual(resp_fail.status_code, 200)
        self.assertContains(resp_fail, 'Insufficient available non-expired')
        req_too_many.refresh_from_db()
        earliest_valid_bag.refresh_from_db()
        self.assertEqual(req_too_many.status, 'Pending')
        self.assertEqual(earliest_valid_bag.status, 'Available')

        # Cancel the 3-unit request
        resp_cancel = self.client.post(reverse('bloodbank_request_cancel', args=[req_too_many.pk]))
        self.assertEqual(resp_cancel.status_code, 302)
        req_too_many.refresh_from_db()
        self.assertEqual(req_too_many.status, 'Cancelled')

        # Request 1 unit -> must issue BAG-FIFO-FIRST (skipping BAG-EXPIRED, before BAG-LATER)
        req_ok = BloodRequest.objects.create(
            patient=self.patient,
            blood_group='O+',
            component_type='Whole Blood',
            units_requested=1,
            urgency='Urgent',
            request_date=self.today,
        )
        resp_issue = self.client.post(reverse('bloodbank_request_issue', args=[req_ok.pk]))
        self.assertEqual(resp_issue.status_code, 302)

        req_ok.refresh_from_db()
        expired_bag.refresh_from_db()
        earliest_valid_bag.refresh_from_db()
        later_bag.refresh_from_db()

        self.assertEqual(req_ok.status, 'Issued')
        self.assertIsNotNone(req_ok.issued_at)
        self.assertEqual(earliest_valid_bag.status, 'Issued')
        self.assertEqual(later_bag.status, 'Available')
        self.assertEqual(expired_bag.status, 'Available')
        self.assertTrue(ActivityLog.objects.filter(event_type='bloodbank').exists())

        # Verify bloodbank report CSV endpoint
        csv_resp = self.client.get(
            reverse('reports_home'),
            {
                'report_type': 'bloodbank',
                'from_date': (self.today - timedelta(days=50)).isoformat(),
                'to_date': (self.today + timedelta(days=1)).isoformat(),
                'export': 'csv',
            },
        )
        self.assertEqual(csv_resp.status_code, 200)
        self.assertIn('BAG-FIFO-FIRST', csv_resp.content.decode('utf-8'))
