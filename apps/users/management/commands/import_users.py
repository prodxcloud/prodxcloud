import csv
import json
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils.crypto import get_random_string
from django.db import connection
import re

User = get_user_model()


def generate_password():
    """Return a random password (replacement for the removed
    ``BaseUserManager.make_random_password``)."""
    return get_random_string(12)

class Command(BaseCommand):
    help = 'Import users from CSV, JSON, or SQL (INSERT statements).'

    def add_arguments(self, parser):
        parser.add_argument('file', type=str, help='Path to CSV, JSON, or SQL file')
        parser.add_argument('--format', type=str, choices=['csv', 'json', 'sql'], default='csv', help='Import format (csv, json, or sql)')

    def handle(self, *args, **options):
        file_path = options['file']
        imported = 0
        try:
            if options['format'] == 'csv':
                with open(file_path, newline='') as csvfile:
                    reader = csv.DictReader(csvfile)
                    for row in reader:
                        email = row.get('email')
                        username = row.get('username') or email.split('@')[0]
                        password = row.get('password') or generate_password()
                        if not User.objects.filter(email=email).exists():
                            User.objects.create_user(email=email, username=username, password=password)
                            imported += 1
            elif options['format'] == 'json':
                with open(file_path) as jsonfile:
                    data = json.load(jsonfile)
                    for row in data:
                        email = row.get('email')
                        username = row.get('username') or email.split('@')[0]
                        password = row.get('password') or generate_password()
                        if not User.objects.filter(email=email).exists():
                            User.objects.create_user(email=email, username=username, password=password)
                            imported += 1
            elif options['format'] == 'sql':
                with open(file_path) as sqlfile:
                    sql = sqlfile.read()
                    # Only process INSERT INTO statements for the User table.
                    # The table name may be optionally double-quoted (as produced
                    # by export_users --format sql).
                    pattern = re.compile(
                        rf'INSERT INTO "?{re.escape(User._meta.db_table)}"? \((.*?)\) VALUES \((.*?)\);',
                        re.IGNORECASE | re.DOTALL,
                    )
                    for match in pattern.finditer(sql):
                        columns = [c.strip().strip('"') for c in match.group(1).split(',')]
                        values = [v.strip().strip("'") for v in match.group(2).split(',')]
                        data = dict(zip(columns, values))
                        email = data.get('email')
                        username = data.get('username') or email.split('@')[0]
                        password = data.get('password') or generate_password()
                        if not User.objects.filter(email=email).exists():
                            User.objects.create_user(email=email, username=username, password=password)
                            imported += 1
            else:
                self.stdout.write(self.style.ERROR('Unsupported file format. Use csv, json, or sql'))
                return
            self.stdout.write(self.style.SUCCESS(f'Imported {imported} users.'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error: {e}')) 