import csv
import json
import os
from pathlib import Path
from django.core.management.base import BaseCommand
from apps.infrastructure.models import CloudOperation, Workspace
from apps.users.models import User

# Define BASE_DIR similar to Django settings
BASE_DIR = Path(__file__).resolve().parent.parent.parent.parent

class Command(BaseCommand):
    help = 'Export all cloud operations for a given user to CSV or JSON. Each operation includes workspace info.'

    def add_arguments(self, parser):
        parser.add_argument('user', type=str, help='User email or username')
        parser.add_argument('--format', type=str, choices=['csv', 'json', 'sql'], default='csv', help='Export format (csv, json, or sql)')
        parser.add_argument('--output', type=str, help='Output file path (optional)')

    def handle(self, *args, **options):
        user = User.objects.filter(email=options['user']).first() or User.objects.filter(username=options['user']).first()
        if not user:
            self.stdout.write(self.style.ERROR(f'User {options["user"]} not found'))
            return
        workspaces = Workspace.objects.filter(user=user)
        ops = CloudOperation.objects.select_related('workspace').filter(workspace__in=workspaces)
        data = [
            {
                'id': str(op.id),
                'operation_type': op.operation_type,
                'status': op.status,
                'workspace_id': str(op.workspace.id),
                'workspace_name': op.workspace.name,
                'created_at': op.created_at.isoformat(),
                'updated_at': op.updated_at.isoformat(),
            }
            for op in ops
        ]
        
        output_path = options['output']
        export_format = options['format']
        
        # Define default output directory and filenames
        default_output_dir = os.path.join(BASE_DIR, 'fixtures', 'data')
        if not output_path:
            if export_format == 'json':
                output_path = os.path.join(default_output_dir, f'user_{user.id}_cloud_operations.json')
            elif export_format == 'csv':
                output_path = os.path.join(default_output_dir, f'user_{user.id}_cloud_operations.csv')
            elif export_format == 'sql':
                output_path = os.path.join(default_output_dir, f'user_{user.id}_cloud_operations.sql')

        # Ensure the output directory exists
        if output_path and os.path.dirname(output_path):
            os.makedirs(os.path.dirname(output_path), exist_ok=True)

        if export_format == 'json':
            output = json.dumps(data, indent=2)
            if output_path:
                with open(output_path, 'w') as f:
                    f.write(output)
                self.stdout.write(f'Successfully exported to {output_path}')
            else:
                self.stdout.write(output)
        elif export_format == 'csv':
            fieldnames = ['id', 'operation_type', 'status', 'workspace_id', 'workspace_name', 'created_at', 'updated_at']
            if output_path:
                with open(output_path, 'w', newline='') as csvfile:
                    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                    writer.writeheader()
                    writer.writerows(data)
                self.stdout.write(f'Successfully exported to {output_path}')
            else:
                writer = csv.DictWriter(self.stdout, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(data)
        elif export_format == 'sql':
            sql = self._build_sql(data)
            if output_path:
                with open(output_path, 'w') as f:
                    f.write(sql)
                self.stdout.write(f'Successfully exported to {output_path}')
            else:
                self.stdout.write(sql)

    def _build_sql(self, data):
        """Build INSERT statements for the exported cloud operations."""
        table = CloudOperation._meta.db_table
        lines = [
            f'-- Cloud operations export ({len(data)} rows)',
            f'-- Target table: "{table}"',
            '',
        ]
        if not data:
            lines.append(f'-- No cloud operations to export for table "{table}"')
            return '\n'.join(lines) + '\n'
        for row in data:
            cols = ', '.join(f'"{k}"' for k in row.keys())
            vals = ', '.join(self._sql_value(v) for v in row.values())
            lines.append(f'INSERT INTO "{table}" ({cols}) VALUES ({vals});')
        return '\n'.join(lines) + '\n'

    @staticmethod
    def _sql_value(value):
        if value is None:
            return 'NULL'
        if isinstance(value, bool):
            return 'TRUE' if value else 'FALSE'
        if isinstance(value, (int, float)):
            return str(value)
        return "'" + str(value).replace("'", "''") + "'"