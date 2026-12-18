import uuid

from django.conf import settings
from django.db import models
from django.utils import timezone


# ============================================================================
# MESSAGING MODELS - Real-time Chat System
# ============================================================================

class ChatRoom(models.Model):
    """
    Chat rooms for real-time communication between members.
    Supports different room types including public rooms, private groups,
    direct messages, and announcement channels.
    """
    ROOM_TYPE_CHOICES = [
        ('public', 'Public Room'),
        ('private', 'Private Group'),
        ('direct', 'Direct Message'),
        ('announcement', 'Announcement Channel'),
        ('support', 'Support Channel'),
        ('signals', 'Signals Room'),
    ]

    SUBSCRIPTION_LEVEL_CHOICES = [
        ('free', 'Free'),
        ('starter', 'Starter'),
        ('basic', 'Basic'),
        ('pro', 'Pro'),
        ('enterprise', 'Enterprise'),
        ('custom', 'Custom'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255, help_text="Name of the chat room")
    description = models.TextField(blank=True, null=True, help_text="Room description")
    room_type = models.CharField(max_length=20, choices=ROOM_TYPE_CHOICES, default='public')

    # Link to existing models
    organization = models.ForeignKey(
        'users.Organization',
        on_delete=models.CASCADE,
        related_name='chat_rooms',
        help_text="Organization that owns this room"
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='created_rooms',
        help_text="User who created this room"
    )

    # Subscription-based access control
    required_subscription_level = models.CharField(
        max_length=20,
        choices=SUBSCRIPTION_LEVEL_CHOICES,
        default='free',
        help_text="Minimum subscription level required to access this room"
    )

    # Room configuration
    max_participants = models.IntegerField(default=1000, help_text="Maximum number of participants")
    is_active = models.BooleanField(default=True)
    is_public = models.BooleanField(default=True, help_text="Whether room is discoverable")

    # Room features
    file_sharing_enabled = models.BooleanField(default=True)

    # Moderation settings
    moderated = models.BooleanField(default=False, help_text="Whether messages need approval")
    slow_mode_seconds = models.IntegerField(default=0, help_text="Minimum seconds between messages")

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_activity = models.DateTimeField(auto_now=True)

    # Extended fields
    extended_json_field_1 = models.JSONField(null=True, blank=True, default=dict)
    extended_json_field_2 = models.JSONField(null=True, blank=True, default=dict)

    # Infinity services compatibility field
    settings = models.JSONField(
        null=True,
        blank=True,
        default=dict,
        help_text="Room settings for infinity messaging services (notifications, permissions, etc.)"
    )

    class Meta:
        db_table = 'chat_rooms'
        verbose_name = 'Chat Room'
        verbose_name_plural = 'Chat Rooms'
        ordering = ['-last_activity']
        indexes = [
            models.Index(fields=['organization', 'room_type']),
            models.Index(fields=['is_active', 'is_public']),
        ]

    def __str__(self):
        return f"{self.name} ({self.get_room_type_display()})"

    def save(self, *args, **kwargs):
        # Update last_activity on save
        self.last_activity = timezone.now()
        super().save(*args, **kwargs)

    @property
    def participant_count(self):
        """Get current number of participants"""
        return self.participants.filter(is_banned=False).count()

    @property
    def is_full(self):
        """Check if room has reached maximum participants"""
        return self.participant_count >= self.max_participants

    def can_user_join(self, user):
        """Check if user can join this room"""
        if not self.is_active:
            return False, "Room is not active"
        if self.is_full:
            return False, "Room is full"
        if self.participants.filter(user=user, is_banned=True).exists():
            return False, "User is banned from this room"

        # Check subscription level
        try:
            from apps.subscriptions import services as subscription_services
            user_plan = subscription_services.get_user_current_plan(user)
            required_plans = ['free', 'starter', 'basic', 'pro', 'enterprise', 'custom']
            user_level = required_plans.index(user_plan) if user_plan in required_plans else 0
            required_level = required_plans.index(self.required_subscription_level)
            if user_level < required_level:
                return False, f"Requires {self.get_required_subscription_level_display()} subscription"
        except Exception:
            # If subscription service unavailable, fall back to permissive behavior
            pass

        return True, "OK"


class RoomParticipant(models.Model):
    """
    Represents user participation in chat rooms with roles and permissions.
    """
    ROLE_CHOICES = [
        ('admin', 'Administrator'),
        ('moderator', 'Moderator'),
        ('trader', 'Member'),
        ('observer', 'Observer'),
        ('vip', 'VIP'),
        ('member', 'Member'),  # Added for infinity services compatibility
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    room = models.ForeignKey(ChatRoom, on_delete=models.CASCADE, related_name='participants')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='room_participations')

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='member')

    # Participation status
    is_muted = models.BooleanField(default=False)
    is_banned = models.BooleanField(default=False)
    mute_until = models.DateTimeField(null=True, blank=True)

    can_mention_all = models.BooleanField(default=False)

    # Activity tracking
    joined_at = models.DateTimeField(auto_now_add=True)
    last_seen = models.DateTimeField(auto_now=True)
    message_count = models.IntegerField(default=0)

    # Notifications
    notifications_enabled = models.BooleanField(default=True)
    mention_notifications = models.BooleanField(default=True)

    # Infinity services compatibility field
    notification_settings = models.JSONField(
        null=True,
        blank=True,
        default=dict,
        help_text="Detailed notification settings for infinity messaging services"
    )

    class Meta:
        db_table = 'chat_room_participants'
        unique_together = ('room', 'user')
        verbose_name = 'Room Participant'
        verbose_name_plural = 'Room Participants'
        indexes = [
            models.Index(fields=['room', 'role']),
            models.Index(fields=['user', 'is_banned']),
        ]

    def __str__(self):
        return f"{self.user.email} in {self.room.name} ({self.get_role_display()})"

    def save(self, *args, **kwargs):
        # Update last_seen on save
        self.last_seen = timezone.now()
        super().save(*args, **kwargs)

    @property
    def can_moderate(self):
        """Check if participant has moderation permissions"""
        return self.role in ['admin', 'moderator']

    @property
    def is_vip(self):
        """Check if participant is VIP"""
        return self.role == 'vip'

    def can_perform_action(self, action):
        """Check if participant can perform a specific action"""
        permissions = {
            'admin': ['delete_messages', 'ban_users', 'mute_users', 'edit_room', 'manage_participants'],
            'moderator': ['delete_messages', 'mute_users', 'moderate_content'],
            'vip': ['mention_all', 'priority_messages'],
            'trader': ['send_messages'],
            'observer': ['read_messages']
        }
        return action in permissions.get(self.role, [])

    def mute(self, duration_minutes=None, muted_by=None):
        """Mute the participant"""
        self.is_muted = True
        if duration_minutes:
            self.mute_until = timezone.now() + timezone.timedelta(minutes=duration_minutes)
        self.save(update_fields=['is_muted', 'mute_until'])

        # Log the mute action
        if muted_by:
            ModerationLog.objects.create(
                action_type='user_mute',
                target_user=self.user,
                room=self.room,
                moderator=muted_by,
                reason=f"User muted for {duration_minutes} minutes" if duration_minutes else "User muted indefinitely",
                duration=timezone.timedelta(minutes=duration_minutes) if duration_minutes else None
            )

    def unmute(self, unmuted_by=None):
        """Unmute the participant"""
        self.is_muted = False
        self.mute_until = None
        self.save(update_fields=['is_muted', 'mute_until'])

        # Log the unmute action
        if unmuted_by:
            ModerationLog.objects.create(
                action_type='user_unmute',
                target_user=self.user,
                room=self.room,
                moderator=unmuted_by,
                reason="User unmuted"
            )


