# Django ⇄ FastAPI schema parity

**Date:** 2026-08-13
**Goal:** the Django admin ORM (`vxdjangoadminorm`) describes the same SQL as the
FastAPI client (`vxcloud_fastapiclient`), which had drifted ahead of it.

Both stacks share one PostgreSQL database, `vacloudopsdb1` (395 tables in
`public`). The FastAPI side is the writer for most of it; Django is the internal
admin over the same rows.

---

## What was out of sync

Three sources were compared table-by-table and column-by-column:

| Source | How it was read |
| --- | --- |
| FastAPI SQLAlchemy ORM | AST scan of `app/orm/*.py` → 226 tables |
| FastAPI raw SQL | `app/data/migrations/001…008*.sql` |
| Live database | `information_schema` / `pg_tables` → 395 tables |
| Django models | `django.apps.get_models()` → **165** tables |

Findings:

1. **79 tables** existed in the live DB *and* in the FastAPI ORM with **no Django
   model at all** — 76 of them SalesShift (`ss_*`, `lp_*`), plus
   `cloud_billing_snapshots`, `prompt_versions`, `messaging_guestinvitation`.
2. **33 further live tables** were created by FastAPI raw SQL or service code and
   modelled nowhere in Django: the send layer / deliverability tables, call
   intelligence, polls, agent memory, and the whole advanced-billing suite.
3. **`account_id` was missing on `users_user` and `users_organization`.** The
   columns, their indexes and the triggers that mint them ship in
   `app/data/migrations/001_iam_account_id.sql`; Django could not see the IAM
   account number at all.
4. 24 apparent column mismatches were **false positives**: SQLAlchemy writes
   `meta_data = Column("metadata", …)` because `metadata` is reserved on the
   declarative base. The DB column is `metadata`, which Django already had.

---

## What changed

### New app: `apps/salesshift` — 86 models

`models.py` mirrors every SalesShift table: CRM core (`ss_contacts`,
`ss_companies`, `ss_deals`, `ss_leads`), pipelines, sequences, campaigns and
email tracking, the send layer (`ss_inbox_policy`, `ss_inbox_health`,
`ss_domain_deliverability`, `ss_seed_addresses`, `ss_placement_tests`,
`ss_sending_alerts`), quote-to-cash, e-sign contracts, calendars and ICS
invites, webmail, SEO/social, SalesShift's own platform billing, and the shared
lead pool (`lp_people`, `lp_companies`, `lp_crawl_*`).

Registered in `config/base.py` `LOCAL_APPS`.

### Extended existing apps

| App | New models | Tables |
| --- | --- | --- |
| `messaging` | 10 | `messaging_call`, `messaging_callparticipant`, `messaging_call_recording`, `messaging_call_transcript`, `messaging_poll`, `messaging_pollvote`, `messaging_accessrequest`, `messaging_messageack`, `messaging_guestinvitation`, `messaging_outbox` |
| `infrastructure` | 5 | `agent_memories` (Memory Bank), `agent_memory`, `agent_traces`, `prompt_versions`, `cloud_billing_snapshots` |
| `subscriptions` | 11 | `billing_invoices`, `billing_invoice_lines`, `billing_refunds`, `billing_disputes`, `billing_dunning_events`, `billing_quote_requests`, `billing_webhook_events`, `user_billing_profiles`, `node_subscriptions`, `seat_add_ons`, `account_closure_requests` |
| `users` | 2 fields | `users_user.account_id`, `users_organization.account_id` |

**112 new models, +2 columns.** Django now describes 277 tables (was 165).

### Everything new is `managed = False`

The FastAPI stack creates and owns these tables, so Django must never issue DDL
against them. `sqlmigrate` confirms it: every operation in the four new
migrations renders as `-- (no-op)`.

The `users.account_id` fields are the one case where Django *does* own the table,
so migration `users/0019_user_organization_account_id.py` uses
`SeparateDatabaseAndState` with empty `database_operations` — the field enters
model state without a second `ADD COLUMN` against columns the raw SQL already
created.

### Admin

