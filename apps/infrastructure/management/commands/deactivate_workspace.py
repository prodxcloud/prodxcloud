from django.core.management.base import BaseCommand
from django.core.exceptions import ValidationError
from apps.infrastructure.models import Workspace

class Command(BaseCommand):
    help = 'Deactivate a workspace by ID or name.'

    def add_arguments(self, parser):
        parser.add_argument('identifier', type=str, help='Workspace ID or name')

    def handle(self, *args, **options):
        identifier = options['identifier']
        try:
            # Look up by primary key (UUID) first, falling back to name.
            # filter(id=<non-uuid>) raises ValidationError, so guard it.
            ws = None
            try:
                ws = Workspace.objects.filter(id=identifier).first()
            except (ValueError, ValidationError):
                ws = None
            if ws is None:
                ws = Workspace.objects.filter(name=identifier).first()
            if not ws:
                self.stdout.write(self.style.ERROR(f'Workspace {identifier} not found'))
                return
            ws.is_active = False
            ws.save()
            self.stdout.write(self.style.SUCCESS(f'Deactivated workspace {ws.name} ({ws.id})'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error: {e}')) 