class Message(models.Model):
    """
    Chat messages with rich content support.
    """
    MESSAGE_TYPE_CHOICES = [
        ('text', 'Text Message'),
        ('image', 'Image'),
        ('file', 'File Attachment'),
        ('chart', 'Chart'),
        ('system', 'System Message'),
        ('gif', 'GIF'),
        ('emoji_reaction', 'Emoji Reaction'),
        ('typing', 'Typing Indicator'),  # Added for infinity services
        ('reaction', 'Reaction'),  # Added for infinity services
        ('edit', 'Edit'),  # Added for infinity services
        ('delete', 'Delete'),  # Added for infinity services
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    room = models.ForeignKey(ChatRoom, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='sent_messages')

    # Message content
    content = models.TextField(help_text="Message content")
    message_type = models.CharField(max_length=20, choices=MESSAGE_TYPE_CHOICES, default='text')

    # Message threading
    reply_to = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='replies'
    )
    thread_root = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='thread_messages'
    )

    price_data = models.JSONField(
        null=True,
        blank=True,
        help_text="Price information for alerts"
    )

    # Message status and metadata
    is_edited = models.BooleanField(default=False)
    is_deleted = models.BooleanField(default=False)
    is_pinned = models.BooleanField(default=False)
    is_system_message = models.BooleanField(default=False)

    # Moderation
    is_flagged = models.BooleanField(default=False)
    moderation_status = models.CharField(
        max_length=20,
        choices=[
            ('approved', 'Approved'),
            ('pending', 'Pending Review'),
            ('rejected', 'Rejected'),
            ('auto_approved', 'Auto Approved'),
        ],
        default='auto_approved'
    )

    # Mentions and notifications
    mentioned_users = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        through='MessageMention',
        related_name='mentioned_in_messages',
        blank=True
    )

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    edited_at = models.DateTimeField(null=True, blank=True)
    deleted_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Timestamp when message was soft deleted (for infinity services)"
    )

    # Analytics
    view_count = models.IntegerField(default=0)
    reaction_count = models.IntegerField(default=0)

    # Infinity services compatibility field
    metadata = models.JSONField(
        null=True,
        blank=True,
        default=dict,
        help_text="Additional message metadata for infinity services (file info, formatting, etc.)"
    )

    class Meta:
        db_table = 'messages'
        verbose_name = 'Message'
        verbose_name_plural = 'Messages'
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['room', 'created_at']),
            models.Index(fields=['sender', 'created_at']),
            models.Index(fields=['is_deleted', 'moderation_status']),
            models.Index(fields=['reply_to']),
            models.Index(fields=['deleted_at']),
        ]

    def __str__(self):
        content_preview = self.content[:50] + "..." if len(self.content) > 50 else self.content
        return f"{self.sender.email}: {content_preview}"

    def save(self, *args, **kwargs):
        # Set edited timestamp if content changed
        if self.pk and self.is_edited:
            self.edited_at = timezone.now()

        # Update thread root if this is a reply
        if self.reply_to and not self.thread_root:
            self.thread_root = self.reply_to.thread_root or self.reply_to

        super().save(*args, **kwargs)

        # Update room's last activity
        if self.room:
            self.room.last_activity = timezone.now()
            self.room.save(update_fields=['last_activity'])

    @property
    def thread_count(self):
        """Get number of replies in this thread"""
        if self.thread_root:
            return 0  # This is a reply, not a thread root
        return self.thread_messages.count()

    @property
    def is_thread_root(self):
        """Check if this message is a thread root"""
        return self.thread_messages.exists()

    def can_user_edit(self, user):
        """Check if user can edit this message"""
        if self.is_deleted or self.is_system_message:
            return False
        if self.sender == user:
            return True
        # Check if user is admin/moderator in the room
        participant = self.room.participants.filter(
            user=user,
            role__in=['admin', 'moderator']
        ).first()
        return participant is not None

    def can_user_delete(self, user):
        """Check if user can delete this message"""
        if self.is_deleted or self.is_system_message:
            return False
        if self.sender == user:
            return True
        # Check if user is admin/moderator in the room
        participant = self.room.participants.filter(
            user=user,
            role__in=['admin', 'moderator']
        ).first()
        return participant is not None

    def soft_delete(self, deleted_by=None):
        """Soft delete the message"""
        self.is_deleted = True
        self.deleted_at = timezone.now()
        self.content = "[Message deleted]"
        self.save(update_fields=['is_deleted', 'deleted_at', 'content'])

        # Log the deletion if moderator action
        if deleted_by and deleted_by != self.sender:
            ModerationLog.objects.create(
                action_type='message_delete',
                target_message=self,
                room=self.room,
                moderator=deleted_by,
                reason="Message deleted by moderator"
            )


