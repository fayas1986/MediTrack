from datetime import timedelta
from django.contrib import messages
from django.db import transaction
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from accounts.views import admin_required
from reports.utils import log_activity
from .forms import BloodDonorForm, BloodRequestForm, BloodUnitForm
from .models import BLOOD_GROUP_CHOICES, BloodDonor, BloodRequest, BloodUnit


@admin_required
def bloodbank_home(request):
    today = timezone.localdate()
    soon_cutoff = today + timedelta(days=7)
    group_filter = request.GET.get('group', '').strip()
    search = request.GET.get('q', '').strip()

    available_units = BloodUnit.objects.filter(
        status='Available',
        expiry_date__gte=today,
    )

    group_counts_raw = dict(
        available_units.values('blood_group')
        .annotate(total=Count('unit_id'))
        .values_list('blood_group', 'total')
    )
    group_summary = [
        {'group': code, 'count': group_counts_raw.get(code, 0)}
        for code, _ in BLOOD_GROUP_CHOICES
    ]

    units_qs = BloodUnit.objects.select_related('donor').order_by('expiry_date', 'unit_id')
    if group_filter:
        units_qs = units_qs.filter(blood_group=group_filter)
    if search:
        units_qs = units_qs.filter(
            Q(bag_code__icontains=search)
            | Q(blood_group__icontains=search)
            | Q(component_type__icontains=search)
            | Q(donor__donor_name__icontains=search)
        )

    requests_qs = BloodRequest.objects.select_related('patient').order_by(
        '-request_date',
        '-request_id',
    )
    if group_filter:
        requests_qs = requests_qs.filter(blood_group=group_filter)
    if search:
        requests_qs = requests_qs.filter(
            Q(patient__patient_name__icontains=search)
            | Q(blood_group__icontains=search)
            | Q(component_type__icontains=search)
        )

    return render(
        request,
        'bloodbank/bloodbank_home.html',
        {
            'today': today,
            'soon_cutoff': soon_cutoff,
            'group_summary': group_summary,
            'blood_groups': [code for code, _ in BLOOD_GROUP_CHOICES],
            'group_filter': group_filter,
            'search': search,
            'total_available_units': available_units.count(),
            'expiring_soon_units': available_units.filter(expiry_date__lte=soon_cutoff).count(),
            'total_donors': BloodDonor.objects.filter(eligible=True).count(),
            'pending_requests_count': BloodRequest.objects.filter(status='Pending').count(),
            'units': units_qs[:15],
            'requests': requests_qs[:20],
        },
    )


@admin_required
def donor_list(request):
    search = request.GET.get('q', '').strip()
    group_filter = request.GET.get('group', '').strip()

    donors = BloodDonor.objects.all()
    if group_filter:
        donors = donors.filter(blood_group=group_filter)
    if search:
        donors = donors.filter(
            Q(donor_name__icontains=search)
            | Q(phone__icontains=search)
            | Q(blood_group__icontains=search)
        )

    return render(
        request,
        'bloodbank/donor_list.html',
        {
            'donors': donors,
            'search': search,
            'group_filter': group_filter,
            'blood_groups': [code for code, _ in BLOOD_GROUP_CHOICES],
        },
    )


@admin_required
def donor_create(request):
    if request.method == 'POST':
        form = BloodDonorForm(request.POST)
        if form.is_valid():
            donor = form.save()
            log_activity(
                'bloodbank',
                f'Donor registered: {donor.donor_name}',
                f'Blood group {donor.blood_group}',
                request.user,
            )
            messages.success(request, f'Blood donor {donor.donor_name} ({donor.donor_code}) registered.')
            return redirect('bloodbank_donor_list')
    else:
        form = BloodDonorForm()

    return render(
        request,
        'bloodbank/form.html',
        {
            'form': form,
            'title': 'Register Blood Donor',
            'cancel_url': 'bloodbank_donor_list',
        },
    )


