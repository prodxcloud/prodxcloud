from django.core.management.base import BaseCommand
from apps.infrastructure.models import CloudOperation, Workspace

class Command(BaseCommand):
    help = 'List all cloud operations, optionally filter by status, type, or workspace.'

    def add_arguments(self, parser):
        parser.add_argument('--status', type=str, help='Filter by status')
        parser.add_argument('--type', type=str, help='Filter by operation type')
        parser.add_argument('--workspace', type=str, help='Filter by workspace ID or name')

    def handle(self, *args, **options):
        ops = CloudOperation.objects.all()
        if options['status']:
            ops = ops.filter(status__iexact=options['status'])
        if options['type']:
            ops = ops.filter(operation_type__iexact=options['type'])
        if options['workspace']:
            ws = None
            try:
                ws = Workspace.objects.filter(id=options['workspace']).first()
            except Exception:
                ws = None
            if ws is None:
                ws = Workspace.objects.filter(name=options['workspace']).first()
            if not ws:
                self.stdout.write(self.style.ERROR(f'Workspace {options["workspace"]} not found'))
                return
            ops = ops.filter(workspace=ws)
        if not ops.exists():
            self.stdout.write(self.style.WARNING('No cloud operations found.'))
            return
        for op in ops:
            self.stdout.write(f'ID: {op.id} | Type: {op.operation_type} | Status: {op.status} | Workspace: {op.workspace.name}') 