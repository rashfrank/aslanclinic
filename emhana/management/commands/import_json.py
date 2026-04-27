import json
import os
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from emhana.models import Patient, Doctor, Appointment
from django.utils.dateparse import parse_datetime

class Command(BaseCommand):
    help = 'Импортирует тестовые данные из JSON файла'

    def add_arguments(self, parser):
        parser.add_argument('json_file', type=str)

    def handle(self, *args, **kwargs):
        json_file = kwargs['json_file']
        if not os.path.exists(json_file):
            self.stdout.write(self.style.ERROR(f'Файл {json_file} не найден!'))
            return

        with open(json_file, 'r', encoding='utf-8') as file:
            data = json.load(file)

        for p in data.get('patients', []):
            Patient.objects.get_or_create(
                iin=p['iin'],
                defaults={'full_name': p['full_name'], 'phone': p['phone']}
            )

        for d in data.get('doctors', []):
            user, created = User.objects.get_or_create(username=d['username'])
            if created:
                user.set_password(d['password'])
                user.first_name = d['first_name']
                user.last_name = d['last_name']
                user.save()
            Doctor.objects.get_or_create(user=user, defaults={'specialty': d['specialty']})

        for a in data.get('appointments', []):
            try:
                patient = Patient.objects.get(iin=a['patient_iin'])
                doctor = Doctor.objects.get(user__username=a['doctor_username'])
                Appointment.objects.get_or_create(
                    date_time=parse_datetime(a['date_time']),
                    patient=patient,
                    doctor=doctor,
                    defaults={'status': a['status'], 'notes': a['notes']}
                )
            except Exception as e:
                self.stdout.write(self.style.WARNING(f'Ошибка: {e}'))

        self.stdout.write(self.style.SUCCESS('Импорт успешно завершён!'))