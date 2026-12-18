#!/usr/bin/env python
"""
Database Migration & Schema Export for Django Admin
====================================================
Single entry point for all database operations.

Usage:
    python migration.py                       # run Django migrations
    python migration.py --check-only          # show migration status
    python migration.py --export              # export DB schema to SQL
    python migration.py --export --no-csv     # schema only, skip CSV
    python migration.py --compare FASTAPI_SQL # compare against FastAPI export
"""
import os
import sys
import re
import csv
import argparse
from datetime import datetime
from collections import OrderedDict
from pathlib import Path

# Resolve project root: scripts/database/ -> scripts/ -> project root
_project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(_project_root))

import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'internalpanel.settings')
django.setup()

from django.db import connection
from django.core.management import call_command


# =============================================================================
# MIGRATION
# =============================================================================

def run_migrate():
    """Run Django makemigrations + migrate."""
    print("=" * 60)
    print("Django Database Migration")
    print("=" * 60)

    db = connection.settings_dict
    print(f"Database : {db['NAME']} @ {db.get('HOST', 'localhost')}:{db.get('PORT', 5432)}")
    print()

    print("Running makemigrations...")
    call_command('makemigrations', verbosity=1)
    print()

    print("Running migrate...")
    call_command('migrate', verbosity=1)
    print()

    # Show table count
    with connection.cursor() as cursor:
        tables = connection.introspection.table_names(cursor)
    print(f"Total tables: {len(tables)}")
    print("=" * 60)
    print("Migration completed!")
    print("=" * 60)


def check_status():
    """Show migration status."""
    print("=" * 60)
    print("Django Migration Status")
    print("=" * 60)

    db = connection.settings_dict
    print(f"Database: {db['NAME']} @ {db.get('HOST', 'localhost')}:{db.get('PORT', 5432)}")
    print()

    call_command('showmigrations', verbosity=1)
    print()

    with connection.cursor() as cursor:
        tables = connection.introspection.table_names(cursor)
    print(f"\nTotal tables: {len(tables)}")
    for i, t in enumerate(sorted(tables), 1):
        print(f"  {i:>3}. {t}")


# =============================================================================
# EXPORT
# =============================================================================

def get_all_tables():
    """Return sorted list of all tables."""
    with connection.cursor() as cursor:
        return sorted(connection.introspection.table_names(cursor))


def get_create_table_sql(table_name):
    """Get CREATE TABLE DDL for a table."""
    sql = """
        SELECT
            'CREATE TABLE "' || c.relname || '" (' || E'\n' ||
            string_agg(
                '    "' || a.attname || '" ' || pg_catalog.format_type(a.atttypid, a.atttypmod) ||
                CASE WHEN a.attnotnull THEN ' NOT NULL' ELSE '' END ||
                CASE WHEN ad.adbin IS NOT NULL
                     THEN ' DEFAULT ' || pg_get_expr(ad.adbin, ad.adrelid)
                     ELSE '' END,
                ',' || E'\n' ORDER BY a.attnum
            ) || E'\n);'
        FROM pg_class c
        JOIN pg_namespace n ON n.oid = c.relnamespace
        JOIN pg_attribute a ON a.attrelid = c.oid
        LEFT JOIN pg_attrdef ad ON ad.adrelid = c.oid AND ad.adnum = a.attnum
        WHERE c.relname = %s AND n.nspname = 'public'
          AND a.attnum > 0 AND NOT a.attisdropped
        GROUP BY c.relname;
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [table_name])
        row = cursor.fetchone()
    return row[0] if row else None


def get_table_constraints(table_name):
    """Get constraint statements."""
    sql = """
        SELECT
            'ALTER TABLE "' || tc.table_name || '" ADD CONSTRAINT "' || tc.constraint_name || '" ' ||
            CASE
                WHEN tc.constraint_type = 'PRIMARY KEY' THEN
                    'PRIMARY KEY (' || string_agg('"' || kcu.column_name || '"', ', ' ORDER BY kcu.ordinal_position) || ');'
                WHEN tc.constraint_type = 'FOREIGN KEY' THEN
                    'FOREIGN KEY (' || string_agg('"' || kcu.column_name || '"', ', ' ORDER BY kcu.ordinal_position) ||
                    ') REFERENCES "' || ccu.table_name || '" ("' || ccu.column_name || '");'
                WHEN tc.constraint_type = 'UNIQUE' THEN
                    'UNIQUE (' || string_agg('"' || kcu.column_name || '"', ', ' ORDER BY kcu.ordinal_position) || ');'
                ELSE '' END
        FROM information_schema.table_constraints tc
        JOIN information_schema.key_column_usage kcu
            ON tc.constraint_name = kcu.constraint_name AND tc.table_schema = kcu.table_schema
        LEFT JOIN information_schema.constraint_column_usage ccu
            ON tc.constraint_name = ccu.constraint_name AND tc.table_schema = ccu.table_schema
        WHERE tc.table_name = %s AND tc.table_schema = 'public'
          AND tc.constraint_type IN ('PRIMARY KEY', 'FOREIGN KEY', 'UNIQUE')
        GROUP BY tc.table_name, tc.constraint_name, tc.constraint_type, ccu.table_name, ccu.column_name
        ORDER BY tc.constraint_type, tc.constraint_name;
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [table_name])
        return [row[0] for row in cursor.fetchall()]


