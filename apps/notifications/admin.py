from django.contrib import admin
from .models import (
    NotificationChannel,
    NotificationTemplate,
    NotificationCategory,
    NotificationPreference,
    Notification,
    NotificationOutbox,
    NotificationEventLog,
    QueueMessage
)


class NotificationEventLogInline(admin.TabularInline):
    model = NotificationEventLog
    extra = 0
    fields = ('event', 'provider_response', 'created_at')
    readonly_fields = ('created_at',)
    ordering = ('-created_at',)


@admin.register(NotificationChannel)
class NotificationChannelAdmin(admin.ModelAdmin):
    list_display = ['name', 'type', 'provider', 'priority', 'is_active', 'created_at']
    list_filter = ['type', 'provider', 'is_active', 'created_at']
    search_fields = ['name', 'provider']
    ordering = ['-priority', 'name']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'type', 'provider', 'priority', 'is_active')
        }),
        ('Configuration', {
            'fields': ('config',),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ['created_at', 'updated_at']


@admin.register(NotificationTemplate)
class NotificationTemplateAdmin(admin.ModelAdmin):
    list_display = ['slug', 'name', 'channel_type', 'version', 'is_active', 'created_at']
    list_filter = ['channel_type', 'is_active', 'created_at']
    search_fields = ['name', 'slug', 'description']
    ordering = ['slug', 'version']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('slug', 'name', 'description', 'channel_type', 'version', 'is_active')
        }),
        ('Templates', {
            'fields': ('subject_template', 'body_template')
        }),
        ('Default Data', {
            'fields': ('default_data',),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ['created_at', 'updated_at']


@admin.register(NotificationCategory)
class NotificationCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'description', 'is_default_enabled', 'created_at']
    list_filter = ['is_default_enabled', 'created_at']
    search_fields = ['name', 'description']
    ordering = ['name']
    readonly_fields = ['created_at']


@admin.register(NotificationPreference)
class NotificationPreferenceAdmin(admin.ModelAdmin):
    list_display = ['username', 'category', 'channel_type', 'enabled', 'organization', 'updated_at']
    list_filter = ['category', 'channel_type', 'enabled', 'organization']
    search_fields = ['username', 'organization']
    ordering = ['username', 'category']
    readonly_fields = ['updated_at']
    
    fieldsets = (
        ('User Information', {
            'fields': ('username', 'organization')
        }),
        ('Preference', {
            'fields': ('category', 'channel_type', 'enabled')
        }),
        ('Timestamps', {
            'fields': ('updated_at',)
        }),
    )


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'recipient', 'event_type', 'channel_type', 
        'status', 'priority', 'retry_count', 'created_at'
    ]
    list_filter = [
        'status', 'priority', 'channel_type', 'event_type', 
        'created_at', 'organization'
    ]
    search_fields = ['recipient', 'username', 'title', 'body', 'error_code']
    readonly_fields = [
        'created_at', 'updated_at', 'sent_at', 
        'delivered_at', 'read_at', 'retry_count'
    ]
    raw_id_fields = ['template']
    inlines = [NotificationEventLogInline]
    
    fieldsets = (
        ('Recipient & Source', {
            'fields': ('username', 'recipient', 'organization', 'tenant_id')
        }),
        ('Trigger Info', {
            'fields': ('event_type', 'entity_type', 'entity_id')
        }),
        ('Content', {
            'fields': ('channel_type', 'template', 'title', 'body', 'data')
        }),
        ('Status & Delivery', {
            'fields': ('status', 'priority', 'scheduled_at')
        }),
        ('Reliability', {
            'fields': ('retry_count', 'max_retries', 'next_retry_at', 'error_code', 'error_message'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at', 'sent_at', 'delivered_at', 'read_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(NotificationOutbox)
class NotificationOutboxAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'user_id', 'event_type', 'status', 'priority', 'retry_count', 'scheduled_at', 'processed_at'
    ]
    list_filter = ['status', 'priority', 'event_type', 'scheduled_at', 'processed_at']
    search_fields = ['event_type', 'aggregate_id', 'user_id']
    readonly_fields = ['created_at']
    ordering = ['-scheduled_at']

    fieldsets = (
        ('Correlation', {
            'fields': ('user_id', 'event_type', 'aggregate_id')
        }),
        ('Payload', {
            'fields': ('payload',)
        }),
        ('State', {
            'fields': ('status', 'priority', 'retry_count', 'max_retries', 'scheduled_at', 'processed_at')
        }),
        ('Tracking', {
            'fields': ('created_at', 'last_error'),
            'classes': ('collapse',)
        }),
    )


@admin.register(NotificationEventLog)
class NotificationEventLogAdmin(admin.ModelAdmin):
    list_display = ['notification_id_short', 'event', 'created_at']
    list_filter = ['event', 'created_at']
    search_fields = ['notification__id', 'event']
    readonly_fields = ['created_at']
    raw_id_fields = ['notification']
    
    def notification_id_short(self, obj):
        return str(obj.notification.id)[:8]
    notification_id_short.short_description = 'Notification ID'


@admin.register(QueueMessage)
class QueueMessageAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'owner_user_id', 'queue_name', 'status', 'is_fifo', 
        'receive_count', 'created_at', 'locked_by', 'locked_at'
    ]
    list_filter = ['owner_user_id', 'queue_name', 'status', 'is_fifo', 'created_at']
    search_fields = ['owner_user_id', 'queue_name', 'locked_by', 'deduplication_id', 'group_id']
    readonly_fields = ['created_at']
    ordering = ['-created_at']

    fieldsets = (
        ('Queue Identity & Ownership', {
            'fields': ('owner_user_id', 'queue_name', 'is_fifo')
        }),
        ('Message Body', {
            'fields': ('message_body',)
        }),
        ('FIFO Settings', {
            'fields': ('deduplication_id', 'group_id')
        }),
        ('State & Timing', {
            'fields': ('status', 'delay_until', 'visibility_until', 'created_at')
        }),
        ('Retry Strategy', {
            'fields': ('receive_count', 'max_receive_count')
        }),
        ('Consumer Locking', {
            'fields': ('locked_by', 'locked_at')
        }),
        ('Extended Fields', {
            'fields': (
                'extended_editable_field_1', 'extended_editable_field_2', 
                'extended_editable_field_3', 'extended_editable_field_4', 
                'extended_editable_field_5', 'extended_boolean_field_1', 
                'extended_boolean_field_2', 'extended_boolean_field_3', 
                'extended_json_field_1', 'extended_json_field_2', 
                'extended_json_field_3', 'extended_json_field_4'
            ),
            'classes': ('collapse',)
        }),
    )
