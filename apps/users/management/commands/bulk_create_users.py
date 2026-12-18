import csv
import json
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils.crypto import get_random_string

User = get_user_model()


def generate_password():
    """Return a random password.

    Django removed ``BaseUserManager.make_random_password`` in 5.1, so we
    generate one directly with the cryptographically-secure helper.
    """
    return get_random_string(12)

class Command(BaseCommand):
    help = 'Create users from a CSV or JSON file.'

    def add_arguments(self, parser):
        parser.add_argument('file', type=str, help='Path to CSV or JSON file')

    def handle(self, *args, **options):
        file_path = options['file']
        created = 0
        try:
            if file_path.endswith('.csv'):
                with open(file_path, newline='') as csvfile:
                    reader = csv.DictReader(csvfile)
                    for row in reader:
                        email = row.get('email')
                        username = row.get('username') or email.split('@')[0]
                        password = row.get('password') or generate_password()
                        if not User.objects.filter(email=email).exists():
                            User.objects.create_user(email=email, username=username, password=password)
                            created += 1
            elif file_path.endswith('.json'):
                with open(file_path) as jsonfile:
                    data = json.load(jsonfile)
                    for row in data:
                        email = row.get('email')
                        username = row.get('username') or email.split('@')[0]
                        password = row.get('password') or generate_password()
                        if not User.objects.filter(email=email).exists():
                            User.objects.create_user(email=email, username=username, password=password)
                            created += 1
            else:
                self.stdout.write(self.style.ERROR('Unsupported file format. Use .csv or .json'))
                return
            self.stdout.write(self.style.SUCCESS(f'Created {created} users.'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error: {e}')) 