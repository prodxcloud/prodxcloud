# Data migration plan: Billing -> Subscriptions

Goal
----
Migrate existing legacy `Billing` records into the new `subscriptions` domain objects (`SubscriptionPlan`, `UserSubscription`, `Invoice`, `Payment`, `SubscriptionTransaction`), then safely drop the `Billing` model.

Constraints
-----------
- Keep the migration reversible where possible.
- Do not lose historical invoices/payments; map as much metadata as possible.
- Minimize downtime. If downtime is required, schedule during low-traffic window.

High-level approach
-------------------
1. Add new subscription models and ensure `apps.subscriptions` is in migrations. (Already present.)
2. Create a data migration that:
   - Iterates over existing `users.Billing` rows.
   - For each Billing row, identify the user (via FK) and:
     - Create or map a SubscriptionPlan (if current_plan exists map to an existing `SubscriptionPlan` by name; otherwise create a placeholder plan record).
     - Create a `UserSubscription` record with:
       - user -> linked user
       - plan -> mapped plan
       - status -> map `subscription_status` (or derive from `is_trial_active`, `is_active`)
       - current_period_start/current_period_end -> best-effort mapping using last_payment_date or created_at; default to created_at + 30 days
       - auto_renew -> True if billing had payment_method on file, else False
     - Create `Invoice` and `Payment` records for any balance or `last_payment_*` info available on Billing.
     - Copy over credits/usage into subscription metadata or `Invoice` adjustment lines.
   - Mark the Billing row as `migrated` via a DB flag (if adding a column) or write migration log table entries.
3. Run migration in a staging environment; verify data integrity.
4. After verification, create a schema migration to drop the `Billing` model and its FK from `User`.

Detailed steps
--------------
1. Preparation
   - Add a new nullable boolean/char field `migrated_to_subscription` to `users.Billing` (optional) to mark migrated rows. This allows safe retries.
   - Add database indexes if needed for efficient lookups (e.g., on `current_plan`, `user_id`).

2. Data migration implementation (Django data migration)
   - Write a `RunPython` migration in `apps.users.migrations` named `xxxx_migrate_billing_to_subscriptions.py`.
   - In the migration's forward function:
     - Import models via `apps.get_model('users', 'Billing')` and `apps.get_model('subscriptions', 'SubscriptionPlan')`, etc.
     - For each Billing row:
       - Map plan_name = billing.current_plan or 'free'
       - plan = SubscriptionPlan.objects.filter(name__iexact=plan_name).first() or create a plan with minimal fields (name=plan_name, price=0)
       - Create UserSubscription with best-effort period dates and status mapping.
       - If billing.current_balance or billing.credits > 0, create an `Invoice` record and link a `Payment` record if `last_payment_date` or `last_four_digits` present.
       - Set migrated flag on Billing row (or write log table entry).
   - Provide thorough error handling and progress logging.

3. Verification
   - In staging, run queries to compare counts and sample rows:
     - `SELECT COUNT(*) FROM users_billing WHERE migrated_to_subscription IS NULL;` should be 0 after migration.
     - Sample 10 users and compare `billing.current_plan` with `subscriptions.usersubscription.plan.name`.
     - Verify invoice totals and payment links for a sample of migrated users.

4. Rollback
   - The migration should be idempotent: if it fails mid-run, rerun the migration after fixing issues; use the `migrated_to_subscription` flag to skip already migrated rows.
   - Keep DB backups and a pre-migration snapshot for emergency rollback.

5. Final schema migration
   - Once verified in staging and production for a period, create a schema-only migration to:
     - Remove the `billing` FK from `users.User` (if still present).
     - Drop the `users.Billing` model.
   - Deploy during a maintenance window if necessary.

6. Post-migration cleanup
   - Remove admin references and docs pointing to Billing.
   - Update tests and CI to assert subscription behaviors.

Notes and caveats
-----------------
- Mapping trial periods and exact renewal dates from Billing may be imprecise; capture best-effort and record provenance in migration logs.
- If Billing stored sensitive payment data, ensure compliance during migration (do not log raw card numbers).
- Communicate to stakeholders about the migration window and rollback plan.

Checklist before applying to production
---------------------------------------
- [ ] Run migration in staging and verify sample users
- [ ] Create DB backups and test restore
- [ ] Communicate maintenance window (if required)
- [ ] Run smoke tests after migration
- [ ] Deploy schema removal migration after 2 weeks of verified stable runs

Contact
-------
If you want, I can implement the `RunPython` migration script and provide the exact migration file content for review.
