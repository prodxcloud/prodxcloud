#!/usr/bin/env python
"""
Export all database table schemas (CREATE TABLE SQL), CSV data, and JSON fixtures.

Usage:
    python export_db_all_tables.py
    python export_db_all_tables.py --output schema_dump.sql
    python export_db_all_tables.py --tables users_user subscriptions_plan
    python export_db_all_tables.py --no-csv          # schema only, skip CSV export
    python export_db_all_tables.py --no-json         # skip JSON export
"""
import os
import sys
import csv
import json
import argparse
from datetime import datetime, date, time
from decimal import Decimal
from uuid import UUID
from pathlib import Path

# Resolve project root: scripts/database/ -> scripts/ -> project root
_project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(_project_root))

import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'internalpanel.settings')
django.setup()

from django.db import connection


def get_all_tables():
    """Return a sorted list of every table in the database."""
    with connection.cursor() as cursor:
        tables = connection.introspection.table_names(cursor)
    return sorted(tables)


def get_create_table_sql(table_name):
    """Get the CREATE TABLE DDL for a PostgreSQL table."""
    sql = """
        SELECT
            'CREATE TABLE "' || c.relname || '" (' || E'\n' ||
            string_agg(
                '    "' || a.attname || '" ' || pg_catalog.format_type(a.atttypid, a.atttypmod) ||
                CASE WHEN a.attnotnull THEN ' NOT NULL' ELSE '' END ||
                CASE WHEN ad.adbin IS NOT NULL
                     THEN ' DEFAULT ' || pg_get_expr(ad.adbin, ad.adrelid)
                     ELSE '' END,
                ',' || E'\n'
                ORDER BY a.attnum
            ) || E'\n);'
        FROM pg_class c
        JOIN pg_namespace n ON n.oid = c.relnamespace
        JOIN pg_attribute a ON a.attrelid = c.oid
        LEFT JOIN pg_attrdef ad ON ad.adrelid = c.oid AND ad.adnum = a.attnum
        WHERE c.relname = %s
          AND n.nspname = 'public'
          AND a.attnum > 0
          AND NOT a.attisdropped
        GROUP BY c.relname;
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [table_name])
        row = cursor.fetchone()
    return row[0] if row else None


def get_table_indexes(table_name):
    """Get CREATE INDEX statements for a table."""
    sql = """
        SELECT indexdef || ';'
        FROM pg_indexes
        WHERE tablename = %s
          AND schemaname = 'public'
          AND indexname NOT LIKE '%%_pkey'
        ORDER BY indexname;
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [table_name])
        return [row[0] for row in cursor.fetchall()]