class MessageMention(models.Model):
    """
    Tracks user mentions in messages for notifications.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    message = models.ForeignKey(Message, on_delete=models.CASCADE)
    mentioned_user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('message', 'mentioned_user')
        verbose_name = 'Message Mention'
        verbose_name_plural = 'Message Mentions'

    def __str__(self):
        return f"@{self.mentioned_user.email} mentioned in message {self.message.id}"


class MessageReaction(models.Model):
    """
    Emoji reactions to messages for enhanced user interaction.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    message = models.ForeignKey(Message, on_delete=models.CASCADE, related_name='reactions')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='message_reactions')
    emoji = models.CharField(max_length=10, help_text="Unicode emoji")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'message_reactions'
        unique_together = ('message', 'user', 'emoji')
        verbose_name = 'Message Reaction'
        verbose_name_plural = 'Message Reactions'
        indexes = [
            models.Index(fields=['message', 'emoji']),
        ]

    def __str__(self):
        return f"{self.user.email} reacted {self.emoji} to message {self.message.id}"


class MessageAttachment(models.Model):
    """
    File attachments for messages including images, documents, and charts.
    """
    ATTACHMENT_TYPE_CHOICES = [
        ('image', 'Image'),
        ('document', 'Document'),
        ('video', 'Video'),
        ('audio', 'Audio'),
        ('chart', 'Chart'),
        ('spreadsheet', 'Spreadsheet'),
        ('archive', 'Archive'),
        ('other', 'Other'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    message = models.ForeignKey(Message, on_delete=models.CASCADE, related_name='attachments')

    # File information
    file_name = models.CharField(max_length=255)
    original_file_name = models.CharField(max_length=255)
    file_size = models.BigIntegerField(help_text="File size in bytes")
    file_type = models.CharField(max_length=50)
    attachment_type = models.CharField(max_length=20, choices=ATTACHMENT_TYPE_CHOICES)

    # File storage
    file_url = models.URLField(help_text="URL to the stored file (S3, CDN, etc.)")
    thumbnail_url = models.URLField(null=True, blank=True, help_text="Thumbnail URL for images/videos")

    # Infinity services compatibility - add file_path and content_type
    file_path = models.CharField(
        max_length=500,
        null=True,
        blank=True,
        help_text="Path to stored file for infinity services"
    )
    content_type = models.CharField(
        max_length=100,
        null=True,
        blank=True,
        help_text="MIME content type"
    )

    # Chart-specific
    is_chart_image = models.BooleanField(default=False)
    chart_metadata = models.JSONField(null=True, blank=True, help_text="Chart-specific metadata")

    # Security and validation
    is_safe = models.BooleanField(default=True)
    virus_scan_status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending Scan'),
            ('clean', 'Clean'),
            ('infected', 'Infected'),
            ('error', 'Scan Error'),
        ],
        default='pending'
    )

    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'message_attachments'
        verbose_name = 'Message Attachment'
        verbose_name_plural = 'Message Attachments'
        ordering = ['uploaded_at']

    def __str__(self):
        return f"{self.original_file_name} ({self.get_attachment_type_display()})"


class UserPresence(models.Model):
    """
    Tracks user online presence and current activity.
    """
    STATUS_CHOICES = [
        ('online', 'Online'),
        ('away', 'Away'),
        ('busy', 'Busy'),
        ('invisible', 'Invisible'),
        ('offline', 'Offline'),
    ]

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, primary_key=True, related_name='presence')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='offline')

    # Current activity
    current_room = models.ForeignKey(
        ChatRoom,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='active_users'
    )
    status_message = models.CharField(max_length=200, blank=True, null=True)

    # Activity tracking
    last_activity = models.DateTimeField(auto_now=True)
    last_seen = models.DateTimeField(
        auto_now=True,
        help_text="Alias for last_activity for infinity services compatibility"
    )
    last_seen_ip = models.CharField(max_length=45, null=True, blank=True)
    device_info = models.JSONField(null=True, blank=True, help_text="Device and browser information")
    updated_at = models.DateTimeField(auto_now=True, help_text="For infinity services compatibility")

    current_portfolio_value = models.DecimalField(
        max_digits=20,
        decimal_places=8,
        null=True,
        blank=True
    )

    class Meta:
        db_table = 'user_presence'
        verbose_name = 'User Presence'
        verbose_name_plural = 'User Presences'

    def __str__(self):
        return f"{self.user.email} - {self.get_status_display()}"

    def is_online(self):
        """Check if user is considered online (last activity within 5 minutes)"""
        if self.status == 'offline':
            return False
        return (timezone.now() - self.last_activity).total_seconds() < 300  # 5 minutes

    def set_status(self, status):
        """Update user status"""
        self.status = status
        self.last_activity = timezone.now()
        self.save(update_fields=['status', 'last_activity'])

    def enter_room(self, room):
        """Set current room for user"""
        self.current_room = room
        self.last_activity = timezone.now()
        self.save(update_fields=['current_room', 'last_activity'])

    def leave_room(self):
        """Clear current room for user"""
        self.current_room = None
        self.last_activity = timezone.now()
        self.save(update_fields=['current_room', 'last_activity'])

    @property
    def display_status(self):
        """Get formatted display status"""
        if not self.is_online():
            return "Offline"
        return f"{self.get_status_display()}"


