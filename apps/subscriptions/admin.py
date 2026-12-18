from django.contrib import admin

from .models import (
    Product,
    ServiceAccount,
    BillingSubscriptionPlan,
    BillingSubscription,
    BillingRecord,
    AdvancedSubscriptionPlan,
    UserSubscription,
    SubscriptionTransaction,
    InvoicePlanning,
    SubscriptionInvoice,
    SubscriptionPayment,
    UserPaymentMethod,
)

# ============================================================================
# Reusable fieldsets for the abstract mixins in models.py.
# Collapsed by default so the extended/AI columns stay out of the way on the
# change form. Add a mixin to a model -> add its fieldset to that ModelAdmin.
# ============================================================================

SEO_AI_FIELDSET = ('SEO & AI', {
    'classes': ('collapse',),
    'fields': ('seo', 'keywords', 'ai_fields'),
})

QUERY_FIELDSET = ('Query & Search', {
    'classes': ('collapse',),
    'fields': ('query_terms', 'inputs', 'search_keys', 'search_results'),
})

AI_MODEL_FIELDSET = ('AI Model Fields', {
    'classes': ('collapse',),
    'fields': tuple(f'ai_model_editable_field_{i}' for i in range(1, 7)),
})

EXTENDED_FIELDSET = ('Extended Fields', {
    'classes': ('collapse',),
    'fields': (
        tuple(f'extended_editable_field_{i}' for i in range(1, 6))
        + tuple(f'extended_boolean_field_{i}' for i in range(1, 6))
        + tuple(f'extended_json_field_{i}' for i in range(1, 11))
    ),
})


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'product_type', 'category', 'is_active', 'created_at')
    list_filter = ('product_type', 'is_active', 'created_at')
    search_fields = ('name', 'sku', 'category')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(ServiceAccount)
class ServiceAccountAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'user__email')
    readonly_fields = ('created_at', 'updated_at')


# ============================================================================
# Billing models (subscription_plans, subscriptions, billing)
# These are the real tables used by the billing API with Stripe/PayPal IDs.
# ============================================================================

class BillingRecordInline(admin.TabularInline):
    model = BillingRecord
    extra = 0
    fields = ('amount', 'currency', 'status', 'payment_method', 'transaction_id', 'paid_at')
    readonly_fields = ('created_at',)


@admin.register(BillingSubscriptionPlan)
class BillingSubscriptionPlanAdmin(admin.ModelAdmin):
    list_display = ('id', 'plan_name', 'plan_slug', 'plan_type', 'price_monthly', 'price_yearly', 'max_users', 'max_nodes', 'trial_days', 'is_active')
    list_filter = ('is_active', 'plan_type')
    search_fields = ('plan_name', 'plan_slug', 'stripe_product_id', 'paypal_product_id')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(BillingSubscription)
class BillingSubscriptionAdmin(admin.ModelAdmin):
    list_display = ('id', 'user_id', 'tenant_id', 'plan', 'status', 'billing_cycle', 'amount', 'payment_method', 'current_period_start', 'current_period_end')
    list_filter = ('status', 'billing_cycle', 'cancel_at_period_end')
    search_fields = ('user_id', 'tenant_id', 'stripe_subscription_id', 'paypal_subscription_id')
    readonly_fields = ('created_at', 'updated_at')
    inlines = (BillingRecordInline,)


@admin.register(BillingRecord)
class BillingRecordAdmin(admin.ModelAdmin):
    list_display = ('id', 'subscription', 'user_id', 'amount', 'currency', 'status', 'payment_method', 'transaction_id', 'paid_at')
    list_filter = ('status', 'currency', 'payment_method')
    search_fields = ('user_id', 'transaction_id', 'provider_invoice_id')
    readonly_fields = ('created_at', 'updated_at', 'billing_date')


# ============================================================================
# Advanced subscription models (UUID PKs, subscriptions_* tables)
# ============================================================================

@admin.register(AdvancedSubscriptionPlan)
class AdvancedSubscriptionPlanAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'price', 'active', 'provider_product_id', 'provider_price_id', 'ai_plan_acceptance_rate', 'created_at')
    list_filter = ('active',)
    search_fields = ('name', 'provider_product_id', 'provider_price_id')
    readonly_fields = ('id', 'created_at', 'updated_at')
    fieldsets = (
        (None, {
            'fields': (
                'id', 'name', 'desc', 'price', 'active', 'thumbnail', 'tags',
                'quantity', 'metadata', 'created_at', 'updated_at',
            ),
        }),
        ('Provider Integration', {
            'fields': ('provider_product_id', 'provider_price_id'),
        }),
        ('AI Plan Analysis', {
            'classes': ('collapse',),
            'fields': (
                'ai_market_analysis', 'ai_pricing_recommendations',
                'ai_feature_suggestions', 'ai_plan_acceptance_rate',
                'ai_plan_modification_details',
            ),
        }),
        SEO_AI_FIELDSET,
        QUERY_FIELDSET,
        AI_MODEL_FIELDSET,
        EXTENDED_FIELDSET,
    )


