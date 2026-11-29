from datetime import date, time
from decimal import Decimal
from django.contrib.auth.models import User
from django.test import Client, TestCase
from django.urls import reverse

from accounts.models import AdminProfile, DoctorProfile, UserProfile
from admissions.models import Admission
from billing.models import Billing
from consultations.models import Consultation
from departments.models import Department, Room
from patients.models import Patient
from reports.models import ActivityLog, HospitalSettings


class HospitalManagementTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.admin_user = User.objects.create_user(
            username='admin',
            email='admin@hospital.local',
            password='password123',
            first_name='Admin',
            is_staff=True,
            is_superuser=True,
        )
        UserProfile.objects.create(user=self.admin_user, role='Admin', phone_number='9876543210')
        AdminProfile.objects.create(user=self.admin_user)

        self.dept_gm = Department.objects.create(department_name='General Medicine', status='Active')
        self.dept_cardio = Department.objects.create(department_name='Cardiology', status='Active')

        self.doc_user = User.objects.create_user(
            username='dr.sharma',
            email='sharma@hospital.local',
            password='password123',
            first_name='Arjun',
            last_name='Sharma',
        )
        UserProfile.objects.create(user=self.doc_user, role='Doctor')
        self.doctor = DoctorProfile.objects.create(
            user=self.doc_user,
            department=self.dept_cardio,
            specialization='Cardiology',
            license_number='LIC-9001',
            contact_number='9811110000',
            daily_rate=Decimal('150.00'),
        )

        self.room = Room.objects.create(
            department=self.dept_gm,
            room_number='101',
            room_type='Ward',
            status='Available',
            bed_capacity=10,
            daily_rate=Decimal('50.00'),
        )

        self.patient = Patient.objects.create(
            patient_name='Ayesha Khan',
            dateofbirth=date(1997, 1, 1),
            gender='Female',
            department=self.dept_gm,
            phone='9876500001',
            email='ayesha@example.com',
            registration_date=date(2025, 1, 10),
            status='Active',
        )

        self.appointment = Consultation.objects.create(
            patient=self.patient,
            doctor=self.doctor,
            consultation_date=date(2025, 1, 12),
            consultation_time=time(10, 30),
            status='Pending',
            remarks='Initial checkup',
        )

    def test_unauthenticated_redirects_to_login(self):
        response = self.client.get(reverse('index'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login/', response['Location'])

    def test_register_creates_user_and_logs_in(self):
        response = self.client.post(reverse('register'), {
            'full_name': 'Sana Verma',
            'email': 'sana@example.com',
            'phone_number': '9988776655',
            'password': 'secretpassword',
            'confirm_password': 'secretpassword',
        })
        self.assertEqual(response.status_code, 302)
        user = User.objects.get(email='sana@example.com')
        self.assertEqual(user.first_name, 'Sana')
        self.assertEqual(user.last_name, 'Verma')
        self.assertEqual(user.user_profile.phone_number, '9988776655')
        self.assertTrue(ActivityLog.objects.filter(title='New account registered').exists())

    def test_register_password_mismatch_and_duplicate_email(self):
        resp_mismatch = self.client.post(reverse('register'), {
            'full_name': 'Test User',
            'email': 'new@example.com',
            'phone_number': '9988776655',
            'password': 'password1',
            'confirm_password': 'password2',
        })
        self.assertEqual(resp_mismatch.status_code, 200)
        self.assertFalse(User.objects.filter(email='new@example.com').exists())

        resp_dup = self.client.post(reverse('register'), {
            'full_name': 'Dup User',
            'email': 'admin@hospital.local',
            'phone_number': '9988776655',
            'password': 'password1',
            'confirm_password': 'password1',
        })
        self.assertEqual(resp_dup.status_code, 200)

    def test_login_by_username_and_email(self):
        resp_user = self.client.post(reverse('login'), {
            'username': 'admin',
            'password': 'password123',
        })
        self.assertRedirects(resp_user, reverse('index'))
        self.client.logout()

        resp_email = self.client.post(reverse('login'), {
            'username': 'admin@hospital.local',
            'password': 'password123',
        })
        self.assertRedirects(resp_email, reverse('index'))

    def test_dashboard_metrics_and_chart(self):
        self.client.force_login(self.admin_user)
        response = self.client.get(reverse('index'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['total_patients'], 1)
        self.assertEqual(response.context['total_appointments'], 1)
        self.assertEqual(response.context['available_beds'], 10)
        self.assertEqual(response.context['total_doctors'], 1)
        self.assertContains(response, 'Patient Overview')
        self.assertContains(response, 'Recent Activities')
        self.assertContains(response, 'Jan')
        self.assertContains(response, 'May')

    def test_patient_crud_and_activity_log(self):
        self.client.force_login(self.admin_user)
        response = self.client.post(reverse('patient_add'), {
            'patient_name': 'Rahul Sharma',
            'dateofbirth': '1990-01-01',
            'age': 35,
            'gender': 'Male',
            'department': self.dept_cardio.department_id,
            'phone': '9812345678',
            'email': 'rahul@example.com',
            'registration_date': '2025-01-12',
            'status': 'Active',
        })
        self.assertRedirects(response, reverse('patient_list'))
        rahul = Patient.objects.get(patient_name='Rahul Sharma')
        self.assertEqual(rahul.gender, 'Male')
        self.assertEqual(rahul.department, self.dept_cardio)
        self.assertTrue(ActivityLog.objects.filter(title='New patient registered').exists())

        list_resp = self.client.get(reverse('patient_list'), {'q': 'Rahul'})
        self.assertContains(list_resp, 'Rahul Sharma')
        self.assertContains(list_resp, rahul.patient_code)

        # Adding a patient by entering Age directly (without Date of Birth)
        age_only_resp = self.client.post(reverse('patient_add'), {
            'patient_name': 'Direct Age Patient',
            'dateofbirth': '',
            'age': 42,
            'gender': 'Female',
            'department': self.dept_gm.department_id,
            'phone': '9812345679',
            'email': 'direct@example.com',
            'registration_date': '2025-02-15',
            'status': 'Active',
        })
        self.assertRedirects(age_only_resp, reverse('patient_list'))
        direct_patient = Patient.objects.get(patient_name='Direct Age Patient')
        self.assertEqual(direct_patient.age, 42)
        self.assertIsNotNone(direct_patient.dateofbirth)

    def test_appointment_add_and_filter(self):
        self.client.force_login(self.admin_user)
        resp = self.client.post(reverse('consultation_add'), {
            'patient': self.patient.patient_id,
            'doctor': self.doctor.id,
            'prescription': '',
            'consultation_date': '2025-02-10',
            'consultation_time': '11:00',
            'status': 'Completed',
            'remarks': 'Follow-up visit',
        })
        self.assertRedirects(resp, reverse('consultation_list'))
        self.assertTrue(ActivityLog.objects.filter(title='Appointment booked').exists())

        filtered = self.client.get(reverse('consultation_list'), {'status': 'Completed'})
        self.assertContains(filtered, 'Follow-up visit')

    def test_reports_filtering_and_csv_export(self):
        self.client.force_login(self.admin_user)
        for rtype in ['patient', 'appointment', 'admission', 'doctor', 'billing']:
            resp = self.client.get(reverse('reports_home'), {
                'report_type': rtype,
                'from_date': '2025-01-01',
                'to_date': '2025-12-31',
                'generated': '1',
            })
            self.assertEqual(resp.status_code, 200)

        self.assertTrue(ActivityLog.objects.filter(title='Report generated').exists())

        csv_resp = self.client.get(reverse('reports_home'), {
            'report_type': 'patient',
            'from_date': '2025-01-01',
            'to_date': '2025-12-31',
            'export': 'csv',
        })
        self.assertEqual(csv_resp.status_code, 200)
        self.assertEqual(csv_resp['Content-Type'], 'text/csv')
        self.assertIn('Ayesha Khan', csv_resp.content.decode('utf-8'))

    def test_settings_updates_profile_and_hospital(self):
        self.client.force_login(self.admin_user)
        resp_hosp = self.client.post(reverse('settings'), {
            'section': 'hospital',
            'hospital_name': 'MediTrack Medical Center',
            'tagline': 'Compassionate Care Always.',
            'contact_email': 'contact@meditrack.local',
            'contact_phone': '1234567890',
            'address': '100 Main Ave',
        })
        self.assertRedirects(resp_hosp, reverse('settings'))
        self.assertEqual(HospitalSettings.get_solo().hospital_name, 'MediTrack Medical Center')

        resp_prof = self.client.post(reverse('settings'), {
            'section': 'profile',
            'first_name': 'Super',
            'last_name': 'Admin',
            'email': 'superadmin@hospital.local',
            'phone_number': '9998887776',
            'password': '',
        })
        self.assertRedirects(resp_prof, reverse('settings'))
        self.admin_user.refresh_from_db()
        self.assertEqual(self.admin_user.first_name, 'Super')

    def test_all_existing_module_routes_return_200(self):
        self.client.force_login(self.admin_user)
        urls = [
            reverse('doctor_list'),
            reverse('nurse_list'),
            reverse('department_list'),
            reverse('room_list'),
            reverse('admission_list'),
            reverse('billing_home'),
            reverse('billing_list'),
            reverse('inventory_home'),
            reverse('medicine_list'),
            reverse('supplies_list'),
            reverse('prescription_list'),
            reverse('medical_record_list'),
        ]
        for url in urls:
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 200, f'Failed route: {url}')