class TypingIndicator(models.Model):
    """
    Temporary model to track typing indicators for real-time updates.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    room = models.ForeignKey(ChatRoom, on_delete=models.CASCADE, related_name='typing_indicators')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    is_typing = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)
    started_at = models.DateTimeField(
        auto_now_add=True,
        help_text="For infinity services compatibility - when user started typing"
    )

    class Meta:
        db_table = 'typing_indicators'
        unique_together = ('room', 'user')
        verbose_name = 'Typing Indicator'
        verbose_name_plural = 'Typing Indicators'

    def __str__(self):
        status = "typing" if self.is_typing else "not typing"
        return f"{self.user.email} is {status} in {self.room.name}"

    def save(self, *args, **kwargs):
        # Auto-expire typing indicators after 10 seconds
        super().save(*args, **kwargs)

    def is_expired(self):
        """Check if typing indicator has expired (older than 10 seconds)"""
        return (timezone.now() - self.updated_at).total_seconds() > 10


class MessageDelivery(models.Model):
    """
    Track message delivery and read status per user for proper message delivery confirmation.
    Essential for time-sensitive communications where message confirmation is critical.
    Maps to infinity services 'message_read_receipts' table.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    message = models.ForeignKey(Message, on_delete=models.CASCADE, related_name='deliveries')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='message_deliveries')

    # Delivery tracking
    delivered_at = models.DateTimeField(null=True, blank=True)
    read_at = models.DateTimeField(null=True, blank=True)
    is_delivered = models.BooleanField(default=False)
    is_read = models.BooleanField(default=False)

    # Additional tracking
    delivery_method = models.CharField(
        max_length=20,
        choices=[
            ('websocket', 'WebSocket'),
            ('push', 'Push Notification'),
            ('email', 'Email'),
            ('sms', 'SMS'),
        ],
        default='websocket'
    )
    read_receipt_requested = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'message_read_receipts'
        unique_together = ('message', 'user')
        verbose_name = 'Message Delivery'
        verbose_name_plural = 'Message Deliveries'
        indexes = [
            models.Index(fields=['message', 'is_delivered']),
            models.Index(fields=['user', 'is_read']),
            models.Index(fields=['delivered_at']),
        ]

    def __str__(self):
        status = "read" if self.is_read else "delivered" if self.is_delivered else "pending"
        return f"Message {self.message.id} to {self.user.email} - {status}"

    def mark_delivered(self):
        """Mark message as delivered"""
        if not self.is_delivered:
            self.is_delivered = True
            self.delivered_at = timezone.now()
            self.save(update_fields=['is_delivered', 'delivered_at'])

    def mark_read(self):
        """Mark message as read"""
        if not self.is_read:
            self.is_read = True
            self.read_at = timezone.now()
            if not self.is_delivered:
                self.mark_delivered()
            self.save(update_fields=['is_read', 'read_at'])


class RoomInvitation(models.Model):
    """
    Manage room invitations for private rooms and exclusive groups.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    room = models.ForeignKey(ChatRoom, on_delete=models.CASCADE, related_name='invitations')
    invited_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='sent_invitations')
    invited_user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='received_invitations')

    # Invitation details
    status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending'),
            ('accepted', 'Accepted'),
            ('declined', 'Declined'),
            ('expired', 'Expired'),
            ('revoked', 'Revoked')
        ],
        default='pending'
    )

    message = models.TextField(blank=True, null=True, help_text="Optional invitation message")
    expires_at = models.DateTimeField(help_text="When this invitation expires")

    # Role assignment
    invited_role = models.CharField(
        max_length=20,
        choices=RoomParticipant.ROLE_CHOICES,
        default='member'
    )

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    responded_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ('room', 'invited_user')
        verbose_name = 'Room Invitation'
        verbose_name_plural = 'Room Invitations'
        indexes = [
            models.Index(fields=['invited_user', 'status']),
            models.Index(fields=['expires_at']),
        ]

    def __str__(self):
        return f"Invitation to {self.room.name} for {self.invited_user.email} ({self.status})"

    def is_expired(self):
        """Check if invitation has expired"""
        return timezone.now() > self.expires_at

    def accept(self):
        """Accept the invitation"""
        if self.status == 'pending' and not self.is_expired():
            self.status = 'accepted'
            self.responded_at = timezone.now()
            self.save()

            # Create room participant
            RoomParticipant.objects.get_or_create(
                room=self.room,
                user=self.invited_user,
                defaults={'role': self.invited_role}
            )
            return True
        return False

    def decline(self):
        """Decline the invitation"""
        if self.status == 'pending':
            self.status = 'declined'
            self.responded_at = timezone.now()
            self.save()
            return True
        return False


class RoomSettings(models.Model):
    """
    User-specific room settings and preferences.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='room_settings')
    room = models.ForeignKey(ChatRoom, on_delete=models.CASCADE, related_name='user_settings')

    # Notification preferences
    notifications_enabled = models.BooleanField(default=True)
    sound_enabled = models.BooleanField(default=True)
    desktop_notifications = models.BooleanField(default=True)
    email_notifications = models.BooleanField(default=False)
    push_notifications = models.BooleanField(default=True)

    # Alert preferences
    keyword_alerts = models.JSONField(
        default=list,
        help_text="Keywords that trigger alerts for this user"
    )
    price_alert_threshold = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Price change threshold for alerts"
    )

    # Display preferences
    custom_theme = models.JSONField(null=True, blank=True, help_text="User's custom theme settings")
    message_display_mode = models.CharField(
        max_length=20,
        choices=[
            ('standard', 'Standard'),
            ('compact', 'Compact'),
            ('detailed', 'Detailed')
        ],
        default='standard'
    )

    # Privacy settings
    show_read_receipts = models.BooleanField(default=True)
    show_typing_indicator = models.BooleanField(default=True)
    show_online_status = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('user', 'room')
        verbose_name = 'Room Settings'
        verbose_name_plural = 'Room Settings'

    def __str__(self):
        return f"{self.user.email} settings for {self.room.name}"


