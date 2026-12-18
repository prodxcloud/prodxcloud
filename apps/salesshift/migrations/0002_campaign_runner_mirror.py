# Hand-written mirror of vxcloud_fastapiclient/app/data/migrations/009_campaign_runner.sql.
#
# ss_campaigns is owned by the FastAPI client (managed=False here), so every
# operation below is state-only: `sqlmigrate salesshift 0002` prints
# "-- (no-op)" for each one. The autodetector does not track field changes on
# unmanaged models, so this file exists to keep the migration state equal to
# models.py rather than because the database needs anything.

import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("salesshift", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="sscampaign",
            name="source",
            field=models.CharField(default="manual", max_length=20),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="sscampaign",
            name="workflow",
            field=models.ForeignKey(
                blank=True, null=True,
                on_delete=django.db.models.deletion.DO_NOTHING,
                related_name="ss_campaigns_workflow", to="salesshift.ssworkflow"),
        ),
        migrations.AddField(
            model_name="sscampaign",
            name="workflow_run",
            field=models.ForeignKey(
                blank=True, null=True,
                on_delete=django.db.models.deletion.DO_NOTHING,
                related_name="ss_campaigns_workflow_run", to="salesshift.ssworkflowrun"),
        ),
        migrations.AddField(
            model_name="sscampaign",
            name="audience_id",
            field=models.UUIDField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="sscampaign",
            name="template_id",
            field=models.UUIDField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="sscampaign",
            name="auto_continue",
            field=models.BooleanField(default=False),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="sscampaign",
            name="batch_gap_seconds",
            field=models.IntegerField(default=120),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="sscampaign",
            name="cooldown_days",
            field=models.IntegerField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="sscampaign",
            name="pause_requested",
            field=models.BooleanField(default=False),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="sscampaign",
            name="halted_reason",
            field=models.CharField(blank=True, max_length=20, null=True),
        ),
        migrations.AddField(
            model_name="sscampaign",
            name="batches_run",
            field=models.IntegerField(default=0),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="sscampaign",
            name="heartbeat_at",
            field=models.DateTimeField(blank=True, null=True),
        ),
    ]