@admin.register(UserSubscription)
class UserSubscriptionAdmin(admin.ModelAdmin):
    list_display = ('id', 'user_id', 'plan', 'status', 'auto_renew', 'current_period_start', 'current_period_end', 'trial_end_date')
    list_filter = ('status', 'auto_renew')
    search_fields = ('user_id',)
    readonly_fields = ('id', 'created_at', 'updated_at')
    fieldsets = (
        (None, {
            'fields': (
                'id', 'user_id', 'plan', 'status', 'auto_renew',
                'created_at', 'updated_at',
            ),
        }),
        ('Billing Period', {
            'fields': ('trial_end_date', 'current_period_start', 'current_period_end'),
        }),
        SEO_AI_FIELDSET,
        AI_MODEL_FIELDSET,
        EXTENDED_FIELDSET,
    )


@admin.register(SubscriptionTransaction)
class SubscriptionTransactionAdmin(admin.ModelAdmin):
    list_display = ('id', 'user_id', 'plan', 'amount', 'currency', 'status', 'provider_transaction_id', 'ai_fraud_score', 'ai_anomaly_detected', 'created_at')
    list_filter = ('status', 'currency', 'ai_anomaly_detected')
    search_fields = ('user_id', 'provider_transaction_id')
    readonly_fields = ('id', 'created_at', 'updated_at')
    fieldsets = (
        (None, {
            'fields': (
                'id', 'user_id', 'plan', 'status', 'amount', 'currency',
                'provider_transaction_id', 'created_at', 'updated_at',
            ),
        }),
        ('AI Fraud & Risk', {
            'classes': ('collapse',),
            'fields': (
                'ai_fraud_score', 'ai_risk_factors', 'ai_anomaly_detected',
                'ai_transaction_outcome_prediction', 'ai_recommendation_action',
                'user_action_on_ai_recommendation',
            ),
        }),
        SEO_AI_FIELDSET,
        QUERY_FIELDSET,
        AI_MODEL_FIELDSET,
        EXTENDED_FIELDSET,
    )


@admin.register(InvoicePlanning)
class InvoicePlanningAdmin(admin.ModelAdmin):
    list_display = ('id', 'subscription', 'plan', 'amount', 'currency', 'status', 'scheduled_for', 'period_start', 'period_end')
    list_filter = ('status', 'currency')
    search_fields = ('id',)
    readonly_fields = ('id', 'created_at', 'updated_at')
    fieldsets = (
        (None, {
            'fields': (
                'id', 'subscription', 'plan', 'amount', 'currency', 'status',
                'scheduled_for', 'period_start', 'period_end', 'metadata',
                'created_at', 'updated_at',
            ),
        }),
        SEO_AI_FIELDSET,
    )


class SubscriptionPaymentInline(admin.TabularInline):
    model = SubscriptionPayment
    extra = 0
    fields = ('amount', 'currency', 'payment_method', 'status', 'provider_transaction_id', 'paid_at')
    readonly_fields = ('created_at',)


@admin.register(SubscriptionInvoice)
class SubscriptionInvoiceAdmin(admin.ModelAdmin):
    list_display = ('id', 'subscription', 'amount', 'currency', 'status', 'issued_at', 'due_date', 'provider_invoice_id')
    list_filter = ('status', 'currency')
    search_fields = ('provider_invoice_id',)
    readonly_fields = ('id',)
    inlines = (SubscriptionPaymentInline,)
    fieldsets = (
        (None, {
            'fields': (
                'id', 'subscription', 'amount', 'currency', 'status',
                'period_start', 'period_end', 'issued_at', 'due_date',
                'pdf_url', 'provider_invoice_id',
            ),
        }),
        SEO_AI_FIELDSET,
    )


@admin.register(UserPaymentMethod)
class UserPaymentMethodAdmin(admin.ModelAdmin):
    list_display = ('id', 'user_id', 'type', 'brand', 'masked_number', 'masked_email', 'is_default', 'created_at')
    list_filter = ('type', 'brand', 'is_default')
    search_fields = ('user_id', 'masked_number', 'masked_email', 'wallet_address', 'provider_payment_method_id')
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        (None, {
            'fields': ('id', 'user_id', 'type', 'is_default', 'provider_payment_method_id'),
        }),
        ('Card / PayPal', {
            'fields': ('brand', 'masked_number', 'masked_email', 'expires', 'account_id'),
        }),
        ('Crypto', {
            'classes': ('collapse',),
            'fields': ('wallet_address', 'crypto_type'),
        }),
        ('Addresses', {
            'classes': ('collapse',),
            'fields': ('billing_address', 'shipping_address'),
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
        }),
    )


@admin.register(SubscriptionPayment)
class SubscriptionPaymentAdmin(admin.ModelAdmin):
    list_display = ('id', 'invoice', 'amount', 'currency', 'payment_method', 'status', 'provider_transaction_id', 'paid_at')
    list_filter = ('status', 'payment_method', 'currency')
    search_fields = ('provider_transaction_id',)
    readonly_fields = ('id', 'created_at')
    fieldsets = (
        (None, {
            'fields': (
                'id', 'invoice', 'amount', 'currency', 'payment_method',
                'status', 'provider_transaction_id', 'paid_at',
                'failure_reason', 'created_at',
            ),
        }),
        SEO_AI_FIELDSET,
    )


