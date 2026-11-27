from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import Patient
from .forms import PatientForm
from departments.models import Department
from reports.utils import log_activity


@login_required(login_url='/login/')
def patient_list(request):
    query = request.GET.get('q', '').strip()
    dept_id = request.GET.get('department', '').strip()

    patients = Patient.objects.select_related('department').all().order_by('patient_id')
    if query:
        patients = patients.filter(
            Q(patient_name__icontains=query)
            | Q(phone__icontains=query)
            | Q(department__department_name__icontains=query)
        )
    if dept_id.isdigit():
        patients = patients.filter(department_id=int(dept_id))

    departments = Department.objects.filter(status='Active').order_by('department_name')
    return render(request, 'patients/patient_list.html', {
        'patients': patients,
        'departments': departments,
        'query': query,
        'selected_department': dept_id,
    })


@login_required(login_url='/login/')
def patient_add(request):
    form = PatientForm(request.POST or None)
    if form.is_valid():
        patient = form.save()
        log_activity('patient', 'New patient registered', f'{patient.patient_code} - {patient.patient_name}', request.user)
        messages.success(request, f'Patient "{patient.patient_name}" added successfully.')
        return redirect('patient_list')
    return render(request, 'patients/form.html', {'form': form, 'title': 'Add Patient', 'back_url': 'patient_list'})


@login_required(login_url='/login/')
def patient_edit(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    form = PatientForm(request.POST or None, instance=patient)
    if form.is_valid():
        patient = form.save()
        messages.success(request, f'Patient "{patient.patient_name}" updated successfully.')
        return redirect('patient_list')
    return render(request, 'patients/form.html', {'form': form, 'title': 'Edit Patient', 'back_url': 'patient_list'})


@login_required(login_url='/login/')
def patient_delete(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    if request.method == 'POST':
        name = patient.patient_name
        patient.delete()
        messages.success(request, f'Patient "{name}" deleted successfully.')
        return redirect('patient_list')
    return render(request, 'patients/confirm_delete.html', {'item': patient.patient_name})