All 109 new registrations subclass a `ReadOnlyMirrorAdmin` base (defined in each
app's `admin.py`): add / change / delete are all disabled, every field is
read-only, `list_per_page = 50` and `show_full_result_count = False` so the
changelists stay fast on large tables. Writes must go through the owning service
so its validation and side effects (sequence scheduling, sending limits, Stripe)
stay in one place.

`account_id` is surfaced in `UserAdmin` and `OrganizationAdmin` (list, search and
detail) as a read-only field.

---

## Verification

| Check | Result |
| --- | --- |
| `manage.py check` | no issues (0 silenced) |
| `manage.py sqlmigrate` on all 4 new migrations | every op `-- (no-op)` |
| `manage.py migrate` | 5 migrations applied |
| `manage.py makemigrations --check` | **no changes detected** |
| Tables in FastAPI ORM with no Django model | **0** (was 79) |
| Shared tables where Django lacks a column | **0** (was 26, 24 of them false positives) |
| Live read of all 114 touched models | 114 OK / 0 failed, 349 sample rows |
| Admin changelists GET as superuser | **111 pages + 5 extras, all HTTP 200** |

The live read also confirms the IAM wiring end to end: the superuser
`os.webmaster@cybershark.com.au` reads back `account_id='100000000003'` through
the new Django field.

Server for manual checking:

```
cd vxdjangoadminorm
.\venv-win\Scripts\python.exe manage.py runserver 0.0.0.0:8742
# http://127.0.0.1:8742/secure/admin/   →  new "SalesShift" section in the index
```

---

## Deliberately left alone

**Three composite-primary-key models are not registered in the admin** —
`LPPerson` (`lp_people`, hash-partitioned on `dedupe_key`), `SSDocCounter` and
`SSOrgMember`. Django refuses to build a changelist for a `CompositePrimaryKey`
model. The models keep the honest key rather than a fake single-column one, so
they are queryable through the ORM but have no admin page. A single-column PK
would have made the admin work at the cost of misdescribing the schema.

**54 live tables are still unmodelled in Django.** They fall into three groups:

- *Django-internal join tables* Django manages implicitly:
  `auth_group_permissions`, `users_user_groups`,
  `users_user_user_permissions`, `users_corenodeprovisioner_insta_node_boxes`,
  `django_migrations`.
- *Legacy demo schemas* that appear only in an old dump
  (`app/data/backups/schema_all_tables.sql`) with no live code reading them: a
  nutrition app (`foods`, `recipes`, `meal_plans`, `diet_profiles`,
  `grocery_lists`, `weight_entries`, `daily_logs`, `meal_logs`,
  `meal_plan_entries`, `recipe_ingredients`, `grocery_items`, `achievements`,
  `user_achievements`), an ERP (`employees`, `departments`, `suppliers`,
  `warehouses`, `inventory_items`, `purchase_orders`, `purchase_order_items`,
  `erp_invoices`, `finance_*`, `financial_reports`, `sales_orders`,
  `sales_order_items`), and an e-commerce demo (`products`, `orders`,
  `order_items`, `carts`, `cart_items`, `categories`, `product_categories`,
  `product_reviews`, `sellers`, `wishlist_items`, `posts`, `post_tags`, `tags`).
- *Legacy duplicates* of tables that already have a real model elsewhere:
  `users` (the old CRM-shaped table — the real one is `users_user`), `contacts`,
  `deals`, `projects`, `crm_activities`, `crm_tasks`, `sessions`,
  `_migration_history`.

Modelling those would add admin pages for dead schemas. If any of them turn out
to be live, the same recipe applies: `manage.py inspectdb <table>`, set
`managed = False`, register with `ReadOnlyMirrorAdmin`.

---

## Keeping it in sync

When the FastAPI side adds or changes a table:

```bash
# 1. mirror the real DDL rather than hand-writing fields
.\venv-win\Scripts\python.exe manage.py inspectdb <table> [<table> ...]

# 2. paste into the right app's models.py, keep `managed = False`,
#    keep db_table and field names exactly as inspectdb emitted them

# 3. register it with ReadOnlyMirrorAdmin in that app's admin.py

# 4. state-only migration; verify it emits no DDL before applying
.\venv-win\Scripts\python.exe manage.py makemigrations <app>
.\venv-win\Scripts\python.exe manage.py sqlmigrate <app> <n>   # must be all -- (no-op)
.\venv-win\Scripts\python.exe manage.py migrate
```

`inspectdb` cannot map four Postgres types and falls back to a
`# This field type is a guess.` `TextField`; these were corrected by hand and
must be corrected again if those tables are regenerated:

| Postgres type | Correct Django field | Where |
| --- | --- | --- |
| `text[]` | `ArrayField(models.TextField())` | `lp_companies.industries/keywords/tech_stack`, `lp_record_sources.fields`, `ss_lead_reveals.revealed_fields`, `ss_leads.tags` |
| `tsvector` | `SearchVectorField` | `lp_people.search_tsv` |
| `citext` | `TextField` (annotated) | `lp_companies.domain`, `lp_people.email/company_domain`, `ss_leads.email/company_domain` |
| `bytea` | `BinaryField` | `ss_contract_docs.executed_pdf` |

Cross-app foreign keys inspectdb guesses at (`'UsersOrganization'`,
`'UsersUser'`, `'ChatRooms'`) must be retargeted to `'users.Organization'`,
`settings.AUTH_USER_MODEL` and `'messaging.ChatRoom'`, each with an explicit
`related_name` — several tables point at `users_user` twice, which clashes on
Django's default reverse accessor.

## Later FastAPI migrations and their mirrors

| FastAPI SQL | Django mirror | Notes |
| --- | --- | --- |
| `009_campaign_runner.sql` | `salesshift/0002_campaign_runner_mirror.py` | 12 `ss_campaigns` columns (provenance, auto-continue, pause/halt, heartbeat). Hand-written state-only `AddField`s — the autodetector ignores field changes on unmanaged models; `sqlmigrate` prints only `-- (no-op)`. |
| `011_telephony.sql` | `salesshift/0003_telephony_mirror.py` | 20 managed-telephony tables (`ss_telephony_accounts` … `ss_telephony_platform_checks`) + `ss_platform_addons` (first mirror) as `CreateModel`; the 4 `ss_platform_plans` telephony columns as hand-written `AddField`s. All `-- (no-op)`. Read-only admins; message bodies, call notes and payloads kept out of list views. `ss_rep_telephony` / `ss_telephony_cost_daily` have composite keys, so no admin. FKs whose column has no `_id` suffix (`created_by`, `purchased_by`, …) carry `db_column`. The shared phone tables of `010` are not here. |
| `010_contact_phone_consent.sql` + `010b_contact_indexes.sql` | `salesshift/0004_phone_consent_mirror.py` | Shared phone tables `ss_phone_consents` (append-only ledger; DB trigger), `ss_phone_suppressions`, `ss_phone_lookups` as `CreateModel`; the 9 `ss_contacts` columns (`phone_e164`, `mobile_phone_e164`, `phone_extension`, `phone_country`, `phone_timezones` text[], `phone_normalized_at`, `phone_normalize_error`, `timezone_source`, `consent_source`) as hand-written `AddField`s. All `-- (no-op)`. Read-only admins for consents and suppressions (consent wording, IP and user agent out of the list view); `ss_phone_lookups` has a composite key, so no admin. `010b` only adds indexes (built `CONCURRENTLY`), nothing to mirror. |
| `012_forms_v2.sql` + `012b_forms_v2_indexes.sql` | `salesshift/0005_forms_v2_mirror.py` | Forms v2: `ss_form_versions` (immutable publish history; DB trigger refuses UPDATE), `ss_form_tokens_retired`, `ss_form_daily_stats`, `ss_form_source_stats`, `ss_custom_field_defs` as `CreateModel`; the 26 `ss_forms` columns (`form_type` … `archived_at`, incl. `draft`/`published` jsonb, `public_token` unique, `settings`, `allowed_domains`) and the 24 `ss_form_submissions` columns (`form_version` … `reviewed_at`, `spam_reasons` text[] as `ArrayField`, `ip` inet as `GenericIPAddressField`) as hand-written `AddField`s. All `-- (no-op)`. 012 also re-points two FKs to `ON DELETE SET NULL` (`ss_form_submissions.contact_id`, `ss_landing_pages.form_id`); the mirrors keep `DO_NOTHING` (Django never deletes these rows). Read-only admins for versions and custom fields (definitions and consent wording out of the list view); the two stats tables have composite keys, so no admin. In `SSForm` the `settings` field is declared after the user FKs because the name shadows `django.conf.settings` inside the class body. `012b` only adds indexes (built `CONCURRENTLY`; `ix_lp_people_email` per partition by `scripts/database/lp_people_partition_index.py --index email`), nothing to mirror. |
| `013_workflow_recipes.sql` + `013b_workflow_recipes_indexes.sql` | `salesshift/0006_workflow_recipes_mirror.py` | Recipes: `ss_audiences`, `ss_audience_members` (hashed address + display fields only, never a clear address), `ss_workflow_jobs` (leased bulk-node jobs, one per run and node) as `CreateModel`, plus the previously missing `ss_email_checks` mirror; the 4 `ss_workflows` columns (`kind`, `recipe_key`, `recipe_config`, `trigger_state`) as hand-written `AddField`s. All `-- (no-op)`. 013 also adds `fk_ss_campaigns_audience` (`ss_campaigns.audience_id` → `ss_audiences`, `ON DELETE SET NULL`); the mirror keeps `audience_id` a plain `UUIDField`. Read-only admins for all four. The FastAPI ORM declares the three recipe tables but does not create_all them (not in `SALESSHIFT_TABLES`); recipe routes answer 503 `recipes_not_migrated` until 013 runs. `013b` only adds `ix_ss_tracking_org_lower_to` (built `CONCURRENTLY`), nothing to mirror. |
