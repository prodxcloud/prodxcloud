import uuid
from django.db import models
from django.conf import settings
from django.utils import timezone


class NotificationChannel(models.Model):
    """
    Defines available communication channels and their specific configurations (e.g., SendGrid, Twilio).
    """
    CHANNEL_TYPES = [
        ('email', 'Email'),
        ('sms', 'SMS'),
        ('push', 'Push Notification'),
        ('in_app', 'In-App'),
        ('slack', 'Slack'),
        ('webhook', 'Webhook'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    type = models.CharField(max_length=50, choices=CHANNEL_TYPES)
    name = models.CharField(max_length=100, help_text="e.g., 'Transactional Email', 'Marketing SMS'")
    provider = models.CharField(max_length=50, help_text="e.g., 'sendgrid', 'aws_ses', 'twilio', 'firebase'")
    
    # Encrypted configuration (API keys, secrets, sender IDs)
    config = models.JSONField(default=dict, blank=True)
    
    priority = models.IntegerField(default=0, help_text="0 = default, higher numbers = higher priority")
    is_active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # AI and Reserved Extensions
    ai_generated_content_1 = models.JSONField(null=True, blank=True)
    ai_generated_content_2 = models.JSONField(null=True, blank=True)
    reserved_field_1 = models.JSONField(null=True, blank=True)

    class Meta:
        db_table = 'notification_channels'
        verbose_name = 'Notification Channel'
        verbose_name_plural = 'Notification Channels'

    def __str__(self):
        return f"{self.name} ({self.provider})"


class NotificationTemplate(models.Model):
    """
    Stores message templates (Jinja2/Mustache) for different channels and events.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    slug = models.CharField(max_length=100, help_text="e.g., 'welcome_user', 'reset_password'")
    channel_type = models.CharField(max_length=50, choices=NotificationChannel.CHANNEL_TYPES)
    
    name = models.CharField(max_length=255)
    description = models.TextField(null=True, blank=True)
    
    # specific field templates
    subject_template = models.TextField(null=True, blank=True, help_text="Only for email/push title")
    body_template = models.TextField(help_text="The main content template")
    
    # Default metadata (e.g., CTA links, action buttons structure)
    default_data = models.JSONField(default=dict, blank=True)
    
    version = models.CharField(max_length=20, default='1.0')
    is_active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # AI and Reserved Extensions
    ai_generated_content_1 = models.JSONField(null=True, blank=True)
    ai_generated_content_2 = models.JSONField(null=True, blank=True)
    reserved_field_1 = models.JSONField(null=True, blank=True)

    class Meta:
        db_table = 'notification_templates'
        verbose_name = 'Notification Template'
        verbose_name_plural = 'Notification Templates'
        unique_together = ('slug', 'channel_type', 'version')

    def __str__(self):
        return f"{self.slug} ({self.channel_type} v{self.version})"


class NotificationCategory(models.Model):
    """
    Notification Groups / Categories for preference management (e.g., "Marketing", "Security").
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, unique=True, help_text="e.g., 'security', 'marketing', 'system'")
    description = models.TextField(null=True, blank=True)
    is_default_enabled = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)

    # AI and Reserved Extensions
    ai_generated_content_1 = models.JSONField(null=True, blank=True)
    ai_generated_content_2 = models.JSONField(null=True, blank=True)
    reserved_field_1 = models.JSONField(null=True, blank=True)

    class Meta:
        db_table = 'notification_categories'
        verbose_name = 'Notification Category'
        verbose_name_plural = 'Notification Categories'

    def __str__(self):
        return self.name


