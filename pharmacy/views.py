from datetime import timedelta
from decimal import Decimal
from django.contrib import messages
from django.db import transaction
from django.db.models import F, Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from accounts.views import admin_required
from inventory.models import InventoryMedicine
from reports.utils import log_activity
from .forms import PharmacyDispenseForm, QuickRestockForm
from .models import PharmacyDispense


@admin_required
def pharmacy_home(request):
    today = timezone.localdate()
    soon_cutoff = today + timedelta(days=30)

    search = request.GET.get('q', '').strip()
    stock_filter = request.GET.get('stock', '').strip()

    medicines_qs = InventoryMedicine.objects.order_by('medicine_name')
    if search:
        medicines_qs = medicines_qs.filter(
            Q(medicine_name__icontains=search) | Q(category__icontains=search)
        )

    if stock_filter == 'low':
        medicines_qs = medicines_qs.filter(quantity__lte=20)
    elif stock_filter == 'expiring':
        medicines_qs = medicines_qs.filter(
            expiry_date__gte=today,
            expiry_date__lte=soon_cutoff,
        )
    elif stock_filter == 'expired':
        medicines_qs = medicines_qs.filter(expiry_date__lt=today)

    dispenses_qs = PharmacyDispense.objects.select_related(
        'patient',
        'prescription',
        'medicine',
    ).order_by('-dispensed_date', '-dispense_id')
    if search:
        dispenses_qs = dispenses_qs.filter(
            Q(patient__patient_name__icontains=search)
            | Q(medicine__medicine_name__icontains=search)
            | Q(dispensed_by__icontains=search)
        )

    all_meds = InventoryMedicine.objects.all()
    total_medicines = all_meds.count()
    low_stock_count = all_meds.filter(quantity__lte=20).count()
    expiring_soon_count = all_meds.filter(
        expiry_date__gte=today,
        expiry_date__lte=soon_cutoff,
    ).count()
    expired_count = all_meds.filter(expiry_date__lt=today).count()
    total_dispenses = PharmacyDispense.objects.count()
    total_revenue = PharmacyDispense.objects.aggregate(total=Sum('total_amount'))['total'] or Decimal('0.00')

    return render(
        request,
        'pharmacy/pharmacy_home.html',
        {
            'medicines': medicines_qs,
            'dispenses': dispenses_qs[:30],
            'today': today,
            'soon_cutoff': soon_cutoff,
            'search': search,
            'stock_filter': stock_filter,
            'total_medicines': total_medicines,
            'low_stock_count': low_stock_count,
            'expiring_soon_count': expiring_soon_count,
            'expired_count': expired_count,
            'total_dispenses': total_dispenses,
            'total_revenue': total_revenue,
        },
    )


@admin_required
def dispense_create(request):
    initial = {}
    med_id = request.GET.get('medicine')
    if med_id and med_id.isdigit():
        initial['medicine'] = int(med_id)

    if request.method == 'POST':
        form = PharmacyDispenseForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                med = InventoryMedicine.objects.select_for_update().get(
                    pk=form.cleaned_data['medicine'].pk
                )
                qty = form.cleaned_data['quantity_dispensed']
                today = timezone.localdate()

                if med.expiry_date and med.expiry_date < today:
                    form.add_error(
                        'medicine',
                        f'{med.medicine_name} expired on {med.expiry_date:%d-%m-%Y}.',
                    )
                elif med.quantity < qty:
                    form.add_error(
                        'quantity_dispensed',
                        f'Only {med.quantity} {med.unit} available in stock.',
                    )
                else:
                    med.quantity = F('quantity') - qty
                    med.save(update_fields=['quantity'])

                    dispense = form.save(commit=False)
                    dispense.unit_price_at_dispense = med.unit_price
                    dispense.total_amount = Decimal(qty) * med.unit_price
                    dispense.dispensed_by = request.user.get_full_name() or request.user.username
                    dispense.save()

                    log_activity(
                        'pharmacy',
                        f'Medicine dispensed: {med.medicine_name}',
                        f'{qty} {med.unit} to {dispense.patient.patient_name}',
                        request.user,
                    )
                    messages.success(
                        request,
                        f'Dispensed {qty} {med.unit} of {med.medicine_name} ({dispense.dispense_code}).',
                    )
                    return redirect('pharmacy_home')
    else:
        form = PharmacyDispenseForm(initial=initial)

    return render(
        request,
        'pharmacy/dispense_form.html',
        {
            'form': form,
            'title': 'Dispense Medicine',
            'is_edit': False,
        },
    )


