from django.db import models
import uuid
from django.conf import settings


# ============================================================================
# ABSTRACT FIELD MIXINS
# These mirror the SQLAlchemy mixins in the FastAPI client
# (vxcloud_fastapiclient/app/orm/base.py). Keep them in sync: a column added
# to a mixin there exists in the shared Postgres DB and must be declared here
# for the Django admin to read or edit it.
# ============================================================================

class SEOFieldsMixin(models.Model):
    """Mirrors orm.base.SEOFieldsMixin."""
    seo = models.JSONField(blank=True, null=True)
    keywords = models.JSONField(blank=True, null=True)

    class Meta:
        abstract = True


class AIFieldsMixin(models.Model):
    """Mirrors orm.base.AIFieldsMixin."""
    ai_fields = models.JSONField(blank=True, null=True)

    class Meta:
        abstract = True


class QueryFieldsMixin(models.Model):
    """Mirrors orm.base.QueryFieldsMixin."""
    query_terms = models.JSONField(blank=True, null=True)
    inputs = models.JSONField(blank=True, null=True)
    search_keys = models.JSONField(blank=True, null=True)
    search_results = models.JSONField(blank=True, null=True)

    class Meta:
        abstract = True


class AIModelFieldsMixin(models.Model):
    """Mirrors orm.base.AIModelFieldsMixin."""
    ai_model_editable_field_1 = models.CharField(max_length=255, blank=True, null=True)
    ai_model_editable_field_2 = models.JSONField(blank=True, null=True)
    ai_model_editable_field_3 = models.JSONField(blank=True, null=True)
    ai_model_editable_field_4 = models.JSONField(blank=True, null=True)
    ai_model_editable_field_5 = models.CharField(max_length=255, blank=True, null=True)
    ai_model_editable_field_6 = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        abstract = True


class ExtendedFieldsLargeMixin(models.Model):
    """Mirrors orm.base.ExtendedFieldsLargeMixin (5 text, 5 boolean, 10 JSON)."""
    extended_editable_field_1 = models.CharField(max_length=255, blank=True, null=True)
    extended_editable_field_2 = models.CharField(max_length=255, blank=True, null=True)
    extended_editable_field_3 = models.CharField(max_length=255, blank=True, null=True)
    extended_editable_field_4 = models.CharField(max_length=255, blank=True, null=True)
    extended_editable_field_5 = models.CharField(max_length=255, blank=True, null=True)
    extended_boolean_field_1 = models.BooleanField(default=True, blank=True, null=True)
    extended_boolean_field_2 = models.BooleanField(default=True, blank=True, null=True)
    extended_boolean_field_3 = models.BooleanField(default=True, blank=True, null=True)
    extended_boolean_field_4 = models.BooleanField(default=True, blank=True, null=True)
    extended_boolean_field_5 = models.BooleanField(default=True, blank=True, null=True)
    extended_json_field_1 = models.JSONField(blank=True, null=True)
    extended_json_field_2 = models.JSONField(blank=True, null=True)
    extended_json_field_3 = models.JSONField(blank=True, null=True)
    extended_json_field_4 = models.JSONField(blank=True, null=True)
    extended_json_field_5 = models.JSONField(blank=True, null=True)
    extended_json_field_6 = models.JSONField(blank=True, null=True)
    extended_json_field_7 = models.JSONField(blank=True, null=True)
    extended_json_field_8 = models.JSONField(blank=True, null=True)
    extended_json_field_9 = models.JSONField(blank=True, null=True)
    extended_json_field_10 = models.JSONField(blank=True, null=True)

    class Meta:
        abstract = True