class NotificationPreference(models.Model):
    """
    Granular control over what users receive and on which channels.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    username = models.CharField(max_length=255)
    organization = models.CharField(max_length=255, default='xcloud')
    
    category = models.ForeignKey(NotificationCategory, on_delete=models.CASCADE)
    channel_type = models.CharField(max_length=50, choices=NotificationChannel.CHANNEL_TYPES)
    
    enabled = models.BooleanField(default=True)
    
    updated_at = models.DateTimeField(auto_now=True)

    # AI and Reserved Extensions
    ai_generated_content_1 = models.JSONField(null=True, blank=True)
    ai_generated_content_2 = models.JSONField(null=True, blank=True)
    reserved_field_1 = models.JSONField(null=True, blank=True)

    class Meta:
        db_table = 'notification_preferences'
        verbose_name = 'Notification Preference'
        verbose_name_plural = 'Notification Preferences'
        unique_together = ('username', 'category', 'channel_type')

    def __str__(self):
        return f"{self.username} - {self.category.name} ({self.channel_type})"


class Notification(models.Model):
    """
    The Transactional Table. Represents a single notification request.
    """
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('queued', 'Queued'),
        ('sending', 'Sending'),
        ('sent', 'Sent'),
        ('delivered', 'Delivered'),
        ('failed', 'Failed'),
        ('bounced', 'Bounced'),
        ('read', 'Read'),
    ]

    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('normal', 'Normal'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Tenant / Scope
    tenant_id = models.CharField(max_length=255, null=True, blank=True)
    organization = models.CharField(max_length=255, default='xcloud')
    
    # Recipient
    username = models.CharField(max_length=255, null=True, blank=True, help_text="Nullable for system-wide broadcast")
    recipient = models.CharField(max_length=255, help_text="Email address, phone number, or push token")
    
    # Source / Trigger
    event_type = models.CharField(max_length=100, null=True, blank=True, help_text="e.g., 'api.trigger', 'system.alert'")
    entity_type = models.CharField(max_length=100, null=True, blank=True, help_text="e.g., 'order', 'user', 'invoice'")
    entity_id = models.CharField(max_length=255, null=True, blank=True)
    
    # Content details
    channel_type = models.CharField(max_length=50, choices=NotificationChannel.CHANNEL_TYPES)
    template = models.ForeignKey(NotificationTemplate, on_delete=models.SET_NULL, null=True, blank=True)
    title = models.CharField(max_length=512, null=True, blank=True)
    body = models.TextField(null=True, blank=True)
    data = models.JSONField(null=True, blank=True, help_text="Dynamic data used for rendering")
    
    # Dispatch Status
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='queued', db_index=True)
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='normal')
    
    # Reliability / Retries
    retry_count = models.IntegerField(default=0)
    max_retries = models.IntegerField(default=3)
    next_retry_at = models.DateTimeField(null=True, blank=True)
    
    # Scheduling
    scheduled_at = models.DateTimeField(null=True, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    sent_at = models.DateTimeField(null=True, blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    read_at = models.DateTimeField(null=True, blank=True)
    
    # Error Tracking
    error_code = models.CharField(max_length=100, null=True, blank=True)
    error_message = models.TextField(null=True, blank=True)

    # AI and Reserved Extensions
    ai_generated_content_1 = models.JSONField(null=True, blank=True)
    ai_generated_content_2 = models.JSONField(null=True, blank=True)
    reserved_field_1 = models.JSONField(null=True, blank=True)

    class Meta:
        db_table = 'notifications'
        verbose_name = 'Notification'
        verbose_name_plural = 'Notifications'
        indexes = [
            models.Index(fields=['username']),
            models.Index(fields=['status']),
            models.Index(fields=['created_at']),
            models.Index(fields=['tenant_id', 'organization']),
            models.Index(name='idx_next_retry', fields=['next_retry_at'], condition=models.Q(status='failed') | models.Q(status='queued')),
        ]

    def __str__(self):
        return f"{self.event_type or 'Notification'} to {self.recipient} ({self.status})"

# Queue System for Reliable Delivery
class NotificationOutbox(models.Model):
    """
    Durable outbox queue to guarantee notification delivery when brokers are unavailable.
    """

    STATUS_PENDING = 'PENDING'
    STATUS_PROCESSING = 'PROCESSING'
    STATUS_SENT = 'SENT'
    STATUS_FAILED = 'FAILED'
    STATUS_EXPIRED = 'EXPIRED'

    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending'),
        (STATUS_PROCESSING, 'Processing'),
        (STATUS_SENT, 'Sent'),
        (STATUS_FAILED, 'Failed'),
        (STATUS_EXPIRED, 'Expired'),
    ]

    PRIORITY_LOW = 0
    PRIORITY_MEDIUM = 1
    PRIORITY_HIGH = 2

    PRIORITY_CHOICES = [
        (PRIORITY_LOW, 'Low'),
        (PRIORITY_MEDIUM, 'Medium'),
        (PRIORITY_HIGH, 'High'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user_id = models.UUIDField()
    event_type = models.CharField(max_length=50)
    aggregate_id = models.CharField(max_length=100, null=True, blank=True)
    payload = models.JSONField()
    priority = models.SmallIntegerField(default=PRIORITY_MEDIUM, choices=PRIORITY_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING, db_index=True)
    retry_count = models.IntegerField(default=0)
    max_retries = models.IntegerField(default=5)
    scheduled_at = models.DateTimeField(default=timezone.now)
    processed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    last_error = models.TextField(null=True, blank=True)

     # Extended fields for future expansion
    extended_editable_field_1 = models.CharField(max_length=64, null=True, blank=True, default=None)
    extended_editable_field_2 = models.CharField(max_length=64, null=True, blank=True, default=None)
    extended_editable_field_3 = models.CharField(max_length=64, null=True, blank=True, default=None)
    extended_editable_field_4 = models.CharField(max_length=64, null=True, blank=True, default=None)
    extended_editable_field_5 = models.CharField(max_length=64, null=True, blank=True, default=None)
    
    extended_boolean_field_1 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_2 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_3 = models.BooleanField(null=True, blank=True, default=True)
    
    extended_json_field_1 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_2 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_3 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_4 = models.JSONField(null=True, blank=True, default=None)

    class Meta:
        db_table = 'notification_outbox'
        verbose_name = 'Notification Outbox'
        verbose_name_plural = 'Notification Outbox'
        indexes = [
            models.Index(
                name='idx_outbox_pending',
                fields=['status', 'scheduled_at'],
                condition=models.Q(status='PENDING'),
            ),
        ]

    def __str__(self):
        return f"{self.event_type} ({self.status})"


class NotificationEventLog(models.Model):
    """
    Detailed interactions (clicks, opens, webhook callbacks).
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    notification = models.ForeignKey(Notification, on_delete=models.CASCADE, related_name='events')
    event = models.CharField(max_length=50, help_text="e.g., 'queued', 'sent', 'delivered', 'opened', 'clicked', 'bounced'")
    provider_response = models.JSONField(null=True, blank=True, help_text="Raw response from SendGrid/Twilio")
    created_at = models.DateTimeField(auto_now_add=True)

    # AI and Reserved Extensions
    ai_generated_content_1 = models.JSONField(null=True, blank=True)
    ai_generated_content_2 = models.JSONField(null=True, blank=True)
    reserved_field_1 = models.JSONField(null=True, blank=True)

    class Meta:
        db_table = 'notification_events_log'
        verbose_name = 'Notification Event Log'
        verbose_name_plural = 'Notification Event Logs'

    def __str__(self):
        return f"{self.event} for {self.notification.id}"