def get_table_indexes(table_name):
    """Get index statements."""
    sql = """
        SELECT indexdef || ';' FROM pg_indexes
        WHERE tablename = %s AND schemaname = 'public' AND indexname NOT LIKE '%%_pkey'
        ORDER BY indexname;
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [table_name])
        return [row[0] for row in cursor.fetchall()]


def export_table_to_csv(table_name, output_dir):
    """Export table rows to CSV."""
    os.makedirs(output_dir, exist_ok=True)
    csv_path = os.path.join(output_dir, f"{table_name}.csv")
    with connection.cursor() as cursor:
        cursor.execute(f'SELECT * FROM "{table_name}" LIMIT 0')
        columns = [desc[0] for desc in cursor.description]
        cursor.execute(f'SELECT * FROM "{table_name}"')
        rows = cursor.fetchall()
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(columns)
        for row in rows:
            writer.writerow([str(v) if v is not None else "" for v in row])
    return len(rows), csv_path


def run_export(output_path, skip_csv=False, csv_dir=None):
    """Export database schema to SQL and optionally CSV."""
    tables = get_all_tables()
    if not tables:
        print("No tables found.")
        sys.exit(1)

    db_name = connection.settings_dict['NAME']
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    print(f"Database : {db_name}")
    print(f"Output   : {os.path.abspath(output_path)}")
    print(f"Tables   : {len(tables)}")
    print(f"Source   : Django ORM (va_django_db_orm_admin)\n")

    lines = []
    lines.append(f"-- ================================================================")
    lines.append(f"-- Schema export: Django ORM (va_django_db_orm_admin)")
    lines.append(f"-- Database: {db_name}")
    lines.append(f"-- Generated: {now}")
    lines.append(f"-- Tables: {len(tables)}")
    lines.append(f"-- ================================================================")
    lines.append("")
    lines.append("-- TABLE INDEX (sorted):")
    for i, t in enumerate(tables, 1):
        lines.append(f"--   {i:>3}. {t}")
    lines.append("")

    ok = 0
    for table in tables:
        ddl = get_create_table_sql(table)
        if not ddl:
            print(f"  SKIP  {table}")
            continue

        lines.append(f"-- -----------------------------------------------")
        lines.append(f"-- Table: {table}")
        lines.append(f"-- -----------------------------------------------")
        lines.append(ddl)
        lines.append("")

        for c in get_table_constraints(table):
            lines.append(c)
        for idx in get_table_indexes(table):
            lines.append(idx)
        lines.append("")

        ok += 1
        print(f"  OK    {table}")

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print(f"\n{ok}/{len(tables)} tables exported to {os.path.abspath(output_path)}")

    # CSV export
    if not skip_csv:
        csv_dir = csv_dir or str(_project_root / "apps" / "fixtures" / "data")
        os.makedirs(csv_dir, exist_ok=True)
        print(f"\nExporting CSV to: {csv_dir}\n")
        total_rows = 0
        for table in tables:
            try:
                row_count, _ = export_table_to_csv(table, csv_dir)
                total_rows += row_count
                status = f"{row_count:>6} rows" if row_count else " empty"
                print(f"  CSV   {table} ({status})")
            except Exception as e:
                print(f"  FAIL  {table} - {e}")

        # Combined db.csv
        combined_path = os.path.join(csv_dir, "db.csv")
        combined_rows = 0
        with open(combined_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            for table in tables:
                try:
                    with connection.cursor() as cursor:
                        cursor.execute(f'SELECT * FROM "{table}" LIMIT 0')
                        columns = [desc[0] for desc in cursor.description]
                        cursor.execute(f'SELECT * FROM "{table}"')
                        rows = cursor.fetchall()
                    for row in rows:
                        writer.writerow([table] + [str(v) if v is not None else "" for v in row])
                        combined_rows += 1
                except Exception:
                    pass
        print(f"\n  Combined: {combined_path} ({combined_rows} rows)")
        print(f"\nCSV done - {total_rows} total rows")


# =============================================================================
# COMPARE
# =============================================================================

def parse_sql_tables(sql_path):
    """Parse SQL file -> dict[table] -> dict[col] -> def."""
    with open(sql_path, "r", encoding="utf-8") as f:
        content = f.read()
    tables = OrderedDict()
    for match in re.finditer(r'CREATE TABLE "([^"]+)"\s*\((.*?)\);', content, re.DOTALL):
        columns = OrderedDict()
        for line in match.group(2).strip().split("\n"):
            line = line.strip().rstrip(",")
            col_match = re.match(r'"([^"]+)"\s+(.+)', line)
            if col_match:
                columns[col_match.group(1)] = col_match.group(2).strip()
        tables[match.group(1)] = columns
    return tables


def run_compare(fastapi_path, django_path):
    """Compare Django vs FastAPI SQL exports."""
    django = parse_sql_tables(django_path)
    fastapi = parse_sql_tables(fastapi_path)

    ignore = {
        '_migration_history', 'django_admin_log', 'django_content_type',
        'django_migrations', 'django_session', 'auth_group',
        'auth_group_permissions', 'auth_permission',
        'account_emailaddress', 'account_emailconfirmation',
        'token_blacklist_blacklistedtoken', 'token_blacklist_outstandingtoken',
        'data_browser_view', 'users_user_groups', 'users_user_user_permissions',
        'users_corenodeprovisioner_insta_node_boxes',
    }

    dj = set(django.keys()) - ignore
    fa = set(fastapi.keys()) - ignore
    missing_fa = sorted(dj - fa)
    missing_dj = sorted(fa - dj)
    shared = sorted(dj & fa)

    print("=" * 60)
    print("SCHEMA COMPARISON: Django vs FastAPI")
    print("=" * 60)
    print(f"  Django tables  : {len(dj)}")
    print(f"  FastAPI tables : {len(fa)}")
    print(f"  Shared         : {len(shared)}")
    print()

    if missing_fa:
        print(f"MISSING FROM FASTAPI ({len(missing_fa)}):")
        for t in missing_fa:
            print(f"  [-] {t}")
        print()

    if missing_dj:
        print(f"MISSING FROM DJANGO ({len(missing_dj)}):")
        for t in missing_dj:
            print(f"  [+] {t}")
        print()

    col_diffs = 0
    for table in shared:
        dj_cols = set(django[table].keys())
        fa_cols = set(fastapi[table].keys())
        only_dj = sorted(dj_cols - fa_cols)
        only_fa = sorted(fa_cols - dj_cols)
        if only_dj or only_fa:
            col_diffs += 1
            print(f"  {table}:")
            for c in only_dj:
                print(f"    [-FastAPI] {c}")
            for c in only_fa:
                print(f"    [+FastAPI] {c}")

    total = len(missing_fa) + len(missing_dj) + col_diffs
    print()
    print("=" * 60)
    if total == 0:
        print("RESULT: SCHEMAS MATCH")
    else:
        print(f"RESULT: {total} difference(s) found")
    print("=" * 60)


# =============================================================================
# MAIN
# =============================================================================

def main():
    today = datetime.now().strftime("%Y-%m-%d")
    default_output = str(_project_root / "scripts" / "database" / f"db_{today}_django.sql")

    parser = argparse.ArgumentParser(
        description="Django Database Migration & Schema Export",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
examples:
  python migration.py                       # run Django migrate
  python migration.py --check-only          # show migration status
  python migration.py --export              # export schema + CSV
  python migration.py --export --no-csv     # schema only
  python migration.py --compare fastapi.sql # compare against FastAPI
        """
    )
    parser.add_argument("--check-only", action="store_true", help="Show migration status only")
    parser.add_argument("--export", action="store_true", help="Export DB schema to SQL")
    parser.add_argument("--no-csv", action="store_true", help="Skip CSV export (with --export)")
    parser.add_argument("--compare", metavar="FASTAPI_SQL", help="Compare against FastAPI SQL export")
    parser.add_argument("--output", help="Output file for --export", default=default_output)

    args = parser.parse_args()

    if args.export:
        run_export(args.output, skip_csv=args.no_csv)

    elif args.compare:
        dj_path = args.output
        if not os.path.exists(dj_path):
            fallback = os.path.join(os.path.dirname(__file__), "schema_all_tables.sql")
            if os.path.exists(fallback):
                dj_path = fallback
            else:
                print("No Django SQL export found. Run --export first.")
                sys.exit(1)
        run_compare(args.compare, dj_path)

    elif args.check_only:
        check_status()

    else:
        run_migrate()


if __name__ == "__main__":
    main()
