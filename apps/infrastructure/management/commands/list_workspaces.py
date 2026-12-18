from django.core.management.base import BaseCommand
from apps.infrastructure.models import Workspace
from apps.users.models import User, Organization

class Command(BaseCommand):
    help = 'List all workspaces, optionally filter by user email or organization name.'

    def add_arguments(self, parser):
        parser.add_argument('--user', type=str, help='Filter by user email')
        parser.add_argument('--organization', type=str, help='Filter by organization name')

    def handle(self, *args, **options):
        workspaces = Workspace.objects.all()
        if options['user']:
            ident = options['user']
            user = (
                User.objects.filter(email=ident).first()
                or User.objects.filter(username=ident).first()
            )
            if not user:
                self.stdout.write(self.style.ERROR(f'User {ident} not found'))
                return
            workspaces = workspaces.filter(user=user)
        if options['organization']:
            orgs = Organization.objects.filter(name=options['organization'])
            if not orgs.exists():
                self.stdout.write(self.style.ERROR(f'Organization {options["organization"]} not found'))
                return
            workspaces = workspaces.filter(organization__in=orgs)
        if not workspaces.exists():
            self.stdout.write(self.style.WARNING('No workspaces found.'))
            return
        for ws in workspaces:
            self.stdout.write(f'ID: {ws.id} | Name: {ws.name} | User: {ws.user.email} | Org: {ws.organization.name} | Active: {ws.is_active}') 