class QueueMessage(models.Model):
    """
    Message queue for asynchronous processing, following SQS-like behavior.

    Example update for a worker:
    UPDATE queue_messages
    SET
      status = 'IN_FLIGHT',
      visibility_until = NOW() + INTERVAL '30 seconds',
      receive_count = receive_count + 1,
      locked_by = 'worker-1',
      locked_at = NOW()
    WHERE id = (
        SELECT id
        FROM queue_messages
        WHERE queue_name = 'email_queue'
          AND owner_user_id = 'user-uuid-123'
          AND status = 'AVAILABLE'
          AND (delay_until IS NULL OR delay_until <= NOW())
          AND (visibility_until IS NULL OR visibility_until <= NOW())
        ORDER BY created_at
        FOR UPDATE SKIP LOCKED
        LIMIT 1
    )
    RETURNING *;
    """
    id = models.BigAutoField(primary_key=True)

    # Queue identity & Ownership
    owner_user_id = models.CharField(max_length=255, null=True, blank=True, db_index=True, help_text="User who owns/managed this queue")
    queue_name = models.CharField(max_length=255)
    is_fifo = models.BooleanField(default=False)

    # Message body
    message_body = models.JSONField()

    # Deduplication (FIFO)
    deduplication_id = models.CharField(max_length=255, null=True, blank=True)
    group_id = models.CharField(max_length=255, null=True, blank=True)

    # State
    status = models.CharField(max_length=30, default='AVAILABLE')
    # AVAILABLE | IN_FLIGHT | DELAYED | DELETED | DEAD

    # Timing (core of SQS behavior)
    delay_until = models.DateTimeField(null=True, blank=True)
    visibility_until = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    # Retry / DLQ
    receive_count = models.IntegerField(default=0)
    max_receive_count = models.IntegerField(default=5)

    # Locking (for consumers)
    locked_by = models.CharField(max_length=255, null=True, blank=True)
    locked_at = models.DateTimeField(null=True, blank=True)

    # Extended fields for future expansion
    extended_editable_field_1 = models.CharField(max_length=64, null=True, blank=True, default=None)
    extended_editable_field_2 = models.CharField(max_length=64, null=True, blank=True, default=None)
    extended_editable_field_3 = models.CharField(max_length=64, null=True, blank=True, default=None)
    extended_editable_field_4 = models.CharField(max_length=64, null=True, blank=True, default=None)
    extended_editable_field_5 = models.CharField(max_length=64, null=True, blank=True, default=None)
    
    extended_boolean_field_1 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_2 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_3 = models.BooleanField(null=True, blank=True, default=True)
    
    extended_json_field_1 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_2 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_3 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_4 = models.JSONField(null=True, blank=True, default=None)

    class Meta:
        db_table = 'queue_messages'
        verbose_name = 'Queue Message'
        verbose_name_plural = 'Queue Messages'
        indexes = [
            models.Index(fields=['queue_name', 'status']),
            models.Index(fields=['owner_user_id', 'queue_name']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"{self.queue_name} ({self.owner_user_id}) - {self.id} ({self.status})"