@admin_required
def donor_edit(request, pk):
    donor = get_object_or_404(BloodDonor, pk=pk)
    if request.method == 'POST':
        form = BloodDonorForm(request.POST, instance=donor)
        if form.is_valid():
            donor = form.save()
            log_activity(
                'bloodbank',
                f'Donor updated: {donor.donor_name}',
                f'Blood group {donor.blood_group}',
                request.user,
            )
            messages.success(request, f'Donor {donor.donor_name} updated.')
            return redirect('bloodbank_donor_list')
    else:
        form = BloodDonorForm(instance=donor)

    return render(
        request,
        'bloodbank/form.html',
        {
            'form': form,
            'title': f'Edit Donor {donor.donor_code}',
            'cancel_url': 'bloodbank_donor_list',
        },
    )


@admin_required
def donor_delete(request, pk):
    donor = get_object_or_404(BloodDonor, pk=pk)
    if request.method == 'POST':
        name = donor.donor_name
        donor.delete()
        log_activity('bloodbank', f'Donor removed: {name}', '', request.user)
        messages.success(request, f'Donor {name} removed.')
        return redirect('bloodbank_donor_list')

    return render(
        request,
        'bloodbank/confirm_delete.html',
        {
            'object_name': f'{donor.donor_name} ({donor.blood_group})',
            'cancel_url': 'bloodbank_donor_list',
        },
    )


@admin_required
def unit_list(request):
    today = timezone.localdate()
    search = request.GET.get('q', '').strip()
    group_filter = request.GET.get('group', '').strip()
    status_filter = request.GET.get('status', '').strip()

    units = BloodUnit.objects.select_related('donor').order_by('expiry_date', 'unit_id')
    if group_filter:
        units = units.filter(blood_group=group_filter)
    if status_filter:
        units = units.filter(status=status_filter)
    if search:
        units = units.filter(
            Q(bag_code__icontains=search)
            | Q(component_type__icontains=search)
            | Q(donor__donor_name__icontains=search)
        )

    return render(
        request,
        'bloodbank/unit_list.html',
        {
            'units': units,
            'today': today,
            'search': search,
            'group_filter': group_filter,
            'status_filter': status_filter,
            'blood_groups': [code for code, _ in BLOOD_GROUP_CHOICES],
            'status_choices': [code for code, _ in BloodUnit.STATUS_CHOICES],
        },
    )


@admin_required
def unit_create(request):
    if request.method == 'POST':
        form = BloodUnitForm(request.POST)
        if form.is_valid():
            unit = form.save()
            log_activity(
                'bloodbank',
                f'Blood unit logged: {unit.bag_code}',
                f'{unit.blood_group} {unit.component_type} ({unit.volume_ml} ml)',
                request.user,
            )
            messages.success(request, f'Blood bag {unit.bag_code} added to inventory.')
            return redirect('bloodbank_unit_list')
    else:
        form = BloodUnitForm()

    return render(
        request,
        'bloodbank/form.html',
        {
            'form': form,
            'title': 'Add Blood Bag Unit',
            'cancel_url': 'bloodbank_unit_list',
        },
    )


@admin_required
def unit_edit(request, pk):
    unit = get_object_or_404(BloodUnit, pk=pk)
    if request.method == 'POST':
        form = BloodUnitForm(request.POST, instance=unit)
        if form.is_valid():
            unit = form.save()
            log_activity(
                'bloodbank',
                f'Blood unit updated: {unit.bag_code}',
                f'Status: {unit.status}',
                request.user,
            )
            messages.success(request, f'Blood bag {unit.bag_code} updated.')
            return redirect('bloodbank_unit_list')
    else:
        form = BloodUnitForm(instance=unit)

    return render(
        request,
        'bloodbank/form.html',
        {
            'form': form,
            'title': f'Edit Blood Unit {unit.bag_code}',
            'cancel_url': 'bloodbank_unit_list',
        },
    )


