# Hand-written mirror of vxcloud_fastapiclient/app/data/migrations/016_verify_jobs.sql:
# ss_verify_jobs, ss_verify_job_items and ss_campaign_verify_skips as CreateModel,
# plus the two verify columns of ss_campaigns as AddFields (the autodetector does
# not track field changes on unmanaged models; same approach as 0002 and 0006).
# Every model is managed=False, so `sqlmigrate salesshift 0007` prints
# "-- (no-op)" for each operation. AddField defaults only satisfy the state
# requirement (preserve_default=False); the database defaults are 016's.

import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("salesshift", "0006_workflow_recipes_mirror"),
    ]

    operations = [
        migrations.AddField(
            model_name="sscampaign",
            name="verify_policy",
            field=models.CharField(default="off", max_length=32),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="sscampaign",
            name="verify_skipped_count",
            field=models.IntegerField(default=0),
            preserve_default=False,
        ),
        migrations.CreateModel(
            name="SSVerifyJob",
            fields=[
                ("id", models.UUIDField(primary_key=True, serialize=False)),
                ("organization_id", models.UUIDField()),
                ("created_by", models.BigIntegerField(blank=True, null=True)),
                ("label", models.CharField(blank=True, max_length=200, null=True)),
                ("source", models.CharField(max_length=20)),
                ("status", models.CharField(max_length=20)),
                ("total", models.IntegerField()),
                ("done", models.IntegerField()),
                ("reused", models.IntegerField()),
                ("counts", models.JSONField()),
                ("error", models.TextField(blank=True, null=True)),
                ("created_at", models.DateTimeField()),
                ("started_at", models.DateTimeField(blank=True, null=True)),
                ("finished_at", models.DateTimeField(blank=True, null=True)),
                ("updated_at", models.DateTimeField()),
                ("campaign", models.ForeignKey(
                    blank=True, null=True, on_delete=django.db.models.deletion.DO_NOTHING,
                    related_name="ss_verify_jobs_campaign", to="salesshift.sscampaign")),
            ],
            options={
                "verbose_name": "SS Verify Job",
                "verbose_name_plural": "SS Verify Jobs",
                "db_table": "ss_verify_jobs",
                "ordering": ["-created_at"],
                "managed": False,
            },
        ),
        migrations.CreateModel(
            name="SSVerifyJobItem",
            fields=[
                ("id", models.UUIDField(primary_key=True, serialize=False)),
                ("position", models.IntegerField()),
                ("email", models.CharField(max_length=320)),
                ("contact_id", models.UUIDField(blank=True, null=True)),
                ("status", models.CharField(blank=True, max_length=20, null=True)),
                ("detail", models.CharField(blank=True, max_length=80, null=True)),
                ("verdict", models.CharField(blank=True, max_length=20, null=True)),
                ("score", models.IntegerField(blank=True, null=True)),
                ("grade", models.CharField(blank=True, max_length=4, null=True)),
                ("evidence", models.JSONField(blank=True, null=True)),
                ("checked_at", models.DateTimeField(blank=True, null=True)),
                ("error", models.TextField(blank=True, null=True)),
                ("reused", models.BooleanField()),
                ("probed", models.BooleanField()),
                ("job", models.ForeignKey(
                    on_delete=django.db.models.deletion.DO_NOTHING,
                    related_name="ss_verify_job_items_job", to="salesshift.ssverifyjob")),
            ],
            options={
                "verbose_name": "SS Verify Job Item",
                "verbose_name_plural": "SS Verify Job Items",
                "db_table": "ss_verify_job_items",
                "ordering": ["job", "position"],
                "managed": False,
                "unique_together": {("job", "position")},
            },
        ),
        migrations.CreateModel(
            name="SSCampaignVerifySkip",
            fields=[
                ("id", models.UUIDField(primary_key=True, serialize=False)),
                ("organization_id", models.UUIDField()),
                ("contact_id", models.UUIDField()),
                ("email", models.CharField(max_length=320)),
                ("verdict", models.CharField(max_length=20)),
                ("reason", models.CharField(max_length=40)),
                ("checked_at", models.DateTimeField(blank=True, null=True)),
                ("skipped_at", models.DateTimeField()),
                ("campaign", models.ForeignKey(
                    on_delete=django.db.models.deletion.DO_NOTHING,
                    related_name="ss_campaign_verify_skips_campaign", to="salesshift.sscampaign")),
            ],
            options={
                "verbose_name": "SS Campaign Verify Skip",
                "verbose_name_plural": "SS Campaign Verify Skips",
                "db_table": "ss_campaign_verify_skips",
                "ordering": ["-skipped_at"],
                "managed": False,
                "unique_together": {("campaign", "contact_id")},
            },
        ),
    ]
