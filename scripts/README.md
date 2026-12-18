# Scripts

Utility scripts for the Django admin panel.

## Directory Layout

```
scripts/
├── database/                    ← All database-related scripts (migrations, exports)
│   ├── migration.py             ← Django makemigrations + migrate (Python)
│   ├── migration.sh             ← migration.py convenience wrapper (Bash)
│   ├── 01_RUN_MIGRATIONS.sh     ← Infrastructure-focused migration runner
│   ├── fix_migrations.py        ← Fix migration history (marketplace rename)
│   ├── export_db_all_tables.py  ← Export all tables: SQL DDL + CSV + JSON
│   ├── export_database_tables.sh ← pg_dump-based export + comparison report (Linux)
│   └── export_database_tables.ps1← pg_dump-based export (Windows PowerShell)
├── django_audit_event_ack_model.py ← AuditEventAck model reference snippet
├── verify_audit_tables.py       ← Verify audit tables exist in DB
├── init.sh                      ← One-time environment initialisation
└── vault/                       ← Secrets / vault integration helpers
```

---

## Database Scripts

All database scripts live in `scripts/database/` and resolve the project root automatically — run them from anywhere.

### Migrations

```bash
# Full migrate (makemigrations + migrate, all apps)
python scripts/database/migration.py

# Show migration status only
python scripts/database/migration.py --check-only

# Infrastructure apps only (Bash)
bash scripts/database/migration.sh

# Infrastructure app + table verification
bash scripts/database/01_RUN_MIGRATIONS.sh
```

### Schema + Data Export (Python — preferred)

Exports SQL DDL, per-table CSVs, combined `db.csv`, per-table JSON, and combined `db.json`.
Output lands in `apps/fixtures/data/` (CSV/JSON) and `apps/fixtures/data/schema_all_tables.sql`.

```bash
# Full export (SQL + CSV + JSON)
python scripts/database/export_db_all_tables.py

# SQL only
python scripts/database/export_db_all_tables.py --no-csv --no-json

# Specific tables
python scripts/database/export_db_all_tables.py --tables users_user users_instanodebox
```

### pg_dump-based Export (Linux/macOS)

Uses `psql` / `pg_dump` directly. Output goes to `database_exports/`.
Requires PostgreSQL client tools: `sudo apt-get install postgresql-client`

```bash
# Make executable (once)
chmod +x scripts/database/export_database_tables.sh

# Run
bash scripts/database/export_database_tables.sh
```

### pg_dump-based Export (Windows PowerShell)

```powershell
.\scripts\database\export_database_tables.ps1
```

### Fix Migration History

Run once after the `product_optimizer` → `marketplace` app rename:

```bash
python scripts/database/fix_migrations.py
```

---

## Configuration

All scripts read database credentials from environment variables:

```bash
export POSTGRES_HOST="localhost"
export POSTGRES_PORT="5432"
export POSTGRES_USER="postgres"
export POSTGRES_DB="vacloudopsdb1"
export POSTGRES_PASSWORD="postgres"
```

Or source a `.env` file before running.

---

## Output Locations

| Script | Output |
|--------|--------|
| `export_db_all_tables.py` | `apps/fixtures/data/` (CSV, JSON, SQL) |
| `export_database_tables.sh` | `database_exports/` (pg_dump SQL, txt reports) |
| `migration.py --export` | `scripts/database/db_<date>_django.sql` |

---

## Security

Never commit database backups or exports to version control.
Add to `.gitignore`:

```gitignore
database_exports/
apps/fixtures/data/*.sql
apps/fixtures/data/*.csv
apps/fixtures/data/json/
```
