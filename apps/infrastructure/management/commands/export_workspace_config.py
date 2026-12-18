import json
import os
from pathlib import Path
from django.core.management.base import BaseCommand
from apps.infrastructure.models import Workspace

# Define BASE_DIR similar to Django settings
BASE_DIR = Path(__file__).resolve().parent.parent.parent.parent

class Command(BaseCommand):
    help = "Export a workspace's configuration as JSON by workspace ID or name."

    def add_arguments(self, parser):
        parser.add_argument('identifier', type=str, help='Workspace ID or name')
        parser.add_argument('--format', type=str, choices=['json', 'sql'], default='json', help='Export format (json or sql)')
        parser.add_argument('--output', type=str, help='Output file path (optional)')

    def handle(self, *args, **options):
        identifier = options['identifier']
        ws = None
        try:
            ws = Workspace.objects.filter(id=identifier).first()
        except Exception:
            ws = None
        if ws is None:
            ws = Workspace.objects.filter(name=identifier).first()
        if not ws:
            self.stdout.write(self.style.ERROR(f'Workspace {identifier} not found'))
            return

        output_path = options['output']
        export_format = options['format']

        # Define default output directory and filenames
        default_output_dir = os.path.join(BASE_DIR, 'fixtures', 'data')
        if not output_path:
            if export_format == 'json':
                output_path = os.path.join(default_output_dir, f'workspace_{ws.id}_config.json')
            elif export_format == 'sql':
                output_path = os.path.join(default_output_dir, f'workspace_{ws.id}_config.sql')

        # Ensure the output directory exists
        if output_path and os.path.dirname(output_path):
            os.makedirs(os.path.dirname(output_path), exist_ok=True)

        if export_format == 'json':
            config_json = json.dumps(ws.configuration, indent=2)
            if output_path:
                with open(output_path, 'w') as f:
                    f.write(config_json)
                self.stdout.write(f'Successfully exported to {output_path}')
            else:
                self.stdout.write(config_json)
        elif export_format == 'sql':
            table = Workspace._meta.db_table
            config_literal = json.dumps(ws.configuration).replace("'", "''")
            sql = (
                f'-- Workspace configuration export for "{ws.name}" ({ws.id})\n'
                f'-- Apply with: psql -f <file>\n'
                f'UPDATE "{table}"\n'
                f"SET configuration = '{config_literal}'::jsonb\n"
                f"WHERE id = '{ws.id}';\n"
            )
            if output_path:
                with open(output_path, 'w') as f:
                    f.write(sql)
                self.stdout.write(f'Successfully exported to {output_path}')
            else:
                self.stdout.write(sql)