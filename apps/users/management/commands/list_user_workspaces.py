from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from apps.infrastructure.models import Workspace

User = get_user_model()

class Command(BaseCommand):
    help = 'List all workspaces for a given user by email or username.'

    def add_arguments(self, parser):
        parser.add_argument('identifier', type=str, help='Email or username of the user')

    def handle(self, *args, **options):
        identifier = options['identifier']
        user = User.objects.filter(email=identifier).first() or User.objects.filter(username=identifier).first()
        if not user:
            self.stdout.write(self.style.ERROR(f'User {identifier} not found'))
            return
        workspaces = Workspace.objects.filter(user=user)
        if not workspaces.exists():
            self.stdout.write(self.style.WARNING(f'No workspaces found for user {user.email}'))
            return
        for ws in workspaces:
            self.stdout.write(f'ID: {ws.id} | Name: {ws.name} | Org: {ws.organization.name} | Active: {ws.is_active}') 