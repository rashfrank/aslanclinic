from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.db.models import Count
from django.db.models.functions import TruncDate
from django.utils import timezone
from datetime import timedelta
import json
from .models import Appointment, Patient, Doctor
from django.core.paginator import Paginator
from django.http import JsonResponse


def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('emhana:dashboard')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('emhana:login')

@login_required
def dashboard_view(request):
    from django.db.models.functions import TruncMonth
    
    monthly_appointments = Appointment.objects \
        .annotate(month=TruncMonth('date_time')) \
        .values('month') \
        .annotate(count=Count('id')) \
        .order_by('month')
    
    dates = [obj['month'].strftime('%m.%Y') for obj in monthly_appointments]
    counts = [obj['count'] for obj in monthly_appointments]
    total_patients = Patient.objects.count()
    pending_appointments = Appointment.objects.filter(status='pending').count()

    status_counts = Appointment.objects.values('status').annotate(count=Count('id'))
    status_map = {'completed': 0, 'pending': 0, 'cancelled': 0}
    for s in status_counts:
        status_map[s['status']] = s['count']

    context = {
        'dates_json': json.dumps(dates),
        'counts_json': json.dumps(counts),
        'total_patients': total_patients,
        'pending_appointments': pending_appointments,
        'status_json': json.dumps([status_map['completed'], status_map['pending'], status_map['cancelled']]),
    }
    return render(request, 'dashboard.html', context)

@login_required
def appointment_list_view(request):
    appointments = Appointment.objects.all().order_by('-date_time')
    status_filter = request.GET.get('status')
    doctor_filter = request.GET.get('doctor_id')
    iin_search = request.GET.get('iin', '')
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')

    if status_filter:
        appointments = appointments.filter(status=status_filter)
    if doctor_filter:
        appointments = appointments.filter(doctor_id=doctor_filter)
    if iin_search:
        appointments = appointments.filter(patient__iin__icontains=iin_search)
    if date_from:
        appointments = appointments.filter(date_time__date__gte=date_from)
    if date_to:
        appointments = appointments.filter(date_time__date__lte=date_to)

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        data = list(appointments.values(
            'patient__full_name', 'patient__iin',
            'doctor__user__first_name', 'doctor__user__last_name',
            'doctor__specialty', 'date_time', 'status', 'notes'
        ))
        return JsonResponse({'results': data})

    paginator = Paginator(appointments, 20)
    page = request.GET.get('page')
    appointments = paginator.get_page(page)
    doctors = Doctor.objects.all()
    context = {
        'appointments': appointments,
        'doctors': doctors,
        'iin_search': iin_search,
    }
    return render(request, 'appointment_list.html', context)

@login_required
def appointment_create_view(request):
    if request.method == 'POST':
        iin = request.POST.get('iin')
        full_name = request.POST.get('full_name')
        phone = request.POST.get('phone')
        doctor_id = request.POST.get('doctor_id')
        date_time = request.POST.get('date_time')
        notes = request.POST.get('notes')
        patient, created = Patient.objects.get_or_create(
            iin=iin,
            defaults={'full_name': full_name, 'phone': phone}
        )
        Appointment.objects.create(
            patient=patient,
            doctor_id=doctor_id,
            date_time=date_time,
            notes=notes
        )
        return redirect('emhana:appointment_list')
    doctors = Doctor.objects.all()
    return render(request, 'appointment_create.html', {'doctors': doctors})