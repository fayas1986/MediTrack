from datetime import date, time, timedelta
from decimal import Decimal
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from accounts.models import AdminProfile, DoctorProfile, NurseProfile, UserProfile
from admissions.models import Admission
from billing.models import Billing
from bloodbank.models import BloodDonor, BloodRequest, BloodUnit
from consultations.models import Consultation, MedicalRecord, Prescription, PrescriptionItem
from departments.models import Department, Room
from inventory.models import InventoryMedicine, Supplies
from patients.models import Patient
from pharmacy.models import PharmacyDispense
from reports.models import ActivityLog, HospitalSettings


def _dob_for_age(target_age):
    today = date.today()
    try:
        return today.replace(year=today.year - target_age) - timedelta(days=1)
    except ValueError:
        return date(today.year - target_age, 2, 28)


class Command(BaseCommand):
    help = 'Seed realistic demo data aligned with the Hospital Management screenshot.'

    @transaction.atomic
    def handle(self, *args, **options):
        HospitalSettings.get_solo()

        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'first_name': 'Admin',
                'last_name': 'User',
                'email': 'admin@hospitalmanagement.local',
                'is_staff': True,
                'is_superuser': True,
            },
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()
        UserProfile.objects.get_or_create(
            user=admin_user,
            defaults={'role': 'Admin', 'phone_number': '+91 9800000001'},
        )
        admin_profile, _ = AdminProfile.objects.get_or_create(
            user=admin_user,
            defaults={'access_level': 'Full Access'},
        )

        dept_names = [
            'General Medicine',
            'Cardiology',
            'Orthopedics',
            'Pediatrics',
            'Neurology',
            'Emergency',
        ]
        departments = {}
        for name in dept_names:
            dept, _ = Department.objects.get_or_create(
                department_name=name,
                defaults={'status': 'Active'},
            )
            departments[name] = dept

        doctors_spec = [
            ('dr.sharma', 'Arjun', 'Sharma', 'Cardiology', 'Cardiology', 'MED-1001'),
            ('dr.patel', 'Meera', 'Patel', 'General Medicine', 'General Medicine', 'MED-1002'),
            ('dr.nair', 'Vikram', 'Nair', 'Orthopedics', 'Orthopedics', 'MED-1003'),
            ('dr.khan', 'Zara', 'Khan', 'Pediatrics', 'Pediatrics', 'MED-1004'),
            ('dr.iyer', 'Rohan', 'Iyer', 'Neurology', 'Neurology', 'MED-1005'),
            ('dr.das', 'Ananya', 'Das', 'Emergency', 'Surgery', 'MED-1006'),
            ('dr.verma', 'Kabir', 'Verma', 'Cardiology', 'Cardiology', 'MED-1007'),
            ('dr.menon', 'Sneha', 'Menon', 'General Medicine', 'General Medicine', 'MED-1008'),
            ('dr.gupta', 'Aditya', 'Gupta', 'Orthopedics', 'Orthopedics', 'MED-1009'),
            ('dr.joshi', 'Neha', 'Joshi', 'Pediatrics', 'Pediatrics', 'MED-1010'),
            ('dr.rao', 'Siddharth', 'Rao', 'Neurology', 'Neurology', 'MED-1011'),
            ('dr.singh', 'Pooja', 'Singh', 'Emergency', 'Anesthesiology', 'MED-1012'),
        ]
        doctors = []
        for uname, fname, lname, dept_name, spec, lic in doctors_spec:
            u, u_created = User.objects.get_or_create(
                username=uname,
                defaults={
                    'first_name': fname,
                    'last_name': lname,
                    'email': f'{uname}@hospitalmanagement.local',
                },
            )
            if u_created:
                u.set_password('doctor123')
                u.save()
            UserProfile.objects.get_or_create(
                user=u,
                defaults={'role': 'Doctor', 'created_by_admin': admin_profile},
            )
            doc, _ = DoctorProfile.objects.get_or_create(
                user=u,
                defaults={
                    'department': departments[dept_name],
                    'specialization': spec,
                    'license_number': lic,
                    'contact_number': '+91 9811110000',
                    'daily_rate': Decimal('150.00'),
                },
            )
            doctors.append(doc)

        nurse_specs = [
            ('nurse.linda', 'Linda', 'Thomas', 'General Medicine', 'Day Shift'),
            ('nurse.rita', 'Rita', 'Fernandez', 'Cardiology', 'Night Shift'),
            ('nurse.maya', 'Maya', 'Pillai', 'Orthopedics', 'Day Shift'),
            ('nurse.sara', 'Sara', 'Ali', 'Emergency', 'Rotational'),
        ]
        for uname, fname, lname, dept_name, shift in nurse_specs:
            u, u_created = User.objects.get_or_create(
                username=uname,
                defaults={
                    'first_name': fname,
                    'last_name': lname,
                    'email': f'{uname}@hospitalmanagement.local',
                },
            )
            if u_created:
                u.set_password('nurse123')
                u.save()
            UserProfile.objects.get_or_create(
                user=u,
                defaults={'role': 'Nurse', 'created_by_admin': admin_profile},
            )
            NurseProfile.objects.get_or_create(
                user=u,
                defaults={
                    'department': departments[dept_name],
                    'shift_schedule': shift,
                    'contact_number': '+91 9822220000',
                },
            )

        # Rooms: 35 available beds across Available rooms + 2 Occupied rooms
        room_specs = [
            ('101', 'General Medicine', 'Ward', 'Available', 10, Decimal('50.00')),
            ('102', 'General Medicine', 'Semi-Private', 'Available', 6, Decimal('85.00')),
            ('201', 'Cardiology', 'ICU', 'Available', 5, Decimal('220.00')),
            ('202', 'Cardiology', 'Private', 'Available', 4, Decimal('140.00')),
            ('301', 'Orthopedics', 'Ward', 'Available', 6, Decimal('55.00')),
            ('401', 'Pediatrics', 'Private', 'Available', 4, Decimal('120.00')),
            ('501', 'Neurology', 'ICU', 'Occupied', 1, Decimal('240.00')),
            ('601', 'Emergency', 'Emergency', 'Occupied', 1, Decimal('180.00')),
        ]
        rooms = {}
        for rnum, dname, rtype, status, cap, rate in room_specs:
            room, _ = Room.objects.get_or_create(
                room_number=rnum,
                defaults={
                    'department': departments[dname],
                    'room_type': rtype,
                    'status': status,
                    'bed_capacity': cap,
                    'daily_rate': rate,
                },
            )
            rooms[rnum] = room

        # Patients: 120 total distributed Jan-May 2025 (16, 20, 24, 28, 32)
        if Patient.objects.count() == 0:
            featured_patients = [
                ('Ayesha Khan', 28, 'Female', 'General Medicine', date(2025, 1, 10)),
                ('Rahul Sharma', 35, 'Male', 'Cardiology', date(2025, 1, 12)),
                ('Priya S', 40, 'Female', 'Orthopedics', date(2025, 1, 15)),
            ]
            for name, age, gender, dname, reg_date in featured_patients:
                Patient.objects.create(
                    patient_name=name,
                    dateofbirth=_dob_for_age(age),
                    gender=gender,
                    department=departments[dname],
                    phone='+91 9876543210',
                    email=f"{name.lower().replace(' ', '.')}@example.com",
                    registration_date=reg_date,
                    status='Active',
                )

            first_names = ['Aarav', 'Diya', 'Kabir', 'Ananya', 'Rohan', 'Sneha', 'Vikram', 'Neha', 'Arjun', 'Isha', 'Karan', 'Pooja']
            last_names = ['Mehta', 'Kapoor', 'Nair', 'Verma', 'Reddy', 'Bose', 'Malhotra', 'Joshi', 'Kulkarni', 'Chauhan']
            month_targets = [
                (1, 13),  # +3 featured = 16 in Jan
                (2, 20),
                (3, 24),
                (4, 28),
                (5, 32),
            ]
            idx = 0
            for month_num, count in month_targets:
                for n in range(count):
                    idx += 1
                    fname = first_names[idx % len(first_names)]
                    lname = last_names[(idx // len(first_names)) % len(last_names)]
                    gender = 'Female' if idx % 2 == 0 else 'Male'
                    age = 20 + (idx % 45)
                    dept_name = dept_names[idx % len(dept_names)]
                    day = min(28, 1 + (n % 28))
                    Patient.objects.create(
                        patient_name=f'{fname} {lname}',
                        dateofbirth=_dob_for_age(age),
                        gender=gender,
                        department=departments[dept_name],
                        phone=f'+91 98765{10000 + idx}',
                        email=f'patient{idx}@example.com',
                        registration_date=date(2025, month_num, day),
                        status='Active' if idx % 7 != 0 else 'Discharged',
                    )

        patients = list(Patient.objects.order_by('patient_id'))

        # Inventory
        if InventoryMedicine.objects.count() == 0:
            meds = [
                ('Paracetamol 500mg', 'Analgesic', 240, 'Tablets', date(2027, 6, 30), Decimal('2.50')),
                ('Amoxicillin 250mg', 'Antibiotic', 150, 'Capsules', date(2027, 3, 15), Decimal('5.00')),
                ('Atorvastatin 10mg', 'Cardiovascular', 90, 'Tablets', date(2027, 9, 20), Decimal('8.00')),
                ('Metformin 500mg', 'Diabetes', 180, 'Tablets', date(2027, 11, 10), Decimal('4.00')),
            ]
            for name, cat, qty, unit, exp, price in meds:
                InventoryMedicine.objects.create(
                    medicine_name=name, category=cat, quantity=qty, unit=unit, expiry_date=exp, unit_price=price
                )

        if Supplies.objects.count() == 0:
            supplies = [
                ('Surgical Gloves', 'Consumables', 500, 'Pairs', None, Decimal('1.20')),
                ('IV Cannula 20G', 'Medical Gear', 180, 'Units', date(2028, 1, 1), Decimal('3.50')),
                ('Sterile Gauze Roll', 'First Aid', 320, 'Rolls', None, Decimal('2.00')),
            ]
            for name, cat, qty, unit, exp, price in supplies:
                Supplies.objects.create(
                    supply_name=name, category=cat, quantity=qty, unit=unit, expiry_date=exp, unit_price=price
                )

        # Prescriptions & Medical Records
        if Prescription.objects.count() == 0 and patients and doctors:
            med = InventoryMedicine.objects.first()
            p1 = Prescription.objects.create(
                patient=patients[0],
                doctor=doctors[1],
                prescription_date=date(2025, 1, 10),
                total_items=1,
                remarks='Take after meals for 5 days',
            )
            if med:
                PrescriptionItem.objects.create(
                    prescription=p1,
                    medicine=med,
                    quantity=10,
                    unit_price=med.unit_price * 10,
                )
            MedicalRecord.objects.create(
                patient=patients[0],
                doctor=doctors[1],
                diagnosis='Seasonal Viral Fever',
                notes='Vitals stable. Advised hydration and rest.',
                record_date=date(2025, 1, 10),
            )

        # Appointments (45 total)
        if Consultation.objects.count() == 0 and patients and doctors:
            statuses = ['Completed', 'Pending', 'Completed', 'Pending', 'Cancelled']
            remarks_pool = [
                'Routine checkup',
                'Cardiac follow-up',
                'Knee joint consultation',
                'Lab report review',
                'General wellness screening',
            ]
            for i in range(45):
                pat = patients[i % len(patients)]
                doc = doctors[i % len(doctors)]
                month_num = 1 + (i % 5)
                day_num = 1 + ((i * 2) % 27)
                Consultation.objects.create(
                    patient=pat,
                    doctor=doc,
                    consultation_date=date(2025, month_num, day_num),
                    consultation_time=time(9 + (i % 8), 0 if i % 2 == 0 else 30),
                    status=statuses[i % len(statuses)],
                    remarks=remarks_pool[i % len(remarks_pool)],
                )

        # Admissions & Billing
        if Admission.objects.count() == 0 and len(patients) >= 5:
            now = timezone.now()
            adm1 = Admission.objects.create(
                patient=patients[3],
                room=rooms['501'],
                attending_doctor=doctors[4],
                admitted_in=now - timedelta(days=3),
                status='Active',
            )
            adm2 = Admission.objects.create(
                patient=patients[4],
                room=rooms['601'],
                attending_doctor=doctors[5],
                admitted_in=now - timedelta(days=1),
                status='Active',
            )
            Billing.objects.create(
                patient=patients[3],
                admission=adm1,
                discount=Decimal('10.00'),
                payment_status='Partially Paid',
            )
            Billing.objects.create(
                patient=patients[4],
                admission=adm2,
                discount=Decimal('0.00'),
                payment_status='Unpaid',
            )

        # Pharmacy Dispenses (connected to shared InventoryMedicine)
        if PharmacyDispense.objects.count() == 0 and patients:
            meds = list(InventoryMedicine.objects.order_by('medicine_id'))
            rx_first = Prescription.objects.first()
            if meds:
                PharmacyDispense.objects.create(
                    patient=patients[0],
                    prescription=rx_first,
                    medicine=meds[0],
                    quantity_dispensed=10,
                    unit_price_at_dispense=meds[0].unit_price,
                    dispensed_by='Admin Pharmacist',
                    dispensed_date=date(2025, 1, 10),
                    notes='5-day fever course post meals',
                )
            if len(meds) > 1 and len(patients) > 1:
                PharmacyDispense.objects.create(
                    patient=patients[1],
                    medicine=meds[1],
                    quantity_dispensed=6,
                    unit_price_at_dispense=meds[1].unit_price,
                    dispensed_by='Admin Pharmacist',
                    dispensed_date=date(2025, 1, 14),
                    notes='Standard antibiotic course',
                )

        # Blood Bank Donors, Units & Requests
        if BloodDonor.objects.count() == 0:
            today_d = timezone.localdate()
            donors_seed = [
                ('Karan Malhotra', 'O+', 29, 'Male', '9811001122', 'karan.m@example.com', today_d - timedelta(days=95), True),
                ('Neha Nair', 'A+', 26, 'Female', '9811002233', 'neha.n@example.com', today_d - timedelta(days=120), True),
                ('Imran Qureshi', 'B+', 34, 'Male', '9811003344', 'imran.q@example.com', today_d - timedelta(days=105), True),
                ('Divya Menon', 'AB-', 31, 'Female', '9811004455', 'divya.m@example.com', today_d - timedelta(days=140), True),
            ]
            created_donors = []
            for d_name, bg, d_age, d_gender, d_phone, d_email, last_don, elig in donors_seed:
                created_donors.append(
                    BloodDonor.objects.create(
                        donor_name=d_name,
                        blood_group=bg,
                        age=d_age,
                        gender=d_gender,
                        phone=d_phone,
                        email=d_email,
                        last_donation_date=last_don,
                        eligible=elig,
                    )
                )

            units_seed = [
                ('BAG-2026-101', 'O+', 'Whole Blood', created_donors[0], 350, today_d - timedelta(days=3), today_d + timedelta(days=28), 'Available'),
                ('BAG-2026-102', 'O+', 'Packed RBC', created_donors[0], 300, today_d - timedelta(days=5), today_d + timedelta(days=5), 'Available'),
                ('BAG-2026-103', 'A+', 'Whole Blood', created_donors[1], 350, today_d - timedelta(days=2), today_d + timedelta(days=32), 'Available'),
                ('BAG-2026-104', 'B+', 'Fresh Frozen Plasma', created_donors[2], 250, today_d - timedelta(days=4), today_d + timedelta(days=60), 'Available'),
                ('BAG-2026-105', 'AB-', 'Platelets', created_donors[3], 220, today_d - timedelta(days=1), today_d + timedelta(days=4), 'Available'),
            ]
            for b_code, bg, comp, d_obj, vol, col_d, exp_d, st in units_seed:
                BloodUnit.objects.create(
                    bag_code=b_code,
                    blood_group=bg,
                    component_type=comp,
                    donor=d_obj,
                    volume_ml=vol,
                    collection_date=col_d,
                    expiry_date=exp_d,
                    status=st,
                )

            if patients:
                BloodRequest.objects.create(
                    patient=patients[1],
                    blood_group='O+',
                    component_type='Whole Blood',
                    units_requested=1,
                    urgency='Urgent',
                    status='Pending',
                    request_date=today_d,
                    notes='Pre-operative cardiac standby unit',
                )

        # Recent Activities matching screenshot
        if ActivityLog.objects.count() == 0:
            now = timezone.now()
            ActivityLog.objects.create(
                event_type='patient',
                title='New patient registered',
                description='P001 - Ayesha Khan',
                actor=admin_user,
                created_at=now - timedelta(minutes=2),
            )
            ActivityLog.objects.create(
                event_type='appointment',
                title='Appointment booked',
                description='Rahul Sharma with Dr. Arjun Sharma',
                actor=admin_user,
                created_at=now - timedelta(minutes=5),
            )
            ActivityLog.objects.create(
                event_type='report',
                title='Report generated',
                description='Patient Report (01-01-2025 to 31-12-2025)',
                actor=admin_user,
                created_at=now - timedelta(minutes=10),
            )

        self.stdout.write(self.style.SUCCESS(
            f"Demo data ready: {Patient.objects.count()} patients, "
            f"{Consultation.objects.count()} appointments, "
            f"{DoctorProfile.objects.count()} doctors, "
            f"{Room.objects.filter(status='Available').count()} available rooms."
        ))
