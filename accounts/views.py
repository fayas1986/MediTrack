from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import HttpResponseForbidden
from django.utils import timezone
from .models import DoctorProfile, NurseProfile, UserProfile, AdminProfile
from .forms import DoctorForm, NurseForm, RegisterForm
from reports.models import HospitalSettings
from reports.utils import log_activity
from functools import wraps


def user_is_admin(user):
    if not user.is_authenticated:
        return False
    if user.is_superuser or user.is_staff:
        return True
    return UserProfile.objects.filter(user=user, role='Admin').exists()


def admin_required(view_func):
    @wraps(view_func)
    @login_required(login_url='/login/')
    def wrapper(request, *args, **kwargs):
        if not user_is_admin(request.user):
            return HttpResponseForbidden("Only admins can access this page.")
        return view_func(request, *args, **kwargs)
    return wrapper


def login_view(request):
    if request.user.is_authenticated:
        return redirect('index')

    error = None
    if request.method == 'POST':
        identifier = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=identifier, password=password)

        if user is None and '@' in identifier:
            matched = User.objects.filter(email__iexact=identifier).first()
            if matched:
                user = authenticate(request, username=matched.username, password=password)

        if user is not None:
            login(request, user)

            if UserProfile.objects.filter(user=user, role='Admin').exists():
                admin_profile = AdminProfile.objects.filter(user=user).first()
                if admin_profile:
                    admin_profile.last_login = timezone.now()
                    admin_profile.save(update_fields=['last_login'])

            return redirect('index')
        else:
            error = 'Invalid username/email or password.'

    hospital_settings = HospitalSettings.get_solo()
    return render(request, 'login.html', {
        'error': error,
        'hospital_settings': hospital_settings,
    })


def register_view(request):
    if request.user.is_authenticated:
        return redirect('index')

    form = RegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        log_activity('staff', 'New account registered', f'{user.get_full_name() or user.username} ({user.email})', user)
        login(request, user)
        messages.success(request, 'Account created successfully! Welcome to Hospital Management.')
        return redirect('index')

    hospital_settings = HospitalSettings.get_solo()
    return render(request, 'register.html', {
        'form': form,
        'hospital_settings': hospital_settings,
    })


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required(login_url='/login/')
def settings_view(request):
    user = request.user
    user_profile = getattr(user, 'user_profile', None)
    hospital_settings = HospitalSettings.get_solo()

    if request.method == 'POST':
        section = request.POST.get('section', 'profile')

        if section == 'hospital':
            hospital_settings.hospital_name = request.POST.get('hospital_name', '').strip() or 'Hospital Management'
            hospital_settings.tagline = request.POST.get('tagline', '').strip() or 'Better Care. Healthier Tomorrow.'
            hospital_settings.contact_email = request.POST.get('contact_email', '').strip()
            hospital_settings.contact_phone = request.POST.get('contact_phone', '').strip()
            hospital_settings.address = request.POST.get('address', '').strip()
            hospital_settings.save()
            messages.success(request, 'Hospital settings updated successfully.')
            return redirect('settings')

        user.first_name = request.POST.get('first_name', '').strip()
        user.last_name = request.POST.get('last_name', '').strip()
        user.email = request.POST.get('email', '').strip()
        user.save()

        if user_profile is not None:
            user_profile.phone_number = request.POST.get('phone_number', '').strip()
            user_profile.save(update_fields=['phone_number'])

        new_password = request.POST.get('password', '').strip()
        if new_password:
            user.set_password(new_password)
            user.save()
            update_session_auth_hash(request, user)

        messages.success(request, 'Account profile updated successfully.')
        return redirect('settings')

    return render(request, 'settings.html', {
        'user': user,
        'user_profile': user_profile,
        'hospital_settings': hospital_settings,
    })


edit_profile = settings_view


@admin_required
def doctor_list(request):
    doctors = DoctorProfile.objects.select_related('user', 'department').order_by('user__last_name', 'user__first_name')
    return render(request, 'accounts/doctor_list.html', {'doctors': doctors})


@admin_required
def doctor_add(request):
    form = DoctorForm(request.POST or None)
    if form.is_valid():
        admin_profile = AdminProfile.objects.filter(user=request.user).first()
        doctor = form.save(created_by_admin=admin_profile)
        messages.success(request, f'Doctor "{doctor}" added successfully.')
        return redirect('doctor_list')
    return render(request, 'accounts/form.html', {
        'form': form,
        'title': 'Add Doctor',
        'subtitle': 'Create a doctor account and complete their profile.',
        'back_url': 'doctor_list'
    })


@admin_required
def doctor_edit(request, pk):
    doctor = get_object_or_404(DoctorProfile, pk=pk)
    form = DoctorForm(request.POST or None, instance=doctor)
    if form.is_valid():
        doctor = form.save()
        messages.success(request, f'Doctor "{doctor}" updated successfully.')
        return redirect('doctor_list')
    return render(request, 'accounts/form.html', {
        'form': form,
        'title': 'Edit Doctor',
        'subtitle': 'Update doctor account and profile details.',
        'back_url': 'doctor_list'
    })


@admin_required
def doctor_delete(request, pk):
    doctor = get_object_or_404(DoctorProfile, pk=pk)
    if request.method == 'POST':
        doctor_name = str(doctor)
        doctor.delete()
        messages.success(request, f'Doctor "{doctor_name}" deleted successfully.')
        return redirect('doctor_list')
    return render(request, 'accounts/confirm_delete.html', {'item': str(doctor)})


@admin_required
def nurse_list(request):
    nurses = NurseProfile.objects.select_related('user', 'department').order_by('user__last_name', 'user__first_name')
    return render(request, 'accounts/nurse_list.html', {'nurses': nurses})


@admin_required
def nurse_add(request):
    form = NurseForm(request.POST or None)
    if form.is_valid():
        admin_profile = AdminProfile.objects.filter(user=request.user).first()
        nurse = form.save(created_by_admin=admin_profile)
        messages.success(request, f'Nurse "{nurse}" added successfully.')
        return redirect('nurse_list')
    return render(request, 'accounts/form.html', {
        'form': form,
        'title': 'Add Nurse',
        'subtitle': 'Create a nurse account and complete their profile.',
        'back_url': 'nurse_list'
    })


@admin_required
def nurse_edit(request, pk):
    nurse = get_object_or_404(NurseProfile, pk=pk)
    form = NurseForm(request.POST or None, instance=nurse)
    if form.is_valid():
        nurse = form.save()
        messages.success(request, f'Nurse "{nurse}" updated successfully.')
        return redirect('nurse_list')
    return render(request, 'accounts/form.html', {
        'form': form,
        'title': 'Edit Nurse',
        'subtitle': 'Update nurse account and profile details.',
        'back_url': 'nurse_list'
    })


@admin_required
def nurse_delete(request, pk):
    nurse = get_object_or_404(NurseProfile, pk=pk)
    if request.method == 'POST':
        nurse_name = str(nurse)
        nurse.delete()
        messages.success(request, f'Nurse "{nurse_name}" deleted successfully.')
        return redirect('nurse_list')
    return render(request, 'accounts/confirm_delete.html', {'item': str(nurse)})