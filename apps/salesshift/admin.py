"""
SalesShift - Django Admin
=========================

Every SalesShift table is owned by the FastAPI client (see models.py), so the
whole section is registered through `ReadOnlyMirrorAdmin`: searchable, filterable
and paginated, but not editable. Writes must go through the SalesShift API so its
validation, org scoping and side effects (sequences, sending limits, invoicing)
stay in one place.
"""
from django.contrib import admin

from .models import (
    LPCompany, LPCrawlRun, LPCrawlTarget, LPErasure, LPRecordSource,
    SSActivity, SSActivityEvent, SSAttributionTouch, SSAutomationRule,
    SSBooking, SSBookingLink, SSCalendar, SSCalendarEvent, SSCalendarInvite,
    SSCampaign, SSCompany, SSContact, SSContractDoc, SSContractEvent,
    SSCurrencyRate, SSDashboard, SSDashboardWidget, SSDeal,
    SSDealStageHistory, SSDomainDeliverability, SSEmailTemplate,
    SSEmailTracking, SSForecastSubmission, SSForm, SSFormSubmission, SSGoal,
    SSInboxHealth, SSInboxPolicy, SSInvoice, SSLandingPage, SSLead,
    SSLeadReveal, SSLeadSearch, SSLineItem, SSList, SSListMembership,
    SSMailbox, SSMrrMovement, SSOpportunity, SSOpportunityApplication,
    SSOpportunitySave, SSOrgIntegration, SSOrgSettings, SSPayment,
    SSPipeline, SSPipelineSnapshot, SSPipelineStage, SSPlacementTest,
    SSPlatformBillingEvent, SSPlatformPlan, SSPlatformSubscription,
    SSProduct, SSQuote, SSQuoteApproval, SSReport, SSReportSchedule,
    SSSeedAddress, SSSendingAlert, SSSeoAudit, SSSeoKeyword,
    SSSeoRankHistory, SSSeoSite, SSSequence, SSSequenceEnrollment,
    SSSequenceStep, SSSocialDelivery, SSSocialPost, SSSubscription,
    SSSubscriptionItem, SSSuppression, SSTask, SSWebmailAccount,
    SSWebmailCategory, SSWebmailMessageMeta, SSWebmailScheduled, SSWorkflow,
    SSWorkflowRun, SSWorkflowRunStep,
)


class ReadOnlyMirrorAdmin(admin.ModelAdmin):
    """
    Admin base for tables owned by the FastAPI client (`managed = False`).

    Django is not the writer for these tables - the FastAPI service and its raw
    SQL migrations are - so the panel exposes them for search and audit only.
    Everything is read-only; enabling writes here would let two services race
    on rows whose invariants are enforced on the other side.
    """

    list_per_page = 50
    list_max_show_all = 200
    show_full_result_count = False

    def get_readonly_fields(self, request, obj=None):
        return [f.name for f in self.model._meta.fields]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(LPCompany)
class LPCompanyAdmin(ReadOnlyMirrorAdmin):
    """`lp_companies` - written by the FastAPI client, read-only here."""
    list_display = ['name', 'domain', 'is_active', 'created_at', 'updated_at']
    list_filter = ['is_active', 'source', 'created_at']
    search_fields = ['name', 'domain']
    date_hierarchy = 'created_at'


@admin.register(LPCrawlRun)
class LPCrawlRunAdmin(ReadOnlyMirrorAdmin):
    """`lp_crawl_runs` - written by the FastAPI client, read-only here."""
    list_display = ['status', 'source', 'started_at', 'finished_at', 'targets_done', 'people_upserted', 'companies_upserted']
    list_filter = ['status', 'source']
    date_hierarchy = 'started_at'


@admin.register(LPCrawlTarget)
class LPCrawlTargetAdmin(ReadOnlyMirrorAdmin):
    """`lp_crawl_targets` - written by the FastAPI client, read-only here."""
    list_display = ['kind', 'status', 'priority', 'created_at', 'target', 'attempts', 'next_attempt_at']
    list_filter = ['status', 'kind', 'priority', 'created_at']
    search_fields = ['target']
    date_hierarchy = 'created_at'


@admin.register(LPErasure)
class LPErasureAdmin(ReadOnlyMirrorAdmin):
    """`lp_erasures` - written by the FastAPI client, read-only here."""
    list_display = ['email_sha256', 'linkedin_sha256', 'reason', 'note', 'requested_at']


@admin.register(LPRecordSource)
class LPRecordSourceAdmin(ReadOnlyMirrorAdmin):
    """`lp_record_sources` - written by the FastAPI client, read-only here."""
    list_display = ['person_id', 'company_id', 'source', 'source_url', 'crawl_run_id', 'observed_at']
    list_filter = ['source']


@admin.register(SSActivity)
class SSActivityAdmin(ReadOnlyMirrorAdmin):
    """`ss_activities` - written by the FastAPI client, read-only here."""
    list_display = ['title', 'organization', 'actor', 'created_at', 'updated_at']
    list_filter = ['created_at']
    search_fields = ['title']
    date_hierarchy = 'created_at'
    raw_id_fields = ['actor', 'organization']


@admin.register(SSActivityEvent)
class SSActivityEventAdmin(ReadOnlyMirrorAdmin):
    """`ss_activity_events` - written by the FastAPI client, read-only here."""
    list_display = ['organization', 'contact', 'status', 'event_type', 'topic', 'partition', 'kafka_offset']
    list_filter = ['status', 'event_type', 'source']
    search_fields = ['topic']
    raw_id_fields = ['contact', 'organization']


@admin.register(SSAttributionTouch)
class SSAttributionTouchAdmin(ReadOnlyMirrorAdmin):
    """`ss_attribution_touches` - written by the FastAPI client, read-only here."""
    list_display = ['channel', 'created_at', 'organization_id', 'contact_id', 'deal_id', 'occurred_at', 'touch_type']
    list_filter = ['channel', 'source', 'created_at']
    date_hierarchy = 'created_at'


@admin.register(SSAutomationRule)
class SSAutomationRuleAdmin(ReadOnlyMirrorAdmin):
    """`ss_automation_rules` - written by the FastAPI client, read-only here."""
    list_display = ['name', 'organization', 'is_active', 'created_at', 'updated_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name']
    date_hierarchy = 'created_at'
    raw_id_fields = ['organization']


@admin.register(SSBooking)
class SSBookingAdmin(ReadOnlyMirrorAdmin):
    """`ss_bookings` - written by the FastAPI client, read-only here."""
    list_display = ['organization', 'contact', 'status', 'created_at', 'updated_at']
    list_filter = ['status', 'created_at']
    date_hierarchy = 'created_at'
    raw_id_fields = ['booking_link', 'contact', 'organization']