@admin_required
def dispense_edit(request, pk):
    dispense = get_object_or_404(PharmacyDispense, pk=pk)

    if request.method == 'POST':
        form = PharmacyDispenseForm(request.POST, instance=dispense)
        if form.is_valid():
            with transaction.atomic():
                locked_dispense = PharmacyDispense.objects.select_for_update().get(pk=dispense.pk)
                old_med_id = locked_dispense.medicine_id
                old_qty = locked_dispense.quantity_dispensed
                new_med = form.cleaned_data['medicine']
                new_qty = form.cleaned_data['quantity_dispensed']

                med_ids = sorted({old_med_id, new_med.pk})
                locked_meds = {
                    m.pk: m
                    for m in InventoryMedicine.objects.select_for_update()
                    .filter(pk__in=med_ids)
                    .order_by('pk')
                }

                target_med = locked_meds[new_med.pk]
                if old_med_id == new_med.pk:
                    delta = new_qty - old_qty
                    if delta > 0 and target_med.quantity < delta:
                        form.add_error(
                            'quantity_dispensed',
                            f'Only {target_med.quantity + old_qty} {target_med.unit} total available.',
                        )
                    else:
                        if delta != 0:
                            target_med.quantity = F('quantity') - delta
                            target_med.save(update_fields=['quantity'])
                        updated = form.save(commit=False)
                        updated.unit_price_at_dispense = target_med.unit_price
                        updated.total_amount = Decimal(new_qty) * target_med.unit_price
                        updated.save()
                        log_activity(
                            'pharmacy',
                            f'Dispense updated: {locked_dispense.dispense_code}',
                            f'{target_med.medicine_name} x{new_qty}',
                            request.user,
                        )
                        messages.success(request, f'Dispense {locked_dispense.dispense_code} updated.')
                        return redirect('pharmacy_home')
                else:
                    if target_med.quantity < new_qty:
                        form.add_error(
                            'quantity_dispensed',
                            f'Only {target_med.quantity} {target_med.unit} available in {target_med.medicine_name}.',
                        )
                    else:
                        prev_med = locked_meds[old_med_id]
                        prev_med.quantity = F('quantity') + old_qty
                        prev_med.save(update_fields=['quantity'])

                        target_med.quantity = F('quantity') - new_qty
                        target_med.save(update_fields=['quantity'])

                        updated = form.save(commit=False)
                        updated.unit_price_at_dispense = target_med.unit_price
                        updated.total_amount = Decimal(new_qty) * target_med.unit_price
                        updated.save()
                        log_activity(
                            'pharmacy',
                            f'Dispense updated: {locked_dispense.dispense_code}',
                            f'Switched to {target_med.medicine_name} x{new_qty}',
                            request.user,
                        )
                        messages.success(request, f'Dispense {locked_dispense.dispense_code} updated.')
                        return redirect('pharmacy_home')
    else:
        form = PharmacyDispenseForm(instance=dispense)

    return render(
        request,
        'pharmacy/dispense_form.html',
        {
            'form': form,
            'title': f'Edit Dispense {dispense.dispense_code}',
            'is_edit': True,
            'dispense': dispense,
        },
    )


@admin_required
def dispense_delete(request, pk):
    dispense = get_object_or_404(PharmacyDispense, pk=pk)

    if request.method == 'POST':
        with transaction.atomic():
            locked_dispense = PharmacyDispense.objects.select_for_update().get(pk=dispense.pk)
            med = InventoryMedicine.objects.select_for_update().get(pk=locked_dispense.medicine_id)
            med.quantity = F('quantity') + locked_dispense.quantity_dispensed
            med.save(update_fields=['quantity'])
            code = locked_dispense.dispense_code
            med_name = med.medicine_name
            qty = locked_dispense.quantity_dispensed
            locked_dispense.delete()

        log_activity(
            'pharmacy',
            f'Dispense reversed: {code}',
            f'Restored {qty} units of {med_name} to stock',
            request.user,
        )
        messages.success(request, f'Reversed dispense {code} and restored {qty} units to inventory.')
        return redirect('pharmacy_home')

    return render(
        request,
        'pharmacy/confirm_delete.html',
        {
            'object_name': f'{dispense.dispense_code} ({dispense.medicine.medicine_name} x{dispense.quantity_dispensed})',
            'cancel_url': 'pharmacy_home',
        },
    )


@admin_required
def restock_medicine(request):
    initial = {}
    med_id = request.GET.get('medicine')
    if med_id and med_id.isdigit():
        initial['medicine'] = int(med_id)

    if request.method == 'POST':
        form = QuickRestockForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                med = InventoryMedicine.objects.select_for_update().get(
                    pk=form.cleaned_data['medicine'].pk
                )
                add_qty = form.cleaned_data['add_quantity']
                new_exp = form.cleaned_data.get('expiry_date')
                med.quantity = F('quantity') + add_qty
                update_fields = ['quantity']
                if new_exp:
                    med.expiry_date = new_exp
                    update_fields.append('expiry_date')
                med.save(update_fields=update_fields)

            log_activity(
                'pharmacy',
                f'Pharmacy restock: {med.medicine_name}',
                f'Added {add_qty} {med.unit}',
                request.user,
            )
            messages.success(request, f'Restocked {add_qty} {med.unit} of {med.medicine_name}.')
            return redirect('pharmacy_home')
    else:
        form = QuickRestockForm(initial=initial)

    return render(
        request,
        'pharmacy/restock_form.html',
        {
            'form': form,
            'title': 'Restock Medicine',
        },
    )
