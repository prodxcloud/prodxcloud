from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from apps.users.models import Organization

User = get_user_model()

class Command(BaseCommand):
    help = 'List all users, optionally filter by active status or organization name.'

    def add_arguments(self, parser):
        parser.add_argument('--active', action='store_true', help='Filter by active users only')
        parser.add_argument('--organization', type=str, help='Filter by organization name')

    def handle(self, *args, **options):
        users = User.objects.all()
        if options['active']:
            users = users.filter(is_active=True)
        if options['organization']:
            orgs = Organization.objects.filter(name=options['organization'])
            if not orgs.exists():
                self.stdout.write(self.style.ERROR(f'Organization {options["organization"]} not found'))
                return
            users = users.filter(organization__in=orgs)
        if not users.exists():
            self.stdout.write(self.style.WARNING('No users found.'))
            return
        for user in users:
            self.stdout.write(f'ID: {user.id} | Email: {user.email} | Active: {user.is_active} | Org: {getattr(user.organization, "name", "-")}') 