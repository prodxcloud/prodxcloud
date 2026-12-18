"""
Django ORM Model for AuditEventAck
===================================

This file contains the Django equivalent of the FastAPI SQLAlchemy model
for audit event acknowledgements.

INSTALLATION INSTRUCTIONS:
--------------------------

Option 1: Create New Audit App (Recommended)
---------------------------------------------
1. Create the app:
   cd admin/va_django_db_orm_admin
   python manage.py startapp audit

2. Add to INSTALLED_APPS in settings.py:
   INSTALLED_APPS = [
       # ... existing apps ...
       'apps.audit',
   ]

3. Copy the model below to: apps/audit/models.py

4. No migration needed (table already exists, use managed=False)


Option 2: Add to Existing App
------------------------------
Add the model below to any existing app's models.py file:
- apps/infrastructure/models.py
- apps/users/models.py
- etc.

"""

from django.db import models
import uuid


class AuditEventAck(models.Model):
    """
    Operator acknowledgement of a synthesised audit event.
    
    This model corresponds to the FastAPI SQLAlchemy model in:
    va_infinityai_ai/app/orm/audit.py
    
    The audit console synthesises events by UNION'ing 6 existing tables
    (request_logs, pipeline_history, infrastructure_workflowexecution,
    infrastructure_cloudoperation, notification_events_log,
    messaging_moderationlog) — no audit events table is created.
    
    This table records operator acknowledgements so they survive restarts
    and are visible across FastAPI workers.
    
    ``event_id`` is the string id returned by ``/api/v3/audit/events``.
    Because each event id is derived from its source table's row id
    (request_logs.id, pipeline_history.id, etc.), it's stable enough to
    key on even though the source row itself lives elsewhere. We do
    NOT add a FK — the source table varies by category.
    
    Note: This table is managed by SQLAlchemy via scripts/database/migration.py
    in the FastAPI application. Django uses managed=False to avoid conflicts.
    """
    
    # Primary Key (from UUIDPrimaryKeyMixin)
    id = models.UUIDField(
        primary_key=True, 
        default=uuid.uuid4, 
        editable=False,
        help_text="Unique identifier for this acknowledgement"
    )
    
    # Event Information
    event_id = models.CharField(
        max_length=255, 
        db_index=True,
        help_text="Event ID from /api/v3/audit/events (derived from source table row ID)"
    )
    
    # Acknowledgement Details
    acknowledged_by = models.CharField(
        max_length=255, 
        db_index=True,
        help_text="Username or identifier of the operator who acknowledged this event"
    )
    
    note = models.TextField(
        null=True, 
        blank=True,
        help_text="Optional note explaining the acknowledgement or action taken"
    )
    
    context = models.JSONField(
        null=True, 
        blank=True,
        help_text="Additional context data (severity, action, metadata, etc.)"
    )
    
    # Timestamps (from TimestampMixin)
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="When this acknowledgement was created"
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="When this acknowledgement was last updated"
    )
    
    class Meta:
        db_table = 'audit_event_acks'
        
        # IMPORTANT: managed=False means Django won't create/modify this table
        # The table is managed by SQLAlchemy in the FastAPI application
        managed = False
        
        # Composite index for fast lookup: "has this event been ack'd, by whom, when"
        indexes = [
            models.Index(
                fields=['event_id', 'acknowledged_by'], 
                name='ix_audit_event_acks_event_lookup'
            ),
        ]
        
        ordering = ['-created_at']
        verbose_name = 'Audit Event Acknowledgement'
        verbose_name_plural = 'Audit Event Acknowledgements'
    
    def __str__(self):
        return f"Ack by {self.acknowledged_by} for event {self.event_id}"
    
    def __repr__(self):
        return f"<AuditEventAck id={self.id} event_id={self.event_id} by={self.acknowledged_by}>"


# ============================================================================
# ADMIN INTERFACE (Optional)
# ============================================================================
# Add this to apps/audit/admin.py or the admin.py of whichever app you use

