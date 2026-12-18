import csv
import json
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.db import connection

User = get_user_model()

class Command(BaseCommand):
    help = 'Export all users to CSV, JSON, or SQL (schema + optional rows).'

    def add_arguments(self, parser):
        parser.add_argument('--format', type=str, choices=['csv', 'json', 'sql'], default='csv', help='Export format (csv, json, or sql)')
        parser.add_argument('--output', type=str, help='Output file path (optional)')
        parser.add_argument('--include-rows', action='store_true', help='When using --format sql, also include INSERT statements for existing rows')

    def handle(self, *args, **options):
        if options['format'] == 'sql':
            # Build a CREATE TABLE statement for the User model by introspecting
            # the live PostgreSQL information_schema, and optionally INSERTs.
            table_name = User._meta.db_table
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT column_name, data_type, is_nullable, column_default,
                           character_maximum_length
                    FROM information_schema.columns
                    WHERE table_schema = 'public' AND table_name = %s
                    ORDER BY ordinal_position
                    """,
                    [table_name],
                )
                cols = cursor.fetchall()

            if cols:
                col_defs = []
                for name, data_type, is_nullable, default, max_len in cols:
                    type_str = data_type
                    if max_len and 'char' in data_type:
                        type_str = f"{data_type}({max_len})"
                    null_clause = "NULL" if is_nullable == 'YES' else "NOT NULL"
                    default_clause = f" DEFAULT {default}" if default else ""
                    col_defs.append(f'    "{name}" {type_str} {null_clause}{default_clause}')
                create_sql = f'CREATE TABLE "{table_name}" (\n' + ",\n".join(col_defs) + "\n);"
            else:
                create_sql = f'-- No SQL schema found for {table_name}'

            sql_parts = [create_sql]

            if options['include_rows']:
                users = User.objects.all()
                table_name = User._meta.db_table

                # Always show columns even if there is no data
                field_names = [f'"{field.column}"' for field in User._meta.fields]
                sql_parts.append(f"-- Columns: {', '.join(field_names)}")

                if users.exists():
                    for u in users:
                        fields = []
                        values = []
                        for field in User._meta.fields:
                            field_name = field.column
                            field_value = getattr(u, field.name)

                            fields.append(f'"{field_name}"')

                            if field_value is None:
                                values.append('NULL')
                            elif isinstance(field_value, str):
                                escaped_value = field_value.replace("'", "''")
                                values.append(f"'{escaped_value}'")
                            elif hasattr(field_value, 'isoformat'):
                                values.append(f"'{field_value.isoformat()}'")
                            else:
                                values.append(f"'{field_value}'")

                        insert_sql = (
                            f'INSERT INTO "{table_name}" ({", ".join(fields)}) '
                            f'VALUES ({", ".join(values)});'
                        )
                        sql_parts.append(insert_sql)
                else:
                    sql_parts.append(f'-- No data for table {User._meta.db_table}')

            full_sql = '\n'.join(sql_parts)

            if options['output']:
                with open(options['output'], 'w') as f:
                    f.write(full_sql)
            else:
                self.stdout.write(full_sql)
            return
        users = User.objects.all()
        data = [
            {
                'id': str(u.id),
                'email': u.email,
                'username': getattr(u, 'username', ''),
                'is_active': u.is_active,
                'date_joined': getattr(u, 'date_joined', None).isoformat() if getattr(u, 'date_joined', None) else '',
            }
            for u in users
        ]
        if options['format'] == 'json':
            output = json.dumps(data, indent=2)
            if options['output']:
                with open(options['output'], 'w') as f:
                    f.write(output)
            else:
                self.stdout.write(output)
        else:
            fieldnames = ['id', 'email', 'username', 'is_active', 'date_joined']
            if options['output']:
                with open(options['output'], 'w', newline='') as csvfile:
                    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                    writer.writeheader()
                    writer.writerows(data)
            else:
                writer = csv.DictWriter(self.stdout, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(data) 