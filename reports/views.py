import csv
from datetime import date, datetime
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Sum
from django.db.models.functions import ExtractMonth
from django.http import HttpResponse
from django.shortcuts import render
from django.utils import timezone

from accounts.models import DoctorProfile
from admissions.models import Admission
from billing.models import Billing
from bloodbank.models import BloodUnit
from consultations.models import Consultation
from departments.models import Room
from patients.models import Patient
from pharmacy.models import PharmacyDispense
from .models import ActivityLog
from .utils import log_activity


def _sanitize_csv_cell(value):
    text = str(value) if value is not None else ''
    if text and text[0] in ('=', '+', '-', '@', '\t', '\r'):
        return "'" + text
    return text


def _parse_date(value, fallback):
    if not value:
        return fallback
    for fmt in ('%Y-%m-%d', '%d-%m-%Y'):
        try:
            return datetime.strptime(value.strip(), fmt).date()
        except ValueError:
            continue
    return fallback


@login_required(login_url='/login/')
def dashboard_view(request):
    total_patients = Patient.objects.count()
    total_appointments = Consultation.objects.count()
    available_beds = (
        Room.objects.filter(status='Available').aggregate(total=Sum('bed_capacity'))['total']
        or 0
    )
    total_doctors = DoctorProfile.objects.count()

    latest_patient = Patient.objects.order_by('-registration_date').first()
    chart_year = latest_patient.registration_date.year if latest_patient else timezone.localdate().year

    month_counts_qs = (
        Patient.objects.filter(registration_date__year=chart_year, registration_date__month__lte=5)
        .annotate(month=ExtractMonth('registration_date'))
        .values('month')
        .annotate(total=Count('patient_id'))
    )
    month_map = {row['month']: row['total'] for row in month_counts_qs}
    months = [(1, 'Jan'), (2, 'Feb'), (3, 'Mar'), (4, 'Apr'), (5, 'May')]

    raw_counts = [month_map.get(m, 0) for m, _ in months]
    peak = max(raw_counts) if raw_counts else 0
    y_max = max(100, ((peak + 24) // 25) * 25)
    y_ticks = [
        {'value': y_max, 'y': 20},
        {'value': int(y_max * 0.75), 'y': 55},
        {'value': int(y_max * 0.50), 'y': 90},
        {'value': int(y_max * 0.25), 'y': 125},
        {'value': 0, 'y': 160},
    ]

    chart_height = 140
    chart_bars = []
    bar_x_positions = [58, 128, 198, 268, 338]
    for idx, (m_num, m_label) in enumerate(months):
        count = month_map.get(m_num, 0)
        bar_h = round((count / y_max) * chart_height, 1) if y_max else 0
        if count > 0 and bar_h < 6:
            bar_h = 6
        bar_y = round(160 - bar_h, 1)
        x = bar_x_positions[idx]
        chart_bars.append({
            'label': m_label,
            'count': count,
            'x': x,
            'y': bar_y,
            'height': bar_h,
            'center_x': x + 21,
        })

    recent_activities = ActivityLog.objects.all()[:5]

    return render(request, 'index.html', {
        'total_patients': total_patients,
        'total_appointments': total_appointments,
        'available_beds': available_beds,
        'total_doctors': total_doctors,
        'chart_year': chart_year,
        'y_ticks': y_ticks,
        'chart_bars': chart_bars,
        'recent_activities': recent_activities,
    })


@login_required(login_url='/login/')
def reports_view(request):
    report_types = [
        ('patient', 'Patient Report'),
        ('appointment', 'Appointment Report'),
        ('admission', 'Admission & Bed Report'),
        ('doctor', 'Doctor Roster Report'),
        ('billing', 'Billing Summary Report'),
        ('pharmacy', 'Pharmacy Dispense Report'),
        ('bloodbank', 'Blood Bank Stock Report'),
    ]
    report_labels = dict(report_types)

    report_type = request.GET.get('report_type', 'patient')
    if report_type not in report_labels:
        report_type = 'patient'

    today = timezone.localdate()
    latest_patient = Patient.objects.order_by('-registration_date').first()
    default_year = latest_patient.registration_date.year if latest_patient else today.year

    default_from = date(default_year, 1, 1)
    default_to = date(max(default_year, today.year), 12, 31)

    from_date = _parse_date(request.GET.get('from_date'), default_from)
    to_date = _parse_date(request.GET.get('to_date'), default_to)
    if from_date > to_date:
        from_date, to_date = to_date, from_date

    columns = []
    rows = []

    if report_type == 'patient':
        columns = ['ID', 'Name', 'Age', 'Gender', 'Department', 'Date']
        qs = (
            Patient.objects.select_related('department')
            .filter(registration_date__range=(from_date, to_date))
            .order_by('patient_id')
        )
        for p in qs:
            rows.append([
                p.patient_code,
                p.patient_name,
                p.age,
                p.gender,
                p.department.department_name if p.department else 'General',
                p.registration_date.strftime('%d-%m-%Y'),
            ])
    elif report_type == 'appointment':
        columns = ['ID', 'Patient', 'Doctor', 'Department', 'Status', 'Date']
        qs = (
            Consultation.objects.select_related('patient', 'doctor', 'doctor__user', 'doctor__department')
            .filter(consultation_date__range=(from_date, to_date))
            .order_by('-consultation_date', '-consultation_time')
        )
        for c in qs:
            doc_name = c.doctor.user.get_full_name().strip() or c.doctor.user.username
            rows.append([
                f'A{c.consultation_id:03d}',
                c.patient.patient_name,
                f'Dr. {doc_name}',
                c.doctor.department.department_name if c.doctor.department else 'General',
                c.status,
                c.consultation_date.strftime('%d-%m-%Y'),
            ])
    elif report_type == 'admission':
        columns = ['ID', 'Patient', 'Room', 'Doctor', 'Status', 'Admitted Date']
        qs = (
            Admission.objects.select_related('patient', 'room', 'attending_doctor', 'attending_doctor__user')
            .filter(admitted_in__date__range=(from_date, to_date))
            .order_by('-admitted_in')
        )
        for a in qs:
            doc_name = a.attending_doctor.user.get_full_name().strip() or a.attending_doctor.user.username
            rows.append([
                f'AD{a.admission_id:03d}',
                a.patient.patient_name,
                f'{a.room.room_number} ({a.room.room_type})',
                f'Dr. {doc_name}',
                a.status,
                timezone.localtime(a.admitted_in).strftime('%d-%m-%Y'),
            ])
    elif report_type == 'doctor':
        columns = ['ID', 'Doctor Name', 'Department', 'Specialization', 'Contact', 'Daily Rate']
        qs = DoctorProfile.objects.select_related('user', 'department').order_by('id')
        for d in qs:
            doc_name = d.user.get_full_name().strip() or d.user.username
            rows.append([
                f'D{d.id:03d}',
                f'Dr. {doc_name}',
                d.department.department_name,
                d.specialization,
                d.contact_number,
                f'${d.daily_rate}',
            ])
    elif report_type == 'billing':
        columns = ['Bill ID', 'Patient', 'Subtotal', 'Discount (%)', 'Total Amount', 'Status', 'Date']
        qs = (
            Billing.objects.select_related('patient')
            .filter(bill_date__range=(from_date, to_date))
            .order_by('-bill_date', '-bill_id')
        )
        for b in qs:
            rows.append([
                f'B{b.bill_id:03d}',
                b.patient.patient_name,
                f'${b.subtotal}',
                f'{b.discount}%',
                f'${b.total_amount}',
                b.payment_status,
                b.bill_date.strftime('%d-%m-%Y'),
            ])

    elif report_type == 'pharmacy':
        columns = ['Dispense ID', 'Patient', 'Medicine', 'Qty', 'Total ($)', 'Dispensed By', 'Date']
        qs = (
            PharmacyDispense.objects.select_related('patient', 'medicine')
            .filter(dispensed_date__range=(from_date, to_date))
            .order_by('-dispensed_date', '-dispense_id')
        )
        for d in qs:
            rows.append([
                d.dispense_code,
                d.patient.patient_name,
                d.medicine.medicine_name,
                f'{d.quantity_dispensed} {d.medicine.unit}',
                f'${d.total_amount}',
                d.dispensed_by or '-',
                d.dispensed_date.strftime('%d-%m-%Y'),
            ])

    elif report_type == 'bloodbank':
        columns = ['Bag Code', 'Blood Group', 'Component', 'Volume (ml)', 'Expiry Date', 'Status', 'Donor']
        qs = (
            BloodUnit.objects.select_related('donor')
            .filter(collection_date__range=(from_date, to_date))
            .order_by('expiry_date', 'unit_id')
        )
        for u in qs:
            rows.append([
                u.bag_code,
                u.blood_group,
                u.component_type,
                u.volume_ml,
                u.expiry_date.strftime('%d-%m-%Y'),
                u.status,
                u.donor.donor_name if u.donor else 'External',
            ])

    if request.GET.get('generated') == '1':
        log_activity(
            'report',
            'Report generated',
            f"{report_labels[report_type]} ({from_date.strftime('%d-%m-%Y')} to {to_date.strftime('%d-%m-%Y')})",
            request.user,
        )

    if request.GET.get('export') == 'csv':
        response = HttpResponse(content_type='text/csv')
        filename = f"{report_type}_report_{from_date.isoformat()}_to_{to_date.isoformat()}.csv"
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        writer = csv.writer(response)
        writer.writerow([_sanitize_csv_cell(c) for c in columns])
        for row in rows:
            writer.writerow([_sanitize_csv_cell(cell) for cell in row])
        return response

    return render(request, 'reports/reports.html', {
        'report_types': report_types,
        'report_type': report_type,
        'report_title': report_labels[report_type],
        'from_date': from_date.strftime('%Y-%m-%d'),
        'to_date': to_date.strftime('%Y-%m-%d'),
        'columns': columns,
        'rows': rows,
        'total_rows': len(rows),
    })
