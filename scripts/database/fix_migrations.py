#!/usr/bin/env python
"""
Script to fix migration history after renaming product_optimizer to marketplace.
Run from: scripts/database/
    python fix_migrations.py
"""
import os
import sys
from pathlib import Path
import django

# Resolve project root: scripts/database/ -> scripts/ -> project root
_project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(_project_root))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'internalpanel.settings')
django.setup()

from django.db import connection

def fix_migration_history():
    cursor = connection.cursor()
    
    # Update django_migrations table
    print("Updating django_migrations table...")
    cursor.execute("UPDATE django_migrations SET app='marketplace' WHERE app='product_optimizer'")
    migrations_updated = cursor.rowcount
    print(f"  Updated {migrations_updated} rows in django_migrations")
    
    # Update django_content_type table
    print("Updating django_content_type table...")
    cursor.execute("UPDATE django_content_type SET app_label='marketplace' WHERE app_label='product_optimizer'")
    content_types_updated = cursor.rowcount
    print(f"  Updated {content_types_updated} rows in django_content_type")
    
    # Commit the transaction
    connection.commit()
    
    print("\nDone! You can now run migrations:")
    print("  python manage.py makemigrations")
    print("  python manage.py migrate")

if __name__ == '__main__':
    fix_migration_history()

