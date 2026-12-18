"""
SalesShift - Django Models
==========================

SalesShift is the sales-engagement / CRM product that shares this PostgreSQL
database with the rest of the platform. Its tables are **owned by the FastAPI
client**, not by Django:

  * `vxcloud_fastapiclient/app/orm/salesshift.py`  - SQLAlchemy ORM (76 tables)
  * `vxcloud_fastapiclient/app/data/migrations/*.sql` - raw SQL that adds the
    send-layer / deliverability / team-role tables and later columns
    (003_salesshift_team_roles, 004_salesshift_activity_events, 005_send_layer,
    007_inbox_health_retention, 008_sending_alerts, ...)

Every model below is therefore `managed = False`. Django never creates, alters
or drops these tables - it mirrors them so the internal admin can read and
audit SalesShift data, and so both stacks describe one schema.

Table families
--------------
  ss_contacts / ss_companies / ss_deals / ss_leads   core CRM records
  ss_pipelines / ss_pipeline_stages / ...            deal pipelines + snapshots
  ss_sequences / ss_sequence_steps / ...             outbound sequences
  ss_campaigns / ss_email_tracking / ss_suppressions email sending + tracking
  ss_inbox_* / ss_domain_deliverability / ...        deliverability + send layer
  ss_quotes / ss_invoices / ss_payments / ...        quote-to-cash
  ss_contract_docs / ss_contract_events              e-sign contracts
  ss_calendars / ss_calendar_events / ss_bookings    scheduling + ICS invites
  ss_webmail_*                                       webmail accounts + metadata
  ss_seo_* / ss_social_*                              SEO + social distribution
  ss_platform_*                                       SalesShift's own billing
  lp_people / lp_companies / lp_*                     the shared lead pool

Regenerating
------------
These models were generated from the live database with
`manage.py inspectdb <tables>` and then curated. If the FastAPI side changes
the schema, re-run inspectdb for the affected tables and update the model here;
do not rename `db_table` values or field names.
"""

from django.conf import settings
from django.db import models
from django.contrib.postgres.fields import ArrayField
from django.contrib.postgres.search import SearchVectorField


class LPCompany(models.Model):
    """Mirror of `lp_companies`."""
    id = models.UUIDField(primary_key=True)
    domain = models.TextField(unique=True)  # postgres citext (case-insensitive)
    name = models.CharField(max_length=300)
    legal_name = models.CharField(max_length=300, blank=True, null=True)
    website = models.TextField(blank=True, null=True)
    linkedin_url = models.TextField(blank=True, null=True)
    logo_url = models.TextField(blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    industry = models.CharField(max_length=120, blank=True, null=True)
    industries = ArrayField(models.TextField(), blank=True, null=True)  # postgres text[]
    employee_count = models.IntegerField(blank=True, null=True)
    employee_range = models.CharField(max_length=20, blank=True, null=True)
    revenue_range = models.CharField(max_length=20, blank=True, null=True)
    founded_year = models.IntegerField(blank=True, null=True)
    city = models.CharField(max_length=120, blank=True, null=True)
    state_province = models.CharField(max_length=120, blank=True, null=True)
    country = models.CharField(max_length=2, blank=True, null=True)
    tech_stack = ArrayField(models.TextField(), blank=True, null=True)  # postgres text[]
    keywords = ArrayField(models.TextField(), blank=True, null=True)  # postgres text[]
    source = models.CharField(max_length=40)
    first_seen_at = models.DateTimeField()
    last_verified_at = models.DateTimeField(blank=True, null=True)
    quality_score = models.SmallIntegerField()
    is_active = models.BooleanField()
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'lp_companies'
        ordering = ['-created_at']
        verbose_name = "LP Company"
        verbose_name_plural = "LP Companies"

    def __str__(self):
        return f"{self.name}"


class LPCrawlRun(models.Model):
    """Mirror of `lp_crawl_runs`."""
    id = models.UUIDField(primary_key=True)
    source = models.CharField(max_length=40)
    started_at = models.DateTimeField()
    finished_at = models.DateTimeField(blank=True, null=True)
    targets_done = models.IntegerField()
    people_upserted = models.IntegerField()
    companies_upserted = models.IntegerField()
    blocked_by_erasure = models.IntegerField()
    status = models.CharField(max_length=16)
    error = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'lp_crawl_runs'
        ordering = ['-id']
        verbose_name = "LP Crawl Run"
        verbose_name_plural = "LP Crawl Runs"

    def __str__(self):
        return f"{self.status}"


class LPCrawlTarget(models.Model):
    """Mirror of `lp_crawl_targets`."""
    id = models.UUIDField(primary_key=True)
    kind = models.CharField(max_length=24)
    target = models.TextField()
    priority = models.SmallIntegerField()
    status = models.CharField(max_length=16)
    attempts = models.SmallIntegerField()
    next_attempt_at = models.DateTimeField(blank=True, null=True)
    last_error = models.TextField(blank=True, null=True)
    robots_allowed = models.BooleanField(blank=True, null=True)
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'lp_crawl_targets'
        unique_together = (('kind', 'target'),)
        ordering = ['-created_at']
        verbose_name = "LP Crawl Target"
        verbose_name_plural = "LP Crawl Targets"

    def __str__(self):
        return f"{self.kind}"


class LPErasure(models.Model):
    """Mirror of `lp_erasures`."""
    id = models.UUIDField(primary_key=True)
    email_sha256 = models.CharField(unique=True, max_length=64, blank=True, null=True)
    linkedin_sha256 = models.CharField(unique=True, max_length=64, blank=True, null=True)
    reason = models.CharField(max_length=40)
    note = models.TextField(blank=True, null=True)
    requested_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'lp_erasures'
        ordering = ['-id']
        verbose_name = "LP Erasure"
        verbose_name_plural = "LP Erasures"

    def __str__(self):
        return f"LPErasure {self.pk}"


class LPPerson(models.Model):
    """Mirror of `lp_people`."""
    pk = models.CompositePrimaryKey('id', 'dedupe_key')
    id = models.UUIDField()
    dedupe_key = models.TextField(unique=True)
    company_id = models.UUIDField(blank=True, null=True)
    company_domain = models.TextField(blank=True, null=True)  # postgres citext (case-insensitive)
    company_name = models.CharField(max_length=300, blank=True, null=True)
    first_name = models.CharField(max_length=120, blank=True, null=True)
    last_name = models.CharField(max_length=120, blank=True, null=True)
    full_name = models.CharField(max_length=240, blank=True, null=True)
    email = models.TextField(blank=True, null=True)  # postgres citext (case-insensitive)
    email_status = models.CharField(max_length=16)
    email_confidence = models.SmallIntegerField(blank=True, null=True)
    phone = models.CharField(max_length=40, blank=True, null=True)
    phone_count = models.SmallIntegerField()
    linkedin_url = models.TextField(blank=True, null=True)
    title = models.CharField(max_length=200, blank=True, null=True)
    seniority = models.CharField(max_length=24, blank=True, null=True)
    department = models.CharField(max_length=40, blank=True, null=True)
    city = models.CharField(max_length=120, blank=True, null=True)
    country = models.CharField(max_length=2, blank=True, null=True)
    source = models.CharField(max_length=40)
    first_seen_at = models.DateTimeField()
    last_verified_at = models.DateTimeField(blank=True, null=True)
    quality_score = models.SmallIntegerField()
    is_active = models.BooleanField()
    search_tsv = SearchVectorField(blank=True, null=True)  # postgres tsvector
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'lp_people'
        unique_together = (('id', 'dedupe_key'),)
        ordering = ['-created_at']
        verbose_name = "LP Person"
        verbose_name_plural = "LP Persons"

    def __str__(self):
        return f"{self.title}"


class LPRecordSource(models.Model):
    """Mirror of `lp_record_sources`."""
    id = models.UUIDField(primary_key=True)
    person_id = models.UUIDField(blank=True, null=True)
    company_id = models.UUIDField(blank=True, null=True)
    source = models.CharField(max_length=40)
    source_url = models.TextField(blank=True, null=True)
    crawl_run_id = models.UUIDField(blank=True, null=True)
    fields = ArrayField(models.TextField(), blank=True, null=True)  # postgres text[]
    observed_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'lp_record_sources'
        ordering = ['-id']
        verbose_name = "LP Record Source"
        verbose_name_plural = "LP Record Sources"

    def __str__(self):
        return f"LPRecordSource {self.pk}"


class SSActivity(models.Model):
    """Mirror of `ss_activities`."""
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_activities_organization')
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, blank=True, null=True, related_name='ss_activities_actor')
    entity_type = models.CharField(max_length=30)
    entity_id = models.UUIDField()
    activity_type = models.CharField(max_length=40)
    title = models.CharField(max_length=500, blank=True, null=True)
    body = models.TextField(blank=True, null=True)
    payload = models.JSONField(blank=True, null=True)
    id = models.UUIDField(primary_key=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_activities'
        ordering = ['-created_at']
        verbose_name = "SS Activity"
        verbose_name_plural = "SS Activities"

    def __str__(self):
        return f"{self.title}"


class SSActivityEvent(models.Model):
    """Mirror of `ss_activity_events`."""
    id = models.UUIDField(primary_key=True)
    topic = models.CharField(max_length=120)
    partition = models.IntegerField()
    kafka_offset = models.BigIntegerField(db_comment='Named kafka_offset, not offset: OFFSET is a reserved word in Postgres and an unquoted reference in any hand-written query would be a syntax error.')
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, blank=True, null=True, related_name='ss_activity_events_organization')
    source = models.CharField(max_length=16, db_comment='email  → SendGrid-vocabulary event from events.py (processed, delivered, open, click, bounce, dropped, spamreport, unsubscribe, deferred, reply). workflow → Go engine (workflow.run.started, workflow.step, workflow.run.finished).')
    event_type = models.CharField(max_length=60)
    contact = models.ForeignKey('SSContact', models.DO_NOTHING, blank=True, null=True, related_name='ss_activity_events_contact')
    contact_email = models.CharField(max_length=254, blank=True, null=True)
    workflow_id = models.UUIDField(blank=True, null=True)
    run_id = models.UUIDField(blank=True, null=True)
    sequence_id = models.UUIDField(blank=True, null=True)
    tracking_id = models.CharField(max_length=120, blank=True, null=True)
    node_id = models.CharField(max_length=80, blank=True, null=True)
    node_type = models.CharField(max_length=60, blank=True, null=True)
    status = models.CharField(max_length=40, blank=True, null=True)
    occurred_at = models.DateTimeField()
    recorded_at = models.DateTimeField()
    payload = models.JSONField()

    class Meta:
        managed = False
        db_table = 'ss_activity_events'
        unique_together = (('topic', 'partition', 'kafka_offset'),)
        db_table_comment = 'Durable projection of the salesshift.email.events and salesshift.workflow.events Kafka topics, written by app/services/salesshift/events_consumer.py. Append-only; the consumer is the only writer. Committed offsets live in Kafka __consumer_offsets, not here — this table must never become the offset store, or a restore from backup would silently rewind the stream.'
        ordering = ['-id']
        verbose_name = "SS Activity Event"
        verbose_name_plural = "SS Activity Events"

    def __str__(self):
        return f"{self.status}"


class SSAttributionTouch(models.Model):
    """Mirror of `ss_attribution_touches`."""
    id = models.UUIDField(primary_key=True)
    organization_id = models.UUIDField()
    contact_id = models.UUIDField(blank=True, null=True)
    deal_id = models.UUIDField(blank=True, null=True)
    occurred_at = models.DateTimeField()
    touch_type = models.CharField(max_length=24)
    channel = models.CharField(max_length=32, blank=True, null=True)
    source = models.CharField(max_length=120, blank=True, null=True)
    campaign_id = models.UUIDField(blank=True, null=True)
    sequence_id = models.UUIDField(blank=True, null=True)
    tracking_id = models.CharField(max_length=100, blank=True, null=True)
    created_at = models.DateTimeField()
    # A unique constraint could not be introspected.

    class Meta:
        managed = False
        db_table = 'ss_attribution_touches'
        unique_together = (('organization_id', 'touch_type', 'occurred_at'),)
        ordering = ['-created_at']
        verbose_name = "SS Attribution Touch"
        verbose_name_plural = "SS Attribution Touches"

    def __str__(self):
        return f"SSAttributionTouch {self.pk}"


class SSAutomationRule(models.Model):
    """Mirror of `ss_automation_rules`."""
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_automation_rules_organization')
    name = models.CharField(max_length=255)
    trigger_type = models.CharField(max_length=40)
    action_type = models.CharField(max_length=40)
    config = models.JSONField()
    is_active = models.BooleanField()
    run_count = models.IntegerField()
    id = models.UUIDField(primary_key=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_automation_rules'
        ordering = ['-created_at']
        verbose_name = "SS Automation Rule"
        verbose_name_plural = "SS Automation Rules"

    def __str__(self):
        return f"{self.name}"


class SSBooking(models.Model):
    """Mirror of `ss_bookings`."""
    booking_link = models.ForeignKey('SSBookingLink', models.DO_NOTHING, related_name='ss_bookings_booking_link')
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_bookings_organization')
    contact = models.ForeignKey('SSContact', models.DO_NOTHING, blank=True, null=True, related_name='ss_bookings_contact')
    guest_name = models.CharField(max_length=255)
    guest_email = models.CharField(max_length=254)
    scheduled_at = models.DateTimeField()
    notes = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=20)
    id = models.UUIDField(primary_key=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_bookings'
        ordering = ['-created_at']
        verbose_name = "SS Booking"
        verbose_name_plural = "SS Bookings"

    def __str__(self):
        return f"{self.status}"


class SSBookingLink(models.Model):
    """Mirror of `ss_booking_links`."""
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_booking_links_organization')
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, blank=True, null=True, related_name='ss_booking_links_owner')
    name = models.CharField(max_length=255)
    slug = models.CharField(unique=True, max_length=120)
    description = models.TextField(blank=True, null=True)
    duration_minutes = models.IntegerField()
    is_active = models.BooleanField()
    id = models.UUIDField(primary_key=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_booking_links'
        ordering = ['-created_at']
        verbose_name = "SS Booking Link"
        verbose_name_plural = "SS Booking Links"

    def __str__(self):
        return f"{self.name}"


class SSCalendar(models.Model):
    """Mirror of `ss_calendars`."""
    id = models.UUIDField(primary_key=True)
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_calendars_organization')
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, blank=True, null=True, related_name='ss_calendars_owner')
    name = models.CharField(max_length=200)
    color = models.CharField(max_length=20)
    is_visible = models.BooleanField()
    is_default = models.BooleanField()
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_calendars'
        ordering = ['-created_at']
        verbose_name = "SS Calendar"
        verbose_name_plural = "SS Calendars"

    def __str__(self):
        return f"{self.name}"


