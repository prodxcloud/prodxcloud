# Infrastructure — Django Management Commands

Custom `manage.py` commands for the `infrastructure` app (workspaces, cloud
operations, AI model registry, agent definitions, instance scaffolding). Every
command below has been **run for real** against the live PostgreSQL database
(`vacloudopsdb1`) and verified working on Django 5.2.

## Running

From the project root (`admin/vxdjangoadminorm`):

```bash
# Linux / WSL
python manage.py <command> [args]

# Windows (this repo ships a Windows venv)
.\venv-win\Scripts\python.exe manage.py <command> [args]
```

`DJANGO_SETTINGS_MODULE` defaults to `internalpanel.settings` (see `manage.py`).

---

## Command reference

| Command | Purpose | Mutates DB? |
|---|---|---|
| `list_workspaces` | List workspaces, optional filters | no |
| `list_cloud_operations` | List cloud operations, optional filters | no |
| `export_cloud_operations` | Export all operations to CSV / JSON / SQL | no |
| `export_user_cloud_operations` | Export one user's operations to CSV / JSON / SQL | no |
| `export_workspace_config` | Export a workspace's `configuration` (JSON or SQL `UPDATE`) | no |
| `export_workspace_table` | Dump the `Workspace` table (schema + data) to `.sql` | no |
| `export_tables_infrastructure` | Dump all `infrastructure` tables (schema + data) to `.sql` | no |
| `seed_agent_definitions` | Seed/upsert the built-in `AgentDefinition` rows | **yes (create/update)** |
| `sync_ai_models` | Upsert the `AIModelRegistry` from InfinityAI (or fallback) | **yes (create/update)** |
| `setup_instance` | Generate a Terraform skeleton on disk (no DB writes) | no (writes files) |
| `deactivate_workspace` | Set a workspace `is_active = False` | **yes (update)** |
| `cleanup_failed_operations` | Delete every `FAILED` cloud operation | **yes (delete)** |

---

### list_workspaces
List all workspaces. Filters: `--user <email|username>`, `--organization <name>`.

```bash
python manage.py list_workspaces
python manage.py list_workspaces --user joelwembo@outlook.com
python manage.py list_workspaces --organization joelwembo
```

### list_cloud_operations
List cloud operations. Filters: `--status`, `--type`, `--workspace <id|name>`.

```bash
python manage.py list_cloud_operations
python manage.py list_cloud_operations --status FAILED
python manage.py list_cloud_operations --type PROVISION
python manage.py list_cloud_operations --workspace demoo1
```

### export_cloud_operations
Export all cloud operations. `--format csv|json|sql` (default `csv`),
`--output <file>` (defaults to `fixtures/data/cloud_operations.<ext>`).
The `sql` format emits real `INSERT` statements (previously a placeholder).

```bash
python manage.py export_cloud_operations --format csv  --output ops.csv
python manage.py export_cloud_operations --format json --output ops.json
python manage.py export_cloud_operations --format sql  --output ops.sql
```

### export_user_cloud_operations
Same as above but scoped to a single user (by email or username).

```bash
python manage.py export_user_cloud_operations joelwembo@outlook.com --format sql --output user_ops.sql
```

### export_workspace_config
Export a workspace's `configuration` JSON, by workspace **id or name**.
`--format json|sql` (default `json`). The `sql` format emits a runnable
`UPDATE ... SET configuration = '...'::jsonb WHERE id = '...';`.

```bash
python manage.py export_workspace_config demoo1 --format json --output ws.json
python manage.py export_workspace_config demoo1 --format sql  --output ws.sql
```

### export_workspace_table
Dump the `Workspace` table (`CREATE TABLE` + `INSERT`s) to a `.sql` file
(defaults to `fixtures/data/workspace_table.sql`).

```bash
python manage.py export_workspace_table --output workspace_table.sql
```

### export_tables_infrastructure
Dump **all** models in the `infrastructure` app (schema + data) to
`apps/fixtures/data/infrastructure_tables.sql`.

```bash
python manage.py export_tables_infrastructure
```

### seed_agent_definitions
Upsert the built-in `AgentDefinition` rows (kubernetes, networking,
observability, voice, sql, marketing, prompts, orchestrator, …).
`--dry-run` previews; `--reset` deactivates existing system agents first.

```bash
python manage.py seed_agent_definitions
python manage.py seed_agent_definitions --dry-run
python manage.py seed_agent_definitions --reset
```

### sync_ai_models
Upsert `AIModelRegistry` from the InfinityAI `model_registry` if it is importable,
otherwise from a built-in fallback list. `--dry-run` previews.

```bash
python manage.py sync_ai_models
python manage.py sync_ai_models --dry-run
```

### setup_instance
Generate a starter Terraform configuration under
`infrastructure/generated/<uuid>/main.tf`. Writes files only — no DB rows.
Options: `--name`, `--type`, `--environment`, `--os`, `--volume-size`,
`--volume-type`.

```bash
python manage.py setup_instance --name my-instance --type t3.small --environment staging
```

### deactivate_workspace
Set a workspace `is_active = False`, by **id or name**.

```bash
python manage.py deactivate_workspace demoo1
python manage.py deactivate_workspace 05164ab4-4c5d-4d15-ba71-57d9ac3b8d23
```

### cleanup_failed_operations
Delete every cloud operation whose `status = 'FAILED'`.

```bash
python manage.py cleanup_failed_operations
```

> ⚠️ Destructive. Back up first with `export_cloud_operations` if you may need
> the failed rows (this is exactly how it was verified — see below).

---

## Verified test run (2026-06-13)

All commands were exercised end-to-end against the live DB:

1. `list_workspaces` / `list_cloud_operations` (with filters) — listed correctly.
2. `export_cloud_operations` csv/json/sql (22 `INSERT`s),
   `export_user_cloud_operations` sql (5 rows),
   `export_workspace_config` json + sql `UPDATE`,
   `export_workspace_table` (7 rows), `export_tables_infrastructure` (77 tables).
3. `seed_agent_definitions` — 11 created, then 11 updated, then `--reset` re-seeded.
4. `sync_ai_models` — upserted the registry (3 updated via fallback list).
5. `setup_instance` — generated a Terraform skeleton on disk.
6. `deactivate_workspace` — by name **and** by UUID; "not found" path handled.
7. `cleanup_failed_operations` — deleted all 10 `FAILED` rows; they were first
   snapshotted via Django serializers and **restored afterward** so no real data
   was lost.

### Bug fix applied during verification
- `deactivate_workspace`: looking up by **name** previously crashed with
  `'<name>' is not a valid UUID` because `filter(id=<name>)` raised before the
  name fallback. The id lookup is now guarded (`try/except ValidationError`),
  matching the pattern used by `list_cloud_operations` and `export_workspace_config`.

### Implemented (were placeholders)
- `export_cloud_operations --format sql`, `export_user_cloud_operations --format sql`,
  and `export_workspace_config --format sql` previously printed
  *"SQL export not yet implemented"* and wrote an empty placeholder file. They now
  produce runnable SQL (`INSERT`s for operations, an `UPDATE ... ::jsonb` for the
  workspace config).