@admin_required
def unit_delete(request, pk):
    unit = get_object_or_404(BloodUnit, pk=pk)
    if request.method == 'POST':
        bag_code = unit.bag_code
        unit.delete()
        log_activity('bloodbank', f'Blood unit removed: {bag_code}', '', request.user)
        messages.success(request, f'Blood unit {bag_code} removed.')
        return redirect('bloodbank_unit_list')

    return render(
        request,
        'bloodbank/confirm_delete.html',
        {
            'object_name': f'{unit.bag_code} ({unit.blood_group} {unit.component_type})',
            'cancel_url': 'bloodbank_unit_list',
        },
    )


@admin_required
def request_create(request):
    if request.method == 'POST':
        form = BloodRequestForm(request.POST)
        if form.is_valid():
            blood_req = form.save()
            log_activity(
                'bloodbank',
                f'Blood request created: {blood_req.request_code}',
                f'{blood_req.patient.patient_name} - {blood_req.blood_group} ({blood_req.units_requested} units)',
                request.user,
            )
            messages.success(
                request,
                f'Blood request {blood_req.request_code} created for {blood_req.patient.patient_name}.',
            )
            return redirect('bloodbank_home')
    else:
        form = BloodRequestForm()

    return render(
        request,
        'bloodbank/form.html',
        {
            'form': form,
            'title': 'New Blood Request',
            'cancel_url': 'bloodbank_home',
        },
    )


@admin_required
@require_POST
def request_issue(request, pk):
    today = timezone.localdate()
    with transaction.atomic():
        blood_req = get_object_or_404(BloodRequest.objects.select_for_update(), pk=pk)
        if blood_req.status != 'Pending':
            messages.error(request, f'Request {blood_req.request_code} is already {blood_req.status}.')
            return redirect('bloodbank_home')

        candidate_units = list(
            BloodUnit.objects.select_for_update()
            .filter(
                blood_group=blood_req.blood_group,
                component_type=blood_req.component_type,
                status='Available',
                expiry_date__gte=today,
            )
            .order_by('expiry_date', 'unit_id')[: blood_req.units_requested]
        )

        if len(candidate_units) < blood_req.units_requested:
            messages.error(
                request,
                f'Insufficient available non-expired {blood_req.blood_group} '
                f'{blood_req.component_type} stock: needed {blood_req.units_requested}, '
                f'found {len(candidate_units)}.',
            )
            return redirect('bloodbank_home')

        unit_ids = [u.unit_id for u in candidate_units]
        bag_codes = ', '.join(u.bag_code for u in candidate_units)
        BloodUnit.objects.filter(unit_id__in=unit_ids).update(status='Issued')

        blood_req.status = 'Issued'
        blood_req.issued_at = timezone.now()
        blood_req.save(update_fields=['status', 'issued_at'])

    log_activity(
        'bloodbank',
        f'Blood units issued: {blood_req.request_code}',
        f'{blood_req.units_requested} unit(s) ({bag_codes}) to {blood_req.patient.patient_name}',
        request.user,
    )
    messages.success(
        request,
        f'Issued {blood_req.units_requested} unit(s) ({bag_codes}) for {blood_req.request_code}.',
    )
    return redirect('bloodbank_home')


@admin_required
@require_POST
def request_cancel(request, pk):
    with transaction.atomic():
        blood_req = get_object_or_404(BloodRequest.objects.select_for_update(), pk=pk)
        if blood_req.status != 'Pending':
            messages.error(request, f'Only pending requests can be cancelled.')
            return redirect('bloodbank_home')
        blood_req.status = 'Cancelled'
        blood_req.save(update_fields=['status'])

    log_activity(
        'bloodbank',
        f'Blood request cancelled: {blood_req.request_code}',
        f'Patient: {blood_req.patient.patient_name}',
        request.user,
    )
    messages.success(request, f'Request {blood_req.request_code} cancelled.')
    return redirect('bloodbank_home')