class SSCalendarEvent(models.Model):
    """Mirror of `ss_calendar_events`."""
    id = models.UUIDField(primary_key=True)
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_calendar_events_organization')
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, blank=True, null=True, related_name='ss_calendar_events_owner')
    title = models.CharField(max_length=300)
    description = models.TextField(blank=True, null=True)
    location = models.CharField(max_length=300, blank=True, null=True)
    meeting_url = models.TextField(blank=True, null=True)
    start_at = models.DateTimeField()
    end_at = models.DateTimeField()
    all_day = models.BooleanField()
    timezone = models.CharField(max_length=64, blank=True, null=True)
    color = models.CharField(max_length=20)
    status = models.CharField(max_length=20)
    transparency = models.CharField(max_length=10)
    recurrence_rule = models.CharField(max_length=300, blank=True, null=True)
    recurring_event = models.ForeignKey('self', models.DO_NOTHING, blank=True, null=True, related_name='ss_calendar_events_recurring_event')
    original_start_at = models.DateTimeField(blank=True, null=True)
    exdates = models.JSONField(blank=True, null=True)
    attendees = models.JSONField(blank=True, null=True)
    contact = models.ForeignKey('SSContact', models.DO_NOTHING, blank=True, null=True, related_name='ss_calendar_events_contact')
    deal_id = models.UUIDField(blank=True, null=True)
    reminders = models.JSONField(blank=True, null=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()
    calendar = models.ForeignKey('SSCalendar', models.DO_NOTHING, blank=True, null=True, related_name='ss_calendar_events_calendar')
    sequence = models.IntegerField(db_comment='RFC 5545 SEQUENCE. Bump only on a change attendees must see (time, place, cancellation); bumping on colour or description re-prompts everyone for an RSVP they already gave.')
    organizer_email = models.CharField(max_length=254, blank=True, null=True, db_comment='Must match the SMTP envelope From of the invitation, or Gmail refuses to render the Yes/No/Maybe controls. Resolved once at send time and stored so the later CANCEL carries the same identity.')
    organizer_name = models.CharField(max_length=200, blank=True, null=True)
    invites_sent_at = models.DateTimeField(blank=True, null=True)
    ics_uid = models.CharField(max_length=120, blank=True, null=True, db_comment="Stable UID across REQUEST and CANCEL. Deliberately NOT unique: a detached recurrence override shares its master's UID and is distinguished by RECURRENCE-ID, so a unique index here would reject legitimate rows.")

    class Meta:
        managed = False
        db_table = 'ss_calendar_events'
        ordering = ['-created_at']
        verbose_name = "SS Calendar Event"
        verbose_name_plural = "SS Calendar Events"

    def __str__(self):
        return f"{self.title}"


class SSCalendarInvite(models.Model):
    """Mirror of `ss_calendar_invites`."""
    id = models.UUIDField(primary_key=True)
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_calendar_invites_organization')
    event = models.ForeignKey('SSCalendarEvent', models.DO_NOTHING, related_name='ss_calendar_invites_event')
    email = models.CharField(max_length=254)
    name = models.CharField(max_length=200, blank=True, null=True)
    token = models.CharField(unique=True, max_length=64)
    status = models.CharField(max_length=20, db_comment='RFC 5545 PARTSTAT: needs-action | accepted | declined | tentative.')
    responded_at = models.DateTimeField(blank=True, null=True)
    comment = models.TextField(blank=True, null=True)
    sent_at = models.DateTimeField(blank=True, null=True)
    send_error = models.TextField(blank=True, null=True)
    sequence_sent = models.IntegerField()
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_calendar_invites'
        unique_together = (('event', 'email'),)
        db_table_comment = 'Authoritative attendee RSVP state. Kept out of ss_calendar_events.attendees because that column is patchable and the edit dialog resends it whole.'
        ordering = ['-created_at']
        verbose_name = "SS Calendar Invite"
        verbose_name_plural = "SS Calendar Invites"

    def __str__(self):
        return f"{self.name}"


class SSCampaign(models.Model):
    """Mirror of `ss_campaigns`."""
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_campaigns_organization')
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, blank=True, null=True, related_name='ss_campaigns_created_by')
    name = models.CharField(max_length=255)
    status = models.CharField(max_length=20)
    subject = models.TextField(blank=True, null=True)
    body_html = models.TextField(blank=True, null=True)
    template_key = models.CharField(max_length=120, blank=True, null=True)
    from_label = models.CharField(max_length=300, blank=True, null=True)
    list_ids = models.JSONField()
    contact_ids = models.JSONField()
    send_at = models.DateTimeField(blank=True, null=True)
    sent_at = models.DateTimeField(blank=True, null=True)
    total_recipients = models.IntegerField()
    sent_count = models.IntegerField()
    failed_count = models.IntegerField()
    suppressed_count = models.IntegerField()
    error = models.TextField(blank=True, null=True)
    id = models.UUIDField(primary_key=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()
    sender_account_id = models.UUIDField(blank=True, null=True)
    from_name = models.CharField(max_length=200, blank=True, null=True)
    from_email = models.CharField(max_length=320, blank=True, null=True)
    reply_to = models.CharField(max_length=320, blank=True, null=True)
    sender_integration_id = models.UUIDField(blank=True, null=True)
    # 009_campaign_runner.sql — provenance, auto-continue, pause/halt, heartbeat.
    source = models.CharField(max_length=20)
    workflow = models.ForeignKey('SSWorkflow', models.DO_NOTHING, blank=True, null=True, related_name='ss_campaigns_workflow')
    workflow_run = models.ForeignKey('SSWorkflowRun', models.DO_NOTHING, blank=True, null=True, related_name='ss_campaigns_workflow_run')
    audience_id = models.UUIDField(blank=True, null=True)
    template_id = models.UUIDField(blank=True, null=True)
    auto_continue = models.BooleanField()
    batch_gap_seconds = models.IntegerField()
    cooldown_days = models.IntegerField(blank=True, null=True)
    pause_requested = models.BooleanField()
    halted_reason = models.CharField(max_length=20, blank=True, null=True)
    batches_run = models.IntegerField()
    heartbeat_at = models.DateTimeField(blank=True, null=True)
    # 016_verify_jobs.sql — verify-before-send: off | skip_undeliverable | skip_undeliverable_and_risky.
    verify_policy = models.CharField(max_length=32)
    verify_skipped_count = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'ss_campaigns'
        ordering = ['-created_at']
        verbose_name = "SS Campaign"
        verbose_name_plural = "SS Campaigns"

    def __str__(self):
        return f"{self.name}"


class SSCompany(models.Model):
    """Mirror of `ss_companies`."""
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_companies_organization')
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, blank=True, null=True, related_name='ss_companies_owner')
    name = models.CharField(max_length=300)
    domain = models.CharField(max_length=255, blank=True, null=True)
    industry = models.CharField(max_length=100, blank=True, null=True)
    employee_count = models.IntegerField(blank=True, null=True)
    employee_range = models.CharField(max_length=50, blank=True, null=True)
    annual_revenue = models.DecimalField(max_digits=15, decimal_places=2, blank=True, null=True)
    funding_stage = models.CharField(max_length=50, blank=True, null=True)
    funding_amount = models.DecimalField(max_digits=15, decimal_places=2, blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True)
    state_province = models.CharField(max_length=100, blank=True, null=True)
    country = models.CharField(max_length=100, blank=True, null=True)
    website = models.TextField(blank=True, null=True)
    linkedin_url = models.TextField(blank=True, null=True)
    logo_url = models.TextField(blank=True, null=True)
    tech_stack = models.JSONField(blank=True, null=True)
    tags = models.JSONField(blank=True, null=True)
    custom_fields = models.JSONField(blank=True, null=True)
    ai_company_summary = models.TextField(blank=True, null=True)
    ai_buying_signals = models.JSONField(blank=True, null=True)
    id = models.UUIDField(primary_key=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_companies'
        ordering = ['-created_at']
        verbose_name = "SS Company"
        verbose_name_plural = "SS Companies"

    def __str__(self):
        return f"{self.name}"


class SSContact(models.Model):
    """Mirror of `ss_contacts`."""
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_contacts_organization')
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, blank=True, null=True, related_name='ss_contacts_owner')
    first_name = models.CharField(max_length=150, blank=True, null=True)
    last_name = models.CharField(max_length=150, blank=True, null=True)
    email = models.CharField(max_length=254, blank=True, null=True)
    phone = models.CharField(max_length=50, blank=True, null=True)
    mobile_phone = models.CharField(max_length=50, blank=True, null=True)
    company = models.ForeignKey('SSCompany', models.DO_NOTHING, blank=True, null=True, related_name='ss_contacts_company')
    company_name = models.CharField(max_length=300, blank=True, null=True)
    job_title = models.CharField(max_length=255, blank=True, null=True)
    department = models.CharField(max_length=100, blank=True, null=True)
    seniority = models.CharField(max_length=50, blank=True, null=True)
    linkedin_url = models.TextField(blank=True, null=True)
    twitter_handle = models.CharField(max_length=100, blank=True, null=True)
    website = models.TextField(blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True)
    state_province = models.CharField(max_length=100, blank=True, null=True)
    country = models.CharField(max_length=100, blank=True, null=True)
    timezone = models.CharField(max_length=64, blank=True, null=True)
    source = models.CharField(max_length=100, blank=True, null=True)
    status = models.CharField(max_length=50)
    lifecycle_stage = models.CharField(max_length=50)
    fit_score = models.IntegerField()
    intent_score = models.IntegerField()
    total_score = models.IntegerField()
    lead_score_details = models.JSONField(blank=True, null=True)
    last_contacted = models.DateTimeField(blank=True, null=True)
    last_activity = models.DateTimeField(blank=True, null=True)
    email_opens_count = models.IntegerField()
    email_clicks_count = models.IntegerField()
    emails_sent_count = models.IntegerField()
    emails_replied_count = models.IntegerField()
    enrichment_status = models.CharField(max_length=30)
    enrichment_providers = models.JSONField(blank=True, null=True)
    enrichment_data = models.JSONField(blank=True, null=True)
    enriched_at = models.DateTimeField(blank=True, null=True)
    tags = models.JSONField(blank=True, null=True)
    custom_fields = models.JSONField(blank=True, null=True)
    ai_summary = models.TextField(blank=True, null=True)
    ai_next_best_action = models.TextField(blank=True, null=True)
    email_subscribed = models.BooleanField()
    sms_subscribed = models.BooleanField()
    marketing_consent = models.BooleanField()
    consent_timestamp = models.DateTimeField(blank=True, null=True)
    # Migration 010_contact_phone_consent.sql: normalised phones (raw phone /
    # mobile_phone untouched) and the time-zone / email-consent provenance.
    phone_e164 = models.CharField(max_length=16, blank=True, null=True)
    mobile_phone_e164 = models.CharField(max_length=16, blank=True, null=True)
    phone_extension = models.CharField(max_length=10, blank=True, null=True)
    phone_country = models.CharField(max_length=2, blank=True, null=True)  # char(2)
    phone_timezones = ArrayField(models.TextField(), blank=True, null=True)  # postgres text[]
    phone_normalized_at = models.DateTimeField(blank=True, null=True)
    phone_normalize_error = models.CharField(max_length=20, blank=True, null=True)
    timezone_source = models.CharField(max_length=8, blank=True, null=True)
    consent_source = models.CharField(max_length=120, blank=True, null=True)
    id = models.UUIDField(primary_key=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_contacts'
        ordering = ['-created_at']
        verbose_name = "SS Contact"
        verbose_name_plural = "SS Contacts"

    def __str__(self):
        return f"{self.email}"


class SSContractDoc(models.Model):
    """Mirror of `ss_contract_docs`."""
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_contract_docs_organization')
    deal_id = models.UUIDField(blank=True, null=True)
    title = models.CharField(max_length=300)
    content_html = models.TextField()
    status = models.CharField(max_length=30)
    party_a_name = models.CharField(max_length=200, blank=True, null=True)
    party_a_email = models.CharField(max_length=320, blank=True, null=True)
    party_b_name = models.CharField(max_length=200, blank=True, null=True)
    party_b_email = models.CharField(max_length=320, blank=True, null=True)
    sign_token_a = models.CharField(unique=True, max_length=64, blank=True, null=True)
    sign_token_b = models.CharField(unique=True, max_length=64, blank=True, null=True)
    signature_a = models.CharField(max_length=300, blank=True, null=True)
    signature_b = models.CharField(max_length=300, blank=True, null=True)
    signed_a_at = models.DateTimeField(blank=True, null=True)
    signed_b_at = models.DateTimeField(blank=True, null=True)
    sent_at = models.DateTimeField(blank=True, null=True)
    completed_at = models.DateTimeField(blank=True, null=True)
    id = models.UUIDField(primary_key=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()
    signature_a_style = models.CharField(max_length=40, blank=True, null=True)
    signature_b_style = models.CharField(max_length=40, blank=True, null=True)
    signature_a_image = models.TextField(blank=True, null=True)
    signature_b_image = models.TextField(blank=True, null=True)
    fields_json = models.TextField(blank=True, null=True)
    content_sha256 = models.CharField(max_length=64, blank=True, null=True, db_comment='sha256 of content_html as it stood at the FIRST signature. Re-checked on every later signature and on every render; a mismatch is a 409, not a silent re-render of different words.')
    signed_snapshot_html = models.TextField(blank=True, null=True, db_comment='The exact body that was signed. Renders read this, never the live content_html column, so the artifact a party downloads next year is the artifact they downloaded at signing.')
    executed_pdf = models.BinaryField(blank=True, null=True, db_comment='The executed PDF bytes, frozen once. Regenerating from live columns meant the "executed contract" was whatever the renderer produced today.')
    executed_pdf_sha256 = models.CharField(max_length=64, blank=True, null=True)
    signer_a_claimed_name = models.CharField(max_length=200, blank=True, null=True)
    signer_b_claimed_name = models.CharField(max_length=200, blank=True, null=True, db_comment='What the counterparty typed into the adopt modal. party_b_name stays the invited identity; a difference is printed on the certificate as "signed as X" rather than silently replacing the invited name.')
    initials_a = models.CharField(max_length=20, blank=True, null=True)
    initials_b = models.CharField(max_length=20, blank=True, null=True)
    signer_a_ip = models.CharField(max_length=64, blank=True, null=True)
    signer_b_ip = models.CharField(max_length=64, blank=True, null=True)
    signer_a_user_agent = models.CharField(max_length=400, blank=True, null=True)
    signer_b_user_agent = models.CharField(max_length=400, blank=True, null=True)
    consent_a_at = models.DateTimeField(blank=True, null=True)
    consent_b_at = models.DateTimeField(blank=True, null=True)
    consent_a_text = models.TextField(blank=True, null=True)
    consent_b_text = models.TextField(blank=True, null=True, db_comment='The exact disclosure sentence shown to the signer, stored verbatim. A version number is not enough — the wording is the record.')
    token_expires_at = models.DateTimeField(blank=True, null=True)
    download_token_a = models.CharField(unique=True, max_length=64, blank=True, null=True, db_comment='Minted at completion while sign_token_a is nulled. That is what closes the signing surface: a forwarded signing link stops resolving, and the parties keep a link that only ever returns the executed copy.')
    download_token_b = models.CharField(unique=True, max_length=64, blank=True, null=True)
    declined_at = models.DateTimeField(blank=True, null=True)
    declined_by = models.CharField(max_length=2, blank=True, null=True)
    decline_reason = models.TextField(blank=True, null=True)
    reminder_count = models.IntegerField()
    last_reminded_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'ss_contract_docs'
        ordering = ['-created_at']
        verbose_name = "SS Contract Doc"
        verbose_name_plural = "SS Contract Docs"

    def __str__(self):
        return f"{self.title}"


class SSContractEvent(models.Model):
    """Mirror of `ss_contract_events`."""
    contract_doc = models.ForeignKey('SSContractDoc', models.DO_NOTHING, related_name='ss_contract_events_contract_doc')
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_contract_events_organization')
    party = models.CharField(max_length=2, blank=True, null=True)
    event = models.CharField(max_length=40)
    ip = models.CharField(max_length=64, blank=True, null=True)
    user_agent = models.CharField(max_length=400, blank=True, null=True)
    detail_json = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField()
    id = models.UUIDField(primary_key=True)

    class Meta:
        managed = False
        db_table = 'ss_contract_events'
        db_table_comment = 'Append-only contract audit trail. Nothing in contracts_router updates or deletes a row; the Certificate of Completion renders it verbatim.'
        ordering = ['-created_at']
        verbose_name = "SS Contract Event"
        verbose_name_plural = "SS Contract Events"

    def __str__(self):
        return f"SSContractEvent {self.pk}"


class SSCurrencyRate(models.Model):
    """Mirror of `ss_currency_rates`."""
    id = models.UUIDField(primary_key=True)
    organization_id = models.UUIDField(blank=True, null=True)
    base_currency = models.CharField(max_length=3)
    quote_currency = models.CharField(max_length=3)
    rate = models.DecimalField(max_digits=18, decimal_places=8)
    as_of_date = models.DateField()
    source = models.CharField(max_length=20)
    created_at = models.DateTimeField()
    # A unique constraint could not be introspected.

    class Meta:
        managed = False
        db_table = 'ss_currency_rates'
        unique_together = (('base_currency', 'quote_currency', 'as_of_date'),)
        ordering = ['-created_at']
        verbose_name = "SS Currency Rate"
        verbose_name_plural = "SS Currency Rates"

    def __str__(self):
        return f"SSCurrencyRate {self.pk}"


class SSDashboard(models.Model):
    """Mirror of `ss_dashboards`."""
    id = models.UUIDField(primary_key=True)
    organization_id = models.UUIDField()
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    owner_id = models.IntegerField(blank=True, null=True)
    visibility = models.CharField(max_length=10)
    is_default = models.BooleanField()
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_dashboards'
        ordering = ['-created_at']
        verbose_name = "SS Dashboard"
        verbose_name_plural = "SS Dashboards"

    def __str__(self):
        return f"{self.name}"


class SSDashboardWidget(models.Model):
    """Mirror of `ss_dashboard_widgets`."""
    id = models.UUIDField(primary_key=True)
    organization_id = models.UUIDField()
    dashboard_id = models.UUIDField()
    report_id = models.UUIDField()
    title_override = models.CharField(max_length=255, blank=True, null=True)
    x = models.IntegerField()
    y = models.IntegerField()
    w = models.IntegerField()
    h = models.IntegerField()
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_dashboard_widgets'
        ordering = ['-created_at']
        verbose_name = "SS Dashboard Widget"
        verbose_name_plural = "SS Dashboard Widgets"

    def __str__(self):
        return f"SSDashboardWidget {self.pk}"


class SSDeal(models.Model):
    """Mirror of `ss_deals`."""
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_deals_organization')
    pipeline = models.ForeignKey('SSPipeline', models.DO_NOTHING, related_name='ss_deals_pipeline')
    stage = models.ForeignKey('SSPipelineStage', models.DO_NOTHING, related_name='ss_deals_stage')
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, blank=True, null=True, related_name='ss_deals_owner')
    name = models.CharField(max_length=300)
    amount = models.DecimalField(max_digits=15, decimal_places=2, blank=True, null=True)
    currency = models.CharField(max_length=3)
    expected_close = models.DateField(blank=True, null=True)
    contact = models.ForeignKey('SSContact', models.DO_NOTHING, blank=True, null=True, related_name='ss_deals_contact')
    company = models.ForeignKey('SSCompany', models.DO_NOTHING, blank=True, null=True, related_name='ss_deals_company')
    status = models.CharField(max_length=20)
    lost_reason = models.TextField(blank=True, null=True)
    closed_at = models.DateTimeField(blank=True, null=True)
    ai_win_prediction = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    tags = models.JSONField(blank=True, null=True)
    custom_fields = models.JSONField(blank=True, null=True)
    id = models.UUIDField(primary_key=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()
    amount_cents = models.BigIntegerField(blank=True, null=True)
    reporting_amount_cents = models.BigIntegerField(blank=True, null=True)
    fx_rate = models.DecimalField(max_digits=18, decimal_places=8)
    fx_as_of = models.DateField(blank=True, null=True)
    forecast_category = models.CharField(max_length=16, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'ss_deals'
        ordering = ['-created_at']
        verbose_name = "SS Deal"
        verbose_name_plural = "SS Deals"

    def __str__(self):
        return f"{self.name}"


class SSDealStageHistory(models.Model):
    """Mirror of `ss_deal_stage_history`."""
    deal = models.ForeignKey('SSDeal', models.DO_NOTHING, related_name='ss_deal_stage_history_deal')
    from_stage_id = models.UUIDField(blank=True, null=True)
    to_stage_id = models.UUIDField()
    changed_by = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, blank=True, null=True, related_name='ss_deal_stage_history_changed_by')
    id = models.UUIDField(primary_key=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_deal_stage_history'
        ordering = ['-created_at']
        verbose_name = "SS Deal Stage History"
        verbose_name_plural = "SS Deal Stage Histories"

    def __str__(self):
        return f"SSDealStageHistory {self.pk}"


class SSDocCounter(models.Model):
    """Mirror of `ss_doc_counters`."""
    pk = models.CompositePrimaryKey('organization_id', 'kind')
    organization_id = models.UUIDField()
    kind = models.CharField(max_length=20)
    next_value = models.BigIntegerField()
    prefix = models.CharField(max_length=12)

    class Meta:
        managed = False
        db_table = 'ss_doc_counters'
        unique_together = (('organization_id', 'kind'),)
        verbose_name = "SS Doc Counter"
        verbose_name_plural = "SS Doc Counters"

    def __str__(self):
        return f"{self.kind}"


class SSDomainDeliverability(models.Model):
    """Mirror of `ss_domain_deliverability`."""
    id = models.UUIDField(primary_key=True)
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_domain_deliverability_organization')
    domain = models.CharField(max_length=255)
    spf = models.JSONField()
    dkim = models.JSONField()
    dmarc = models.JSONField()
    mx = models.JSONField()
    blocklist = models.JSONField()
    issues = models.JSONField()
    source = models.CharField(max_length=120)
    checked_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_domain_deliverability'
        unique_together = (('organization', 'domain'),)
        ordering = ['-id']
        verbose_name = "SS Domain Deliverability"
        verbose_name_plural = "SS Domain Deliverabilities"

    def __str__(self):
        return f"{self.domain}"


class SSEmailTemplate(models.Model):
    """Mirror of `ss_email_templates`."""
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_email_templates_organization')
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, blank=True, null=True, related_name='ss_email_templates_created_by')
    name = models.CharField(max_length=255)
    category = models.CharField(max_length=100, blank=True, null=True)
    subject = models.TextField(blank=True, null=True)
    body_html = models.TextField(blank=True, null=True)
    body_mjml = models.TextField(blank=True, null=True)
    editor_data = models.JSONField(blank=True, null=True)
    id = models.UUIDField(primary_key=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_email_templates'
        ordering = ['-created_at']
        verbose_name = "SS Email Template"
        verbose_name_plural = "SS Email Templates"

    def __str__(self):
        return f"{self.name}"


class SSEmailTracking(models.Model):
    """Mirror of `ss_email_tracking`."""
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_email_tracking_organization')
    contact = models.ForeignKey('SSContact', models.DO_NOTHING, blank=True, null=True, related_name='ss_email_tracking_contact')
    sequence_id = models.UUIDField(blank=True, null=True)
    sequence_step_id = models.UUIDField(blank=True, null=True)
    from_email = models.CharField(max_length=254)
    to_email = models.CharField(max_length=254)
    subject = models.TextField(blank=True, null=True)
    provider = models.CharField(max_length=50, blank=True, null=True)
    tracking_id = models.CharField(unique=True, max_length=100, blank=True, null=True)
    status = models.CharField(max_length=20)
    error = models.TextField(blank=True, null=True)
    sent_at = models.DateTimeField(blank=True, null=True)
    first_opened_at = models.DateTimeField(blank=True, null=True)
    first_clicked_at = models.DateTimeField(blank=True, null=True)
    replied_at = models.DateTimeField(blank=True, null=True)
    reply_category = models.CharField(max_length=40, blank=True, null=True)
    open_count = models.IntegerField()
    click_count = models.IntegerField()
    id = models.UUIDField(primary_key=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()
    body_html = models.TextField(blank=True, null=True)
    reply_body = models.TextField(blank=True, null=True)
    campaign_id = models.UUIDField(blank=True, null=True)
    message_id = models.CharField(max_length=998, blank=True, null=True)
    reply_message_id = models.CharField(max_length=998, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'ss_email_tracking'
        ordering = ['-created_at']
        verbose_name = "SS Email Tracking"
        verbose_name_plural = "SS Email Trackings"

    def __str__(self):
        return f"{self.subject}"


class SSForecastSubmission(models.Model):
    """Mirror of `ss_forecast_submissions`."""
    id = models.UUIDField(primary_key=True)
    organization_id = models.UUIDField()
    user_id = models.IntegerField()
    period_start = models.DateField()
    period_end = models.DateField()
    commit_cents = models.BigIntegerField()
    best_case_cents = models.BigIntegerField()
    pipeline_cents = models.BigIntegerField()
    currency = models.CharField(max_length=3)
    note = models.TextField(blank=True, null=True)
    submitted_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_forecast_submissions'
        ordering = ['-id']
        verbose_name = "SS Forecast Submission"
        verbose_name_plural = "SS Forecast Submissions"

    def __str__(self):
        return f"SSForecastSubmission {self.pk}"


class SSForm(models.Model):
    """Mirror of `ss_forms`."""
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_forms_organization')
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    fields = models.JSONField()
    submit_label = models.CharField(max_length=100)
    success_message = models.TextField(blank=True, null=True)
    is_active = models.BooleanField()
    submission_count = models.IntegerField()
    id = models.UUIDField(primary_key=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()
    # Forms v2 (012_forms_v2.sql). The legacy columns above are the write-through
    # mirror of the published version. FKs before `settings` (that field name
    # shadows django.conf.settings inside this class body).
    published_by = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, blank=True, null=True, related_name='ss_forms_published_by', db_column='published_by')
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, blank=True, null=True, related_name='ss_forms_owner')
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, blank=True, null=True, related_name='ss_forms_created_by', db_column='created_by')
    updated_by = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, blank=True, null=True, related_name='ss_forms_updated_by', db_column='updated_by')
    form_type = models.CharField(max_length=16)
    status = models.CharField(max_length=16)
    public_token = models.CharField(unique=True, max_length=43)
    token_rotated_at = models.DateTimeField(blank=True, null=True)
    draft = models.JSONField()
    draft_rev = models.IntegerField()
    published = models.JSONField(blank=True, null=True)
    published_version = models.IntegerField()
    published_draft_rev = models.IntegerField()
    published_at = models.DateTimeField(blank=True, null=True)
    allowed_domains = models.JSONField()
    share_link_enabled = models.BooleanField()
    share_background = models.CharField(max_length=16)
    internal_note = models.TextField(blank=True, null=True)
    view_count = models.BigIntegerField()
    enrichment_count = models.IntegerField()
    rr_cursor = models.IntegerField()
    last_submission_at = models.DateTimeField(blank=True, null=True)
    installed_last_seen_at = models.DateTimeField(blank=True, null=True)
    installed_host = models.CharField(max_length=255, blank=True, null=True)
    archived_at = models.DateTimeField(blank=True, null=True)
    settings = models.JSONField()

    class Meta:
        managed = False
        db_table = 'ss_forms'
        ordering = ['-created_at']
        verbose_name = "SS Form"
        verbose_name_plural = "SS Forms"

    def __str__(self):
        return f"{self.name}"


class SSFormSubmission(models.Model):
    """Mirror of `ss_form_submissions`."""
    form = models.ForeignKey('SSForm', models.DO_NOTHING, related_name='ss_form_submissions_form')
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_form_submissions_organization')
    contact = models.ForeignKey('SSContact', models.DO_NOTHING, blank=True, null=True, related_name='ss_form_submissions_contact')
    data = models.JSONField()
    id = models.UUIDField(primary_key=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()
    # Forms v2 (012_forms_v2.sql). contact is ON DELETE SET NULL in the database.
    form_version = models.IntegerField(blank=True, null=True)
    status = models.CharField(max_length=12)
    spam_reasons = ArrayField(models.TextField())
    held_reason = models.CharField(max_length=24, blank=True, null=True)
    mode = models.CharField(max_length=8)
    email = models.CharField(max_length=254, blank=True, null=True)
    utm = models.JSONField()
    page_url = models.CharField(max_length=2048, blank=True, null=True)
    referrer = models.CharField(max_length=2048, blank=True, null=True)
    embed_origin = models.CharField(max_length=255, blank=True, null=True)
    ip = models.GenericIPAddressField(blank=True, null=True)
    user_agent = models.CharField(max_length=512, blank=True, null=True)
    country = models.CharField(max_length=2, blank=True, null=True)
    visitor_id = models.CharField(max_length=36, blank=True, null=True)
    visitor_tz = models.CharField(max_length=64, blank=True, null=True)
    fill_ms = models.IntegerField(blank=True, null=True)
    render_nonce = models.CharField(max_length=32, blank=True, null=True)
    consent = models.JSONField()
    enrichment = models.JSONField()
    enrichment_status = models.CharField(max_length=12)
    is_new_contact = models.BooleanField(blank=True, null=True)
    workflows_fired = models.IntegerField()
    reviewed_by = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, blank=True, null=True, related_name='ss_form_submissions_reviewed_by', db_column='reviewed_by')
    reviewed_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'ss_form_submissions'
        ordering = ['-created_at']
        verbose_name = "SS Form Submission"
        verbose_name_plural = "SS Form Submissions"

    def __str__(self):
        return f"SSFormSubmission {self.pk}"


class SSGoal(models.Model):
    """Mirror of `ss_goals`."""
    id = models.UUIDField(primary_key=True)
    organization_id = models.UUIDField()
    subject_type = models.CharField(max_length=10)
    subject_id = models.CharField(max_length=64, blank=True, null=True)
    metric = models.CharField(max_length=32)
    period = models.CharField(max_length=10)
    period_start = models.DateField()
    period_end = models.DateField()
    target_value = models.BigIntegerField()
    currency = models.CharField(max_length=3, blank=True, null=True)
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_goals'
        ordering = ['-created_at']
        verbose_name = "SS Goal"
        verbose_name_plural = "SS Goals"

    def __str__(self):
        return f"SSGoal {self.pk}"


class SSInboxHealth(models.Model):
    """Mirror of `ss_inbox_health`."""
    id = models.UUIDField(primary_key=True)
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_inbox_health_organization')
    webmail_account = models.ForeignKey('SSWebmailAccount', models.DO_NOTHING, blank=True, null=True, db_comment='The mailbox this snapshot describes. ON DELETE CASCADE (migration 007, reversing the SET NULL in 005): both readers of this table reach it only through a live ss_webmail_accounts row, so a snapshot whose mailbox is gone is unreadable — it only grows the table. Still nullable because rows written before 007 were nulled by the old rule; ss_prune_inbox_health() clears those.', related_name='ss_inbox_health_webmail_account')
    from_email = models.CharField(max_length=320)
    window_days = models.IntegerField()
    sent = models.IntegerField()
    bounced = models.IntegerField()
    complained = models.IntegerField(db_comment="Spam complaints attributed to this inbox. ss_email_tracking cannot carry them directly — webhooks_router maps BOTH bounce and spamreport to status='bounced' — so a complaint is a bounced tracking row whose recipient also holds an ss_suppressions row with reason='complaint'. ss_inbox_health.bounced excludes those, so the two never double-count.")
    failed = models.IntegerField()
    unsubscribed = models.IntegerField()
    replied = models.IntegerField()
    opened = models.IntegerField()
    bounce_rate = models.DecimalField(max_digits=8, decimal_places=6, blank=True, null=True)
    complaint_rate = models.DecimalField(max_digits=8, decimal_places=6, blank=True, null=True)
    failure_rate = models.DecimalField(max_digits=8, decimal_places=6, blank=True, null=True)
    reply_rate = models.DecimalField(max_digits=8, decimal_places=6, blank=True, null=True)
    open_rate = models.DecimalField(max_digits=8, decimal_places=6, blank=True, null=True)
    score = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    grade = models.CharField(max_length=20)
    auto_pause_reason = models.CharField(max_length=80, blank=True, null=True)
    computed_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_inbox_health'
        db_table_comment = 'Append-only health snapshots per inbox, pruned by ss_prune_inbox_health() on a daily Celery schedule (migration 007). Derived telemetry only: every column is recomputed from ss_email_tracking on the next pass, so pruning costs history, never truth. The newest row per mailbox is never pruned.'
        ordering = ['-id']
        verbose_name = "SS Inbox Health"
        verbose_name_plural = "SS Inbox Healths"

    def __str__(self):
        return f"SSInboxHealth {self.pk}"


class SSInboxPolicy(models.Model):
    """Mirror of `ss_inbox_policy`."""
    id = models.UUIDField(primary_key=True)
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_inbox_policy_organization')
    webmail_account = models.OneToOneField('SSWebmailAccount', models.DO_NOTHING, related_name='ss_webmail_categories_webmail_account')
    in_pool = models.BooleanField()
    weight = models.DecimalField(max_digits=6, decimal_places=3)
    daily_cap = models.IntegerField()
    ramp_start_date = models.DateField(blank=True, null=True)
    ramp_initial = models.IntegerField()
    ramp_daily_increment = models.IntegerField()
    send_gap_seconds = models.IntegerField()
    paused_at = models.DateTimeField(blank=True, null=True)
    pause_kind = models.CharField(max_length=10, blank=True, null=True)
    pause_reason = models.CharField(max_length=80, blank=True, null=True)
    pause_details = models.JSONField()
    resume_ack_by = models.CharField(max_length=150, blank=True, null=True)
    resume_ack_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_inbox_policy'
        db_table_comment = 'Per-mailbox sending policy for the SalesShift sending pool: cap, ramp, weight, cooldown and pause state. Read by app/services/salesshift/sending_pool.py on every send.'
        ordering = ['-created_at']
        verbose_name = "SS Inbox Policy"
        verbose_name_plural = "SS Inbox Policies"

    def __str__(self):
        return f"SSInboxPolicy {self.pk}"


class SSInvoice(models.Model):
    """Mirror of `ss_invoices`."""
    id = models.UUIDField(primary_key=True)
    organization_id = models.UUIDField()
    number = models.CharField(max_length=40)
    quote_id = models.UUIDField(blank=True, null=True)
    deal_id = models.UUIDField(blank=True, null=True)
    contact_id = models.UUIDField(blank=True, null=True)
    company_id = models.UUIDField(blank=True, null=True)
    subscription_id = models.UUIDField(blank=True, null=True)
    status = models.CharField(max_length=20)
    currency = models.CharField(max_length=3)
    fx_rate = models.DecimalField(max_digits=18, decimal_places=8)
    fx_as_of = models.DateField(blank=True, null=True)
    subtotal_cents = models.BigIntegerField()
    discount_cents = models.BigIntegerField()
    tax_cents = models.BigIntegerField()
    total_cents = models.BigIntegerField()
    amount_paid_cents = models.BigIntegerField()
    reporting_total_cents = models.BigIntegerField()
    due_date = models.DateField(blank=True, null=True)
    issued_at = models.DateTimeField(blank=True, null=True)
    paid_at = models.DateTimeField(blank=True, null=True)
    voided_at = models.DateTimeField(blank=True, null=True)
    provider = models.CharField(max_length=20, blank=True, null=True)
    provider_ref = models.CharField(max_length=255, blank=True, null=True)
    hosted_url = models.TextField(blank=True, null=True)
    public_token = models.CharField(unique=True, max_length=64, blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()
    title = models.CharField(max_length=255, blank=True, null=True)
    po_number = models.CharField(max_length=64, blank=True, null=True)
    payment_terms = models.CharField(max_length=20, db_comment='due_on_receipt | net_7 | net_14 | net_30 | net_45 | net_60 | net_90. due_date is derived from this at issue time and then frozen.')
    terms = models.TextField(blank=True, null=True)
    footer_note = models.TextField(blank=True, null=True, db_comment="Customer-facing: printed on the PDF and quoted in the invoice email. ss_invoices.notes stays internal and must never be rendered — that split is what keeps the dunning sweep's bookkeeping off a customer document.")
    bill_to_name = models.CharField(max_length=300, blank=True, null=True)
    bill_to_email = models.CharField(max_length=254, blank=True, null=True)
    bill_to_address = models.TextField(blank=True, null=True)
    bill_to_tax_id = models.CharField(max_length=64, blank=True, null=True)
    sent_at = models.DateTimeField(blank=True, null=True)
    last_pdf_at = models.DateTimeField(blank=True, null=True)
    pdf_sha256 = models.CharField(max_length=64, blank=True, null=True)
    dunning_state = models.CharField(max_length=32, blank=True, null=True, db_comment="Where this invoice is in the overdue chase. Replaces the '[overdue_fired]' marker the sweep used to append to notes.")
    created_by = models.IntegerField(blank=True, null=True)
    order_discount_kind = models.CharField(max_length=10)
    order_discount_value = models.DecimalField(max_digits=12, decimal_places=4)

    class Meta:
        managed = False
        db_table = 'ss_invoices'
        unique_together = (('organization_id', 'number'),)
        ordering = ['-created_at']
        verbose_name = "SS Invoice"
        verbose_name_plural = "SS Invoices"

    def __str__(self):
        return f"{self.title}"


class SSLandingPage(models.Model):
    """Mirror of `ss_landing_pages`."""
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_landing_pages_organization')
    name = models.CharField(max_length=255)
    slug = models.CharField(unique=True, max_length=120)
    content = models.JSONField()
    form = models.ForeignKey('SSForm', models.DO_NOTHING, blank=True, null=True, related_name='ss_landing_pages_form')
    is_published = models.BooleanField()
    view_count = models.IntegerField()
    id = models.UUIDField(primary_key=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_landing_pages'
        ordering = ['-created_at']
        verbose_name = "SS Landing Page"
        verbose_name_plural = "SS Landing Pages"

    def __str__(self):
        return f"{self.name}"


class SSLead(models.Model):
    """Mirror of `ss_leads`."""
    id = models.UUIDField(primary_key=True)
    organization_id = models.UUIDField()
    owner_id = models.IntegerField(blank=True, null=True)
    pool_person_id = models.UUIDField(blank=True, null=True)
    first_name = models.CharField(max_length=120, blank=True, null=True)
    last_name = models.CharField(max_length=120, blank=True, null=True)
    full_name = models.CharField(max_length=240, blank=True, null=True)
    email = models.TextField(blank=True, null=True)  # postgres citext (case-insensitive)
    email_status = models.CharField(max_length=16)
    phone = models.CharField(max_length=40, blank=True, null=True)
    linkedin_url = models.TextField(blank=True, null=True)
    title = models.CharField(max_length=200, blank=True, null=True)
    seniority = models.CharField(max_length=24, blank=True, null=True)
    department = models.CharField(max_length=40, blank=True, null=True)
    company_name = models.CharField(max_length=300, blank=True, null=True)
    company_domain = models.TextField(blank=True, null=True)  # postgres citext (case-insensitive)
    company_size = models.CharField(max_length=20, blank=True, null=True)
    industry = models.CharField(max_length=120, blank=True, null=True)
    city = models.CharField(max_length=120, blank=True, null=True)
    country = models.CharField(max_length=2, blank=True, null=True)
    status = models.CharField(max_length=20)
    score = models.SmallIntegerField(blank=True, null=True)
    disqualify_reason = models.CharField(max_length=120, blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    tags = ArrayField(models.TextField(), blank=True, null=True)  # postgres text[]
    source = models.CharField(max_length=40)
    erasure_pending = models.BooleanField()
    converted_contact_id = models.UUIDField(blank=True, null=True)
    converted_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_leads'
        unique_together = (('organization_id', 'email'),)
        ordering = ['-created_at']
        verbose_name = "SS Lead"
        verbose_name_plural = "SS Leads"

    def __str__(self):
        return f"{self.title}"


class SSLeadReveal(models.Model):
    """Mirror of `ss_lead_reveals`."""
    id = models.UUIDField(primary_key=True)
    organization_id = models.UUIDField()
    pool_person_id = models.UUIDField()
    user_id = models.IntegerField(blank=True, null=True)
    revealed_fields = ArrayField(models.TextField())  # postgres text[]
    revealed_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_lead_reveals'
        unique_together = (('organization_id', 'pool_person_id'),)
        ordering = ['-id']
        verbose_name = "SS Lead Reveal"
        verbose_name_plural = "SS Lead Reveals"

    def __str__(self):
        return f"SSLeadReveal {self.pk}"


class SSLeadSearch(models.Model):
    """Mirror of `ss_lead_searches`."""
    id = models.UUIDField(primary_key=True)
    organization_id = models.UUIDField()
    owner_id = models.IntegerField(blank=True, null=True)
    name = models.CharField(max_length=200)
    filters_json = models.JSONField()
    is_shared = models.BooleanField()
    last_run_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_lead_searches'
        ordering = ['-created_at']
        verbose_name = "SS Lead Search"
        verbose_name_plural = "SS Lead Searches"

    def __str__(self):
        return f"{self.name}"


class SSLineItem(models.Model):
    """Mirror of `ss_line_items`."""
    id = models.UUIDField(primary_key=True)
    organization_id = models.UUIDField()
    parent_type = models.CharField(max_length=10)
    parent_id = models.UUIDField()
    product_id = models.UUIDField(blank=True, null=True)
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    quantity = models.DecimalField(max_digits=12, decimal_places=3)
    unit_price_cents = models.BigIntegerField()
    discount_kind = models.CharField(max_length=10)
    discount_value = models.DecimalField(max_digits=12, decimal_places=4)
    tax_rate = models.DecimalField(max_digits=5, decimal_places=2)
    currency = models.CharField(max_length=3)
    subtotal_cents = models.BigIntegerField()
    discount_cents = models.BigIntegerField()
    tax_cents = models.BigIntegerField()
    total_cents = models.BigIntegerField()
    billing_interval = models.CharField(max_length=10, blank=True, null=True)
    billing_interval_count = models.IntegerField()
    position = models.IntegerField()
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_line_items'
        ordering = ['-created_at']
        verbose_name = "SS Line Item"
        verbose_name_plural = "SS Line Items"

    def __str__(self):
        return f"{self.name}"


class SSList(models.Model):
    """Mirror of `ss_lists`."""
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_lists_organization')
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    list_type = models.CharField(max_length=20)
    filter_json = models.JSONField(blank=True, null=True)
    id = models.UUIDField(primary_key=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_lists'
        ordering = ['-created_at']
        verbose_name = "SS List"
        verbose_name_plural = "SS Lists"

    def __str__(self):
        return f"{self.name}"


class SSListMembership(models.Model):
    """Mirror of `ss_list_memberships`."""
    list = models.ForeignKey('SSList', models.DO_NOTHING, related_name='ss_list_memberships_list')
    contact = models.ForeignKey('SSContact', models.DO_NOTHING, related_name='ss_list_memberships_contact')
    id = models.UUIDField(primary_key=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_list_memberships'
        unique_together = (('list', 'contact'),)
        ordering = ['-created_at']
        verbose_name = "SS List Membership"
        verbose_name_plural = "SS List Memberships"

    def __str__(self):
        return f"SSListMembership {self.pk}"


class SSMailbox(models.Model):
    """Mirror of `ss_mailboxes`."""
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_mailboxes_organization')
    integration = models.ForeignKey('SSOrgIntegration', models.DO_NOTHING, blank=True, null=True, related_name='ss_mailboxes_integration')
    from_email = models.CharField(max_length=254)
    from_name = models.CharField(max_length=150, blank=True, null=True)
    daily_cap = models.IntegerField()
    sent_today = models.IntegerField()
    sent_today_date = models.DateField(blank=True, null=True)
    warmup_enabled = models.BooleanField()
    warmup_stage = models.IntegerField()
    health_status = models.CharField(max_length=20)
    id = models.UUIDField(primary_key=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_mailboxes'
        unique_together = (('organization', 'from_email'),)
        ordering = ['-created_at']
        verbose_name = "SS Mailbox"
        verbose_name_plural = "SS Mailboxes"

    def __str__(self):
        return f"SSMailbox {self.pk}"


class SSMrrMovement(models.Model):
    """Mirror of `ss_mrr_movements`."""
    id = models.UUIDField(primary_key=True)
    organization_id = models.UUIDField()
    subscription_id = models.UUIDField(blank=True, null=True)
    occurred_on = models.DateField()
    kind = models.CharField(max_length=16)
    delta_cents = models.BigIntegerField()
    currency = models.CharField(max_length=3)
    reporting_delta_cents = models.BigIntegerField()
    note = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_mrr_movements'
        ordering = ['-created_at']
        verbose_name = "SS Mrr Movement"
        verbose_name_plural = "SS Mrr Movements"

    def __str__(self):
        return f"{self.kind}"


class SSOpportunity(models.Model):
    """Mirror of `ss_opportunities`."""
    organization_id = models.UUIDField(blank=True, null=True)
    posted_by = models.CharField(max_length=150, blank=True, null=True)
    is_platform = models.BooleanField()
    title = models.CharField(max_length=300)
    description = models.TextField()
    category = models.CharField(max_length=80)
    skills = models.JSONField()
    company_name = models.CharField(max_length=200, blank=True, null=True)
    # Required: ck_ss_opportunities_contact_email rejects NULL and blank at
    # the database level, so leaving this optional only turns a validation
    # error in the admin form into an IntegrityError 500 on save.
    contact_email = models.CharField(max_length=320)
    location = models.CharField(max_length=150, blank=True, null=True)
    budget_min = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    budget_max = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    currency = models.CharField(max_length=8)
    duration = models.CharField(max_length=80, blank=True, null=True)
    status = models.CharField(max_length=20)
    applications_count = models.IntegerField()
    id = models.UUIDField(primary_key=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()
    source = models.CharField(max_length=24)
    signal_type = models.CharField(max_length=24)
    source_url = models.TextField(blank=True, null=True)
    scraped_at = models.DateTimeField(blank=True, null=True)
    relevance_score = models.IntegerField(blank=True, null=True)
    industry = models.CharField(max_length=120, blank=True, null=True)
    company_size = models.CharField(max_length=60, blank=True, null=True)
    funding_amount = models.CharField(max_length=80, blank=True, null=True)
    assigned_to = models.CharField(max_length=150, blank=True, null=True)
    external_key = models.CharField(unique=True, max_length=120, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'ss_opportunities'
        ordering = ['-created_at']
        verbose_name = "SS Opportunity"
        verbose_name_plural = "SS Opportunities"

    def __str__(self):
        return f"{self.title}"


class SSOpportunityApplication(models.Model):
    """Mirror of `ss_opportunity_applications`."""
    opportunity = models.ForeignKey('SSOpportunity', models.DO_NOTHING, related_name='ss_opportunity_applications_opportunity')
    organization_id = models.UUIDField()
    applicant = models.CharField(max_length=150)
    message = models.TextField(blank=True, null=True)
    proposed_rate = models.CharField(max_length=120, blank=True, null=True)
    status = models.CharField(max_length=20)
    converted_contact_id = models.UUIDField(blank=True, null=True)
    converted_deal_id = models.UUIDField(blank=True, null=True)
    id = models.UUIDField(primary_key=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_opportunity_applications'
        unique_together = (('opportunity', 'organization_id'),)
        ordering = ['-created_at']
        verbose_name = "SS Opportunity Application"
        verbose_name_plural = "SS Opportunity Applications"

    def __str__(self):
        return f"{self.status}"


class SSOpportunitySave(models.Model):
    """Mirror of `ss_opportunity_saves`."""
    opportunity = models.ForeignKey('SSOpportunity', models.DO_NOTHING, related_name='ss_opportunity_saves_opportunity')
    organization_id = models.UUIDField()
    is_saved = models.BooleanField()
    is_dismissed = models.BooleanField()
    id = models.UUIDField(primary_key=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_opportunity_saves'
        unique_together = (('opportunity', 'organization_id'),)
        ordering = ['-created_at']
        verbose_name = "SS Opportunity Save"
        verbose_name_plural = "SS Opportunity Saves"

    def __str__(self):
        return f"SSOpportunitySave {self.pk}"


class SSOrgIntegration(models.Model):
    """Mirror of `ss_org_integrations`."""
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_org_integrations_organization')
    integration_type = models.CharField(max_length=50)
    provider = models.CharField(max_length=50)
    vault_path = models.CharField(max_length=255)
    metadata_json = models.JSONField(blank=True, null=True)
    is_active = models.BooleanField()
    is_default = models.BooleanField()
    spf_valid = models.BooleanField()
    dkim_valid = models.BooleanField()
    dmarc_valid = models.BooleanField()
    last_tested_at = models.DateTimeField(blank=True, null=True)
    last_test_status = models.CharField(max_length=20, blank=True, null=True)
    last_test_error = models.TextField(blank=True, null=True)
    id = models.UUIDField(primary_key=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()
    # A unique constraint could not be introspected.

    class Meta:
        managed = False
        db_table = 'ss_org_integrations'
        unique_together = (('organization', 'integration_type', 'provider'),)
        ordering = ['-created_at']
        verbose_name = "SS Org Integration"
        verbose_name_plural = "SS Org Integrations"

    def __str__(self):
        return f"{self.provider}"


class SSOrgMember(models.Model):
    """Mirror of `ss_org_members`."""
    pk = models.CompositePrimaryKey('organization_id', 'user_id')
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_org_members_organization')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, related_name='ss_org_members_user')
    role = models.CharField(max_length=16)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_org_members'
        unique_together = (('organization', 'user'),)
        ordering = ['-created_at']
        verbose_name = "SS Org Member"
        verbose_name_plural = "SS Org Members"

    def __str__(self):
        return f"SSOrgMember {self.pk}"


class SSOrgSettings(models.Model):
    """Mirror of `ss_org_settings`."""
    organization_id = models.UUIDField(primary_key=True)
    settings_json = models.JSONField()
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_org_settings'
        ordering = ['-created_at']
        verbose_name = "SS Org Settings"
        verbose_name_plural = "SS Org Settingses"

    def __str__(self):
        return f"SSOrgSettings {self.pk}"


class SSPayment(models.Model):
    """Mirror of `ss_payments`."""
    id = models.UUIDField(primary_key=True)
    organization_id = models.UUIDField()
    invoice_id = models.UUIDField(blank=True, null=True)
    quote_id = models.UUIDField(blank=True, null=True)
    subscription_id = models.UUIDField(blank=True, null=True)
    provider = models.CharField(max_length=20)
    provider_ref = models.CharField(max_length=255, blank=True, null=True)
    provider_event_id = models.CharField(max_length=255, blank=True, null=True)
    amount_cents = models.BigIntegerField()
    currency = models.CharField(max_length=3)
    fee_cents = models.BigIntegerField(blank=True, null=True)
    reporting_amount_cents = models.BigIntegerField()
    status = models.CharField(max_length=20)
    failure_reason = models.TextField(blank=True, null=True)
    paid_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_payments'
        unique_together = (('provider', 'provider_event_id'),)
        ordering = ['-created_at']
        verbose_name = "SS Payment"
        verbose_name_plural = "SS Payments"

    def __str__(self):
        return f"{self.status}"


class SSPipeline(models.Model):
    """Mirror of `ss_pipelines`."""
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_pipelines_organization')
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    is_default = models.BooleanField()
    is_active = models.BooleanField()
    display_order = models.IntegerField()
    id = models.UUIDField(primary_key=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_pipelines'
        ordering = ['-created_at']
        verbose_name = "SS Pipeline"
        verbose_name_plural = "SS Pipelines"

    def __str__(self):
        return f"{self.name}"


class SSPipelineSnapshot(models.Model):
    """Mirror of `ss_pipeline_snapshots`."""
    id = models.UUIDField(primary_key=True)
    organization_id = models.UUIDField()
    pipeline_id = models.UUIDField()
    stage_id = models.UUIDField()
    as_of_date = models.DateField()
    deal_count = models.IntegerField()
    amount_cents = models.BigIntegerField()
    weighted_cents = models.BigIntegerField()
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_pipeline_snapshots'
        unique_together = (('organization_id', 'pipeline_id', 'stage_id', 'as_of_date'),)
        ordering = ['-created_at']
        verbose_name = "SS Pipeline Snapshot"
        verbose_name_plural = "SS Pipeline Snapshots"

    def __str__(self):
        return f"SSPipelineSnapshot {self.pk}"


class SSPipelineStage(models.Model):
    """Mirror of `ss_pipeline_stages`."""
    pipeline = models.ForeignKey('SSPipeline', models.DO_NOTHING, related_name='ss_pipeline_stages_pipeline')
    name = models.CharField(max_length=100)
    display_order = models.IntegerField()
    color = models.CharField(max_length=7)
    win_probability = models.DecimalField(max_digits=5, decimal_places=2)
    is_won = models.BooleanField()
    is_lost = models.BooleanField()
    id = models.UUIDField(primary_key=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_pipeline_stages'
        ordering = ['-created_at']
        verbose_name = "SS Pipeline Stage"
        verbose_name_plural = "SS Pipeline Stages"

    def __str__(self):
        return f"{self.name}"


class SSPlacementTest(models.Model):
    """Mirror of `ss_placement_tests`."""
    id = models.UUIDField(primary_key=True)
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_placement_tests_organization')
    webmail_account = models.ForeignKey('SSWebmailAccount', models.DO_NOTHING, blank=True, null=True, related_name='ss_placement_tests_webmail_account')
    from_email = models.CharField(max_length=320, blank=True, null=True)
    subject = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=20)
    seed_count = models.IntegerField()
    sent_count = models.IntegerField()
    failed_count = models.IntegerField()
    results = models.JSONField()
    note = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField()
    completed_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'ss_placement_tests'
        ordering = ['-created_at']
        verbose_name = "SS Placement Test"
        verbose_name_plural = "SS Placement Tests"

    def __str__(self):
        return f"{self.subject}"


class SSPlatformBillingEvent(models.Model):
    """Mirror of `ss_platform_billing_events`."""
    organization_id = models.UUIDField(blank=True, null=True)
    subscription_id = models.UUIDField(blank=True, null=True)
    kind = models.CharField(max_length=60)
    summary = models.TextField(blank=True, null=True)
    amount_cents = models.IntegerField(blank=True, null=True)
    currency = models.CharField(max_length=3, blank=True, null=True)
    payload = models.JSONField(blank=True, null=True)
    stripe_event_id = models.CharField(unique=True, max_length=80, blank=True, null=True)
    created_at = models.DateTimeField()
    id = models.UUIDField(primary_key=True)

    class Meta:
        managed = False
        db_table = 'ss_platform_billing_events'
        ordering = ['-created_at']
        verbose_name = "SS Platform Billing Event"
        verbose_name_plural = "SS Platform Billing Events"

    def __str__(self):
        return f"{self.kind}"


class SSPlatformPlan(models.Model):
    """Mirror of `ss_platform_plans`."""
    code = models.CharField(unique=True, max_length=40)
    name = models.CharField(max_length=80)
    tagline = models.TextField(blank=True, null=True)
    unit_amount_cents = models.IntegerField()
    currency = models.CharField(max_length=3)
    interval = models.CharField(max_length=10)
    quota_emails = models.IntegerField()
    quota_reveals = models.IntegerField()
    quota_ai = models.IntegerField()
    quota_mailboxes = models.IntegerField()
    quota_contacts = models.IntegerField()
    features = models.JSONField()
    stripe_product_id = models.CharField(max_length=80, blank=True, null=True)
    stripe_price_id = models.CharField(max_length=80, blank=True, null=True)
    sort_order = models.IntegerField()
    is_active = models.BooleanField()
    id = models.UUIDField(primary_key=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()
    # 011_telephony.sql — managed Calls + SMS allowances (0 / false until approved).
    managed_telephony = models.BooleanField()
    quota_call_minutes = models.IntegerField()
    quota_sms_segments = models.IntegerField()
    quota_phone_numbers = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'ss_platform_plans'
        ordering = ['-created_at']
        verbose_name = "SS Platform Plan"
        verbose_name_plural = "SS Platform Plans"

    def __str__(self):
        return f"{self.name}"


class SSPlatformSubscription(models.Model):
    """Mirror of `ss_platform_subscriptions`."""
    organization = models.OneToOneField('users.Organization', models.DO_NOTHING, related_name='ss_org_settings_organization')
    plan = models.ForeignKey('SSPlatformPlan', models.DO_NOTHING, related_name='ss_platform_subscriptions_plan')
    status = models.CharField(max_length=20)
    source = models.CharField(max_length=20)
    seats = models.IntegerField()
    stripe_customer_id = models.CharField(max_length=80, blank=True, null=True)
    stripe_subscription_id = models.CharField(max_length=80, blank=True, null=True)
    current_period_start = models.DateTimeField(blank=True, null=True)
    current_period_end = models.DateTimeField(blank=True, null=True)
    cancel_at_period_end = models.BooleanField()
    canceled_at = models.DateTimeField(blank=True, null=True)
    note = models.TextField(blank=True, null=True)
    id = models.UUIDField(primary_key=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_platform_subscriptions'
        ordering = ['-created_at']
        verbose_name = "SS Platform Subscription"
        verbose_name_plural = "SS Platform Subscriptions"

    def __str__(self):
        return f"{self.status}"


class SSProduct(models.Model):
    """Mirror of `ss_products`."""
    id = models.UUIDField(primary_key=True)
    organization_id = models.UUIDField()
    sku = models.CharField(max_length=64, blank=True, null=True)
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    kind = models.CharField(max_length=16)
    unit_price_cents = models.BigIntegerField()
    currency = models.CharField(max_length=3)
    cost_cents = models.BigIntegerField(blank=True, null=True)
    billing_interval = models.CharField(max_length=10, blank=True, null=True)
    billing_interval_count = models.IntegerField()
    trial_days = models.IntegerField(blank=True, null=True)
    tax_rate = models.DecimalField(max_digits=5, decimal_places=2)
    is_active = models.BooleanField()
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()
    # A unique constraint could not be introspected.

    class Meta:
        managed = False
        db_table = 'ss_products'
        ordering = ['-created_at']
        verbose_name = "SS Product"
        verbose_name_plural = "SS Products"

    def __str__(self):
        return f"{self.name}"


class SSQuote(models.Model):
    """Mirror of `ss_quotes`."""
    id = models.UUIDField(primary_key=True)
    organization_id = models.UUIDField()
    number = models.CharField(max_length=40)
    title = models.CharField(max_length=255, blank=True, null=True)
    deal_id = models.UUIDField(blank=True, null=True)
    contact_id = models.UUIDField(blank=True, null=True)
    company_id = models.UUIDField(blank=True, null=True)
    status = models.CharField(max_length=20)
    currency = models.CharField(max_length=3)
    fx_rate = models.DecimalField(max_digits=18, decimal_places=8)
    fx_as_of = models.DateField(blank=True, null=True)
    subtotal_cents = models.BigIntegerField()
    discount_cents = models.BigIntegerField()
    tax_cents = models.BigIntegerField()
    total_cents = models.BigIntegerField()
    reporting_total_cents = models.BigIntegerField()
    order_discount_kind = models.CharField(max_length=10)
    order_discount_value = models.DecimalField(max_digits=12, decimal_places=4)
    valid_until = models.DateField(blank=True, null=True)
    terms = models.TextField(blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    contract_doc_id = models.UUIDField(blank=True, null=True)
    public_token = models.CharField(unique=True, max_length=64, blank=True, null=True)
    sent_at = models.DateTimeField(blank=True, null=True)
    viewed_at = models.DateTimeField(blank=True, null=True)
    accepted_at = models.DateTimeField(blank=True, null=True)
    declined_at = models.DateTimeField(blank=True, null=True)
    created_by = models.IntegerField(blank=True, null=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_quotes'
        unique_together = (('organization_id', 'number'),)
        ordering = ['-created_at']
        verbose_name = "SS Quote"
        verbose_name_plural = "SS Quotes"

    def __str__(self):
        return f"{self.title}"


class SSQuoteApproval(models.Model):
    """Mirror of `ss_quote_approvals`."""
    id = models.UUIDField(primary_key=True)
    organization_id = models.UUIDField()
    quote_id = models.UUIDField()
    approver_user_id = models.IntegerField(blank=True, null=True)
    status = models.CharField(max_length=16)
    reason = models.TextField(blank=True, null=True)
    requested_by = models.IntegerField(blank=True, null=True)
    decided_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_quote_approvals'
        ordering = ['-created_at']
        verbose_name = "SS Quote Approval"
        verbose_name_plural = "SS Quote Approvals"

    def __str__(self):
        return f"{self.status}"


class SSReport(models.Model):
    """Mirror of `ss_reports`."""
    id = models.UUIDField(primary_key=True)
    organization_id = models.UUIDField()
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    dataset = models.CharField(max_length=40)
    config_json = models.JSONField()
    owner_id = models.IntegerField(blank=True, null=True)
    visibility = models.CharField(max_length=10)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_reports'
        ordering = ['-created_at']
        verbose_name = "SS Report"
        verbose_name_plural = "SS Reports"

    def __str__(self):
        return f"{self.name}"


class SSReportSchedule(models.Model):
    """Mirror of `ss_report_schedules`."""
    id = models.UUIDField(primary_key=True)
    organization_id = models.UUIDField()
    report_id = models.UUIDField()
    frequency = models.CharField(max_length=10)
    hour_utc = models.IntegerField()
    weekday = models.IntegerField(blank=True, null=True)
    day_of_month = models.IntegerField(blank=True, null=True)
    recipients = models.TextField()
    format = models.CharField(max_length=10)
    is_active = models.BooleanField()
    last_run_at = models.DateTimeField(blank=True, null=True)
    next_run_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_report_schedules'
        ordering = ['-created_at']
        verbose_name = "SS Report Schedule"
        verbose_name_plural = "SS Report Schedules"

    def __str__(self):
        return f"SSReportSchedule {self.pk}"


class SSSeedAddress(models.Model):
    """Mirror of `ss_seed_addresses`."""
    id = models.UUIDField(primary_key=True)
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_seed_addresses_organization')
    email = models.CharField(max_length=320)
    provider = models.CharField(max_length=40)
    is_active = models.BooleanField()
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_seed_addresses'
        unique_together = (('organization', 'email'),)
        ordering = ['-created_at']
        verbose_name = "SS Seed Address"
        verbose_name_plural = "SS Seed Addresses"

    def __str__(self):
        return f"{self.email}"


class SSSendingAlert(models.Model):
    """Mirror of `ss_sending_alerts`."""
    id = models.UUIDField(primary_key=True)
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_sending_alerts_organization')
    webmail_account = models.ForeignKey('SSWebmailAccount', models.DO_NOTHING, related_name='ss_sending_alerts_webmail_account')
    from_email = models.CharField(max_length=320)
    kind = models.CharField(max_length=32)
    reason = models.CharField(max_length=120, blank=True, null=True)
    details = models.JSONField()
    opened_at = models.DateTimeField()
    notified_open_at = models.DateTimeField(blank=True, null=True, db_comment='When the open notification actually went out, or NULL when it was suppressed by the cooldown. The incident is still recorded — only the notification is rate-limited.')
    resolved_at = models.DateTimeField(blank=True, null=True)
    resolved_reason = models.CharField(max_length=120, blank=True, null=True)
    notified_resolved_at = models.DateTimeField(blank=True, null=True, db_comment='When the "it is fixed" notification went out. Only ever set when notified_open_at is set: announcing a fix for a break nobody was told about is its own lie.')
    open_email_at = models.DateTimeField(blank=True, null=True)
    open_email_error = models.TextField(blank=True, null=True)
    resolved_email_at = models.DateTimeField(blank=True, null=True)
    resolved_email_error = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'ss_sending_alerts'
        unique_together = (('webmail_account', 'kind'),)
        db_table_comment = 'One row per sending-broken incident (inbox auto-paused, OAuth grant revoked). Written by app/services/salesshift/sending_alerts.py. The partial unique index ux_ss_sending_alerts_open is the cross-process dedupe: the INSERT that wins it is the one call that notifies, and the UPDATE that finds resolved_at IS NULL is the one call that announces the fix.'
        ordering = ['-id']
        verbose_name = "SS Sending Alert"
        verbose_name_plural = "SS Sending Alerts"

    def __str__(self):
        return f"{self.kind}"


class SSSeoAudit(models.Model):
    """Mirror of `ss_seo_audits`."""
    id = models.UUIDField(primary_key=True)
    organization_id = models.UUIDField()
    site = models.ForeignKey('SSSeoSite', models.DO_NOTHING, blank=True, null=True, related_name='ss_seo_audits_site')
    url = models.TextField()
    health_score = models.IntegerField(blank=True, null=True)
    pages_crawled = models.IntegerField(blank=True, null=True)
    total_issues = models.IntegerField(blank=True, null=True)
    ssl_valid = models.BooleanField(blank=True, null=True)
    robots_found = models.BooleanField(blank=True, null=True)
    sitemap_found = models.BooleanField(blank=True, null=True)
    result_json = models.JSONField(blank=True, null=True)
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_seo_audits'
        ordering = ['-created_at']
        verbose_name = "SS Seo Audit"
        verbose_name_plural = "SS Seo Audits"

    def __str__(self):
        return f"SSSeoAudit {self.pk}"


class SSSeoKeyword(models.Model):
    """Mirror of `ss_seo_keywords`."""
    id = models.UUIDField(primary_key=True)
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_seo_keywords_organization')
    site = models.ForeignKey('SSSeoSite', models.DO_NOTHING, blank=True, null=True, related_name='ss_seo_keywords_site')
    keyword = models.CharField(max_length=300)
    country = models.CharField(max_length=8)
    device = models.CharField(max_length=16)
    current_rank = models.IntegerField(blank=True, null=True)
    best_rank = models.IntegerField(blank=True, null=True)
    previous_rank = models.IntegerField(blank=True, null=True)
    search_volume = models.IntegerField(blank=True, null=True)
    difficulty = models.IntegerField(blank=True, null=True)
    cpc = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    landing_url = models.TextField(blank=True, null=True)
    last_checked_at = models.DateTimeField(blank=True, null=True)
    is_tracking = models.BooleanField()
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_seo_keywords'
        unique_together = (('organization', 'site', 'keyword', 'country', 'device'),)
        ordering = ['-created_at']
        verbose_name = "SS Seo Keyword"
        verbose_name_plural = "SS Seo Keywords"

    def __str__(self):
        return f"SSSeoKeyword {self.pk}"


class SSSeoRankHistory(models.Model):
    """Mirror of `ss_seo_rank_history`."""
    id = models.UUIDField(primary_key=True)
    organization_id = models.UUIDField()
    keyword = models.ForeignKey('SSSeoKeyword', models.DO_NOTHING, related_name='ss_seo_rank_history_keyword')
    rank = models.IntegerField(blank=True, null=True)
    landing_url = models.TextField(blank=True, null=True)
    checked_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_seo_rank_history'
        ordering = ['-id']
        verbose_name = "SS Seo Rank History"
        verbose_name_plural = "SS Seo Rank Histories"

    def __str__(self):
        return f"SSSeoRankHistory {self.pk}"


class SSSeoSite(models.Model):
    """Mirror of `ss_seo_sites`."""
    id = models.UUIDField(primary_key=True)
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_seo_sites_organization')
    domain = models.CharField(max_length=255)
    name = models.CharField(max_length=200, blank=True, null=True)
    last_audit_at = models.DateTimeField(blank=True, null=True)
    health_score = models.IntegerField(blank=True, null=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_seo_sites'
        unique_together = (('organization', 'domain'),)
        ordering = ['-created_at']
        verbose_name = "SS Seo Site"
        verbose_name_plural = "SS Seo Sites"

    def __str__(self):
        return f"{self.name}"


class SSSequence(models.Model):
    """Mirror of `ss_sequences`."""
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_sequences_organization')
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, blank=True, null=True, related_name='ss_sequences_created_by')
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=20)
    send_as_reply = models.BooleanField()
    stop_on_reply = models.BooleanField()
    stop_on_meeting = models.BooleanField()
    send_window_start = models.TimeField(blank=True, null=True)
    send_window_end = models.TimeField(blank=True, null=True)
    send_timezone = models.CharField(max_length=64)
    send_days = models.JSONField(blank=True, null=True)
    mailbox_id = models.UUIDField(blank=True, null=True)
    total_enrolled = models.IntegerField()
    total_replied = models.IntegerField()
    reply_rate = models.DecimalField(max_digits=5, decimal_places=2)
    id = models.UUIDField(primary_key=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()
    sender_integration_id = models.UUIDField(blank=True, null=True)
    sender_account_id = models.UUIDField(blank=True, null=True)
    daily_cap = models.IntegerField(blank=True, null=True)
    stop_on_click = models.BooleanField()
    archived_at = models.DateTimeField(blank=True, null=True)
    total_sent = models.IntegerField()
    total_opened = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'ss_sequences'
        ordering = ['-created_at']
        verbose_name = "SS Sequence"
        verbose_name_plural = "SS Sequences"

    def __str__(self):
        return f"{self.name}"


class SSSequenceEnrollment(models.Model):
    """Mirror of `ss_sequence_enrollments`."""
    sequence = models.ForeignKey('SSSequence', models.DO_NOTHING, related_name='ss_sequence_enrollments_sequence')
    contact = models.ForeignKey('SSContact', models.DO_NOTHING, related_name='ss_sequence_enrollments_contact')
    status = models.CharField(max_length=20)
    current_step = models.IntegerField()
    next_action_at = models.DateTimeField(blank=True, null=True)
    last_error = models.TextField(blank=True, null=True)
    id = models.UUIDField(primary_key=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()
    enrolled_by_id = models.BigIntegerField(blank=True, null=True)
    paused_at = models.DateTimeField(blank=True, null=True)
    completed_at = models.DateTimeField(blank=True, null=True)
    last_step_at = models.DateTimeField(blank=True, null=True)
    variant_picks = models.JSONField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'ss_sequence_enrollments'
        unique_together = (('sequence', 'contact'),)
        ordering = ['-created_at']
        verbose_name = "SS Sequence Enrollment"
        verbose_name_plural = "SS Sequence Enrollments"

    def __str__(self):
        return f"{self.status}"


class SSSequenceStep(models.Model):
    """Mirror of `ss_sequence_steps`."""
    sequence = models.ForeignKey('SSSequence', models.DO_NOTHING, related_name='ss_sequence_steps_sequence')
    step_number = models.IntegerField()
    step_type = models.CharField(max_length=20)
    subject = models.TextField(blank=True, null=True)
    body_html = models.TextField(blank=True, null=True)
    delay_days = models.IntegerField()
    sent_count = models.IntegerField()
    opened_count = models.IntegerField()
    replied_count = models.IntegerField()
    id = models.UUIDField(primary_key=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()
    delay_hours = models.IntegerField()
    name = models.CharField(max_length=200, blank=True, null=True)
    task_title = models.CharField(max_length=300, blank=True, null=True)
    task_notes = models.TextField(blank=True, null=True)
    task_priority = models.CharField(max_length=20, blank=True, null=True)
    condition_config = models.JSONField(blank=True, null=True)
    is_active = models.BooleanField()
    clicked_count = models.IntegerField()
    bounced_count = models.IntegerField()
    variant_of = models.ForeignKey('self', models.DO_NOTHING, db_column='variant_of', blank=True, null=True, related_name='ss_sequence_steps_variant_of')
    variant_label = models.CharField(max_length=10, blank=True, null=True)
    variant_weight = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'ss_sequence_steps'
        ordering = ['-created_at']
        verbose_name = "SS Sequence Step"
        verbose_name_plural = "SS Sequence Steps"

    def __str__(self):
        return f"{self.name}"


class SSSocialDelivery(models.Model):
    """Mirror of `ss_social_deliveries`."""
    organization_id = models.UUIDField()
    post = models.ForeignKey('SSSocialPost', models.DO_NOTHING, related_name='ss_social_deliveries_post')
    job_id = models.CharField(max_length=80, blank=True, null=True)
    channel = models.CharField(max_length=40)
    channel_name = models.CharField(max_length=80, blank=True, null=True)
    status = models.CharField(max_length=20)
    remote_id = models.CharField(max_length=120, blank=True, null=True)
    permalink = models.TextField(blank=True, null=True)
    error = models.TextField(blank=True, null=True)
    attempts = models.IntegerField()
    duration_ms = models.IntegerField(blank=True, null=True)
    simulated = models.BooleanField()
    created_at = models.DateTimeField()
    id = models.UUIDField(primary_key=True)

    class Meta:
        managed = False
        db_table = 'ss_social_deliveries'
        ordering = ['-created_at']
        verbose_name = "SS Social Delivery"
        verbose_name_plural = "SS Social Deliveries"

    def __str__(self):
        return f"{self.status}"


class SSSocialPost(models.Model):
    """Mirror of `ss_social_posts`."""
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_social_posts_organization')
    author_id = models.BigIntegerField(blank=True, null=True)
    title = models.CharField(max_length=300, blank=True, null=True)
    content = models.TextField()
    link_url = models.TextField(blank=True, null=True)
    images = models.IntegerField()
    hashtags = models.JSONField()
    channels = models.JSONField()
    status = models.CharField(max_length=20)
    scheduled_at = models.DateTimeField(blank=True, null=True)
    distributed_at = models.DateTimeField(blank=True, null=True)
    job_id = models.CharField(max_length=80, blank=True, null=True)
    wall_ms = models.IntegerField(blank=True, null=True)
    sequential_ms = models.IntegerField(blank=True, null=True)
    speedup = models.DecimalField(max_digits=6, decimal_places=2, blank=True, null=True)
    id = models.UUIDField(primary_key=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_social_posts'
        ordering = ['-created_at']
        verbose_name = "SS Social Post"
        verbose_name_plural = "SS Social Posts"

    def __str__(self):
        return f"{self.title}"


class SSSubscription(models.Model):
    """Mirror of `ss_subscriptions`."""
    id = models.UUIDField(primary_key=True)
    organization_id = models.UUIDField()
    contact_id = models.UUIDField(blank=True, null=True)
    company_id = models.UUIDField(blank=True, null=True)
    quote_id = models.UUIDField(blank=True, null=True)
    deal_id = models.UUIDField(blank=True, null=True)
    status = models.CharField(max_length=20)
    currency = models.CharField(max_length=3)
    mrr_cents = models.BigIntegerField()
    arr_cents = models.BigIntegerField()
    reporting_mrr_cents = models.BigIntegerField()
    billing_interval = models.CharField(max_length=10)
    billing_interval_count = models.IntegerField()
    current_period_start = models.DateTimeField(blank=True, null=True)
    current_period_end = models.DateTimeField(blank=True, null=True)
    started_at = models.DateTimeField(blank=True, null=True)
    trial_end = models.DateTimeField(blank=True, null=True)
    canceled_at = models.DateTimeField(blank=True, null=True)
    cancel_reason = models.TextField(blank=True, null=True)
    provider = models.CharField(max_length=20, blank=True, null=True)
    provider_ref = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_subscriptions'
        ordering = ['-created_at']
        verbose_name = "SS Subscription"
        verbose_name_plural = "SS Subscriptions"

    def __str__(self):
        return f"{self.status}"


class SSSubscriptionItem(models.Model):
    """Mirror of `ss_subscription_items`."""
    id = models.UUIDField(primary_key=True)
    organization_id = models.UUIDField()
    subscription_id = models.UUIDField()
    product_id = models.UUIDField(blank=True, null=True)
    name = models.CharField(max_length=255)
    quantity = models.DecimalField(max_digits=12, decimal_places=3)
    unit_price_cents = models.BigIntegerField()
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_subscription_items'
        ordering = ['-created_at']
        verbose_name = "SS Subscription Item"
        verbose_name_plural = "SS Subscription Items"

    def __str__(self):
        return f"{self.name}"


class SSSuppression(models.Model):
    """Mirror of `ss_suppressions`."""
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_suppressions_organization')
    email = models.CharField(max_length=254)
    reason = models.CharField(max_length=30)
    source = models.CharField(max_length=100, blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    id = models.UUIDField(primary_key=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_suppressions'
        unique_together = (('organization', 'email'),)
        ordering = ['-created_at']
        verbose_name = "SS Suppression"
        verbose_name_plural = "SS Suppressions"

    def __str__(self):
        return f"{self.email}"


class SSTask(models.Model):
    """Mirror of `ss_tasks`."""
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_tasks_organization')
    assignee = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, blank=True, null=True, related_name='ss_tasks_assignee')
    title = models.CharField(max_length=500)
    description = models.TextField(blank=True, null=True)
    task_type = models.CharField(max_length=30)
    status = models.CharField(max_length=20)
    priority = models.CharField(max_length=10)
    due_at = models.DateTimeField(blank=True, null=True)
    completed_at = models.DateTimeField(blank=True, null=True)
    contact = models.ForeignKey('SSContact', models.DO_NOTHING, blank=True, null=True, related_name='ss_tasks_contact')
    company = models.ForeignKey('SSCompany', models.DO_NOTHING, blank=True, null=True, related_name='ss_tasks_company')
    deal_id = models.UUIDField(blank=True, null=True)
    id = models.UUIDField(primary_key=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()
    goal = models.TextField(blank=True, null=True)
    progress = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'ss_tasks'
        ordering = ['-created_at']
        verbose_name = "SS Task"
        verbose_name_plural = "SS Tasks"

    def __str__(self):
        return f"{self.title}"


class SSWebmailAccount(models.Model):
    """Mirror of `ss_webmail_accounts`."""
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_webmail_accounts_organization')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, blank=True, null=True, related_name='ss_webmail_accounts_user')
    email = models.CharField(max_length=320)
    display_name = models.CharField(max_length=200, blank=True, null=True)
    provider = models.CharField(max_length=20)
    imap_host = models.CharField(max_length=255)
    imap_port = models.IntegerField()
    smtp_host = models.CharField(max_length=255)
    smtp_port = models.IntegerField()
    smtp_security = models.CharField(max_length=20)
    is_shared = models.BooleanField()
    is_active = models.BooleanField()
    signature = models.TextField(blank=True, null=True)
    vault_path = models.TextField(blank=True, null=True)
    last_sync_at = models.DateTimeField(blank=True, null=True)
    sync_status = models.CharField(max_length=30, blank=True, null=True)
    sync_error = models.TextField(blank=True, null=True)
    id = models.UUIDField(primary_key=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()
    auth_method = models.CharField(max_length=20, db_comment='password | oauth. Chooses the SASL mechanism at connect time: LOGIN with the Vault password, or XOAUTH2 with a bearer token minted from the Vault refresh token. Defaults to password so every row that predates OAuth keeps working untouched.')
    oauth_provider = models.CharField(max_length=20, blank=True, null=True, db_comment='microsoft | google. Selects the authorize/token endpoints and the IMAP and SMTP hosts; NULL for password accounts.')
    oauth_scopes = models.TextField(blank=True, null=True, db_comment='Space-separated scopes the user actually granted, as returned by the token endpoint — not what we asked for. A consent screen where the user unticks a box is the difference between "can send" and "cannot", and only the granted set can answer that.')
    oauth_token_expires_at = models.DateTimeField(blank=True, null=True, db_comment='Expiry of the CACHED ACCESS token, for UI health only. Never a permission gate: the refresh path is the authority on whether the connection still works, and this column is a copy that a crash can leave stale.')
    oauth_connected_at = models.DateTimeField(blank=True, null=True, db_comment='When consent was last granted. Answers "how old is this connection?" when a provider expires a refresh token by age (Google: 6 months idle, and unverified-app testing tokens after 7 days).')
    oauth_error = models.TextField(blank=True, null=True, db_comment="Last refresh failure in the user's words, NULL when healthy. A revoked or expired refresh token is the common failure and it is unrecoverable server-side — the only fix is the user reconnecting, so the UI has to be able to say exactly that instead of showing a stack trace.")

    class Meta:
        managed = False
        db_table = 'ss_webmail_accounts'
        unique_together = (('organization', 'email'),)
        ordering = ['-created_at']
        verbose_name = "SS Webmail Account"
        verbose_name_plural = "SS Webmail Accounts"

    def __str__(self):
        return f"{self.display_name}"


class SSWebmailCategory(models.Model):
    """Mirror of `ss_webmail_categories`."""
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_webmail_categories_organization')
    name = models.CharField(max_length=80)
    color = models.CharField(max_length=20)
    is_active = models.BooleanField()
    id = models.UUIDField(primary_key=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_webmail_categories'
        unique_together = (('organization', 'name'),)
        ordering = ['-created_at']
        verbose_name = "SS Webmail Category"
        verbose_name_plural = "SS Webmail Categories"

    def __str__(self):
        return f"{self.name}"


class SSWebmailMessageMeta(models.Model):
    """Mirror of `ss_webmail_message_meta`."""
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_webmail_message_meta_organization')
    account = models.ForeignKey('SSWebmailAccount', models.DO_NOTHING, related_name='ss_webmail_message_meta_account')
    folder = models.CharField(max_length=120)
    uid = models.BigIntegerField()
    category = models.CharField(max_length=80, blank=True, null=True)
    id = models.UUIDField(primary_key=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()
    snooze_until = models.DateTimeField(blank=True, null=True)
    snooze_folder = models.CharField(max_length=120, blank=True, null=True)
    pinned = models.BooleanField()

    class Meta:
        managed = False
        db_table = 'ss_webmail_message_meta'
        unique_together = (('account', 'folder', 'uid'),)
        ordering = ['-created_at']
        verbose_name = "SS Webmail Message Meta"
        verbose_name_plural = "SS Webmail Message Metas"

    def __str__(self):
        return f"SSWebmailMessageMeta {self.pk}"


class SSWebmailScheduled(models.Model):
    """Mirror of `ss_webmail_scheduled`."""
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_webmail_scheduled_organization')
    account = models.ForeignKey('SSWebmailAccount', models.DO_NOTHING, related_name='ss_webmail_scheduled_account')
    payload = models.JSONField()
    send_at = models.DateTimeField()
    status = models.CharField(max_length=20)
    error = models.TextField(blank=True, null=True)
    sent_at = models.DateTimeField(blank=True, null=True)
    id = models.UUIDField(primary_key=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_webmail_scheduled'
        ordering = ['-created_at']
        verbose_name = "SS Webmail Scheduled"
        verbose_name_plural = "SS Webmail Scheduleds"

    def __str__(self):
        return f"{self.status}"


class SSWorkflow(models.Model):
    """Mirror of `ss_workflows`."""
    id = models.UUIDField(primary_key=True)
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_workflows_organization')
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, blank=True, null=True, related_name='ss_workflows_owner')
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=20)
    trigger_type = models.CharField(max_length=60)
    trigger_config = models.JSONField(blank=True, null=True)
    graph = models.JSONField()
    stats = models.JSONField(blank=True, null=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()
    # 013_workflow_recipes.sql — a recipe is a workflow with a form-shaped config.
    kind = models.CharField(max_length=20)
    recipe_key = models.CharField(max_length=60, blank=True, null=True)
    recipe_config = models.JSONField(blank=True, null=True)
    trigger_state = models.JSONField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'ss_workflows'
        ordering = ['-created_at']
        verbose_name = "SS Workflow"
        verbose_name_plural = "SS Workflows"

    def __str__(self):
        return f"{self.name}"


class SSWorkflowRun(models.Model):
    """Mirror of `ss_workflow_runs`."""
    id = models.UUIDField(primary_key=True)
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_workflow_runs_organization')
    workflow = models.ForeignKey('SSWorkflow', models.DO_NOTHING, related_name='ss_workflow_runs_workflow')
    contact = models.ForeignKey('SSContact', models.DO_NOTHING, blank=True, null=True, related_name='ss_workflow_runs_contact')
    status = models.CharField(max_length=20)
    trigger_payload = models.JSONField(blank=True, null=True)
    context = models.JSONField(blank=True, null=True)
    current_node_id = models.CharField(max_length=80, blank=True, null=True)
    error = models.TextField(blank=True, null=True)
    started_at = models.DateTimeField()
    finished_at = models.DateTimeField(blank=True, null=True)
    resume_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'ss_workflow_runs'
        ordering = ['-id']
        verbose_name = "SS Workflow Run"
        verbose_name_plural = "SS Workflow Runs"

    def __str__(self):
        return f"{self.status}"


class SSWorkflowRunStep(models.Model):
    """Mirror of `ss_workflow_run_steps`."""
    id = models.UUIDField(primary_key=True)
    run = models.ForeignKey('SSWorkflowRun', models.DO_NOTHING, related_name='ss_workflow_run_steps_run')
    node_id = models.CharField(max_length=80)
    node_type = models.CharField(max_length=60)
    status = models.CharField(max_length=20)
    output = models.JSONField(blank=True, null=True)
    error = models.TextField(blank=True, null=True)
    duration_ms = models.IntegerField(blank=True, null=True)
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_workflow_run_steps'
        ordering = ['-created_at']
        verbose_name = "SS Workflow Run Step"
        verbose_name_plural = "SS Workflow Run Steps"

    def __str__(self):
        return f"{self.status}"


# ---------------------------------------------------------------------------
# Platform add-ons + managed telephony (vxcloud_fastapiclient migration
# 011_telephony.sql). Owned by the FastAPI client like everything above.
# Message bodies, call notes and recordings live in these tables; the admin
# keeps them out of every list view. The shared phone tables
# (ss_phone_consents / ss_phone_suppressions / ss_phone_lookups) belong to
# migration 010 and are mirrored with it.
# ---------------------------------------------------------------------------


class SSPlatformAddon(models.Model):
    """Mirror of `ss_platform_addons` (interval 'month' | 'once')."""
    id = models.UUIDField(primary_key=True)
    code = models.CharField(unique=True, max_length=40)
    name = models.CharField(max_length=80)
    tagline = models.TextField(blank=True, null=True)
    unit_amount_cents = models.IntegerField()
    currency = models.CharField(max_length=3)
    interval = models.CharField(max_length=10)
    grant_emails = models.IntegerField()
    grant_reveals = models.IntegerField()
    grant_ai = models.IntegerField()
    grant_mailboxes = models.IntegerField()
    grant_call_minutes = models.IntegerField()
    grant_sms_segments = models.IntegerField()
    grant_phone_numbers = models.IntegerField()
    features = models.JSONField()
    stripe_product_id = models.CharField(max_length=80, blank=True, null=True)
    stripe_price_id = models.CharField(max_length=80, blank=True, null=True)
    paypal_product_id = models.CharField(max_length=80, blank=True, null=True)
    paypal_plan_id = models.CharField(max_length=80, blank=True, null=True)
    sort_order = models.IntegerField()
    is_active = models.BooleanField()
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_platform_addons'
        ordering = ['sort_order']
        verbose_name = "SS Platform Add-on"
        verbose_name_plural = "SS Platform Add-ons"

    def __str__(self):
        return f"{self.code}"


class SSTelephonyAccount(models.Model):
    """Mirror of `ss_telephony_accounts` (one managed Twilio subaccount per org; no secrets)."""
    id = models.UUIDField(primary_key=True)
    organization = models.OneToOneField('users.Organization', models.DO_NOTHING, related_name='ss_telephony_accounts_organization')
    status = models.CharField(max_length=20)
    hook_id = models.CharField(unique=True, max_length=40)
    provision_state = models.JSONField()
    subaccount_sid = models.CharField(unique=True, max_length=34, blank=True, null=True)
    api_key_sid = models.CharField(max_length=34, blank=True, null=True)
    twiml_app_sid = models.CharField(max_length=34, blank=True, null=True)
    messaging_service_sid = models.CharField(max_length=34, blank=True, null=True)
    vault_path = models.CharField(max_length=255, blank=True, null=True)
    policy = models.JSONField()
    terms_version = models.CharField(max_length=20, blank=True, null=True)
    terms_accepted_by = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, blank=True, null=True, related_name='ss_telephony_accounts_terms_accepted_by', db_column='terms_accepted_by')
    terms_accepted_at = models.DateTimeField(blank=True, null=True)
    terms_accepted_ip = models.GenericIPAddressField(blank=True, null=True)
    suspended_reason = models.CharField(max_length=30, blank=True, null=True)
    suspended_note = models.TextField(blank=True, null=True)
    suspended_at = models.DateTimeField(blank=True, null=True)
    suspended_by = models.CharField(max_length=40, blank=True, null=True)
    lapse_started_at = models.DateTimeField(blank=True, null=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, blank=True, null=True, related_name='ss_telephony_accounts_created_by', db_column='created_by')
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_telephony_accounts'
        ordering = ['-created_at']
        verbose_name = "SS Telephony Account"
        verbose_name_plural = "SS Telephony Accounts"

    def __str__(self):
        return f"{self.status}"


class SSPhoneNumber(models.Model):
    """Mirror of `ss_phone_numbers`."""
    id = models.UUIDField(primary_key=True)
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_phone_numbers_organization')
    account = models.ForeignKey('SSTelephonyAccount', models.DO_NOTHING, related_name='ss_phone_numbers_account')
    e164 = models.CharField(max_length=16)
    twilio_sid = models.CharField(max_length=34)
    number_type = models.CharField(max_length=12)
    country = models.CharField(max_length=2)
    locality = models.CharField(max_length=80, blank=True, null=True)
    region = models.CharField(max_length=40, blank=True, null=True)
    capabilities = models.JSONField()
    label = models.CharField(max_length=80, blank=True, null=True)
    assigned_user = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, blank=True, null=True, related_name='ss_phone_numbers_assigned_user')
    is_default_voice = models.BooleanField()
    is_default_sms = models.BooleanField()
    inbound_route = models.CharField(max_length=12)
    in_messaging_service = models.BooleanField()
    sms_registration = models.ForeignKey('SSMessagingRegistration', models.DO_NOTHING, blank=True, null=True, related_name='ss_phone_numbers_sms_registration')
    status = models.CharField(max_length=12)
    purchased_by = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, blank=True, null=True, related_name='ss_phone_numbers_purchased_by', db_column='purchased_by')
    purchased_at = models.DateTimeField()
    released_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_phone_numbers'
        ordering = ['-created_at']
        verbose_name = "SS Phone Number"
        verbose_name_plural = "SS Phone Numbers"

    def __str__(self):
        return f"{self.e164}"


class SSMessagingRegistration(models.Model):
    """Mirror of `ss_messaging_registrations` (payloads hold business PII)."""
    id = models.UUIDField(primary_key=True)
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_messaging_registrations_organization')
    account = models.ForeignKey('SSTelephonyAccount', models.DO_NOTHING, related_name='ss_messaging_registrations_account')
    kind = models.CharField(max_length=24)
    path = models.CharField(max_length=10)
    parent = models.ForeignKey('self', models.DO_NOTHING, blank=True, null=True, related_name='ss_messaging_registrations_parent')
    phone_number = models.ForeignKey('SSPhoneNumber', models.DO_NOTHING, blank=True, null=True, related_name='ss_messaging_registrations_phone_number')
    twilio_sid = models.CharField(max_length=34, blank=True, null=True)
    status = models.CharField(max_length=30)
    normalized_status = models.CharField(max_length=12)
    draft_payload = models.JSONField(blank=True, null=True)
    submitted_payload = models.JSONField(blank=True, null=True)
    errors = models.JSONField()
    attempt = models.SmallIntegerField()
    submitted_by = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, blank=True, null=True, related_name='ss_messaging_registrations_submitted_by', db_column='submitted_by')
    submitted_at = models.DateTimeField(blank=True, null=True)
    decided_at = models.DateTimeField(blank=True, null=True)
    last_polled_at = models.DateTimeField(blank=True, null=True)
    next_poll_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_messaging_registrations'
        ordering = ['-created_at']
        verbose_name = "SS Messaging Registration"
        verbose_name_plural = "SS Messaging Registrations"

    def __str__(self):
        return f"{self.kind}"


class SSCallPurpose(models.Model):
    """Mirror of `ss_call_purposes`."""
    id = models.UUIDField(primary_key=True)
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_call_purposes_organization')
    name = models.CharField(max_length=80)
    sort_order = models.IntegerField()
    is_archived = models.BooleanField()
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_call_purposes'
        ordering = ['sort_order']
        verbose_name = "SS Call Purpose"
        verbose_name_plural = "SS Call Purposes"

    def __str__(self):
        return f"{self.name}"


class SSCallDisposition(models.Model):
    """Mirror of `ss_call_dispositions`."""
    id = models.UUIDField(primary_key=True)
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_call_dispositions_organization')
    name = models.CharField(max_length=80)
    result = models.CharField(max_length=15)
    sentiment = models.CharField(max_length=10, blank=True, null=True)
    maps_dial_status = models.CharField(max_length=12, blank=True, null=True)
    sort_order = models.IntegerField()
    is_archived = models.BooleanField()
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_call_dispositions'
        ordering = ['sort_order']
        verbose_name = "SS Call Disposition"
        verbose_name_plural = "SS Call Dispositions"

    def __str__(self):
        return f"{self.name}"


class SSRepTelephony(models.Model):
    """Mirror of `ss_rep_telephony` (composite key: no admin page)."""
    pk = models.CompositePrimaryKey('organization_id', 'user_id')
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_rep_telephony_organization')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, related_name='ss_rep_telephony_user')
    enabled = models.BooleanField()
    inbound_enabled = models.BooleanField()
    default_number = models.ForeignKey('SSPhoneNumber', models.DO_NOTHING, blank=True, null=True, related_name='ss_rep_telephony_default_number')
    default_purpose = models.ForeignKey('SSCallPurpose', models.DO_NOTHING, blank=True, null=True, related_name='ss_rep_telephony_default_purpose')
    last_registered_at = models.DateTimeField(blank=True, null=True)
    notify_when_ready = models.BooleanField()
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_rep_telephony'
        verbose_name = "SS Rep Telephony"
        verbose_name_plural = "SS Rep Telephony"


class SSCallIntent(models.Model):
    """Mirror of `ss_call_intents` (blocked intents are the audit trail of refused dials)."""
    id = models.UUIDField(primary_key=True)
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_call_intents_organization')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, related_name='ss_call_intents_user')
    contact = models.ForeignKey('SSContact', models.DO_NOTHING, blank=True, null=True, related_name='ss_call_intents_contact')
    task = models.ForeignKey('SSTask', models.DO_NOTHING, blank=True, null=True, related_name='ss_call_intents_task')
    to_e164 = models.CharField(max_length=16)
    send_digits = models.CharField(max_length=20, blank=True, null=True)
    from_number = models.ForeignKey('SSPhoneNumber', models.DO_NOTHING, blank=True, null=True, related_name='ss_call_intents_from_number')
    verdict = models.CharField(max_length=8)
    checks = models.JSONField()
    rules_version = models.CharField(max_length=20)
    confirmed_at = models.DateTimeField(blank=True, null=True)
    time_limit_s = models.IntegerField()
    record = models.BooleanField()
    expires_at = models.DateTimeField()
    consumed_at = models.DateTimeField(blank=True, null=True)
    call_id = models.UUIDField(blank=True, null=True)
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_call_intents'
        ordering = ['-created_at']
        verbose_name = "SS Call Intent"
        verbose_name_plural = "SS Call Intents"

    def __str__(self):
        return f"{self.verdict}"


class SSCall(models.Model):
    """Mirror of `ss_calls` (notes and the announcement text stay out of list views)."""
    id = models.UUIDField(primary_key=True)
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_calls_organization')
    account = models.ForeignKey('SSTelephonyAccount', models.DO_NOTHING, related_name='ss_calls_account')
    direction = models.CharField(max_length=8)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, blank=True, null=True, related_name='ss_calls_user')
    contact = models.ForeignKey('SSContact', models.DO_NOTHING, blank=True, null=True, related_name='ss_calls_contact')
    task = models.ForeignKey('SSTask', models.DO_NOTHING, blank=True, null=True, related_name='ss_calls_task')
    intent = models.ForeignKey('SSCallIntent', models.DO_NOTHING, blank=True, null=True, related_name='ss_calls_intent')
    number = models.ForeignKey('SSPhoneNumber', models.DO_NOTHING, blank=True, null=True, related_name='ss_calls_number')
    from_e164 = models.CharField(max_length=16)
    to_e164 = models.CharField(max_length=16)
    parent_call_sid = models.CharField(unique=True, max_length=34)
    child_call_sid = models.CharField(max_length=34, blank=True, null=True)
    status = models.CharField(max_length=12)
    status_rank = models.SmallIntegerField()
    dial_call_status = models.CharField(max_length=12, blank=True, null=True)
    time_limit_s = models.IntegerField(blank=True, null=True)
    answered_at = models.DateTimeField(blank=True, null=True)
    ended_at = models.DateTimeField(blank=True, null=True)
    duration_s = models.IntegerField(blank=True, null=True)
    billed_minutes = models.IntegerField(blank=True, null=True)
    recording_applied = models.BooleanField()
    announcement_text = models.TextField(blank=True, null=True)
    compliance_snapshot = models.JSONField()
    purpose = models.ForeignKey('SSCallPurpose', models.DO_NOTHING, blank=True, null=True, related_name='ss_calls_purpose')
    disposition = models.ForeignKey('SSCallDisposition', models.DO_NOTHING, blank=True, null=True, related_name='ss_calls_disposition')
    notes = models.TextField(blank=True, null=True)
    logged_at = models.DateTimeField(blank=True, null=True)
    quality_warnings = models.JSONField()
    error_code = models.CharField(max_length=10, blank=True, null=True)
    missed = models.BooleanField()
    voicemail = models.BooleanField()
    handled_at = models.DateTimeField(blank=True, null=True)
    deleted_at = models.DateTimeField(blank=True, null=True)
    deleted_by = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, blank=True, null=True, related_name='ss_calls_deleted_by', db_column='deleted_by')
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_calls'
        ordering = ['-created_at']
        verbose_name = "SS Call"
        verbose_name_plural = "SS Calls"

    def __str__(self):
        return f"{self.direction} {self.status}"


class SSCallEvent(models.Model):
    """Mirror of `ss_call_events` (raw Twilio callback params)."""
    id = models.UUIDField(primary_key=True)
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_call_events_organization')
    call = models.ForeignKey('SSCall', models.DO_NOTHING, blank=True, null=True, related_name='ss_call_events_call')
    call_sid = models.CharField(max_length=34)
    source = models.CharField(max_length=24)
    sequence_number = models.IntegerField()
    event = models.CharField(max_length=24)
    payload = models.JSONField()
    received_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_call_events'
        unique_together = (('call_sid', 'source', 'sequence_number', 'event'),)
        ordering = ['-received_at']
        verbose_name = "SS Call Event"
        verbose_name_plural = "SS Call Events"

    def __str__(self):
        return f"{self.event}"


class SSCallRecording(models.Model):
    """Mirror of `ss_call_recordings` (metadata only; the audio stays at Twilio)."""
    id = models.UUIDField(primary_key=True)
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_call_recordings_organization')
    call = models.ForeignKey('SSCall', models.DO_NOTHING, related_name='ss_call_recordings_call')
    recording_sid = models.CharField(unique=True, max_length=34)
    kind = models.CharField(max_length=10)
    status = models.CharField(max_length=12)
    channels = models.SmallIntegerField(blank=True, null=True)
    duration_s = models.IntegerField(blank=True, null=True)
    announcement_played = models.BooleanField()
    retention_until = models.DateTimeField()
    deleted_at = models.DateTimeField(blank=True, null=True)
    deleted_by = models.CharField(max_length=40, blank=True, null=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_call_recordings'
        ordering = ['-created_at']
        verbose_name = "SS Call Recording"
        verbose_name_plural = "SS Call Recordings"

    def __str__(self):
        return f"{self.kind} {self.status}"


class SSSmsTemplate(models.Model):
    """Mirror of `ss_sms_templates`."""
    id = models.UUIDField(primary_key=True)
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_sms_templates_organization')
    name = models.CharField(max_length=120)
    body = models.TextField()
    shared = models.BooleanField()
    use_count = models.IntegerField()
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, blank=True, null=True, related_name='ss_sms_templates_created_by', db_column='created_by')
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_sms_templates'
        ordering = ['-created_at']
        verbose_name = "SS SMS Template"
        verbose_name_plural = "SS SMS Templates"

    def __str__(self):
        return f"{self.name}"


class SSSmsThread(models.Model):
    """Mirror of `ss_sms_threads` (`last_preview` is message content: not listed)."""
    id = models.UUIDField(primary_key=True)
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_sms_threads_organization')
    number = models.ForeignKey('SSPhoneNumber', models.DO_NOTHING, related_name='ss_sms_threads_number')
    remote_e164 = models.CharField(max_length=16)
    contact = models.ForeignKey('SSContact', models.DO_NOTHING, blank=True, null=True, related_name='ss_sms_threads_contact')
    assigned_user = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, blank=True, null=True, related_name='ss_sms_threads_assigned_user')
    status = models.CharField(max_length=8)
    unread_count = models.IntegerField()
    last_message_at = models.DateTimeField(blank=True, null=True)
    last_inbound_at = models.DateTimeField(blank=True, null=True)
    last_outbound_at = models.DateTimeField(blank=True, null=True)
    last_preview = models.CharField(max_length=160, blank=True, null=True)
    last_direction = models.CharField(max_length=8, blank=True, null=True)
    opted_out = models.BooleanField()
    revoke_confirmation_sent_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_sms_threads'
        unique_together = (('organization', 'number', 'remote_e164'),)
        ordering = ['-created_at']
        verbose_name = "SS SMS Thread"
        verbose_name_plural = "SS SMS Threads"

    def __str__(self):
        return f"{self.remote_e164}"


class SSSmsBulkSend(models.Model):
    """Mirror of `ss_sms_bulk_sends`."""
    id = models.UUIDField(primary_key=True)
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_sms_bulk_sends_organization')
    name = models.CharField(max_length=120)
    body = models.TextField()
    template = models.ForeignKey('SSSmsTemplate', models.DO_NOTHING, blank=True, null=True, related_name='ss_sms_bulk_sends_template')
    number = models.ForeignKey('SSPhoneNumber', models.DO_NOTHING, related_name='ss_sms_bulk_sends_number')
    status = models.CharField(max_length=12)
    pause_reason = models.TextField(blank=True, null=True)
    pause_acknowledged_at = models.DateTimeField(blank=True, null=True)
    mps = models.DecimalField(max_digits=5, decimal_places=2)
    daily_cap = models.IntegerField()
    start_at = models.DateTimeField(blank=True, null=True)
    audience = models.JSONField()
    counts = models.JSONField()
    attested_by = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, blank=True, null=True, related_name='ss_sms_bulk_sends_attested_by', db_column='attested_by')
    attested_at = models.DateTimeField(blank=True, null=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, blank=True, null=True, related_name='ss_sms_bulk_sends_created_by', db_column='created_by')
    started_at = models.DateTimeField(blank=True, null=True)
    finished_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_sms_bulk_sends'
        ordering = ['-created_at']
        verbose_name = "SS SMS Bulk Send"
        verbose_name_plural = "SS SMS Bulk Sends"

    def __str__(self):
        return f"{self.name}"


class SSSmsMessage(models.Model):
    """Mirror of `ss_sms_messages` (`body` never appears in a list view)."""
    id = models.UUIDField(primary_key=True)
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_sms_messages_organization')
    thread = models.ForeignKey('SSSmsThread', models.DO_NOTHING, related_name='ss_sms_messages_thread')
    contact = models.ForeignKey('SSContact', models.DO_NOTHING, blank=True, null=True, related_name='ss_sms_messages_contact')
    direction = models.CharField(max_length=8)
    from_e164 = models.CharField(max_length=16)
    to_e164 = models.CharField(max_length=16)
    body = models.TextField()
    num_segments = models.SmallIntegerField()
    encoding = models.CharField(max_length=6)
    message_sid = models.CharField(max_length=34, blank=True, null=True)
    status = models.CharField(max_length=20)
    status_rank = models.SmallIntegerField()
    error_code = models.CharField(max_length=10, blank=True, null=True)
    blocked_reason = models.CharField(max_length=40, blank=True, null=True)
    consent_basis = models.CharField(max_length=16, blank=True, null=True)
    consent_id = models.UUIDField(blank=True, null=True)
    source = models.CharField(max_length=12)
    bulk_send = models.ForeignKey('SSSmsBulkSend', models.DO_NOTHING, blank=True, null=True, related_name='ss_sms_messages_bulk_send')
    template = models.ForeignKey('SSSmsTemplate', models.DO_NOTHING, blank=True, null=True, related_name='ss_sms_messages_template')
    sent_by_user = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, blank=True, null=True, related_name='ss_sms_messages_sent_by_user')
    scheduled_for = models.DateTimeField(blank=True, null=True)
    validity_period_s = models.IntegerField(blank=True, null=True)
    idempotency_key = models.CharField(max_length=64, blank=True, null=True)
    send_attempts = models.SmallIntegerField()
    sent_at = models.DateTimeField(blank=True, null=True)
    delivered_at = models.DateTimeField(blank=True, null=True)
    read_at = models.DateTimeField(blank=True, null=True)
    opt_out_type = models.CharField(max_length=12, blank=True, null=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_sms_messages'
        ordering = ['-created_at']
        verbose_name = "SS SMS Message"
        verbose_name_plural = "SS SMS Messages"

    def __str__(self):
        return f"{self.direction} {self.status}"


class SSSmsBulkRecipient(models.Model):
    """Mirror of `ss_sms_bulk_recipients`."""
    id = models.UUIDField(primary_key=True)
    bulk_send = models.ForeignKey('SSSmsBulkSend', models.DO_NOTHING, related_name='ss_sms_bulk_recipients_bulk_send')
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_sms_bulk_recipients_organization')
    contact = models.ForeignKey('SSContact', models.DO_NOTHING, blank=True, null=True, related_name='ss_sms_bulk_recipients_contact')
    e164 = models.CharField(max_length=16)
    state = models.CharField(max_length=12)
    skip_reason = models.CharField(max_length=40, blank=True, null=True)
    next_attempt_at = models.DateTimeField(blank=True, null=True)
    message = models.ForeignKey('SSSmsMessage', models.DO_NOTHING, blank=True, null=True, related_name='ss_sms_bulk_recipients_message')
    attempted_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'ss_sms_bulk_recipients'
        unique_together = (('bulk_send', 'e164'),)
        ordering = ['-attempted_at']
        verbose_name = "SS SMS Bulk Recipient"
        verbose_name_plural = "SS SMS Bulk Recipients"

    def __str__(self):
        return f"{self.state}"


class SSSmsEvent(models.Model):
    """Mirror of `ss_sms_events` (raw Twilio status callbacks)."""
    id = models.UUIDField(primary_key=True)
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_sms_events_organization')
    message = models.ForeignKey('SSSmsMessage', models.DO_NOTHING, blank=True, null=True, related_name='ss_sms_events_message')
    message_sid = models.CharField(max_length=34)
    status = models.CharField(max_length=20)
    error_code = models.CharField(max_length=10, blank=True, null=True)
    payload = models.JSONField()
    received_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_sms_events'
        unique_together = (('message_sid', 'status'),)
        ordering = ['-received_at']
        verbose_name = "SS SMS Event"
        verbose_name_plural = "SS SMS Events"

    def __str__(self):
        return f"{self.status}"


class SSTelephonyUsage(models.Model):
    """Mirror of `ss_telephony_usage` (append-only meter; `ref` is exactly-once)."""
    id = models.UUIDField(primary_key=True)
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_telephony_usage_organization')
    kind = models.CharField(max_length=20)
    quantity = models.IntegerField()
    twilio_cost_micros = models.BigIntegerField(blank=True, null=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, blank=True, null=True, related_name='ss_telephony_usage_user')
    call_id = models.UUIDField(blank=True, null=True)
    message_id = models.UUIDField(blank=True, null=True)
    number_id = models.UUIDField(blank=True, null=True)
    ref = models.CharField(unique=True, max_length=120)
    occurred_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_telephony_usage'
        ordering = ['-occurred_at']
        verbose_name = "SS Telephony Usage"
        verbose_name_plural = "SS Telephony Usage"

    def __str__(self):
        return f"{self.kind} {self.quantity}"


class SSTelephonyCostDaily(models.Model):
    """Mirror of `ss_telephony_cost_daily` (composite key: no admin page)."""
    pk = models.CompositePrimaryKey('organization_id', 'day', 'category')
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_telephony_cost_daily_organization')
    day = models.DateField()
    category = models.CharField(max_length=60)
    count = models.DecimalField(max_digits=65535, decimal_places=65535, blank=True, null=True)
    usage = models.DecimalField(max_digits=65535, decimal_places=65535, blank=True, null=True)
    price_micros = models.BigIntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'ss_telephony_cost_daily'
        verbose_name = "SS Telephony Cost (daily)"
        verbose_name_plural = "SS Telephony Costs (daily)"


class SSTelephonyAudit(models.Model):
    """Mirror of `ss_telephony_audit`."""
    id = models.UUIDField(primary_key=True)
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, blank=True, null=True, related_name='ss_telephony_audit_organization')
    actor = models.CharField(max_length=40)
    action = models.CharField(max_length=40)
    target = models.CharField(max_length=80, blank=True, null=True)
    e164 = models.CharField(max_length=16, blank=True, null=True)
    detail = models.JSONField()
    ip = models.GenericIPAddressField(blank=True, null=True)
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_telephony_audit'
        ordering = ['-created_at']
        verbose_name = "SS Telephony Audit"
        verbose_name_plural = "SS Telephony Audit"

    def __str__(self):
        return f"{self.action}"


class SSTelephonyPlatformCheck(models.Model):
    """Mirror of `ss_telephony_platform_checks` (platform readiness; no tenant scope)."""
    key = models.CharField(primary_key=True, max_length=40)
    ok = models.BooleanField()
    note = models.TextField(blank=True, null=True)
    checked_by = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, blank=True, null=True, related_name='ss_telephony_platform_checks_checked_by', db_column='checked_by')
    checked_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'ss_telephony_platform_checks'
        ordering = ['key']
        verbose_name = "SS Telephony Platform Check"
        verbose_name_plural = "SS Telephony Platform Checks"

    def __str__(self):
        return f"{self.key}"


# ---------------------------------------------------------------------------
# Shared phone tables - migration 010_contact_phone_consent.sql (WP-03)
# ---------------------------------------------------------------------------

class SSPhoneConsent(models.Model):
    """Mirror of `ss_phone_consents` - the append-only SMS/voice consent ledger
    (a DB trigger refuses UPDATE/DELETE). Read-only here, like everything."""
    id = models.UUIDField(primary_key=True)
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_phone_consents_organization')
    e164 = models.CharField(max_length=16)
    contact = models.ForeignKey('SSContact', models.DO_NOTHING, blank=True, null=True, related_name='ss_phone_consents_contact')
    channel = models.CharField(max_length=6)
    purpose = models.CharField(max_length=16)
    action = models.CharField(max_length=12)
    source = models.CharField(max_length=20)
    thread_id = models.UUIDField(blank=True, null=True)
    consent_text = models.TextField(blank=True, null=True)
    form_id = models.UUIDField(blank=True, null=True)
    form_version = models.IntegerField(blank=True, null=True)
    form_submission_id = models.UUIDField(blank=True, null=True)
    page_url = models.TextField(blank=True, null=True)
    ip = models.GenericIPAddressField(blank=True, null=True)
    user_agent = models.TextField(blank=True, null=True)
    evidence_type = models.CharField(max_length=20, blank=True, null=True)
    evidence_ref = models.CharField(max_length=200, blank=True, null=True)
    note = models.TextField(blank=True, null=True)
    captured_by = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, blank=True, null=True, related_name='ss_phone_consents_captured_by', db_column='captured_by')
    expires_at = models.DateTimeField(blank=True, null=True)
    occurred_at = models.DateTimeField()
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_phone_consents'
        ordering = ['-occurred_at']
        verbose_name = "SS Phone Consent"
        verbose_name_plural = "SS Phone Consents"

    def __str__(self):
        return f"{self.e164} {self.channel} {self.action}"


class SSPhoneSuppression(models.Model):
    """Mirror of `ss_phone_suppressions` (soft-lifted, never deleted)."""
    id = models.UUIDField(primary_key=True)
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_phone_suppressions_organization')
    e164 = models.CharField(max_length=16)
    channel = models.CharField(max_length=6)
    reason = models.CharField(max_length=20)
    source = models.CharField(max_length=120, blank=True, null=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, blank=True, null=True, related_name='ss_phone_suppressions_created_by', db_column='created_by')
    note = models.TextField(blank=True, null=True)
    lifted_at = models.DateTimeField(blank=True, null=True)
    lifted_by = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, blank=True, null=True, related_name='ss_phone_suppressions_lifted_by', db_column='lifted_by')
    lift_note = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_phone_suppressions'
        ordering = ['-created_at']
        verbose_name = "SS Phone Suppression"
        verbose_name_plural = "SS Phone Suppressions"

    def __str__(self):
        return f"{self.e164} {self.channel} {self.reason}"


class SSPhoneLookup(models.Model):
    """Mirror of `ss_phone_lookups` (number facts per org). Composite primary
    key, so it has a model but no admin page (Django refuses to register one)."""
    pk = models.CompositePrimaryKey('organization_id', 'e164')
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_phone_lookups_organization')
    e164 = models.CharField(max_length=16)
    line_type = models.CharField(max_length=16, blank=True, null=True)
    carrier_name = models.CharField(max_length=120, blank=True, null=True)
    checked_at = models.DateTimeField(blank=True, null=True)
    business_attested_by = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, blank=True, null=True, related_name='ss_phone_lookups_business_attested_by', db_column='business_attested_by')
    business_attested_at = models.DateTimeField(blank=True, null=True)
    reassigned_suspected = models.BooleanField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_phone_lookups'
        verbose_name = "SS Phone Lookup"
        verbose_name_plural = "SS Phone Lookups"

    def __str__(self):
        return f"{self.e164}"


# ---------------------------------------------------------------------------
# Forms v2 - migration 012_forms_v2.sql (WP-07). Publish history, retired
# tokens, stats rollups and contact custom-field definitions.
# ---------------------------------------------------------------------------

class SSFormVersion(models.Model):
    """Mirror of `ss_form_versions` - one immutable row per publish (a DB
    trigger refuses UPDATE): the definition visitors saw plus the resolved
    consent texts with their sha256."""
    id = models.UUIDField(primary_key=True)
    form = models.ForeignKey('SSForm', models.DO_NOTHING, related_name='ss_form_versions_form')
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_form_versions_organization')
    version = models.IntegerField()
    schema = models.JSONField()
    consent_texts = models.JSONField()
    published_by = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, blank=True, null=True, related_name='ss_form_versions_published_by', db_column='published_by')
    published_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_form_versions'
        unique_together = (('form', 'version'),)
        ordering = ['-published_at']
        verbose_name = "SS Form Version"
        verbose_name_plural = "SS Form Versions"

    def __str__(self):
        return f"{self.form_id} v{self.version}"


class SSFormTokenRetired(models.Model):
    """Mirror of `ss_form_tokens_retired` - rotated-out public tokens (never reused)."""
    public_token = models.CharField(primary_key=True, max_length=43)
    form = models.ForeignKey('SSForm', models.DO_NOTHING, related_name='ss_form_tokens_retired_form')
    retired_at = models.DateTimeField()
    retired_by = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, blank=True, null=True, related_name='ss_form_tokens_retired_retired_by', db_column='retired_by')

    class Meta:
        managed = False
        db_table = 'ss_form_tokens_retired'
        verbose_name = "SS Form Retired Token"
        verbose_name_plural = "SS Form Retired Tokens"

    def __str__(self):
        return f"{self.public_token[:6]}..."


class SSFormDailyStat(models.Model):
    """Mirror of `ss_form_daily_stats` (per form, per UTC day). Composite
    primary key, so it has a model but no admin page."""
    pk = models.CompositePrimaryKey('form_id', 'day')
    form = models.ForeignKey('SSForm', models.DO_NOTHING, related_name='ss_form_daily_stats_form')
    day = models.DateField()
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_form_daily_stats_organization')
    views = models.IntegerField()
    unique_views = models.IntegerField()
    starts = models.IntegerField()
    submissions = models.IntegerField()
    new_contacts = models.IntegerField()
    enriched = models.IntegerField()
    spam = models.IntegerField()
    held = models.IntegerField()
    blocked = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'ss_form_daily_stats'
        verbose_name = "SS Form Daily Stat"
        verbose_name_plural = "SS Form Daily Stats"

    def __str__(self):
        return f"{self.form_id} {self.day}"


class SSFormSourceStat(models.Model):
    """Mirror of `ss_form_source_stats` (per form, day and source). Composite
    primary key, so it has a model but no admin page."""
    pk = models.CompositePrimaryKey('form_id', 'day', 'source')
    form = models.ForeignKey('SSForm', models.DO_NOTHING, related_name='ss_form_source_stats_form')
    day = models.DateField()
    source = models.CharField(max_length=160)
    views = models.IntegerField()
    submissions = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'ss_form_source_stats'
        verbose_name = "SS Form Source Stat"
        verbose_name_plural = "SS Form Source Stats"

    def __str__(self):
        return f"{self.form_id} {self.day} {self.source}"


class SSCustomFieldDef(models.Model):
    """Mirror of `ss_custom_field_defs` - workspace-defined contact fields
    (values live in ss_contacts.custom_fields[key])."""
    id = models.UUIDField(primary_key=True)
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_custom_field_defs_organization')
    object_type = models.CharField(max_length=16)
    key = models.CharField(max_length=40)
    label = models.CharField(max_length=120)
    field_type = models.CharField(max_length=16)
    options = models.JSONField()
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, blank=True, null=True, related_name='ss_custom_field_defs_created_by', db_column='created_by')
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_custom_field_defs'
        unique_together = (('organization', 'object_type', 'key'),)
        ordering = ['label']
        verbose_name = "SS Custom Field"
        verbose_name_plural = "SS Custom Fields"

    def __str__(self):
        return f"{self.key} ({self.field_type})"


# ---------------------------------------------------------------------------
# Recipes: audiences and bulk-node jobs (vxcloud_fastapiclient migration
# 013_workflow_recipes.sql, WP-21), plus the ss_email_checks mirror that was
# missing. Owned by the FastAPI client like everything above. Audience members
# never hold a clear address (email_sha256 + display fields only).
# ---------------------------------------------------------------------------

class SSAudience(models.Model):
    """Mirror of `ss_audiences` - the people one bulk workflow run works on."""
    id = models.UUIDField(primary_key=True)
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_audiences_organization')
    workflow = models.ForeignKey('SSWorkflow', models.DO_NOTHING, blank=True, null=True, related_name='ss_audiences_workflow')
    workflow_run = models.ForeignKey('SSWorkflowRun', models.DO_NOTHING, blank=True, null=True, related_name='ss_audiences_workflow_run')
    source = models.CharField(max_length=20)
    filters = models.JSONField()
    exclusions = models.JSONField()
    max_members = models.IntegerField()
    status = models.CharField(max_length=20)
    counts = models.JSONField()
    list = models.ForeignKey('SSList', models.DO_NOTHING, blank=True, null=True, related_name='ss_audiences_list')
    created_by_id = models.BigIntegerField(blank=True, null=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()
    expires_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_audiences'
        ordering = ['-created_at']
        verbose_name = "SS Audience"
        verbose_name_plural = "SS Audiences"

    def __str__(self):
        return f"{self.source} audience {self.pk}"


class SSAudienceMember(models.Model):
    """Mirror of `ss_audience_members`."""
    id = models.BigAutoField(primary_key=True)
    audience = models.ForeignKey('SSAudience', models.DO_NOTHING, related_name='ss_audience_members_audience')
    organization_id = models.UUIDField()
    position = models.IntegerField()
    pool_person_id = models.UUIDField(blank=True, null=True)
    contact = models.ForeignKey('SSContact', models.DO_NOTHING, blank=True, null=True, related_name='ss_audience_members_contact')
    email_sha256 = models.CharField(max_length=64, blank=True, null=True)
    display_name = models.CharField(max_length=240, blank=True, null=True)
    company_name = models.CharField(max_length=300, blank=True, null=True)
    state = models.CharField(max_length=20)
    reason = models.CharField(max_length=40, blank=True, null=True)
    verify_status = models.CharField(max_length=20, blank=True, null=True)
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_audience_members'
        ordering = ['audience', 'position']
        verbose_name = "SS Audience Member"
        verbose_name_plural = "SS Audience Members"

    def __str__(self):
        return f"{self.display_name or self.pk} ({self.state})"


class SSWorkflowJob(models.Model):
    """Mirror of `ss_workflow_jobs` - one leased unit of bulk work per (run, node)."""
    id = models.UUIDField(primary_key=True)
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='ss_workflow_jobs_organization')
    workflow = models.ForeignKey('SSWorkflow', models.DO_NOTHING, related_name='ss_workflow_jobs_workflow')
    run = models.ForeignKey('SSWorkflowRun', models.DO_NOTHING, related_name='ss_workflow_jobs_run')
    node_id = models.CharField(max_length=80)
    kind = models.CharField(max_length=30)
    audience = models.ForeignKey('SSAudience', models.DO_NOTHING, blank=True, null=True, related_name='ss_workflow_jobs_audience')
    status = models.CharField(max_length=20)
    input = models.JSONField()
    output = models.JSONField(blank=True, null=True)
    progress = models.JSONField()
    error = models.TextField(blank=True, null=True)
    attempts = models.IntegerField()
    lease_owner = models.CharField(max_length=120, blank=True, null=True)
    lease_until = models.DateTimeField(blank=True, null=True)
    not_before = models.DateTimeField(blank=True, null=True)
    cancel_requested = models.BooleanField()
    created_at = models.DateTimeField()
    started_at = models.DateTimeField(blank=True, null=True)
    finished_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'ss_workflow_jobs'
        unique_together = (('run', 'node_id'),)
        ordering = ['-created_at']
        verbose_name = "SS Workflow Job"
        verbose_name_plural = "SS Workflow Jobs"

    def __str__(self):
        return f"{self.kind} {self.status}"


class SSEmailCheck(models.Model):
    """Mirror of `ss_email_checks` - the last mailbox check an org ran for a
    pool person or one of its own contacts (per org; never written to the
    shared pool). Migration 015 added contact_id + evidence."""
    id = models.UUIDField(primary_key=True)
    organization_id = models.UUIDField()
    pool_person_id = models.UUIDField(blank=True, null=True)
    contact_id = models.UUIDField(blank=True, null=True)
    email_sha256 = models.CharField(max_length=64)
    status = models.CharField(max_length=20)
    detail = models.CharField(max_length=80)
    evidence = models.JSONField(blank=True, null=True)
    checked_by = models.BigIntegerField(blank=True, null=True)
    checked_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_email_checks'
        unique_together = (('organization_id', 'pool_person_id'),)
        ordering = ['-checked_at']
        verbose_name = "SS Email Check"
        verbose_name_plural = "SS Email Checks"

    def __str__(self):
        return f"{self.status} ({self.detail})"


# ---------------------------------------------------------------------------
# Bulk email verification jobs + campaign verify-before-send skips
# (vxcloud_fastapiclient migration 016_verify_jobs.sql). Owned by the FastAPI
# client; mirrors only.
# ---------------------------------------------------------------------------

class SSVerifyJob(models.Model):
    """Mirror of `ss_verify_jobs` - one bulk Lead Verifier run (paste, CSV,
    list, picked contacts or a campaign's audience)."""
    id = models.UUIDField(primary_key=True)
    organization_id = models.UUIDField()
    created_by = models.BigIntegerField(blank=True, null=True)
    label = models.CharField(max_length=200, blank=True, null=True)
    source = models.CharField(max_length=20)
    campaign = models.ForeignKey('SSCampaign', models.DO_NOTHING, blank=True, null=True, related_name='ss_verify_jobs_campaign')
    status = models.CharField(max_length=20)
    total = models.IntegerField()
    done = models.IntegerField()
    reused = models.IntegerField()
    counts = models.JSONField()
    error = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField()
    started_at = models.DateTimeField(blank=True, null=True)
    finished_at = models.DateTimeField(blank=True, null=True)
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_verify_jobs'
        ordering = ['-created_at']
        verbose_name = "SS Verify Job"
        verbose_name_plural = "SS Verify Jobs"

    def __str__(self):
        return f"{self.label or self.source} ({self.status} {self.done}/{self.total})"


class SSVerifyJobItem(models.Model):
    """Mirror of `ss_verify_job_items` - one address in a verification job."""
    id = models.UUIDField(primary_key=True)
    job = models.ForeignKey('SSVerifyJob', models.DO_NOTHING, related_name='ss_verify_job_items_job')
    position = models.IntegerField()
    email = models.CharField(max_length=320)
    contact_id = models.UUIDField(blank=True, null=True)
    status = models.CharField(max_length=20, blank=True, null=True)
    detail = models.CharField(max_length=80, blank=True, null=True)
    verdict = models.CharField(max_length=20, blank=True, null=True)
    score = models.IntegerField(blank=True, null=True)
    grade = models.CharField(max_length=4, blank=True, null=True)
    evidence = models.JSONField(blank=True, null=True)
    checked_at = models.DateTimeField(blank=True, null=True)
    error = models.TextField(blank=True, null=True)
    reused = models.BooleanField()
    probed = models.BooleanField()

    class Meta:
        managed = False
        db_table = 'ss_verify_job_items'
        unique_together = (('job', 'position'),)
        ordering = ['job', 'position']
        verbose_name = "SS Verify Job Item"
        verbose_name_plural = "SS Verify Job Items"

    def __str__(self):
        return f"{self.email} {self.verdict or 'pending'}"


class SSCampaignVerifySkip(models.Model):
    """Mirror of `ss_campaign_verify_skips` - a contact a campaign's verify
    policy skipped for that campaign's send only (never a suppression)."""
    id = models.UUIDField(primary_key=True)
    organization_id = models.UUIDField()
    campaign = models.ForeignKey('SSCampaign', models.DO_NOTHING, related_name='ss_campaign_verify_skips_campaign')
    contact_id = models.UUIDField()
    email = models.CharField(max_length=320)
    verdict = models.CharField(max_length=20)
    reason = models.CharField(max_length=40)
    checked_at = models.DateTimeField(blank=True, null=True)
    skipped_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'ss_campaign_verify_skips'
        unique_together = (('campaign', 'contact_id'),)
        ordering = ['-skipped_at']
        verbose_name = "SS Campaign Verify Skip"
        verbose_name_plural = "SS Campaign Verify Skips"

    def __str__(self):
        return f"{self.email} ({self.verdict})"