def get_table_constraints(table_name):
    """Get ALTER TABLE constraint statements (PK, FK, UNIQUE)."""
    sql = """
        SELECT
            'ALTER TABLE "' || tc.table_name || '" ADD CONSTRAINT "' || tc.constraint_name || '" ' ||
            CASE
                WHEN tc.constraint_type = 'PRIMARY KEY' THEN
                    'PRIMARY KEY (' ||
                    string_agg('"' || kcu.column_name || '"', ', ' ORDER BY kcu.ordinal_position) ||
                    ');'
                WHEN tc.constraint_type = 'FOREIGN KEY' THEN
                    'FOREIGN KEY (' ||
                    string_agg('"' || kcu.column_name || '"', ', ' ORDER BY kcu.ordinal_position) ||
                    ') REFERENCES "' || ccu.table_name || '" ("' || ccu.column_name || '");'
                WHEN tc.constraint_type = 'UNIQUE' THEN
                    'UNIQUE (' ||
                    string_agg('"' || kcu.column_name || '"', ', ' ORDER BY kcu.ordinal_position) ||
                    ');'
                ELSE ''
            END
        FROM information_schema.table_constraints tc
        JOIN information_schema.key_column_usage kcu
            ON tc.constraint_name = kcu.constraint_name
            AND tc.table_schema = kcu.table_schema
        LEFT JOIN information_schema.constraint_column_usage ccu
            ON tc.constraint_name = ccu.constraint_name
            AND tc.table_schema = ccu.table_schema
        WHERE tc.table_name = %s
          AND tc.table_schema = 'public'
          AND tc.constraint_type IN ('PRIMARY KEY', 'FOREIGN KEY', 'UNIQUE')
        GROUP BY tc.table_name, tc.constraint_name, tc.constraint_type,
                 ccu.table_name, ccu.column_name
        ORDER BY tc.constraint_type, tc.constraint_name;
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [table_name])
        return [row[0] for row in cursor.fetchall()]


def _json_default(obj):
    if isinstance(obj, (datetime, date, time)):
        return obj.isoformat()
    if isinstance(obj, Decimal):
        return float(obj)
    if isinstance(obj, UUID):
        return str(obj)
    if isinstance(obj, bytes):
        return obj.decode("utf-8", errors="replace")
    if isinstance(obj, memoryview):
        return bytes(obj).decode("utf-8", errors="replace")
    return str(obj)


def export_table_to_json(table_name, output_dir):
    """Export all rows of a table to a JSON file. Returns (row_count, file_path)."""
    os.makedirs(output_dir, exist_ok=True)
    json_path = os.path.join(output_dir, f"{table_name}.json")

    with connection.cursor() as cursor:
        cursor.execute(f'SELECT * FROM "{table_name}" LIMIT 0')
        columns = [desc[0] for desc in cursor.description]
        cursor.execute(f'SELECT * FROM "{table_name}"')
        rows = cursor.fetchall()

    records = [dict(zip(columns, row)) for row in rows]
    payload = {"table": table_name, "count": len(records), "rows": records}

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, default=_json_default, indent=2, ensure_ascii=False)

    return len(records), json_path


def get_table_row_count(table_name):
    """Get the number of rows in a table."""
    with connection.cursor() as cursor:
        cursor.execute(f'SELECT COUNT(*) FROM "{table_name}"')
        return cursor.fetchone()[0]


def export_table_to_csv(table_name, output_dir):
    """Export all rows of a table to a CSV file. Returns (row_count, file_path)."""
    os.makedirs(output_dir, exist_ok=True)
    csv_path = os.path.join(output_dir, f"{table_name}.csv")

    with connection.cursor() as cursor:
        # Get column names
        cursor.execute(f'SELECT * FROM "{table_name}" LIMIT 0')
        columns = [desc[0] for desc in cursor.description]

        # Fetch all rows
        cursor.execute(f'SELECT * FROM "{table_name}"')
        rows = cursor.fetchall()

    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(columns)
        for row in rows:
            # Convert non-string types to str for clean CSV output
            writer.writerow([str(v) if v is not None else "" for v in row])

    return len(rows), csv_path


def main():
    parser = argparse.ArgumentParser(
        description="Export database table schemas (SQL DDL) and CSV data"
    )
    parser.add_argument(
        "--output",
        default=str(_project_root / "apps" / "fixtures" / "data" / "schema_all_tables.sql"),
        help="Output SQL file (default: apps/fixtures/data/schema_all_tables.sql)",
    )
    parser.add_argument(
        "--tables",
        nargs="*",
        help="Specific table names to export (default: all tables)",
    )
    parser.add_argument(
        "--csv-dir",
        default=str(_project_root / "apps" / "fixtures" / "data"),
        help="Directory for CSV exports (default: apps/fixtures/data)",
    )
    parser.add_argument(
        "--no-csv",
        action="store_true",
        help="Skip CSV data export (schema only)",
    )
    parser.add_argument(
        "--no-json",
        action="store_true",
        help="Skip JSON fixtures export",
    )
    parser.add_argument(
        "--json-dir",
        default=str(_project_root / "apps" / "fixtures" / "data" / "json"),
        help="Directory for JSON exports (default: apps/fixtures/data/json)",
    )
    args = parser.parse_args()

    all_tables = get_all_tables()

    if args.tables:
        missing = set(args.tables) - set(all_tables)
        if missing:
            print(f"WARNING: tables not found: {', '.join(sorted(missing))}")
        tables = [t for t in args.tables if t in all_tables]
    else:
        tables = all_tables

    if not tables:
        print("No tables to export.")
        sys.exit(0)

    db_name = connection.settings_dict['NAME']

    print(f"Database : {db_name}")
    print(f"Output   : {os.path.abspath(args.output)}")
    print(f"Tables   : {len(tables)}\n")

    lines = []
    lines.append(f"-- Schema export for database: {db_name}")
    lines.append(f"-- Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"-- Tables: {len(tables)}")
    lines.append("")

    for table in tables:
        ddl = get_create_table_sql(table)
        if not ddl:
            print(f"  SKIP  {table} (could not read schema)")
            continue

        lines.append(f"-- -----------------------------------------------")
        lines.append(f"-- Table: {table}")
        lines.append(f"-- -----------------------------------------------")
        lines.append(ddl)
        lines.append("")

        constraints = get_table_constraints(table)
        for c in constraints:
            lines.append(c)
        if constraints:
            lines.append("")

        indexes = get_table_indexes(table)
        for idx in indexes:
            lines.append(idx)
        if indexes:
            lines.append("")

        print(f"  OK    {table}")

    with open(args.output, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print(f"\nSchema — {len(tables)} tables written to {os.path.abspath(args.output)}")

    # --- CSV data export ---
    if not args.no_csv:
        csv_dir = os.path.abspath(args.csv_dir)
        os.makedirs(csv_dir, exist_ok=True)
        print(f"\nExporting CSV data to: {csv_dir}\n")

        total_rows = 0
        csv_count = 0
        for table in tables:
            try:
                row_count, csv_path = export_table_to_csv(table, csv_dir)
                total_rows += row_count
                csv_count += 1
                status = f"{row_count:>6} rows" if row_count else " empty"
                print(f"  CSV   {table} ({status})")
            except Exception as e:
                print(f"  FAIL  {table} — {e}")

        # --- Combined db.csv (all tables in one file) ---
        # Format: _table column as first col, then all original columns.
        # Each table section has a header row followed by its data rows.
        combined_path = os.path.join(csv_dir, "db.csv")
        combined_data_rows = 0
        with open(combined_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)

            for table in tables:
                try:
                    with connection.cursor() as cursor:
                        cursor.execute(f'SELECT * FROM "{table}" LIMIT 0')
                        columns = [desc[0] for desc in cursor.description]
                        cursor.execute(f'SELECT * FROM "{table}"')
                        rows = cursor.fetchall()

                    # Write table header row (first column is _table)
                    writer.writerow(["_table"] + columns)
                    for row in rows:
                        writer.writerow(
                            [table] + [str(v) if v is not None else "" for v in row]
                        )
                        combined_data_rows += 1

                    # Blank separator between tables
                    writer.writerow([])
                except Exception as e:
                    print(f"  WARN  {table} skipped in db.csv — {e}")

        print(f"\n  Combined: {combined_path} ({combined_data_rows} data rows across all tables)")
        print(f"\nCSV export done — {csv_count} individual files + db.csv, {total_rows} total data rows in {csv_dir}")

    # --- JSON fixtures export ---
    if not args.no_json:
        json_dir = os.path.abspath(args.json_dir)
        os.makedirs(json_dir, exist_ok=True)
        print(f"\nExporting JSON fixtures to: {json_dir}\n")

        json_total = 0
        json_count = 0
        db_export: dict = {}

        for table in tables:
            try:
                row_count, json_path = export_table_to_json(table, json_dir)
                json_total += row_count
                json_count += 1
                status = f"{row_count:>6} rows" if row_count else " empty"
                print(f"  JSON  {table} ({status})")
                # Load back for combined file
                with open(json_path, "r", encoding="utf-8") as f:
                    db_export[table] = json.load(f).get("rows", [])
            except Exception as e:
                print(f"  FAIL  {table} — {e}")
                db_export[table] = []

        # Combined db.json
        combined_json_path = os.path.join(json_dir, "db.json")
        with open(combined_json_path, "w", encoding="utf-8") as f:
            json.dump({
                "database":    db_name,
                "exported_at": datetime.now().isoformat(),
                "table_count": len(tables),
                "tables":      db_export,
            }, f, default=_json_default, indent=2, ensure_ascii=False)

        print(f"\n  Combined: {combined_json_path}")
        print(f"\nJSON export done — {json_count} individual files + db.json, {json_total} total data rows in {json_dir}")


if __name__ == "__main__":
    main()