class MessageArchive(models.Model):
    """
    Archive old messages for performance optimization while maintaining history.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    original_message_id = models.UUIDField(db_index=True)
    room = models.ForeignKey(ChatRoom, on_delete=models.CASCADE, related_name='archived_messages')
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='archived_sent_messages')

    # Archived message content
    content = models.TextField()
    message_type = models.CharField(max_length=20)
    price_data = models.JSONField(null=True, blank=True)

    # Original timestamps
    original_created_at = models.DateTimeField()
    original_updated_at = models.DateTimeField()

    # Archive metadata
    archived_at = models.DateTimeField(auto_now_add=True)
    archived_reason = models.CharField(
        max_length=50,
        choices=[
            ('age', 'Message Age'),
            ('storage', 'Storage Optimization'),
            ('compliance', 'Compliance Requirements'),
            ('manual', 'Manual Archive')
        ],
        default='age'
    )

    class Meta:
        verbose_name = 'Message Archive'
        verbose_name_plural = 'Message Archives'
        ordering = ['-original_created_at']
        indexes = [
            models.Index(fields=['room', 'original_created_at']),
            models.Index(fields=['original_message_id']),
        ]

    def __str__(self):
        return f"Archived message {self.original_message_id} from {self.room.name}"


class UserRateLimit(models.Model):
    """
    Track user message rates for anti-spam and rate limiting.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='rate_limits')
    room = models.ForeignKey(ChatRoom, on_delete=models.CASCADE, related_name='user_rate_limits')

    # Rate limiting data
    message_count = models.IntegerField(default=0)
    window_start = models.DateTimeField(default=timezone.now)
    window_duration_minutes = models.IntegerField(default=60)  # 1 hour window

    # Status
    is_rate_limited = models.BooleanField(default=False)
    rate_limit_until = models.DateTimeField(null=True, blank=True)

    # Violation tracking
    violation_count = models.IntegerField(default=0)
    last_violation = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('user', 'room')
        verbose_name = 'User Rate Limit'
        verbose_name_plural = 'User Rate Limits'

    def __str__(self):
        return f"Rate limit for {self.user.email} in {self.room.name}"

    def is_window_expired(self):
        """Check if the current rate limiting window has expired"""
        window_end = self.window_start + timezone.timedelta(minutes=self.window_duration_minutes)
        return timezone.now() > window_end

    def reset_window(self):
        """Reset the rate limiting window"""
        self.window_start = timezone.now()
        self.message_count = 0
        self.save(update_fields=['window_start', 'message_count'])

    def increment_count(self):
        """Increment message count for this window"""
        if self.is_window_expired():
            self.reset_window()

        self.message_count += 1
        self.save(update_fields=['message_count'])


class ScheduledMessage(models.Model):
    """
    Schedule messages for future delivery - useful for market announcements and alerts.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    room = models.ForeignKey(ChatRoom, on_delete=models.CASCADE, related_name='scheduled_messages')
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='scheduled_messages')

    # Message content
    content = models.TextField()
    message_type = models.CharField(
        max_length=20,
        choices=Message.MESSAGE_TYPE_CHOICES,
        default='text'
    )

    # Scheduling
    scheduled_for = models.DateTimeField()
    timezone_name = models.CharField(max_length=50, default='UTC')

    # Status
    is_sent = models.BooleanField(default=False)
    sent_at = models.DateTimeField(null=True, blank=True)
    sent_message = models.ForeignKey(
        Message,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='scheduled_source'
    )

    # Recurrence
    is_recurring = models.BooleanField(default=False)
    recurrence_pattern = models.JSONField(
        null=True,
        blank=True,
        help_text="Recurrence pattern (daily, weekly, monthly, etc.)"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Scheduled Message'
        verbose_name_plural = 'Scheduled Messages'
        ordering = ['scheduled_for']
        indexes = [
            models.Index(fields=['scheduled_for', 'is_sent']),
            models.Index(fields=['room', 'sender']),
        ]

    def __str__(self):
        return f"Scheduled message for {self.room.name} at {self.scheduled_for}"

    def is_due(self):
        """Check if the message is due for sending"""
        return timezone.now() >= self.scheduled_for and not self.is_sent


class ModerationLog(models.Model):
    """
    Track moderation actions for audit and compliance.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    # Action details
    action_type = models.CharField(
        max_length=20,
        choices=[
            ('message_delete', 'Message Deleted'),
            ('message_edit', 'Message Edited'),
            ('user_mute', 'User Muted'),
            ('user_unmute', 'User Unmuted'),
            ('user_ban', 'User Banned'),
            ('user_unban', 'User Unbanned'),
            ('user_kick', 'User Kicked'),
            ('message_flag', 'Message Flagged'),
            ('message_approve', 'Message Approved'),
            ('message_reject', 'Message Rejected')
        ]
    )

    # Targets
    target_message = models.ForeignKey(
        Message,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='moderation_logs'
    )
    target_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='moderation_targets'
    )
    room = models.ForeignKey(ChatRoom, on_delete=models.CASCADE, related_name='moderation_logs')

    # Moderator
    moderator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='moderation_actions'
    )

    # Details
    reason = models.TextField()
    additional_data = models.JSONField(null=True, blank=True)
    duration = models.DurationField(null=True, blank=True, help_text="Duration for temporary actions")

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Moderation Log'
        verbose_name_plural = 'Moderation Logs'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['room', 'action_type']),
            models.Index(fields=['moderator', 'created_at']),
            models.Index(fields=['target_user']),
        ]

    def __str__(self):
        return f"{self.action_type} by {self.moderator.email} in {self.room.name}"