"""
from django.contrib import admin
from .models import AuditEventAck


@admin.register(AuditEventAck)
class AuditEventAckAdmin(admin.ModelAdmin):
    list_display = [
        'event_id', 
        'acknowledged_by', 
        'created_at', 
        'has_note',
        'has_context'
    ]
    list_filter = ['acknowledged_by', 'created_at']
    search_fields = ['event_id', 'acknowledged_by', 'note']
    readonly_fields = ['id', 'created_at', 'updated_at']
    date_hierarchy = 'created_at'
    
    def has_note(self, obj):
        return bool(obj.note)
    has_note.boolean = True
    has_note.short_description = 'Has Note'
    
    def has_context(self, obj):
        return bool(obj.context)
    has_context.boolean = True
    has_context.short_description = 'Has Context'
    
    fieldsets = (
        ('Event Information', {
            'fields': ('id', 'event_id')
        }),
        ('Acknowledgement Details', {
            'fields': ('acknowledged_by', 'note', 'context')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def has_add_permission(self, request):
        # Optional: Disable adding through admin if you want
        return True
    
    def has_delete_permission(self, request, obj=None):
        # Optional: Control delete permissions
        return request.user.is_superuser
"""


# ============================================================================
# USAGE EXAMPLES
# ============================================================================

"""
# Query acknowledgements
from apps.audit.models import AuditEventAck

# Get all acknowledgements for a specific event
acks = AuditEventAck.objects.filter(event_id='event-123')

# Get all acknowledgements by a specific user
user_acks = AuditEventAck.objects.filter(acknowledged_by='admin@vxcloud.io')

# Check if an event has been acknowledged
is_acknowledged = AuditEventAck.objects.filter(
    event_id='event-123'
).exists()

# Get the latest acknowledgement
latest_ack = AuditEventAck.objects.order_by('-created_at').first()

# Create a new acknowledgement
ack = AuditEventAck.objects.create(
    event_id='event-456',
    acknowledged_by='operator@vxcloud.io',
    note='Reviewed and approved. No action needed.',
    context={
        'severity': 'high',
        'action': 'approved',
        'reviewed_at': '2026-04-16T10:30:00Z',
        'metadata': {
            'source': 'pipeline_history',
            'pipeline_id': 'abc-123'
        }
    }
)

# Update an acknowledgement
ack.note = 'Updated note with additional information'
ack.context['follow_up'] = 'Scheduled for review next week'
ack.save()

# Get acknowledgements with notes
acks_with_notes = AuditEventAck.objects.exclude(note__isnull=True).exclude(note='')

# Get recent acknowledgements (last 7 days)
from django.utils import timezone
from datetime import timedelta

seven_days_ago = timezone.now() - timedelta(days=7)
recent_acks = AuditEventAck.objects.filter(created_at__gte=seven_days_ago)

# Count acknowledgements by user
from django.db.models import Count

ack_counts = AuditEventAck.objects.values('acknowledged_by').annotate(
    count=Count('id')
).order_by('-count')

# Get events acknowledged by multiple people
from django.db.models import Count

multi_ack_events = AuditEventAck.objects.values('event_id').annotate(
    ack_count=Count('id')
).filter(ack_count__gt=1)
"""


# ============================================================================
# FIELD MAPPING REFERENCE
# ============================================================================

"""
SQLAlchemy (FastAPI)              →  Django ORM
=====================================  =====================================
Base                              →  models.Model
UUIDPrimaryKeyMixin               →  id = UUIDField(primary_key=True)
TimestampMixin                    →  created_at, updated_at DateTimeFields
Column(String(255))               →  CharField(max_length=255)
Column(Text)                      →  TextField()
Column(JSONB)                     →  JSONField()
nullable=False                    →  null=False (default)
nullable=True                     →  null=True, blank=True
index=True                        →  db_index=True
Index("name", "col1", "col2")     →  models.Index(fields=[...], name="...")
__table_args__                    →  class Meta: indexes = [...]
__tablename__                     →  class Meta: db_table = '...'
"""