class Product(models.Model):
    """
    Billable product (maps to subscriptions_product).
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    short_description = models.CharField(max_length=300, blank=True)
    sku = models.CharField(max_length=100, blank=True)
    product_type = models.CharField(
        max_length=30,
        choices=[
            ('hosting', 'Hosting'),
            ('digital', 'Digital'),
            ('service', 'Service'),
            ('software', 'Software'),
            ('other', 'Other'),
        ],
        default='hosting',
    )
    category = models.CharField(max_length=100, blank=True)
    image = models.ImageField(upload_to='subscription_products/', blank=True, null=True)
    url = models.URLField(blank=True, null=True)
    features = models.JSONField(blank=True, null=True)
    seo = models.JSONField(blank=True, null=True)
    keywords = models.JSONField(blank=True, null=True)
    ai_fields = models.JSONField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    metadata = models.JSONField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'subscriptions_product'

    def __str__(self):
        return self.name


class ServiceAccount(models.Model):
    """
    Service account binding user to subscription ops (maps to subscriptions_serviceaccount).
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='service_accounts')
    name = models.CharField(max_length=255)
    is_active = models.BooleanField(default=True)
    seo = models.JSONField(blank=True, null=True)
    keywords = models.JSONField(blank=True, null=True)
    ai_fields = models.JSONField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'subscriptions_serviceaccount'

    def __str__(self):
        return f"{self.name} ({self.user.email})"


# ============================================================================
# BILLING TABLES (subscription_plans, subscriptions, billing)
# These use INTEGER (SERIAL) PKs and carry Stripe/PayPal catalog IDs.
# Created by: scripts/database/create_subscription_tables.py
# managed = False — Django does not create/alter these tables.
# ============================================================================