class WebSocketConnection(models.Model):
    """
    Track active WebSocket connections for real-time features.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='websocket_connections')
    connection_id = models.CharField(max_length=255, unique=True)

    # Connection details
    room = models.ForeignKey(
        ChatRoom,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='websocket_connections'
    )
    device_info = models.JSONField(null=True, blank=True)
    ip_address = models.CharField(max_length=45, null=True, blank=True)

    # Status tracking
    is_active = models.BooleanField(default=True)
    connected_at = models.DateTimeField(auto_now_add=True)
    last_ping = models.DateTimeField(auto_now=True)
    disconnected_at = models.DateTimeField(null=True, blank=True)

    # Connection metadata
    user_agent = models.TextField(null=True, blank=True)
    connection_type = models.CharField(
        max_length=20,
        choices=[
            ('web', 'Web Browser'),
            ('mobile', 'Mobile App'),
            ('desktop', 'Desktop App'),
            ('api', 'API Client')
        ],
        default='web'
    )

    class Meta:
        verbose_name = 'WebSocket Connection'
        verbose_name_plural = 'WebSocket Connections'
        ordering = ['-last_ping']
        indexes = [
            models.Index(fields=['user', 'is_active']),
            models.Index(fields=['room', 'is_active']),
            models.Index(fields=['last_ping']),
        ]

    def __str__(self):
        return f"Connection {self.connection_id} for {self.user.email}"

    def is_stale(self, timeout_minutes=5):
        """Check if connection is stale (no ping for specified minutes)"""
        timeout = timezone.timedelta(minutes=timeout_minutes)
        return timezone.now() - self.last_ping > timeout

    def disconnect(self):
        """Mark connection as disconnected"""
        self.is_active = False
        self.disconnected_at = timezone.now()
        self.save(update_fields=['is_active', 'disconnected_at'])


class MessageEncryption(models.Model):
    """
    Handle message encryption for sensitive data.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    message = models.OneToOneField(Message, on_delete=models.CASCADE, related_name='encryption')

    # Encryption details
    encryption_algorithm = models.CharField(
        max_length=50,
        choices=[
            ('aes256', 'AES-256'),
            ('rsa2048', 'RSA-2048'),
            ('chacha20', 'ChaCha20'),
        ],
        default='aes256'
    )

    # Key management
    key_id = models.CharField(max_length=255, help_text="Reference to encryption key")
    iv = models.CharField(max_length=255, null=True, blank=True, help_text="Initialization vector")

    # Metadata
    encrypted_at = models.DateTimeField(auto_now_add=True)
    is_end_to_end = models.BooleanField(default=False)

    class Meta:
        verbose_name = 'Message Encryption'
        verbose_name_plural = 'Message Encryptions'

    def __str__(self):
        return f"Encryption for message {self.message.id}"


class VoiceMessage(models.Model):
    """
    Support for voice messages in chats.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    message = models.OneToOneField(Message, on_delete=models.CASCADE, related_name='voice_message')

    # Audio file details
    audio_url = models.URLField(help_text="URL to the audio file")
    duration_seconds = models.IntegerField(help_text="Duration in seconds")
    file_size = models.BigIntegerField(help_text="File size in bytes")
    audio_format = models.CharField(
        max_length=10,
        choices=[
            ('mp3', 'MP3'),
            ('wav', 'WAV'),
            ('ogg', 'OGG'),
            ('m4a', 'M4A')
        ],
        default='mp3'
    )

    # Processing status
    transcription = models.TextField(null=True, blank=True, help_text="Auto-generated transcription")
    is_transcribed = models.BooleanField(default=False)
    processing_status = models.CharField(
        max_length=20,
        choices=[
            ('uploading', 'Uploading'),
            ('processing', 'Processing'),
            ('ready', 'Ready'),
            ('error', 'Error')
        ],
        default='uploading'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Voice Message'
        verbose_name_plural = 'Voice Messages'

    def __str__(self):
        return f"Voice message {self.duration_seconds}s for message {self.message.id}"


class MessagePriority(models.Model):
    """
    Message priority levels for urgent alerts.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    message = models.OneToOneField(Message, on_delete=models.CASCADE, related_name='priority')

    priority_level = models.CharField(
        max_length=20,
        choices=[
            ('low', 'Low Priority'),
            ('normal', 'Normal Priority'),
            ('high', 'High Priority'),
            ('urgent', 'Urgent'),
            ('critical', 'Critical Alert')
        ],
        default='normal'
    )

    # Escalation settings
    auto_escalate = models.BooleanField(default=False)
    escalate_after_minutes = models.IntegerField(null=True, blank=True)
    escalated_at = models.DateTimeField(null=True, blank=True)

    # Delivery preferences
    requires_acknowledgment = models.BooleanField(default=False)
    send_push_notification = models.BooleanField(default=True)
    send_email_notification = models.BooleanField(default=False)
    send_sms_notification = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Message Priority'
        verbose_name_plural = 'Message Priorities'

    def __str__(self):
        return f"{self.priority_level} priority for message {self.message.id}"


