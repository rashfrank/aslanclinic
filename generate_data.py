import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from faker import Faker
from django.contrib.auth.models import User
from emhana.models import Patient, Doctor, Appointment
import random
from datetime import datetime

fake = Faker('ru_RU')

# Удаляем старые данные
Appointment.objects.all().delete()
Patient.objects.all().delete()
Doctor.objects.filter(user__username__startswith='doc_').delete()
User.objects.filter(username__startswith='doc_').delete()

# Создаём врачей
doctors_data = [
    ('Смагулова', 'Алия', 'Терапевт'),
    ('Байжанов', 'Асет', 'Хирург'),
    ('Нурланова', 'Гульмира', 'Кардиолог'),
    ('Сейткали', 'Данияр', 'Невролог'),
    ('Жакупова', 'Меруерт', 'Педиатр'),
    ('Абенов', 'Руслан', 'Офтальмолог'),
]

doctors = []
for i, (last, first, specialty) in enumerate(doctors_data):
    username = f'doc_{i+1}'
    user, created = User.objects.get_or_create(username=username)
    if created:
        user.set_password('pass123')
        user.first_name = first
        user.last_name = last
        user.save()
    doc, _ = Doctor.objects.get_or_create(user=user, defaults={'specialty': specialty})
    doctors.append(doc)

# Реальные симптомы
symptoms = [
    'Жалобы на головную боль и головокружение',
    'Высокая температура, кашель, насморк',
    'Боли в животе, тошнота',
    'Плановый осмотр',
    'Боли в спине и пояснице',
    'Аллергическая реакция, сыпь на коже',
    'Слабость, быстрая утомляемость',
    'Боли в груди, одышка',
    'Повышенное давление',
    'Боли в суставах',
    'Нарушение сна, стресс',
    'Боли в горле, затруднённое глотание',
    'Отёки ног',
    'Нарушение зрения',
    'Диабет, контроль сахара',
    'Боли в сердце, учащённый пульс',
    'Травма, ушиб',
    'Профилактический осмотр',
    'Боли в ухе, снижение слуха',
    'Проблемы с желудком, изжога',
]

print('Генерируем данные...')
for i in range(1000):
    iin = str(random.randint(800101000000, 991231999999))
    patient, _ = Patient.objects.get_or_create(
        iin=iin,
        defaults={
            'full_name': fake.name(),
            'phone': fake.phone_number()
        }
    )
    Appointment.objects.create(
        patient=patient,
        doctor=random.choice(doctors),
        date_time=fake.date_time_between(start_date='-1y', end_date='now'),
        status=random.choice(['pending', 'completed', 'cancelled']),
        notes=random.choice(symptoms)
    )

print('Готово! Создано 1000 записей, 6 врачей.')