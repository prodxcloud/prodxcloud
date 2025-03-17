from celery import Celery
import os

# CELERY SETTINGS
CELERY_BROKER_URL = os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0")
CELERY_RESULT_BACKEND = os.getenv("CELERY_RESULT_BACKEND", "redis://localhost:6379/0")

# Optional Celery Configurations
CELERY_ACCEPT_CONTENT = ['json']  # Content types to accept
CELERY_TASK_SERIALIZER = 'json'  # Serialize tasks in JSON format
CELERY_RESULT_SERIALIZER = 'json'
CELERY_TIMEZONE = 'UTC'  # Ensure it matches your Django TIME_ZONE


Here’s how you can update the settings.py file in your Django project to integrate Celery and Redis:

Update settings.py
python
Copy code
from celery import Celery
import os

# CELERY SETTINGS
CELERY_BROKER_URL = os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0")
CELERY_RESULT_BACKEND = os.getenv("CELERY_RESULT_BACKEND", "redis://localhost:6379/0")

# Optional Celery Configurations
CELERY_ACCEPT_CONTENT = ['json']  # Content types to accept
CELERY_TASK_SERIALIZER = 'json'  # Serialize tasks in JSON format
CELERY_RESULT_SERIALIZER = 'json'
CELERY_TIMEZONE = 'UTC'  # Ensure it matches your Django TIME_ZONE
Create celery.py in Your Django Project
In the root of your Django project (same directory as settings.py), create a file named celery.py to configure Celery:


from __future__ import absolute_import, unicode_literals
import os
from celery import Celery

# Set the default Django settings module for the 'celery' program.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'your_project_name.settings')  # Replace 'your_project_name'

app = Celery('your_project_name')

# Using a string here means the worker doesn't have to serialize
# the configuration object to child processes.
app.config_from_object('django.conf:settings', namespace='CELERY')

# Load task modules from all registered Django app configs.
app.autodiscover_tasks()


@app.task(bind=True)
def debug_task(self):
    print(f'Request: {self.request!r}')


Update __init__.py in Your Django Project
Modify the __init__.py file in the root of your Django project to ensure Celery is loaded with Django:

from __future__ import absolute_import, unicode_literals

# This will make sure the app is always imported when
# Django starts, and shared tasks use this app.
from .celery import app as celery_app

__all__ = ('celery_app',)


Creating Tasks in Your Django App
Create a file named tasks.py in any of your apps to define Celery tasks:

from celery import shared_task

@shared_task
def example_task(x, y):
    return x + y



Here’s how you can update the settings.py file in your Django project to integrate Celery and Redis:

Update settings.py
python
Copy code
from celery import Celery
import os

# CELERY SETTINGS
CELERY_BROKER_URL = os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0")
CELERY_RESULT_BACKEND = os.getenv("CELERY_RESULT_BACKEND", "redis://localhost:6379/0")

# Optional Celery Configurations
CELERY_ACCEPT_CONTENT = ['json']  # Content types to accept
CELERY_TASK_SERIALIZER = 'json'  # Serialize tasks in JSON format
CELERY_RESULT_SERIALIZER = 'json'
CELERY_TIMEZONE = 'UTC'  # Ensure it matches your Django TIME_ZONE
Create celery.py in Your Django Project
In the root of your Django project (same directory as settings.py), create a file named celery.py to configure Celery:

python
Copy code
from __future__ import absolute_import, unicode_literals
import os
from celery import Celery

# Set the default Django settings module for the 'celery' program.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'your_project_name.settings')  # Replace 'your_project_name'

app = Celery('your_project_name')

# Using a string here means the worker doesn't have to serialize
# the configuration object to child processes.
app.config_from_object('django.conf:settings', namespace='CELERY')

# Load task modules from all registered Django app configs.
app.autodiscover_tasks()


@app.task(bind=True)
def debug_task(self):
    print(f'Request: {self.request!r}')
Update __init__.py in Your Django Project
Modify the __init__.py file in the root of your Django project to ensure Celery is loaded with Django:

python
Copy code
from __future__ import absolute_import, unicode_literals

# This will make sure the app is always imported when
# Django starts, and shared tasks use this app.
from .celery import app as celery_app

__all__ = ('celery_app',)
Creating Tasks in Your Django App
Create a file named tasks.py in any of your apps to define Celery tasks:

python
Copy code
from celery import shared_task

@shared_task
def example_task(x, y):
    return x + y
Testing the Celery Setup
Start Redis (already done via Kubernetes setup).
Start the Celery Worker:
bash
Copy code
celery -A your_project_name worker --loglevel=info
Run a Task (e.g., from the Django shell):
bash
Copy code
from your_app.tasks import example_task
example_task.delay(4, 6)  # Outputs 10 asynchronously
Flower Monitoring
Access the Flower dashboard through the service's LoadBalancer or ClusterIP. By default, it will be available at http://<FLOWER_SERVICE_EXTERNAL_IP>:5555.


docker build -t xxxxxxxxxxx.dkr.ecr.us-west-2.amazonaws.com/prodxcloud-backend/celery-worker:staging -f Dockerfile-celery .
docker push xxxxxxxxxxx.dkr.ecr.us-west-2.amazonaws.com/prodxcloud-backend/celery-worker:staging