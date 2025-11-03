import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'wooltrack.settings')
django.setup()

from django.contrib.auth import get_user_model
from core.models import WoolBatch, ProcessingStage

User = get_user_model()

# Ensure a manufacturer user exists
username = 'manufacturer1'
password = 'pass1234'
user, created = User.objects.get_or_create(
    username=username,
    defaults={
        'role': 'manufacturer',
        'email': 'manufacturer1@example.com',
    }
)
if created:
    user.set_password(password)
    user.save()
    print(f"Created manufacturer user: {username}")
else:
    if user.role != 'manufacturer':
        user.role = 'manufacturer'
    user.set_password(password)
    user.save()
    print(f"Ensured manufacturer user exists and password is set: {username}")

# Create a processing stage for BATCH001
batch_id = 'BATCH001'
try:
    batch = WoolBatch.objects.get(batch_id=batch_id)
except WoolBatch.DoesNotExist:
    print(f"Batch {batch_id} does not exist. Please create it first.")
    raise

stage, created = ProcessingStage.objects.get_or_create(
    batch=batch,
    manufacturer=user,
    stage_type='cleaning',
    defaults={
        'status': 'in_progress',
        'notes': 'Initial cleaning stage for traceability test.'
    }
)

print(f"Processing stage {'created' if created else 'already exists'}: {stage}")
print(f"Total stages for {batch_id}: {ProcessingStage.objects.filter(batch=batch).count()}")
for s in ProcessingStage.objects.filter(batch=batch).order_by('start_date'):
    print(f"- {s.get_stage_type_display()} ({s.status}) by {s.manufacturer.username}")