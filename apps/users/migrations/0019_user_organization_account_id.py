"""
Register the IAM `account_id` columns in Django's model state.

The columns themselves, their indexes and the triggers that mint/sync the value
are created by the FastAPI client's raw SQL migration:

    vxcloud_fastapiclient/app/data/migrations/001_iam_account_id.sql
      - iam_next_account_id()            mints a 12-digit account number
      - users_organization.account_id    char(12), UNIQUE  (authoritative copy)
      - users_user.account_id            char(12), indexed (mirrored from org)
      - trg_users_organization_account_id / trg_users_user_account_id

So this migration is deliberately **state-only** (SeparateDatabaseAndState with
an empty `database_operations`): Django must know the fields exist so the admin
and the ORM can use them, but it must not try to ADD COLUMN a second time.
"""
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('users', '0018_alter_corenodeprovisioner_cloud_provider'),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[],
            state_operations=[
                migrations.AddField(
                    model_name='organization',
                    name='account_id',
                    field=models.CharField(
                        blank=True, editable=False,
                        help_text='12-digit IAM account number, minted by the DB trigger on insert',
                        max_length=12, null=True, unique=True,
                    ),
                ),
                migrations.AddField(
                    model_name='user',
                    name='account_id',
                    field=models.CharField(
                        blank=True, db_index=True, editable=False,
                        help_text='12-digit IAM account number, synced from the organization by a DB trigger',
                        max_length=12, null=True,
                    ),
                ),
            ],
        ),
    ]