class MessageAnalytics(models.Model):
    """
    Track message analytics for insights and improvements.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    room = models.ForeignKey(ChatRoom, on_delete=models.CASCADE, related_name='analytics')
    date = models.DateField(default=timezone.now)

    # Message statistics
    total_messages = models.IntegerField(default=0)
    text_messages = models.IntegerField(default=0)
    image_messages = models.IntegerField(default=0)
    file_messages = models.IntegerField(default=0)

    # User activity
    active_users = models.IntegerField(default=0)
    new_participants = models.IntegerField(default=0)
    total_participants = models.IntegerField(default=0)

    # Engagement metrics
    total_reactions = models.IntegerField(default=0)
    total_replies = models.IntegerField(default=0)
    average_response_time = models.FloatField(null=True, blank=True, help_text="Average response time in minutes")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('room', 'date')
        verbose_name = 'Message Analytics'
        verbose_name_plural = 'Message Analytics'
        ordering = ['-date']

    def __str__(self):
        return f"Analytics for {self.room.name} on {self.date}"


class MessageTemplate(models.Model):
    """
    Pre-defined message templates for quick communications.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(
        'users.Organization',
        on_delete=models.CASCADE,
        related_name='message_templates'
    )
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='created_templates')

    # Template details
    name = models.CharField(max_length=100, help_text="Template name")
    description = models.TextField(blank=True, null=True)
    content = models.TextField(help_text="Template content with placeholders")

    # Template configuration
    template_type = models.CharField(
        max_length=20,
        choices=[
            ('signal', 'Signal'),
            ('alert', 'Alert'),
            ('analysis', 'Analysis'),
            ('announcement', 'Announcement'),
            ('welcome', 'Welcome Message'),
            ('custom', 'Custom')
        ],
        default='custom'
    )

    # Variables and placeholders
    variables = models.JSONField(
        default=list,
        help_text="List of variables that can be replaced in the template"
    )

    # Usage and permissions
    usage_count = models.IntegerField(default=0)
    is_public = models.BooleanField(default=False, help_text="Available to all org members")
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Message Template'
        verbose_name_plural = 'Message Templates'
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.get_template_type_display()})"

    def render(self, **kwargs):
        """Render template with provided variables"""
        content = self.content
        for key, value in kwargs.items():
            placeholder = f"{{{key}}}"
            content = content.replace(placeholder, str(value))
        return content