# ============================================================================
# FASTAPI-OWNED ADVANCED BILLING MIRRORS (read-only)
# ============================================================================
# Invoices, refunds, disputes, dunning, webhook journal, Stripe customer
# profiles, node/seat charges and closure requests are written by the FastAPI
# billing service. Read-only here: editing an invoice row behind the payment
# provider's back would desync Stripe. See models.py.
# ============================================================================
from .models import (
    AccountClosureRequest, BillingDispute, BillingDunningEvent, BillingInvoice,
    BillingInvoiceLine, BillingQuoteRequest, BillingRefund, BillingWebhookEvent,
    NodeSubscription, SeatAddOn, UserBillingProfile,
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


@admin.register(AccountClosureRequest)
class AccountClosureRequestAdmin(ReadOnlyMirrorAdmin):
    """`account_closure_requests` - written by the FastAPI client, read-only here."""
    list_display = ['status', 'created_at', 'updated_at', 'user_id', 'reason', 'scheduled_for', 'data_export_url']
    list_filter = ['status', 'created_at']
    date_hierarchy = 'created_at'


@admin.register(BillingDispute)
class BillingDisputeAdmin(ReadOnlyMirrorAdmin):
    """`billing_disputes` - written by the FastAPI client, read-only here."""
    list_display = ['status', 'provider', 'amount', 'currency', 'created_at', 'updated_at']
    list_filter = ['status', 'provider', 'currency', 'created_at']
    date_hierarchy = 'created_at'


@admin.register(BillingDunningEvent)
class BillingDunningEventAdmin(ReadOnlyMirrorAdmin):
    """`billing_dunning_events` - written by the FastAPI client, read-only here."""
    list_display = ['kind', 'user_id', 'subscription_id', 'invoice_id', 'attempt_number', 'outcome', 'notes']
    list_filter = ['kind']


@admin.register(BillingInvoice)
class BillingInvoiceAdmin(ReadOnlyMirrorAdmin):
    """`billing_invoices` - written by the FastAPI client, read-only here."""
    list_display = ['number', 'status', 'provider', 'total', 'currency', 'created_at', 'updated_at']
    list_filter = ['status', 'provider', 'currency', 'created_at']
    search_fields = ['number']
    date_hierarchy = 'created_at'


@admin.register(BillingInvoiceLine)
class BillingInvoiceLineAdmin(ReadOnlyMirrorAdmin):
    """`billing_invoice_lines` - written by the FastAPI client, read-only here."""
    list_display = ['kind', 'amount', 'invoice', 'quantity', 'unit_amount', 'proration', 'period_start']
    list_filter = ['kind']
    raw_id_fields = ['invoice']


@admin.register(BillingQuoteRequest)
class BillingQuoteRequestAdmin(ReadOnlyMirrorAdmin):
    """`billing_quote_requests` - written by the FastAPI client, read-only here."""
    list_display = ['full_name', 'email', 'company', 'status', 'created_at', 'updated_at']
    list_filter = ['status', 'created_at']
    search_fields = ['full_name', 'email']
    date_hierarchy = 'created_at'


@admin.register(BillingRefund)
class BillingRefundAdmin(ReadOnlyMirrorAdmin):
    """`billing_refunds` - written by the FastAPI client, read-only here."""
    list_display = ['status', 'provider', 'amount', 'currency', 'created_at']
    list_filter = ['status', 'provider', 'currency', 'created_at']
    date_hierarchy = 'created_at'


@admin.register(BillingWebhookEvent)
class BillingWebhookEventAdmin(ReadOnlyMirrorAdmin):
    """`billing_webhook_events` - written by the FastAPI client, read-only here."""
    list_display = ['provider', 'event_type', 'provider_event_id', 'signature_verified', 'processed_at', 'processing_result', 'processing_error']
    list_filter = ['provider', 'event_type']


@admin.register(NodeSubscription)
class NodeSubscriptionAdmin(ReadOnlyMirrorAdmin):
    """`node_subscriptions` - written by the FastAPI client, read-only here."""
    list_display = ['status', 'created_at', 'updated_at', 'user_id', 'subscription_id', 'node_id', 'hostname']
    list_filter = ['status', 'created_at']
    date_hierarchy = 'created_at'


@admin.register(SeatAddOn)
class SeatAddOnAdmin(ReadOnlyMirrorAdmin):
    """`seat_add_ons` - written by the FastAPI client, read-only here."""
    list_display = ['status', 'created_at', 'updated_at', 'user_id', 'subscription_id', 'quantity', 'unit_price']
    list_filter = ['status', 'created_at']
    date_hierarchy = 'created_at'


@admin.register(UserBillingProfile)
class UserBillingProfileAdmin(ReadOnlyMirrorAdmin):
    """`user_billing_profiles` - written by the FastAPI client, read-only here."""
    list_display = ['created_at', 'updated_at', 'user_id', 'billing_email', 'company_name', 'company_address', 'po_number']
    list_filter = ['created_at']
    search_fields = ['company_name']
    date_hierarchy = 'created_at'