class BillingSubscriptionPlan(models.Model):
    """
    Subscription plan with Stripe/PayPal catalog IDs (SERIAL PK).
    Maps to the 'subscription_plans' table.
    """
    plan_name = models.CharField(max_length=100)
    plan_slug = models.CharField(max_length=100, unique=True)
    plan_type = models.CharField(max_length=50, default='', blank=True)
    description = models.TextField(blank=True, null=True)
    price_monthly = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    price_yearly = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    features = models.JSONField(default=list, blank=True)
    feature_set = models.TextField(default='', blank=True)
    max_users = models.IntegerField(default=1)
    max_nodes = models.IntegerField(default=0)
    trial_days = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)

    stripe_product_id = models.CharField(max_length=255, blank=True, null=True)
    stripe_price_id_monthly = models.CharField(max_length=255, blank=True, null=True)
    stripe_price_id_yearly = models.CharField(max_length=255, blank=True, null=True)

    paypal_product_id = models.CharField(max_length=255, blank=True, null=True)
    paypal_plan_id_monthly = models.CharField(max_length=255, blank=True, null=True)
    paypal_plan_id_yearly = models.CharField(max_length=255, blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        managed = False
        db_table = 'subscription_plans'
        verbose_name = 'Subscription Plan'
        verbose_name_plural = 'Subscription Plans'
        ordering = ['price_monthly']

    def __str__(self):
        return f"{self.plan_name} (${self.price_monthly}/mo)"


class BillingSubscription(models.Model):
    """
    Active subscription linking a user/tenant to a plan (SERIAL PK).
    Maps to the 'subscriptions' table.
    """
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('trial', 'Trial'),
        ('pending', 'Pending'),
        ('cancelled', 'Cancelled'),
        ('expired', 'Expired'),
        ('suspended', 'Suspended'),
        ('past_due', 'Past Due'),
    ]
    CYCLE_CHOICES = [
        ('monthly', 'Monthly'),
        ('yearly', 'Yearly'),
    ]

    user_id = models.IntegerField(null=True, blank=True)
    tenant_id = models.CharField(max_length=255, blank=True, null=True)
    plan = models.ForeignKey(
        BillingSubscriptionPlan, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='subscriptions_billing',
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    billing_cycle = models.CharField(max_length=20, choices=CYCLE_CHOICES, default='monthly')
    current_period_start = models.DateTimeField(null=True, blank=True)
    current_period_end = models.DateTimeField(null=True, blank=True)
    trial_end = models.DateTimeField(null=True, blank=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    payment_method = models.CharField(max_length=50, blank=True, null=True)
    cancel_at_period_end = models.BooleanField(default=False)
    stripe_subscription_id = models.CharField(max_length=255, blank=True, null=True)
    paypal_subscription_id = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        managed = False
        db_table = 'subscriptions'
        verbose_name = 'Subscription'
        verbose_name_plural = 'Subscriptions'

    def __str__(self):
        plan_name = self.plan.plan_name if self.plan else 'No plan'
        return f"User {self.user_id} - {plan_name} ({self.status})"


class BillingRecord(models.Model):
    """
    Billing/transaction record for a subscription (SERIAL PK).
    Maps to the 'billing' table.
    """
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
    ]

    subscription = models.ForeignKey(
        BillingSubscription, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='billing_records',
    )
    user_id = models.IntegerField(null=True, blank=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    currency = models.CharField(max_length=10, default='USD')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    payment_method = models.CharField(max_length=50, blank=True, null=True)
    transaction_id = models.CharField(max_length=100, blank=True, null=True)
    billing_date = models.DateTimeField(auto_now_add=True)
    description = models.TextField(blank=True, null=True)
    invoice_url = models.URLField(max_length=500, blank=True, null=True)
    provider_invoice_id = models.CharField(max_length=255, blank=True, null=True)
    paid_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        managed = False
        db_table = 'billing'
        verbose_name = 'Billing Record'
        verbose_name_plural = 'Billing Records'

    def __str__(self):
        return f"Billing #{self.pk} - ${self.amount} ({self.status})"


# ============================================================================
# ADVANCED SUBSCRIPTION TABLES (UUID PKs)
# subscriptions_subscriptionplan, subscriptions_usersubscription,
# subscriptions_subscriptiontransaction, subscriptions_invoiceplanning,
# subscriptions_invoice, subscriptions_payment
# ============================================================================

class AdvancedSubscriptionPlan(
    SEOFieldsMixin,
    AIFieldsMixin,
    QueryFieldsMixin,
    AIModelFieldsMixin,
    ExtendedFieldsLargeMixin,
):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255)
    desc = models.TextField(blank=True, null=True)
    price = models.DecimalField(max_digits=59, decimal_places=2, default=0)
    active = models.BooleanField(default=True)
    thumbnail = models.CharField(max_length=255, blank=True, null=True)
    tags = models.JSONField(blank=True, null=True)
    quantity = models.IntegerField(blank=True, null=True)
    provider_product_id = models.CharField(max_length=255, blank=True)
    provider_price_id = models.CharField(max_length=255, blank=True)
    metadata = models.JSONField(blank=True, null=True)

    # AI plan analysis
    ai_market_analysis = models.JSONField(blank=True, null=True)
    ai_pricing_recommendations = models.JSONField(blank=True, null=True)
    ai_feature_suggestions = models.JSONField(blank=True, null=True)
    ai_plan_acceptance_rate = models.DecimalField(
        max_digits=5, decimal_places=2, blank=True, null=True,
    )
    ai_plan_modification_details = models.JSONField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        managed = False
        db_table = 'subscriptions_subscriptionplan'
        verbose_name = 'Advanced Subscription Plan'
        verbose_name_plural = 'Advanced Subscription Plans'

    def __str__(self):
        return f"{self.name} (${self.price})"


class UserSubscription(
    SEOFieldsMixin,
    AIFieldsMixin,
    AIModelFieldsMixin,
    ExtendedFieldsLargeMixin,
):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user_id = models.BigIntegerField()
    plan = models.ForeignKey(
        AdvancedSubscriptionPlan, on_delete=models.CASCADE,
        related_name='user_subscriptions', db_column='plan_id',
    )
    status = models.CharField(max_length=20, default='trial')
    auto_renew = models.BooleanField(default=True)
    trial_end_date = models.DateTimeField(blank=True, null=True)
    current_period_start = models.DateTimeField()
    current_period_end = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        managed = False
        db_table = 'subscriptions_usersubscription'
        verbose_name = 'User Subscription'
        verbose_name_plural = 'User Subscriptions'

    def __str__(self):
        return f"User {self.user_id} - {self.plan.name} ({self.status})"


class SubscriptionTransaction(
    SEOFieldsMixin,
    AIFieldsMixin,
    QueryFieldsMixin,
    AIModelFieldsMixin,
    ExtendedFieldsLargeMixin,
):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user_id = models.BigIntegerField()
    plan = models.ForeignKey(
        AdvancedSubscriptionPlan, on_delete=models.CASCADE,
        related_name='transactions', db_column='plan_id',
    )
    status = models.CharField(max_length=20, default='pending')
    provider_transaction_id = models.CharField(max_length=255, blank=True, null=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=10, default='USD')
    ai_fraud_score = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    ai_risk_factors = models.JSONField(blank=True, null=True)
    ai_transaction_outcome_prediction = models.CharField(max_length=50, blank=True, null=True)
    ai_recommendation_action = models.CharField(max_length=50, blank=True, null=True)
    user_action_on_ai_recommendation = models.CharField(max_length=50, blank=True, null=True)
    ai_anomaly_detected = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        managed = False
        db_table = 'subscriptions_subscriptiontransaction'
        verbose_name = 'Subscription Transaction'
        verbose_name_plural = 'Subscription Transactions'

    def __str__(self):
        return f"Txn {self.pk} - User {self.user_id} - ${self.amount} ({self.status})"


class InvoicePlanning(SEOFieldsMixin, AIFieldsMixin):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    subscription = models.ForeignKey(
        UserSubscription, on_delete=models.CASCADE,
        related_name='planned_invoices', db_column='subscription_id',
    )
    plan = models.ForeignKey(
        AdvancedSubscriptionPlan, on_delete=models.CASCADE,
        related_name='planned_invoices', db_column='plan_id',
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default='USD')
    period_start = models.DateTimeField()
    period_end = models.DateTimeField()
    scheduled_for = models.DateTimeField()
    status = models.CharField(max_length=20, default='scheduled')
    metadata = models.JSONField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        managed = False
        db_table = 'subscriptions_invoiceplanning'
        verbose_name = 'Invoice Planning'
        verbose_name_plural = 'Invoice Plannings'

    def __str__(self):
        return f"Planned #{self.pk} - ${self.amount} ({self.status})"


class SubscriptionInvoice(SEOFieldsMixin, AIFieldsMixin):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    subscription = models.ForeignKey(
        UserSubscription, on_delete=models.CASCADE,
        related_name='invoices', db_column='subscription_id',
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default='USD')
    period_start = models.DateTimeField()
    period_end = models.DateTimeField()
    issued_at = models.DateTimeField()
    due_date = models.DateTimeField()
    status = models.CharField(max_length=20, default='issued')
    pdf_url = models.URLField(max_length=200, blank=True, null=True)
    provider_invoice_id = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'subscriptions_invoice'
        verbose_name = 'Subscription Invoice'
        verbose_name_plural = 'Subscription Invoices'

    def __str__(self):
        return f"Invoice #{self.pk} - ${self.amount} ({self.status})"


class UserPaymentMethod(models.Model):
    """
    Stored payment method (card, PayPal, crypto wallet) for a user.

    Table owned by the FastAPI client
    (vxcloud_fastapiclient/app/orm/subscriptions.py::UserPaymentMethod),
    so managed = False. Note `shipping_address` exists in Postgres but is not
    declared in the FastAPI ORM — it is mapped here because the DB is the
    source of truth.
    """
    id = models.CharField(max_length=36, primary_key=True)
    user_id = models.IntegerField()
    type = models.CharField(max_length=50)

    brand = models.CharField(max_length=50, blank=True, null=True)
    masked_number = models.CharField(max_length=100, blank=True, null=True)
    masked_email = models.CharField(max_length=100, blank=True, null=True)
    wallet_address = models.CharField(max_length=255, blank=True, null=True)
    crypto_type = models.CharField(max_length=50, blank=True, null=True)
    account_id = models.CharField(max_length=255, blank=True, null=True)
    expires = models.CharField(max_length=20, blank=True, null=True)

    is_default = models.BooleanField(default=False, blank=True, null=True)
    provider_payment_method_id = models.CharField(max_length=255, blank=True, null=True)
    billing_address = models.JSONField(blank=True, null=True)
    shipping_address = models.JSONField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        managed = False
        db_table = 'user_payment_methods'
        verbose_name = 'User Payment Method'
        verbose_name_plural = 'User Payment Methods'
        ordering = ['-created_at']

    def __str__(self):
        label = self.masked_number or self.masked_email or self.wallet_address or self.id
        return f"User {self.user_id} - {self.type} ({label})"


class SubscriptionPayment(SEOFieldsMixin, AIFieldsMixin):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    invoice = models.ForeignKey(
        SubscriptionInvoice, on_delete=models.CASCADE,
        related_name='payments', db_column='invoice_id',
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default='USD')
    provider_transaction_id = models.CharField(max_length=255)
    payment_method = models.CharField(max_length=50)
    status = models.CharField(max_length=20, default='pending')
    paid_at = models.DateTimeField(blank=True, null=True)
    failure_reason = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = 'subscriptions_payment'
        verbose_name = 'Subscription Payment'
        verbose_name_plural = 'Subscription Payments'

    def __str__(self):
        return f"Payment #{self.pk} - ${self.amount} ({self.status})"


# ============================================================================
# FASTAPI-OWNED ADVANCED BILLING TABLES (mirrors)
# ============================================================================
# The production billing stack lives on the FastAPI side. These tables are
# created by `app/services/billing/schema_migrations.py` and written by
# `advanced_billing_router.py`, `invoice_generator.py` and `lifecycle_service.py`:
#
#   billing_invoices / billing_invoice_lines   real invoices + line items
#   billing_refunds / billing_disputes         refund + dispute lifecycle
#   billing_dunning_events                     dunning / retry timeline
#   billing_quote_requests                     enterprise quote requests
#   billing_webhook_events                     Stripe/PayPal webhook journal
#   user_billing_profiles                      persistent Stripe Customer per user
#   node_subscriptions / seat_add_ons          per-node and per-seat charges
#   account_closure_requests                   account closure workflow
#
# All are `managed = False` - Django does not create/alter them, it mirrors them
# so the internal admin can audit billing. Note these are distinct from the
# older `subscriptions_*` and `subscription_plans`/`subscriptions`/`billing`
# tables already modelled above.
# ============================================================================


class AccountClosureRequest(models.Model):
    """Mirror of `account_closure_requests`."""
    id = models.CharField(primary_key=True, max_length=36)
    user_id = models.IntegerField()
    reason = models.TextField(blank=True, null=True)
    scheduled_for = models.DateTimeField(blank=True, null=True)
    status = models.CharField(max_length=30, blank=True, null=True)
    data_export_url = models.CharField(max_length=500, blank=True, null=True)
    final_invoice_id = models.CharField(max_length=36, blank=True, null=True)
    created_at = models.DateTimeField(blank=True, null=True)
    updated_at = models.DateTimeField(blank=True, null=True)
    completed_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'account_closure_requests'
        ordering = ['-created_at']
        verbose_name = "Account Closure Request"
        verbose_name_plural = "Account Closure Requests"

    def __str__(self):
        return f"{self.status}"


class BillingDispute(models.Model):
    """Mirror of `billing_disputes`."""
    id = models.CharField(primary_key=True, max_length=36)
    user_id = models.IntegerField()
    invoice_id = models.CharField(max_length=36, blank=True, null=True)
    provider = models.CharField(max_length=50)
    provider_dispute_id = models.CharField(unique=True, max_length=255, blank=True, null=True)
    transaction_id = models.CharField(max_length=255, blank=True, null=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    currency = models.CharField(max_length=10, blank=True, null=True)
    reason = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=40, blank=True, null=True)
    opened_at = models.DateTimeField(blank=True, null=True)
    due_by = models.DateTimeField(blank=True, null=True)
    resolved_at = models.DateTimeField(blank=True, null=True)
    metadata = models.JSONField(blank=True, null=True)
    created_at = models.DateTimeField(blank=True, null=True)
    updated_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'billing_disputes'
        ordering = ['-created_at']
        verbose_name = "Billing Dispute"
        verbose_name_plural = "Billing Disputes"

    def __str__(self):
        return f"{self.status}"


class BillingDunningEvent(models.Model):
    """Mirror of `billing_dunning_events`."""
    id = models.CharField(primary_key=True, max_length=36)
    user_id = models.IntegerField()
    subscription_id = models.IntegerField(blank=True, null=True)
    invoice_id = models.CharField(max_length=36, blank=True, null=True)
    attempt_number = models.IntegerField()
    kind = models.CharField(max_length=30)
    outcome = models.CharField(max_length=30, blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    attempted_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'billing_dunning_events'
        ordering = ['-id']
        verbose_name = "Billing Dunning Event"
        verbose_name_plural = "Billing Dunning Events"

    def __str__(self):
        return f"{self.kind}"


class BillingInvoice(models.Model):
    """Mirror of `billing_invoices`."""
    id = models.CharField(primary_key=True, max_length=36)
    user_id = models.IntegerField()
    subscription_id = models.IntegerField(blank=True, null=True)
    number = models.CharField(unique=True, max_length=40)
    status = models.CharField(max_length=20, blank=True, null=True)
    currency = models.CharField(max_length=10, blank=True, null=True)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    tax_amount = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    total = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    amount_paid = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    amount_due = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    period_start = models.DateTimeField(blank=True, null=True)
    period_end = models.DateTimeField(blank=True, null=True)
    issued_at = models.DateTimeField(blank=True, null=True)
    due_at = models.DateTimeField(blank=True, null=True)
    paid_at = models.DateTimeField(blank=True, null=True)
    provider = models.CharField(max_length=50, blank=True, null=True)
    provider_invoice_id = models.CharField(max_length=255, blank=True, null=True)
    po_number = models.CharField(max_length=100, blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    pdf_url = models.CharField(max_length=500, blank=True, null=True)
    metadata = models.JSONField(blank=True, null=True)
    created_at = models.DateTimeField(blank=True, null=True)
    updated_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'billing_invoices'
        ordering = ['-created_at']
        verbose_name = "Billing Invoice"
        verbose_name_plural = "Billing Invoices"

    def __str__(self):
        return f"{self.number}"


class BillingInvoiceLine(models.Model):
    """Mirror of `billing_invoice_lines`."""
    id = models.CharField(primary_key=True, max_length=36)
    invoice = models.ForeignKey('BillingInvoice', models.DO_NOTHING, related_name='billing_invoice_lines_invoice')
    kind = models.CharField(max_length=40)
    description = models.TextField()
    quantity = models.DecimalField(max_digits=12, decimal_places=4, blank=True, null=True)
    unit_amount = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    proration = models.BooleanField(blank=True, null=True)
    period_start = models.DateTimeField(blank=True, null=True)
    period_end = models.DateTimeField(blank=True, null=True)
    reference_type = models.CharField(max_length=50, blank=True, null=True)
    reference_id = models.CharField(max_length=100, blank=True, null=True)
    metadata = models.JSONField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'billing_invoice_lines'
        ordering = ['-id']
        verbose_name = "Billing Invoice Line"
        verbose_name_plural = "Billing Invoice Lines"

    def __str__(self):
        return f"{self.kind}"


class BillingQuoteRequest(models.Model):
    """Mirror of `billing_quote_requests`."""
    id = models.CharField(primary_key=True, max_length=36)
    user_id = models.IntegerField(blank=True, null=True)
    email = models.CharField(max_length=255)
    company = models.CharField(max_length=255, blank=True, null=True)
    full_name = models.CharField(max_length=255, blank=True, null=True)
    phone = models.CharField(max_length=50, blank=True, null=True)
    requested_plan = models.CharField(max_length=50, blank=True, null=True)
    seats_needed = models.IntegerField(blank=True, null=True)
    nodes_needed = models.IntegerField(blank=True, null=True)
    environments = models.IntegerField(blank=True, null=True)
    needs = models.JSONField(blank=True, null=True)
    status = models.CharField(max_length=30, blank=True, null=True)
    assigned_to = models.CharField(max_length=255, blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(blank=True, null=True)
    updated_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'billing_quote_requests'
        ordering = ['-created_at']
        verbose_name = "Billing Quote Request"
        verbose_name_plural = "Billing Quote Requests"

    def __str__(self):
        return f"{self.full_name}"


class BillingRefund(models.Model):
    """Mirror of `billing_refunds`."""
    user_id = models.IntegerField()
    billing_id = models.IntegerField(blank=True, null=True)
    original_transaction_id = models.CharField(max_length=512, blank=True, null=True)
    refund_id = models.CharField(max_length=255, blank=True, null=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    currency = models.CharField(max_length=10, blank=True, null=True)
    reason = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=50, blank=True, null=True)
    provider = models.CharField(max_length=50, blank=True, null=True)
    provider_refund_id = models.CharField(max_length=255, blank=True, null=True)
    error_message = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(blank=True, null=True)
    completed_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'billing_refunds'
        ordering = ['-created_at']
        verbose_name = "Billing Refund"
        verbose_name_plural = "Billing Refunds"

    def __str__(self):
        return f"{self.status}"


class BillingWebhookEvent(models.Model):
    """Mirror of `billing_webhook_events`."""
    id = models.CharField(primary_key=True, max_length=36)
    provider = models.CharField(max_length=50)
    event_type = models.CharField(max_length=100)
    provider_event_id = models.CharField(max_length=255, blank=True, null=True)
    signature_verified = models.BooleanField(blank=True, null=True)
    processed_at = models.DateTimeField(blank=True, null=True)
    processing_result = models.CharField(max_length=40, blank=True, null=True)
    processing_error = models.TextField(blank=True, null=True)
    raw_payload = models.JSONField(blank=True, null=True)
    received_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'billing_webhook_events'
        unique_together = (('provider', 'provider_event_id'),)
        ordering = ['-id']
        verbose_name = "Billing Webhook Event"
        verbose_name_plural = "Billing Webhook Events"

    def __str__(self):
        return f"{self.event_type}"


class NodeSubscription(models.Model):
    """Mirror of `node_subscriptions`."""
    id = models.CharField(primary_key=True, max_length=36)
    user_id = models.IntegerField()
    subscription_id = models.IntegerField(blank=True, null=True)
    node_id = models.CharField(max_length=100, blank=True, null=True)
    hostname = models.CharField(max_length=255, blank=True, null=True)
    tier = models.CharField(max_length=50)
    monthly_price = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, blank=True, null=True)
    current_period_start = models.DateTimeField(blank=True, null=True)
    current_period_end = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(blank=True, null=True)
    updated_at = models.DateTimeField(blank=True, null=True)
    cancelled_at = models.DateTimeField(blank=True, null=True)
    cancellation_reason = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'node_subscriptions'
        ordering = ['-created_at']
        verbose_name = "Node Subscription"
        verbose_name_plural = "Node Subscriptions"

    def __str__(self):
        return f"{self.status}"


class SeatAddOn(models.Model):
    """Mirror of `seat_add_ons`."""
    id = models.CharField(primary_key=True, max_length=36)
    user_id = models.IntegerField()
    subscription_id = models.IntegerField(blank=True, null=True)
    quantity = models.IntegerField()
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    current_period_start = models.DateTimeField(blank=True, null=True)
    current_period_end = models.DateTimeField(blank=True, null=True)
    status = models.CharField(max_length=20, blank=True, null=True)
    created_at = models.DateTimeField(blank=True, null=True)
    updated_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'seat_add_ons'
        ordering = ['-created_at']
        verbose_name = "Seat Add On"
        verbose_name_plural = "Seat Add Ons"

    def __str__(self):
        return f"{self.status}"


class UserBillingProfile(models.Model):
    """Mirror of `user_billing_profiles`."""
    user_id = models.IntegerField(primary_key=True)
    billing_email = models.CharField(max_length=255, blank=True, null=True)
    company_name = models.CharField(max_length=255, blank=True, null=True)
    company_address = models.JSONField(blank=True, null=True)
    po_number = models.CharField(max_length=100, blank=True, null=True)
    preferred_currency = models.CharField(max_length=10, blank=True, null=True)
    auto_send_invoices = models.BooleanField(blank=True, null=True)
    created_at = models.DateTimeField(blank=True, null=True)
    updated_at = models.DateTimeField(blank=True, null=True)
    stripe_customer_id = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'user_billing_profiles'
        ordering = ['-created_at']
        verbose_name = "User Billing Profile"
        verbose_name_plural = "User Billing Profiles"

    def __str__(self):
        return f"UserBillingProfile {self.pk}"