class RoomBookmark(models.Model):
    """
    Allow users to bookmark important messages for quick access.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='bookmarks')
    message = models.ForeignKey(Message, on_delete=models.CASCADE, related_name='bookmarks')

    # Bookmark metadata
    note = models.TextField(blank=True, null=True, help_text="Personal note about this bookmark")
    tags = models.JSONField(default=list, help_text="User-defined tags for organization")

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'message')
        verbose_name = 'Room Bookmark'
        verbose_name_plural = 'Room Bookmarks'
        ordering = ['-created_at']

    def __str__(self):
        return f"Bookmark by {self.user.email} for message {self.message.id}"


# ============================================================================
# FASTAPI-OWNED MESSAGING TABLES (mirrors)
# ============================================================================
# The tables below are created and written by the FastAPI client, not Django:
#
#   messaging_call, messaging_callparticipant   vxcloud_fastapiclient/app/data/
#   messaging_call_recording,                     migrations/006_call_intelligence.sql
#   messaging_call_transcript                     + app/services/messaging/calls.py
#                                                 + .../call_intelligence.py
#   messaging_poll, messaging_pollvote,         app/services/messaging/
#   messaging_accessrequest, messaging_messageack messaging_services_router.py
#   messaging_guestinvitation                   app/orm/messaging.py (GuestInvitation)
#   messaging_outbox                            FastAPI outbox writer
#
# All are `managed = False`: Django mirrors them so the internal admin can read
# call intelligence, poll results, guest invitations and delivery acks without
# duplicating the schema. Do not rename db_table values or field names - the two
# stacks must agree. Regenerate with `manage.py inspectdb <table>` when the
# FastAPI side changes.
# ============================================================================


class AccessRequest(models.Model):
    """Mirror of `messaging_accessrequest`."""
    id = models.UUIDField(primary_key=True)
    room_id = models.UUIDField()
    user_id = models.BigIntegerField()
    message = models.TextField(blank=True, null=True)
    status = models.TextField()
    decided_by = models.BigIntegerField(blank=True, null=True)
    decided_at = models.DateTimeField(blank=True, null=True)
    decision_note = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'messaging_accessrequest'
        unique_together = (('room_id', 'user_id'),)
        ordering = ['-created_at']
        verbose_name = "Access Request"
        verbose_name_plural = "Access Requests"

    def __str__(self):
        return f"{self.status}"


class Call(models.Model):
    """Mirror of `messaging_call`."""
    id = models.UUIDField(primary_key=True)
    room_id = models.UUIDField()
    initiator_id = models.BigIntegerField(blank=True, null=True)
    mode = models.TextField()
    status = models.TextField()
    started_at = models.DateTimeField()
    answered_at = models.DateTimeField(blank=True, null=True)
    ended_at = models.DateTimeField(blank=True, null=True)
    duration_seconds = models.IntegerField()
    end_reason = models.TextField(blank=True, null=True)
    peak_participants = models.IntegerField()
    metadata = models.JSONField(blank=True, null=True)
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'messaging_call'
        ordering = ['-created_at']
        verbose_name = "Call"
        verbose_name_plural = "Calls"

    def __str__(self):
        return f"{self.status}"


class CallParticipant(models.Model):
    """Mirror of `messaging_callparticipant`."""
    id = models.UUIDField(primary_key=True)
    call_id = models.UUIDField()
    user_id = models.BigIntegerField()
    invited_at = models.DateTimeField(blank=True, null=True)
    joined_at = models.DateTimeField(blank=True, null=True)
    left_at = models.DateTimeField(blank=True, null=True)
    duration_seconds = models.IntegerField()
    outcome = models.TextField(blank=True, null=True)
    device = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'messaging_callparticipant'
        unique_together = (('call_id', 'user_id'),)
        ordering = ['-id']
        verbose_name = "Call Participant"
        verbose_name_plural = "Call Participants"

    def __str__(self):
        return f"CallParticipant {self.pk}"


class CallRecording(models.Model):
    """Mirror of `messaging_call_recording`."""
    id = models.UUIDField(primary_key=True)
    call = models.ForeignKey('Call', models.DO_NOTHING, related_name='messaging_call_recording_call')
    room = models.ForeignKey('messaging.ChatRoom', models.DO_NOTHING, related_name='messaging_call_recording_room')
    organization = models.ForeignKey('users.Organization', models.DO_NOTHING, related_name='messaging_call_recording_organization')
    started_by = models.ForeignKey(settings.AUTH_USER_MODEL, models.DO_NOTHING, blank=True, null=True, related_name='messaging_call_recording_started_by')
    storage_path = models.TextField(db_comment='Absolute path on the API host. Served only through the membership-checked download endpoint, never as a static file.')
    mime = models.CharField(max_length=120)
    bytes = models.BigIntegerField()
    duration_seconds = models.IntegerField()
    consent_shown_to = models.JSONField(db_comment="Server-side roster of participants the recording indicator was shown to, each with the moment their client acknowledged it. Sourced from messaging_call.metadata->'recordings', never from the uploader's claim.")
    announced_at = models.DateTimeField(db_comment='When call-recording-start was broadcast to the room. NOT NULL by design — a recording that was never announced cannot be finalized.')
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'messaging_call_recording'
        db_table_comment = 'One browser-recorded audio mix of a peer-to-peer call. Uploaded after the call ends; the server never sees live media because there is no SFU.'
        ordering = ['-created_at']
        verbose_name = "Call Recording"
        verbose_name_plural = "Call Recordings"

    def __str__(self):
        return f"CallRecording {self.pk}"


class CallTranscript(models.Model):
    """Mirror of `messaging_call_transcript`."""
    id = models.UUIDField(primary_key=True)
    call = models.ForeignKey('Call', models.DO_NOTHING, related_name='messaging_call_transcript_call')
    recording = models.OneToOneField('CallRecording', models.DO_NOTHING, blank=True, null=True, related_name='messaging_call_transcript_recording')
    provider = models.CharField(max_length=50, blank=True, null=True)
    model = models.CharField(max_length=120, blank=True, null=True)
    language = models.CharField(max_length=20, blank=True, null=True)
    text = models.TextField(blank=True, null=True)
    segments = models.JSONField()
    summary = models.TextField(blank=True, null=True)
    action_items = models.JSONField(db_comment='Extracted from the transcript only. An empty array means none were found; it never means "we could not tell".')
    status = models.CharField(max_length=20, db_comment='pending | transcribing | ready | unavailable | failed')
    error = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'messaging_call_transcript'
        db_table_comment = "ASR output + LLM summary for one call, produced with the tenant's own model key. status=unavailable with a populated `error` is the correct terminal state when no key is configured — the UI says so rather than showing a fabricated transcript."
        ordering = ['-created_at']
        verbose_name = "Call Transcript"
        verbose_name_plural = "Call Transcripts"

    def __str__(self):
        return f"{self.status}"


class GuestInvitation(models.Model):
    """Mirror of `messaging_guestinvitation`."""
    id = models.UUIDField(primary_key=True)
    token = models.CharField(unique=True, max_length=64)
    room_id = models.UUIDField()
    contact_id = models.UUIDField(blank=True, null=True)
    email = models.CharField(max_length=254)
    display_name = models.CharField(max_length=200, blank=True, null=True)
    message = models.TextField(blank=True, null=True)
    invited_by_id = models.BigIntegerField(blank=True, null=True)
    status = models.TextField()
    expires_at = models.DateTimeField(blank=True, null=True)
    accepted_at = models.DateTimeField(blank=True, null=True)
    revoked_at = models.DateTimeField(blank=True, null=True)
    guest_user_id = models.BigIntegerField(blank=True, null=True)
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'messaging_guestinvitation'
        ordering = ['-created_at']
        verbose_name = "Guest Invitation"
        verbose_name_plural = "Guest Invitations"

    def __str__(self):
        return f"{self.display_name}"


class MessageAck(models.Model):
    """Mirror of `messaging_messageack`."""
    id = models.UUIDField(primary_key=True)
    message_id = models.UUIDField()
    user_id = models.BigIntegerField()
    acked_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'messaging_messageack'
        unique_together = (('message_id', 'user_id'),)
        ordering = ['-id']
        verbose_name = "Message Ack"
        verbose_name_plural = "Message Acks"

    def __str__(self):
        return f"MessageAck {self.pk}"


class Outbox(models.Model):
    """Mirror of `messaging_outbox`."""
    id = models.UUIDField(primary_key=True)
    message_id = models.UUIDField(blank=True, null=True)
    room_id = models.UUIDField(blank=True, null=True)
    sender_id = models.BigIntegerField(blank=True, null=True)
    event_type = models.TextField()
    payload = models.JSONField()
    priority = models.IntegerField()
    status = models.TextField()
    retry_count = models.IntegerField()
    max_retries = models.IntegerField()
    scheduled_at = models.DateTimeField()
    next_retry_at = models.DateTimeField(blank=True, null=True)
    last_error = models.TextField(blank=True, null=True)
    error_code = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()
    processed_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'messaging_outbox'
        ordering = ['-created_at']
        verbose_name = "Outbox"
        verbose_name_plural = "Outboxes"

    def __str__(self):
        return f"{self.status}"


class Poll(models.Model):
    """Mirror of `messaging_poll`."""
    id = models.UUIDField(primary_key=True)
    message_id = models.UUIDField(unique=True)
    room_id = models.UUIDField()
    question = models.TextField()
    options = models.JSONField()
    allows_multiple = models.BooleanField()
    is_closed = models.BooleanField()
    created_by = models.BigIntegerField(blank=True, null=True)
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'messaging_poll'
        ordering = ['-created_at']
        verbose_name = "Poll"
        verbose_name_plural = "Polls"

    def __str__(self):
        return f"Poll {self.pk}"


class PollVote(models.Model):
    """Mirror of `messaging_pollvote`."""
    id = models.UUIDField(primary_key=True)
    poll = models.ForeignKey('Poll', models.DO_NOTHING, related_name='messaging_pollvote_poll')
    option_id = models.TextField()
    user_id = models.BigIntegerField()
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'messaging_pollvote'
        unique_together = (('poll', 'option_id', 'user_id'),)
        ordering = ['-created_at']
        verbose_name = "Poll Vote"
        verbose_name_plural = "Poll Votes"

    def __str__(self):
        return f"PollVote {self.pk}"