@admin.register(SSBookingLink)
class SSBookingLinkAdmin(ReadOnlyMirrorAdmin):
    """`ss_booking_links` - written by the FastAPI client, read-only here."""
    list_display = ['name', 'slug', 'organization', 'owner', 'is_active', 'created_at', 'updated_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'slug']
    date_hierarchy = 'created_at'
    raw_id_fields = ['organization', 'owner']


@admin.register(SSCalendar)
class SSCalendarAdmin(ReadOnlyMirrorAdmin):
    """`ss_calendars` - written by the FastAPI client, read-only here."""
    list_display = ['name', 'organization', 'owner', 'created_at', 'updated_at']
    list_filter = ['created_at']
    search_fields = ['name']
    date_hierarchy = 'created_at'
    raw_id_fields = ['organization', 'owner']


@admin.register(SSCalendarEvent)
class SSCalendarEventAdmin(ReadOnlyMirrorAdmin):
    """`ss_calendar_events` - written by the FastAPI client, read-only here."""
    list_display = ['title', 'organization', 'owner', 'contact', 'status', 'created_at', 'updated_at']
    list_filter = ['status', 'created_at']
    search_fields = ['title']
    date_hierarchy = 'created_at'
    raw_id_fields = ['calendar', 'contact', 'organization', 'owner', 'recurring_event']


@admin.register(SSCalendarInvite)
class SSCalendarInviteAdmin(ReadOnlyMirrorAdmin):
    """`ss_calendar_invites` - written by the FastAPI client, read-only here."""
    list_display = ['name', 'email', 'organization', 'status', 'sent_at', 'created_at', 'updated_at']
    list_filter = ['status', 'created_at', 'sent_at']
    search_fields = ['name', 'email', 'token']
    date_hierarchy = 'created_at'
    raw_id_fields = ['event', 'organization']


@admin.register(SSCampaign)
class SSCampaignAdmin(ReadOnlyMirrorAdmin):
    """`ss_campaigns` - written by the FastAPI client, read-only here."""
    list_display = ['name', 'subject', 'organization', 'status', 'source', 'auto_continue',
                    'halted_reason', 'batches_run', 'heartbeat_at', 'sent_at', 'created_at', 'updated_at']
    list_filter = ['status', 'source', 'auto_continue', 'halted_reason', 'created_at', 'sent_at']
    search_fields = ['name', 'subject', 'template_key']
    date_hierarchy = 'created_at'
    raw_id_fields = ['created_by', 'organization', 'workflow', 'workflow_run']


@admin.register(SSCompany)
class SSCompanyAdmin(ReadOnlyMirrorAdmin):
    """`ss_companies` - written by the FastAPI client, read-only here."""
    list_display = ['name', 'domain', 'organization', 'owner', 'created_at', 'updated_at']
    list_filter = ['created_at']
    search_fields = ['name', 'domain']
    date_hierarchy = 'created_at'
    raw_id_fields = ['organization', 'owner']


@admin.register(SSContact)
class SSContactAdmin(ReadOnlyMirrorAdmin):
    """`ss_contacts` - written by the FastAPI client, read-only here."""
    list_display = ['email', 'organization', 'owner', 'company', 'status', 'created_at', 'updated_at']
    list_filter = ['status', 'source', 'created_at']
    search_fields = ['email', 'company_name']
    date_hierarchy = 'created_at'
    raw_id_fields = ['company', 'organization', 'owner']


@admin.register(SSContractDoc)
class SSContractDocAdmin(ReadOnlyMirrorAdmin):
    """`ss_contract_docs` - written by the FastAPI client, read-only here."""
    list_display = ['title', 'organization', 'status', 'sent_at', 'created_at', 'updated_at']
    list_filter = ['status', 'created_at', 'sent_at']
    search_fields = ['title']
    date_hierarchy = 'created_at'
    raw_id_fields = ['organization']


@admin.register(SSContractEvent)
class SSContractEventAdmin(ReadOnlyMirrorAdmin):
    """`ss_contract_events` - written by the FastAPI client, read-only here."""
    list_display = ['organization', 'created_at', 'contract_doc', 'party', 'event', 'ip', 'user_agent']
    list_filter = ['created_at']
    date_hierarchy = 'created_at'
    raw_id_fields = ['contract_doc', 'organization']


@admin.register(SSCurrencyRate)
class SSCurrencyRateAdmin(ReadOnlyMirrorAdmin):
    """`ss_currency_rates` - written by the FastAPI client, read-only here."""
    list_display = ['created_at', 'organization_id', 'base_currency', 'quote_currency', 'rate', 'as_of_date', 'source']
    list_filter = ['source', 'created_at']
    date_hierarchy = 'created_at'


@admin.register(SSDashboard)
class SSDashboardAdmin(ReadOnlyMirrorAdmin):
    """`ss_dashboards` - written by the FastAPI client, read-only here."""
    list_display = ['name', 'created_at', 'updated_at', 'organization_id', 'owner_id', 'visibility', 'is_default']
    list_filter = ['created_at']
    search_fields = ['name']
    date_hierarchy = 'created_at'


@admin.register(SSDashboardWidget)
class SSDashboardWidgetAdmin(ReadOnlyMirrorAdmin):
    """`ss_dashboard_widgets` - written by the FastAPI client, read-only here."""
    list_display = ['created_at', 'organization_id', 'dashboard_id', 'report_id', 'title_override', 'x', 'y']
    list_filter = ['created_at']
    date_hierarchy = 'created_at'


@admin.register(SSDeal)
class SSDealAdmin(ReadOnlyMirrorAdmin):
    """`ss_deals` - written by the FastAPI client, read-only here."""
    list_display = ['name', 'organization', 'owner', 'contact', 'company', 'status', 'stage']
    list_filter = ['status', 'stage', 'currency', 'created_at']
    search_fields = ['name']
    date_hierarchy = 'created_at'
    raw_id_fields = ['company', 'contact', 'organization', 'owner', 'pipeline', 'stage']


@admin.register(SSDealStageHistory)
class SSDealStageHistoryAdmin(ReadOnlyMirrorAdmin):
    """`ss_deal_stage_history` - written by the FastAPI client, read-only here."""
    list_display = ['created_at', 'updated_at', 'deal', 'from_stage_id', 'to_stage_id', 'changed_by']
    list_filter = ['created_at']
    date_hierarchy = 'created_at'
    raw_id_fields = ['changed_by', 'deal']


@admin.register(SSDomainDeliverability)
class SSDomainDeliverabilityAdmin(ReadOnlyMirrorAdmin):
    """`ss_domain_deliverability` - written by the FastAPI client, read-only here."""
    list_display = ['domain', 'organization', 'spf', 'dkim', 'dmarc', 'mx', 'blocklist']
    list_filter = ['source']
    search_fields = ['domain']
    raw_id_fields = ['organization']


@admin.register(SSEmailTemplate)
class SSEmailTemplateAdmin(ReadOnlyMirrorAdmin):
    """`ss_email_templates` - written by the FastAPI client, read-only here."""
    list_display = ['name', 'subject', 'organization', 'created_at', 'updated_at']
    list_filter = ['created_at']
    search_fields = ['name', 'subject']
    date_hierarchy = 'created_at'
    raw_id_fields = ['created_by', 'organization']


@admin.register(SSEmailTracking)
class SSEmailTrackingAdmin(ReadOnlyMirrorAdmin):
    """`ss_email_tracking` - written by the FastAPI client, read-only here."""
    list_display = ['subject', 'organization', 'contact', 'status', 'provider', 'sent_at', 'created_at']
    list_filter = ['status', 'provider', 'created_at', 'sent_at']
    search_fields = ['subject']
    date_hierarchy = 'created_at'
    raw_id_fields = ['contact', 'organization']


@admin.register(SSForecastSubmission)
class SSForecastSubmissionAdmin(ReadOnlyMirrorAdmin):
    """`ss_forecast_submissions` - written by the FastAPI client, read-only here."""
    list_display = ['currency', 'organization_id', 'user_id', 'period_start', 'period_end', 'commit_cents', 'best_case_cents']
    list_filter = ['currency']


@admin.register(SSForm)
class SSFormAdmin(ReadOnlyMirrorAdmin):
    """`ss_forms` - written by the FastAPI client, read-only here."""
    list_display = ['name', 'organization', 'is_active', 'created_at', 'updated_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name']
    date_hierarchy = 'created_at'
    raw_id_fields = ['organization']


@admin.register(SSFormSubmission)
class SSFormSubmissionAdmin(ReadOnlyMirrorAdmin):
    """`ss_form_submissions` - written by the FastAPI client, read-only here."""
    list_display = ['organization', 'contact', 'created_at', 'updated_at', 'form']
    list_filter = ['created_at']
    date_hierarchy = 'created_at'
    raw_id_fields = ['contact', 'form', 'organization']


@admin.register(SSGoal)
class SSGoalAdmin(ReadOnlyMirrorAdmin):
    """`ss_goals` - written by the FastAPI client, read-only here."""
    list_display = ['currency', 'created_at', 'organization_id', 'subject_type', 'subject_id', 'metric', 'period']
    list_filter = ['currency', 'created_at']
    date_hierarchy = 'created_at'


@admin.register(SSInboxHealth)
class SSInboxHealthAdmin(ReadOnlyMirrorAdmin):
    """`ss_inbox_health` - written by the FastAPI client, read-only here."""
    list_display = ['organization', 'score', 'webmail_account', 'from_email', 'window_days', 'sent', 'bounced']
    raw_id_fields = ['organization', 'webmail_account']


@admin.register(SSInboxPolicy)
class SSInboxPolicyAdmin(ReadOnlyMirrorAdmin):
    """`ss_inbox_policy` - written by the FastAPI client, read-only here."""
    list_display = ['organization', 'created_at', 'updated_at', 'webmail_account', 'in_pool', 'weight', 'daily_cap']
    list_filter = ['created_at']
    date_hierarchy = 'created_at'
    raw_id_fields = ['organization', 'webmail_account']


@admin.register(SSInvoice)
class SSInvoiceAdmin(ReadOnlyMirrorAdmin):
    """`ss_invoices` - written by the FastAPI client, read-only here."""
    list_display = ['title', 'number', 'status', 'provider', 'currency', 'sent_at', 'created_at']
    list_filter = ['status', 'provider', 'currency', 'created_at']
    search_fields = ['title', 'number']
    date_hierarchy = 'created_at'


@admin.register(SSLandingPage)
class SSLandingPageAdmin(ReadOnlyMirrorAdmin):
    """`ss_landing_pages` - written by the FastAPI client, read-only here."""
    list_display = ['name', 'slug', 'organization', 'created_at', 'updated_at']
    list_filter = ['created_at']
    search_fields = ['name', 'slug']
    date_hierarchy = 'created_at'
    raw_id_fields = ['form', 'organization']


@admin.register(SSLead)
class SSLeadAdmin(ReadOnlyMirrorAdmin):
    """`ss_leads` - written by the FastAPI client, read-only here."""
    list_display = ['title', 'full_name', 'status', 'score', 'created_at', 'updated_at']
    list_filter = ['status', 'source', 'email_status', 'created_at']
    search_fields = ['title', 'full_name', 'email', 'company_name', 'company_domain']
    date_hierarchy = 'created_at'


@admin.register(SSLeadReveal)
class SSLeadRevealAdmin(ReadOnlyMirrorAdmin):
    """`ss_lead_reveals` - written by the FastAPI client, read-only here."""
    list_display = ['organization_id', 'pool_person_id', 'user_id', 'revealed_at']


@admin.register(SSLeadSearch)
class SSLeadSearchAdmin(ReadOnlyMirrorAdmin):
    """`ss_lead_searches` - written by the FastAPI client, read-only here."""
    list_display = ['name', 'created_at', 'organization_id', 'owner_id', 'filters_json', 'is_shared', 'last_run_at']
    list_filter = ['created_at']
    search_fields = ['name']
    date_hierarchy = 'created_at'


@admin.register(SSLineItem)
class SSLineItemAdmin(ReadOnlyMirrorAdmin):
    """`ss_line_items` - written by the FastAPI client, read-only here."""
    list_display = ['name', 'currency', 'created_at', 'organization_id', 'parent_type', 'parent_id', 'product_id']
    list_filter = ['currency', 'created_at']
    search_fields = ['name']
    date_hierarchy = 'created_at'


@admin.register(SSList)
class SSListAdmin(ReadOnlyMirrorAdmin):
    """`ss_lists` - written by the FastAPI client, read-only here."""
    list_display = ['name', 'organization', 'created_at', 'updated_at', 'list_type', 'filter_json']
    list_filter = ['created_at']
    search_fields = ['name']
    date_hierarchy = 'created_at'
    raw_id_fields = ['organization']


@admin.register(SSListMembership)
class SSListMembershipAdmin(ReadOnlyMirrorAdmin):
    """`ss_list_memberships` - written by the FastAPI client, read-only here."""
    list_display = ['contact', 'created_at', 'updated_at', 'list']
    list_filter = ['created_at']
    date_hierarchy = 'created_at'
    raw_id_fields = ['contact', 'list']


@admin.register(SSMailbox)
class SSMailboxAdmin(ReadOnlyMirrorAdmin):
    """`ss_mailboxes` - written by the FastAPI client, read-only here."""
    list_display = ['organization', 'created_at', 'updated_at', 'integration', 'from_email', 'from_name', 'daily_cap']
    list_filter = ['created_at']
    date_hierarchy = 'created_at'
    raw_id_fields = ['integration', 'organization']


@admin.register(SSMrrMovement)
class SSMrrMovementAdmin(ReadOnlyMirrorAdmin):
    """`ss_mrr_movements` - written by the FastAPI client, read-only here."""
    list_display = ['kind', 'currency', 'created_at', 'organization_id', 'subscription_id', 'occurred_on', 'delta_cents']
    list_filter = ['kind', 'currency', 'created_at']
    date_hierarchy = 'created_at'


@admin.register(SSOpportunity)
class SSOpportunityAdmin(ReadOnlyMirrorAdmin):
    """`ss_opportunities` - written by the FastAPI client, read-only here."""
    list_display = ['title', 'status', 'currency', 'created_at', 'updated_at']
    list_filter = ['status', 'currency', 'source', 'created_at']
    search_fields = ['title', 'company_name']
    date_hierarchy = 'created_at'


@admin.register(SSOpportunityApplication)
class SSOpportunityApplicationAdmin(ReadOnlyMirrorAdmin):
    """`ss_opportunity_applications` - written by the FastAPI client, read-only here."""
    list_display = ['status', 'created_at', 'updated_at', 'opportunity', 'organization_id', 'applicant', 'message']
    list_filter = ['status', 'created_at']
    date_hierarchy = 'created_at'
    raw_id_fields = ['opportunity']


@admin.register(SSOpportunitySave)
class SSOpportunitySaveAdmin(ReadOnlyMirrorAdmin):
    """`ss_opportunity_saves` - written by the FastAPI client, read-only here."""
    list_display = ['created_at', 'updated_at', 'opportunity', 'organization_id', 'is_saved', 'is_dismissed']
    list_filter = ['created_at']
    date_hierarchy = 'created_at'
    raw_id_fields = ['opportunity']


@admin.register(SSOrgIntegration)
class SSOrgIntegrationAdmin(ReadOnlyMirrorAdmin):
    """`ss_org_integrations` - written by the FastAPI client, read-only here."""
    list_display = ['organization', 'provider', 'is_active', 'created_at', 'updated_at']
    list_filter = ['provider', 'is_active', 'created_at']
    date_hierarchy = 'created_at'
    raw_id_fields = ['organization']


@admin.register(SSOrgSettings)
class SSOrgSettingsAdmin(ReadOnlyMirrorAdmin):
    """`ss_org_settings` - written by the FastAPI client, read-only here."""
    list_display = ['created_at', 'updated_at', 'organization_id', 'settings_json']
    list_filter = ['created_at']
    date_hierarchy = 'created_at'


@admin.register(SSPayment)
class SSPaymentAdmin(ReadOnlyMirrorAdmin):
    """`ss_payments` - written by the FastAPI client, read-only here."""
    list_display = ['status', 'provider', 'currency', 'created_at', 'organization_id', 'invoice_id', 'quote_id']
    list_filter = ['status', 'provider', 'currency', 'created_at']
    date_hierarchy = 'created_at'


@admin.register(SSPipeline)
class SSPipelineAdmin(ReadOnlyMirrorAdmin):
    """`ss_pipelines` - written by the FastAPI client, read-only here."""
    list_display = ['name', 'organization', 'is_active', 'created_at', 'updated_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name']
    date_hierarchy = 'created_at'
    raw_id_fields = ['organization']


@admin.register(SSPipelineSnapshot)
class SSPipelineSnapshotAdmin(ReadOnlyMirrorAdmin):
    """`ss_pipeline_snapshots` - written by the FastAPI client, read-only here."""
    list_display = ['created_at', 'organization_id', 'pipeline_id', 'stage_id', 'as_of_date', 'deal_count', 'amount_cents']
    list_filter = ['created_at']
    date_hierarchy = 'created_at'


@admin.register(SSPipelineStage)
class SSPipelineStageAdmin(ReadOnlyMirrorAdmin):
    """`ss_pipeline_stages` - written by the FastAPI client, read-only here."""
    list_display = ['name', 'created_at', 'updated_at', 'pipeline', 'display_order', 'color', 'win_probability']
    list_filter = ['created_at']
    search_fields = ['name']
    date_hierarchy = 'created_at'
    raw_id_fields = ['pipeline']


@admin.register(SSPlacementTest)
class SSPlacementTestAdmin(ReadOnlyMirrorAdmin):
    """`ss_placement_tests` - written by the FastAPI client, read-only here."""
    list_display = ['subject', 'organization', 'status', 'created_at', 'webmail_account', 'from_email', 'seed_count']
    list_filter = ['status', 'created_at']
    search_fields = ['subject']
    date_hierarchy = 'created_at'
    raw_id_fields = ['organization', 'webmail_account']


@admin.register(SSPlatformBillingEvent)
class SSPlatformBillingEventAdmin(ReadOnlyMirrorAdmin):
    """`ss_platform_billing_events` - written by the FastAPI client, read-only here."""
    list_display = ['kind', 'currency', 'created_at', 'organization_id', 'subscription_id', 'amount_cents', 'stripe_event_id']
    list_filter = ['kind', 'currency', 'created_at']
    date_hierarchy = 'created_at'


@admin.register(SSPlatformPlan)
class SSPlatformPlanAdmin(ReadOnlyMirrorAdmin):
    """`ss_platform_plans` - written by the FastAPI client, read-only here."""
    list_display = ['name', 'currency', 'is_active', 'created_at', 'updated_at']
    list_filter = ['is_active', 'currency', 'created_at']
    search_fields = ['name']
    date_hierarchy = 'created_at'


@admin.register(SSPlatformSubscription)
class SSPlatformSubscriptionAdmin(ReadOnlyMirrorAdmin):
    """`ss_platform_subscriptions` - written by the FastAPI client, read-only here."""
    list_display = ['organization', 'status', 'created_at', 'updated_at', 'plan', 'source', 'seats']
    list_filter = ['status', 'source', 'created_at']
    date_hierarchy = 'created_at'
    raw_id_fields = ['organization', 'plan']


@admin.register(SSProduct)
class SSProductAdmin(ReadOnlyMirrorAdmin):
    """`ss_products` - written by the FastAPI client, read-only here."""
    list_display = ['name', 'kind', 'currency', 'is_active', 'created_at', 'updated_at']
    list_filter = ['kind', 'is_active', 'currency', 'created_at']
    search_fields = ['name']
    date_hierarchy = 'created_at'


@admin.register(SSQuote)
class SSQuoteAdmin(ReadOnlyMirrorAdmin):
    """`ss_quotes` - written by the FastAPI client, read-only here."""
    list_display = ['title', 'number', 'status', 'currency', 'sent_at', 'created_at', 'updated_at']
    list_filter = ['status', 'currency', 'created_at', 'sent_at']
    search_fields = ['title', 'number']
    date_hierarchy = 'created_at'


@admin.register(SSQuoteApproval)
class SSQuoteApprovalAdmin(ReadOnlyMirrorAdmin):
    """`ss_quote_approvals` - written by the FastAPI client, read-only here."""
    list_display = ['status', 'created_at', 'organization_id', 'quote_id', 'approver_user_id', 'reason', 'requested_by']
    list_filter = ['status', 'created_at']
    date_hierarchy = 'created_at'


@admin.register(SSReport)
class SSReportAdmin(ReadOnlyMirrorAdmin):
    """`ss_reports` - written by the FastAPI client, read-only here."""
    list_display = ['name', 'created_at', 'updated_at', 'organization_id', 'dataset', 'config_json', 'owner_id']
    list_filter = ['created_at']
    search_fields = ['name']
    date_hierarchy = 'created_at'


@admin.register(SSReportSchedule)
class SSReportScheduleAdmin(ReadOnlyMirrorAdmin):
    """`ss_report_schedules` - written by the FastAPI client, read-only here."""
    list_display = ['is_active', 'created_at', 'organization_id', 'report_id', 'frequency', 'hour_utc', 'weekday']
    list_filter = ['is_active', 'created_at']
    date_hierarchy = 'created_at'


@admin.register(SSSeedAddress)
class SSSeedAddressAdmin(ReadOnlyMirrorAdmin):
    """`ss_seed_addresses` - written by the FastAPI client, read-only here."""
    list_display = ['email', 'organization', 'provider', 'is_active', 'created_at']
    list_filter = ['provider', 'is_active', 'created_at']
    search_fields = ['email']
    date_hierarchy = 'created_at'
    raw_id_fields = ['organization']


@admin.register(SSSendingAlert)
class SSSendingAlertAdmin(ReadOnlyMirrorAdmin):
    """`ss_sending_alerts` - written by the FastAPI client, read-only here."""
    list_display = ['kind', 'organization', 'webmail_account', 'from_email', 'reason', 'details', 'opened_at']
    list_filter = ['kind']
    raw_id_fields = ['organization', 'webmail_account']


@admin.register(SSSeoAudit)
class SSSeoAuditAdmin(ReadOnlyMirrorAdmin):
    """`ss_seo_audits` - written by the FastAPI client, read-only here."""
    list_display = ['created_at', 'organization_id', 'site', 'url', 'health_score', 'pages_crawled', 'total_issues']
    list_filter = ['created_at']
    date_hierarchy = 'created_at'
    raw_id_fields = ['site']


@admin.register(SSSeoKeyword)
class SSSeoKeywordAdmin(ReadOnlyMirrorAdmin):
    """`ss_seo_keywords` - written by the FastAPI client, read-only here."""
    list_display = ['organization', 'created_at', 'updated_at', 'site', 'keyword', 'country', 'device']
    list_filter = ['created_at']
    date_hierarchy = 'created_at'
    raw_id_fields = ['organization', 'site']


@admin.register(SSSeoRankHistory)
class SSSeoRankHistoryAdmin(ReadOnlyMirrorAdmin):
    """`ss_seo_rank_history` - written by the FastAPI client, read-only here."""
    list_display = ['organization_id', 'keyword', 'rank', 'landing_url', 'checked_at']
    raw_id_fields = ['keyword']


@admin.register(SSSeoSite)
class SSSeoSiteAdmin(ReadOnlyMirrorAdmin):
    """`ss_seo_sites` - written by the FastAPI client, read-only here."""
    list_display = ['name', 'domain', 'organization', 'created_at', 'updated_at']
    list_filter = ['created_at']
    search_fields = ['name', 'domain']
    date_hierarchy = 'created_at'
    raw_id_fields = ['organization']


@admin.register(SSSequence)
class SSSequenceAdmin(ReadOnlyMirrorAdmin):
    """`ss_sequences` - written by the FastAPI client, read-only here."""
    list_display = ['name', 'organization', 'status', 'created_at', 'updated_at']
    list_filter = ['status', 'created_at']
    search_fields = ['name']
    date_hierarchy = 'created_at'
    raw_id_fields = ['created_by', 'organization']


@admin.register(SSSequenceEnrollment)
class SSSequenceEnrollmentAdmin(ReadOnlyMirrorAdmin):
    """`ss_sequence_enrollments` - written by the FastAPI client, read-only here."""
    list_display = ['contact', 'status', 'created_at', 'updated_at', 'sequence', 'current_step', 'next_action_at']
    list_filter = ['status', 'created_at']
    date_hierarchy = 'created_at'
    raw_id_fields = ['contact', 'sequence']


@admin.register(SSSequenceStep)
class SSSequenceStepAdmin(ReadOnlyMirrorAdmin):
    """`ss_sequence_steps` - written by the FastAPI client, read-only here."""
    list_display = ['name', 'subject', 'is_active', 'created_at', 'updated_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'subject']
    date_hierarchy = 'created_at'
    raw_id_fields = ['sequence', 'variant_of']


@admin.register(SSSocialDelivery)
class SSSocialDeliveryAdmin(ReadOnlyMirrorAdmin):
    """`ss_social_deliveries` - written by the FastAPI client, read-only here."""
    list_display = ['status', 'channel', 'created_at', 'organization_id', 'post', 'job_id', 'channel_name']
    list_filter = ['status', 'channel', 'created_at']
    date_hierarchy = 'created_at'
    raw_id_fields = ['post']


@admin.register(SSSocialPost)
class SSSocialPostAdmin(ReadOnlyMirrorAdmin):
    """`ss_social_posts` - written by the FastAPI client, read-only here."""
    list_display = ['title', 'organization', 'status', 'created_at', 'updated_at']
    list_filter = ['status', 'created_at']
    search_fields = ['title']
    date_hierarchy = 'created_at'
    raw_id_fields = ['organization']


@admin.register(SSSubscription)
class SSSubscriptionAdmin(ReadOnlyMirrorAdmin):
    """`ss_subscriptions` - written by the FastAPI client, read-only here."""
    list_display = ['status', 'provider', 'currency', 'created_at', 'updated_at']
    list_filter = ['status', 'provider', 'currency', 'created_at']
    date_hierarchy = 'created_at'


@admin.register(SSSubscriptionItem)
class SSSubscriptionItemAdmin(ReadOnlyMirrorAdmin):
    """`ss_subscription_items` - written by the FastAPI client, read-only here."""
    list_display = ['name', 'created_at', 'organization_id', 'subscription_id', 'product_id', 'quantity', 'unit_price_cents']
    list_filter = ['created_at']
    search_fields = ['name']
    date_hierarchy = 'created_at'


@admin.register(SSSuppression)
class SSSuppressionAdmin(ReadOnlyMirrorAdmin):
    """`ss_suppressions` - written by the FastAPI client, read-only here."""
    list_display = ['email', 'organization', 'created_at', 'updated_at', 'reason', 'source', 'notes']
    list_filter = ['source', 'created_at']
    search_fields = ['email']
    date_hierarchy = 'created_at'
    raw_id_fields = ['organization']


@admin.register(SSTask)
class SSTaskAdmin(ReadOnlyMirrorAdmin):
    """`ss_tasks` - written by the FastAPI client, read-only here."""
    list_display = ['title', 'organization', 'contact', 'company', 'status', 'priority', 'created_at']
    list_filter = ['status', 'priority', 'created_at']
    search_fields = ['title']
    date_hierarchy = 'created_at'
    raw_id_fields = ['assignee', 'company', 'contact', 'organization']


@admin.register(SSWebmailAccount)
class SSWebmailAccountAdmin(ReadOnlyMirrorAdmin):
    """`ss_webmail_accounts` - written by the FastAPI client, read-only here."""
    list_display = ['display_name', 'email', 'organization', 'user', 'provider', 'is_active', 'created_at']
    list_filter = ['provider', 'auth_method', 'oauth_provider', 'is_active']
    search_fields = ['display_name', 'email']
    date_hierarchy = 'created_at'
    raw_id_fields = ['organization', 'user']


@admin.register(SSWebmailCategory)
class SSWebmailCategoryAdmin(ReadOnlyMirrorAdmin):
    """`ss_webmail_categories` - written by the FastAPI client, read-only here."""
    list_display = ['name', 'organization', 'is_active', 'created_at', 'updated_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name']
    date_hierarchy = 'created_at'
    raw_id_fields = ['organization']


@admin.register(SSWebmailMessageMeta)
class SSWebmailMessageMetaAdmin(ReadOnlyMirrorAdmin):
    """`ss_webmail_message_meta` - written by the FastAPI client, read-only here."""
    list_display = ['organization', 'created_at', 'updated_at', 'account', 'folder', 'uid', 'category']
    list_filter = ['created_at']
    date_hierarchy = 'created_at'
    raw_id_fields = ['account', 'organization']


@admin.register(SSWebmailScheduled)
class SSWebmailScheduledAdmin(ReadOnlyMirrorAdmin):
    """`ss_webmail_scheduled` - written by the FastAPI client, read-only here."""
    list_display = ['organization', 'status', 'sent_at', 'created_at', 'updated_at']
    list_filter = ['status', 'created_at', 'sent_at']
    date_hierarchy = 'created_at'
    raw_id_fields = ['account', 'organization']


@admin.register(SSWorkflow)
class SSWorkflowAdmin(ReadOnlyMirrorAdmin):
    """`ss_workflows` - written by the FastAPI client, read-only here."""
    list_display = ['name', 'organization', 'owner', 'status', 'created_at', 'updated_at']
    list_filter = ['status', 'created_at']
    search_fields = ['name']
    date_hierarchy = 'created_at'
    raw_id_fields = ['organization', 'owner']


@admin.register(SSWorkflowRun)
class SSWorkflowRunAdmin(ReadOnlyMirrorAdmin):
    """`ss_workflow_runs` - written by the FastAPI client, read-only here."""
    list_display = ['organization', 'contact', 'status', 'workflow', 'current_node_id', 'error', 'started_at']
    list_filter = ['status']
    date_hierarchy = 'started_at'
    raw_id_fields = ['contact', 'organization', 'workflow']


@admin.register(SSWorkflowRunStep)
class SSWorkflowRunStepAdmin(ReadOnlyMirrorAdmin):
    """`ss_workflow_run_steps` - written by the FastAPI client, read-only here."""
    list_display = ['status', 'created_at', 'run', 'node_id', 'node_type', 'error', 'duration_ms']
    list_filter = ['status', 'created_at']
    date_hierarchy = 'created_at'
    raw_id_fields = ['run']


# Not registered - Django cannot build an admin for a CompositePrimaryKey model:
#   LPPerson                 lp_people
#   SSDocCounter             ss_doc_counters
#   SSOrgMember              ss_org_members


# ---------------------------------------------------------------------------
# Platform add-ons + managed telephony (FastAPI migration 011_telephony.sql).
# Read-only like everything here. Message bodies, call notes, announcement
# text, SMS previews, registration payloads and raw callback payloads are
# deliberately absent from every list_display / search_fields: they open only
# on the read-only detail page, one record at a time.
# Not registered (CompositePrimaryKey): SSRepTelephony, SSTelephonyCostDaily.
# ---------------------------------------------------------------------------

from .models import (  # noqa: E402
    SSCall, SSCallDisposition, SSCallEvent, SSCallIntent, SSCallPurpose,
    SSCallRecording, SSMessagingRegistration, SSPhoneNumber, SSPlatformAddon,
    SSSmsBulkRecipient, SSSmsBulkSend, SSSmsEvent, SSSmsMessage, SSSmsTemplate,
    SSSmsThread, SSTelephonyAccount, SSTelephonyAudit, SSTelephonyPlatformCheck,
    SSTelephonyUsage,
)


@admin.register(SSPlatformAddon)
class SSPlatformAddonAdmin(ReadOnlyMirrorAdmin):
    """`ss_platform_addons` - written by the FastAPI client, read-only here."""
    list_display = ['code', 'name', 'interval', 'unit_amount_cents', 'is_active', 'grant_emails',
                    'grant_call_minutes', 'grant_sms_segments', 'grant_phone_numbers', 'sort_order']
    list_filter = ['is_active', 'interval']
    search_fields = ['code', 'name']


@admin.register(SSTelephonyAccount)
class SSTelephonyAccountAdmin(ReadOnlyMirrorAdmin):
    """`ss_telephony_accounts` - one managed Twilio subaccount per org (no secrets stored)."""
    list_display = ['organization', 'status', 'subaccount_sid', 'suspended_reason', 'lapse_started_at', 'created_at']
    list_filter = ['status', 'suspended_reason', 'created_at']
    search_fields = ['subaccount_sid']
    date_hierarchy = 'created_at'
    raw_id_fields = ['organization', 'terms_accepted_by', 'created_by']


@admin.register(SSPhoneNumber)
class SSPhoneNumberAdmin(ReadOnlyMirrorAdmin):
    """`ss_phone_numbers` - written by the FastAPI client, read-only here."""
    list_display = ['e164', 'organization', 'number_type', 'country', 'status', 'assigned_user',
                    'is_default_voice', 'is_default_sms', 'purchased_at']
    list_filter = ['status', 'number_type', 'country', 'inbound_route']
    search_fields = ['e164', 'twilio_sid']
    date_hierarchy = 'purchased_at'
    raw_id_fields = ['organization', 'account', 'assigned_user', 'sms_registration', 'purchased_by']


@admin.register(SSMessagingRegistration)
class SSMessagingRegistrationAdmin(ReadOnlyMirrorAdmin):
    """`ss_messaging_registrations` - payloads hold business PII; never listed."""
    list_display = ['organization', 'kind', 'path', 'normalized_status', 'status', 'attempt', 'submitted_at', 'decided_at']
    list_filter = ['kind', 'path', 'normalized_status']
    search_fields = ['twilio_sid']
    date_hierarchy = 'created_at'
    raw_id_fields = ['organization', 'account', 'parent', 'phone_number', 'submitted_by']


@admin.register(SSCallPurpose)
class SSCallPurposeAdmin(ReadOnlyMirrorAdmin):
    """`ss_call_purposes` - written by the FastAPI client, read-only here."""
    list_display = ['name', 'organization', 'sort_order', 'is_archived']
    list_filter = ['is_archived']
    search_fields = ['name']
    raw_id_fields = ['organization']


@admin.register(SSCallDisposition)
class SSCallDispositionAdmin(ReadOnlyMirrorAdmin):
    """`ss_call_dispositions` - written by the FastAPI client, read-only here."""
    list_display = ['name', 'organization', 'result', 'sentiment', 'maps_dial_status', 'is_archived']
    list_filter = ['result', 'sentiment', 'is_archived']
    search_fields = ['name']
    raw_id_fields = ['organization']


@admin.register(SSCallIntent)
class SSCallIntentAdmin(ReadOnlyMirrorAdmin):
    """`ss_call_intents` - refused intents are the audit trail of blocked dials."""
    list_display = ['organization', 'user', 'to_e164', 'verdict', 'time_limit_s', 'expires_at', 'consumed_at', 'created_at']
    list_filter = ['verdict', 'record', 'created_at']
    search_fields = ['to_e164']
    date_hierarchy = 'created_at'
    raw_id_fields = ['organization', 'user', 'contact', 'task', 'from_number']


@admin.register(SSCall)
class SSCallAdmin(ReadOnlyMirrorAdmin):
    """`ss_calls` - notes and announcement text are not listed."""
    list_display = ['organization', 'direction', 'status', 'from_e164', 'to_e164', 'user', 'duration_s',
                    'billed_minutes', 'recording_applied', 'missed', 'created_at']
    list_filter = ['direction', 'status', 'recording_applied', 'missed', 'voicemail', 'created_at']
    search_fields = ['parent_call_sid', 'to_e164', 'from_e164']
    date_hierarchy = 'created_at'
    raw_id_fields = ['organization', 'account', 'user', 'contact', 'task', 'intent', 'number',
                     'purpose', 'disposition', 'deleted_by']


@admin.register(SSCallEvent)
class SSCallEventAdmin(ReadOnlyMirrorAdmin):
    """`ss_call_events` - raw Twilio params are not listed."""
    list_display = ['call_sid', 'source', 'event', 'sequence_number', 'received_at']
    list_filter = ['source', 'event']
    search_fields = ['call_sid']
    date_hierarchy = 'received_at'
    raw_id_fields = ['organization', 'call']


@admin.register(SSCallRecording)
class SSCallRecordingAdmin(ReadOnlyMirrorAdmin):
    """`ss_call_recordings` - metadata only; no audio is stored or linked here."""
    list_display = ['recording_sid', 'organization', 'kind', 'status', 'duration_s', 'announcement_played',
                    'retention_until', 'deleted_at']
    list_filter = ['kind', 'status', 'announcement_played']
    date_hierarchy = 'created_at'
    raw_id_fields = ['organization', 'call']


@admin.register(SSSmsTemplate)
class SSSmsTemplateAdmin(ReadOnlyMirrorAdmin):
    """`ss_sms_templates` - the body is not listed."""
    list_display = ['name', 'organization', 'shared', 'use_count', 'created_at']
    list_filter = ['shared']
    search_fields = ['name']
    raw_id_fields = ['organization', 'created_by']


@admin.register(SSSmsThread)
class SSSmsThreadAdmin(ReadOnlyMirrorAdmin):
    """`ss_sms_threads` - the last-message preview is not listed."""
    list_display = ['remote_e164', 'organization', 'number', 'status', 'unread_count', 'opted_out', 'last_message_at']
    list_filter = ['status', 'opted_out']
    search_fields = ['remote_e164']
    raw_id_fields = ['organization', 'number', 'contact', 'assigned_user']


@admin.register(SSSmsBulkSend)
class SSSmsBulkSendAdmin(ReadOnlyMirrorAdmin):
    """`ss_sms_bulk_sends` - the body is not listed."""
    list_display = ['name', 'organization', 'status', 'daily_cap', 'start_at', 'started_at', 'finished_at']
    list_filter = ['status']
    search_fields = ['name']
    date_hierarchy = 'created_at'
    raw_id_fields = ['organization', 'template', 'number', 'attested_by', 'created_by']


@admin.register(SSSmsMessage)
class SSSmsMessageAdmin(ReadOnlyMirrorAdmin):
    """`ss_sms_messages` - the body is not listed or searchable."""
    list_display = ['organization', 'direction', 'status', 'from_e164', 'to_e164', 'num_segments', 'source',
                    'consent_basis', 'created_at']
    list_filter = ['direction', 'status', 'source', 'consent_basis', 'created_at']
    search_fields = ['message_sid', 'to_e164', 'from_e164']
    date_hierarchy = 'created_at'
    raw_id_fields = ['organization', 'thread', 'contact', 'bulk_send', 'template', 'sent_by_user']


@admin.register(SSSmsBulkRecipient)
class SSSmsBulkRecipientAdmin(ReadOnlyMirrorAdmin):
    """`ss_sms_bulk_recipients` - written by the FastAPI client, read-only here."""
    list_display = ['bulk_send', 'e164', 'state', 'skip_reason', 'attempted_at']
    list_filter = ['state']
    search_fields = ['e164']
    raw_id_fields = ['bulk_send', 'organization', 'contact', 'message']


@admin.register(SSSmsEvent)
class SSSmsEventAdmin(ReadOnlyMirrorAdmin):
    """`ss_sms_events` - raw Twilio params are not listed."""
    list_display = ['message_sid', 'status', 'error_code', 'received_at']
    list_filter = ['status']
    search_fields = ['message_sid']
    date_hierarchy = 'received_at'
    raw_id_fields = ['organization', 'message']


@admin.register(SSTelephonyUsage)
class SSTelephonyUsageAdmin(ReadOnlyMirrorAdmin):
    """`ss_telephony_usage` - the append-only meter."""
    list_display = ['organization', 'kind', 'quantity', 'ref', 'twilio_cost_micros', 'occurred_at']
    list_filter = ['kind', 'occurred_at']
    search_fields = ['ref']
    date_hierarchy = 'occurred_at'
    raw_id_fields = ['organization', 'user']


@admin.register(SSTelephonyAudit)
class SSTelephonyAuditAdmin(ReadOnlyMirrorAdmin):
    """`ss_telephony_audit` - written by the FastAPI client, read-only here."""
    list_display = ['organization', 'actor', 'action', 'target', 'e164', 'created_at']
    list_filter = ['action', 'created_at']
    search_fields = ['actor', 'target', 'e164']
    date_hierarchy = 'created_at'
    raw_id_fields = ['organization']


@admin.register(SSTelephonyPlatformCheck)
class SSTelephonyPlatformCheckAdmin(ReadOnlyMirrorAdmin):
    """`ss_telephony_platform_checks` - platform readiness checklist."""
    list_display = ['key', 'ok', 'checked_by', 'checked_at']
    list_filter = ['ok']
    raw_id_fields = ['checked_by']


# ---------------------------------------------------------------------------
# Shared phone tables - migration 010_contact_phone_consent.sql (WP-03).
# Not registered (CompositePrimaryKey): SSPhoneLookup.
# ---------------------------------------------------------------------------

from .models import SSPhoneConsent, SSPhoneSuppression  # noqa: E402


@admin.register(SSPhoneConsent)
class SSPhoneConsentAdmin(ReadOnlyMirrorAdmin):
    """`ss_phone_consents` - the append-only consent ledger (a DB trigger refuses
    UPDATE/DELETE). Consent wording, IP and user agent stay out of the list."""
    list_display = ['organization', 'e164', 'channel', 'purpose', 'action', 'source', 'evidence_type', 'occurred_at']
    list_filter = ['channel', 'purpose', 'action', 'source', 'occurred_at']
    search_fields = ['e164', 'evidence_ref']
    date_hierarchy = 'occurred_at'
    raw_id_fields = ['organization', 'contact', 'captured_by']


@admin.register(SSPhoneSuppression)
class SSPhoneSuppressionAdmin(ReadOnlyMirrorAdmin):
    """`ss_phone_suppressions` - current opt-out state, soft-lifted, never deleted."""
    list_display = ['organization', 'e164', 'channel', 'reason', 'created_at', 'lifted_at']
    list_filter = ['channel', 'reason', 'created_at']
    search_fields = ['e164', 'source']
    date_hierarchy = 'created_at'
    raw_id_fields = ['organization', 'created_by', 'lifted_by']


# ---------------------------------------------------------------------------
# Forms v2 - migration 012_forms_v2.sql (WP-07).
# Not registered (CompositePrimaryKey): SSFormDailyStat, SSFormSourceStat.
# ---------------------------------------------------------------------------

from .models import SSCustomFieldDef, SSFormVersion  # noqa: E402


@admin.register(SSFormVersion)
class SSFormVersionAdmin(ReadOnlyMirrorAdmin):
    """`ss_form_versions` - immutable publish history (consent evidence; a DB
    trigger refuses UPDATE). The definition and consent wording stay out of the list."""
    list_display = ['form', 'version', 'organization', 'published_by', 'published_at']
    date_hierarchy = 'published_at'
    raw_id_fields = ['form', 'organization', 'published_by']


@admin.register(SSCustomFieldDef)
class SSCustomFieldDefAdmin(ReadOnlyMirrorAdmin):
    """`ss_custom_field_defs` - workspace-defined contact fields."""
    list_display = ['organization', 'key', 'label', 'field_type', 'created_at']
    list_filter = ['field_type']
    search_fields = ['key', 'label']
    raw_id_fields = ['organization', 'created_by']


# ---------------------------------------------------------------------------
# Recipes - migration 013_workflow_recipes.sql (WP-21), plus ss_email_checks.
# ---------------------------------------------------------------------------

from .models import SSAudience, SSAudienceMember, SSEmailCheck, SSWorkflowJob  # noqa: E402


@admin.register(SSAudience)
class SSAudienceAdmin(ReadOnlyMirrorAdmin):
    """`ss_audiences` - the people a bulk workflow run works on."""
    list_display = ['organization', 'source', 'status', 'max_members', 'workflow', 'created_at', 'expires_at']
    list_filter = ['source', 'status', 'created_at']
    date_hierarchy = 'created_at'
    raw_id_fields = ['organization', 'workflow', 'workflow_run', 'list']


@admin.register(SSAudienceMember)
class SSAudienceMemberAdmin(ReadOnlyMirrorAdmin):
    """`ss_audience_members` - hashed address + display fields only."""
    list_display = ['audience', 'position', 'display_name', 'company_name', 'state', 'reason', 'verify_status']
    list_filter = ['state', 'reason', 'verify_status']
    search_fields = ['display_name', 'company_name']
    raw_id_fields = ['audience', 'contact']


@admin.register(SSWorkflowJob)
class SSWorkflowJobAdmin(ReadOnlyMirrorAdmin):
    """`ss_workflow_jobs` - leased bulk work (find / verify / convert)."""
    list_display = ['kind', 'status', 'organization', 'workflow', 'node_id', 'attempts', 'lease_until', 'created_at', 'finished_at']
    list_filter = ['kind', 'status', 'cancel_requested', 'created_at']
    date_hierarchy = 'created_at'
    raw_id_fields = ['organization', 'workflow', 'run', 'audience']


@admin.register(SSEmailCheck)
class SSEmailCheckAdmin(ReadOnlyMirrorAdmin):
    """`ss_email_checks` - per-org mailbox check verdicts."""
    list_display = ['organization_id', 'pool_person_id', 'status', 'detail', 'checked_at']
    list_filter = ['status', 'checked_at']
    date_hierarchy = 'checked_at'
