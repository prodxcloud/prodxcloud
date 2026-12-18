from django.core.management.base import BaseCommand
from django.db import connection


class Command(BaseCommand):
    help = "Export CREATE TABLE statements for every table in the (PostgreSQL) database (schema only, no rows)."

    def add_arguments(self, parser):
        parser.add_argument('--output', type=str, help='Output file path (optional)')
        parser.add_argument('--schema', type=str, default='public',
                            help='PostgreSQL schema to dump (default: public)')

    def handle(self, *args, **options):
        schema = options['schema']
        statements = []
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT tablename
                FROM pg_tables
                WHERE schemaname = %s
                ORDER BY tablename
                """,
                [schema],
            )
            tables = [row[0] for row in cursor.fetchall()]

            for table in tables:
                cursor.execute(
                    """
                    SELECT column_name, data_type, is_nullable, column_default,
                           character_maximum_length
                    FROM information_schema.columns
                    WHERE table_schema = %s AND table_name = %s
                    ORDER BY ordinal_position
                    """,
                    [schema, table],
                )
                cols = cursor.fetchall()
                col_defs = []
                for name, data_type, is_nullable, default, max_len in cols:
                    type_str = data_type
                    if max_len and 'char' in data_type:
                        type_str = f"{data_type}({max_len})"
                    null_clause = "NULL" if is_nullable == 'YES' else "NOT NULL"
                    default_clause = f" DEFAULT {default}" if default else ""
                    col_defs.append(f'    "{name}" {type_str} {null_clause}{default_clause}')
                stmt = f'CREATE TABLE "{schema}"."{table}" (\n' + ",\n".join(col_defs) + "\n);"
                statements.append(stmt)

        output = "\n\n".join(statements)
        if options['output']:
            with open(options['output'], 'w') as f:
                f.write(output)
            self.stdout.write(self.style.SUCCESS(f"Wrote {len(statements)} tables to {options['output']}"))
        else:
            self.stdout.write(output)
