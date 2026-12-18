from django.contrib import admin

from .models import (
    ChatRoom, RoomParticipant, Message, MessageReaction,
    MessageAttachment, UserPresence, TypingIndicator, MessageMention,
    MessageDelivery, RoomInvitation, RoomSettings, MessageArchive,
    UserRateLimit, ScheduledMessage, ModerationLog, WebSocketConnection,
    MessageEncryption, VoiceMessage, MessagePriority, MessageAnalytics,
    MessageTemplate, RoomBookmark
)


class RoomParticipantInline(admin.TabularInline):
    model = RoomParticipant
    extra = 0
    fields = ('user', 'role', 'is_muted', 'is_banned', 'joined_at', 'message_count')
    readonly_fields = ('joined_at', 'message_count')
    raw_id_fields = ('user',)


class MessageInline(admin.TabularInline):
    model = Message
    extra = 0
    fields = ('sender', 'content', 'message_type', 'created_at', 'is_deleted')
    readonly_fields = ('created_at',)
    raw_id_fields = ('sender',)
    ordering = ('-created_at',)


@admin.register(ChatRoom)
class ChatRoomAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'room_type', 'organization', 'created_by',
        'participant_count', 'message_count', 'is_active', 'created_at'
    ]
    list_filter = [
        'room_type', 'is_active', 'is_public', 'required_subscription_level',
        'moderated', 'created_at'
    ]
    search_fields = ['name', 'description', 'organization__name']
    readonly_fields = ['created_at', 'updated_at', 'last_activity']
    raw_id_fields = ['organization', 'created_by']
    inlines = [RoomParticipantInline, MessageInline]

    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'description', 'room_type')
        }),
        ('Organization & Access', {
            'fields': ('organization', 'created_by', 'required_subscription_level', 'is_public')
        }),
        ('Room Configuration', {
            'fields': ('max_participants', 'is_active', 'moderated', 'slow_mode_seconds')
        }),
        ('Room Features', {
            'fields': ('file_sharing_enabled',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at', 'last_activity'),
            'classes': ('collapse',)
        }),
    )

    def participant_count(self, obj):
        return obj.participants.filter(is_banned=False).count()
    participant_count.short_description = 'Participants'

    def message_count(self, obj):
        return obj.messages.filter(is_deleted=False).count()
    message_count.short_description = 'Messages'


@admin.register(RoomParticipant)
class RoomParticipantAdmin(admin.ModelAdmin):
    list_display = [
        'user', 'room', 'role', 'is_muted', 'is_banned', 'message_count',
        'joined_at', 'last_seen'
    ]
    list_filter = ['role', 'is_muted', 'is_banned']
    search_fields = ['user__email', 'room__name']
    readonly_fields = ['joined_at', 'last_seen']
    raw_id_fields = ['room', 'user']

    fieldsets = (
        ('Basic Information', {
            'fields': ('room', 'user', 'role')
        }),
        ('Status', {
            'fields': ('is_muted', 'is_banned', 'mute_until')
        }),
        ('Permissions', {
            'fields': ('can_mention_all',)
        }),
        ('Activity', {
            'fields': ('joined_at', 'last_seen', 'message_count', 'notifications_enabled')
        }),
    )


class MessageReactionInline(admin.TabularInline):
    model = MessageReaction
    extra = 0
    fields = ('user', 'emoji', 'created_at')
    readonly_fields = ('created_at',)
    raw_id_fields = ('user',)


class MessageAttachmentInline(admin.TabularInline):
    model = MessageAttachment
    extra = 0
    fields = ('file_name', 'attachment_type', 'file_size', 'is_safe', 'uploaded_at')
    readonly_fields = ('uploaded_at',)


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'sender', 'room', 'message_type', 'content_preview',
        'reaction_count', 'is_edited', 'is_deleted', 'is_pinned', 'created_at'
    ]
    list_filter = [
        'message_type', 'is_edited', 'is_deleted', 'is_pinned', 'is_system_message',
        'moderation_status', 'created_at'
    ]
    search_fields = ['content', 'sender__email', 'room__name']
    readonly_fields = ['created_at', 'updated_at', 'edited_at', 'view_count', 'reaction_count']
    raw_id_fields = ['room', 'sender', 'reply_to', 'thread_root']
    inlines = [MessageReactionInline, MessageAttachmentInline]

    fieldsets = (
        ('Message Content', {
            'fields': ('room', 'sender', 'content', 'message_type')
        }),
        ('Threading', {
            'fields': ('reply_to', 'thread_root')
        }),
        ('Additional Data', {
            'fields': ('price_data',),
            'classes': ('collapse',)
        }),
        ('Status & Moderation', {
            'fields': ('is_edited', 'is_deleted', 'is_pinned', 'is_system_message', 'is_flagged', 'moderation_status')
        }),
        ('Analytics', {
            'fields': ('view_count', 'reaction_count'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at', 'edited_at'),
            'classes': ('collapse',)
        }),
    )

    def content_preview(self, obj):
        return obj.content[:50] + ('...' if len(obj.content) > 50 else '')
    content_preview.short_description = 'Content'


@admin.register(MessageReaction)
class MessageReactionAdmin(admin.ModelAdmin):
    list_display = ['message', 'user', 'emoji', 'created_at']
    list_filter = ['emoji', 'created_at']
    search_fields = ['message__content', 'user__email']
    readonly_fields = ['created_at']
    raw_id_fields = ['message', 'user']


@admin.register(MessageAttachment)
class MessageAttachmentAdmin(admin.ModelAdmin):
    list_display = [
        'original_file_name', 'message', 'attachment_type', 'file_size',
        'is_safe', 'virus_scan_status', 'uploaded_at'
    ]
    list_filter = [
        'attachment_type', 'is_safe', 'virus_scan_status', 'is_chart_image',
        'uploaded_at'
    ]
    search_fields = ['original_file_name', 'file_name']
    readonly_fields = ['uploaded_at']
    raw_id_fields = ['message']

    fieldsets = (
        ('File Information', {
            'fields': ('message', 'original_file_name', 'file_name', 'file_size', 'file_type')
        }),
        ('File Classification', {
            'fields': ('attachment_type', 'is_chart_image')
        }),
        ('URLs', {
            'fields': ('file_url', 'thumbnail_url')
        }),
        ('Security', {
            'fields': ('is_safe', 'virus_scan_status')
        }),
        ('Metadata', {
            'fields': ('chart_metadata', 'uploaded_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(UserPresence)
class UserPresenceAdmin(admin.ModelAdmin):
    list_display = [
        'user', 'status', 'current_room', 'last_activity', 'is_online_display'
    ]
    list_filter = ['status', 'last_activity']
    search_fields = ['user__email', 'status_message']
    readonly_fields = ['last_activity']
    raw_id_fields = ['user', 'current_room']

    fieldsets = (
        ('User Information', {
            'fields': ('user', 'status', 'status_message')
        }),
        ('Current Activity', {
            'fields': ('current_room', 'last_activity', 'last_seen_ip')
        }),
        ('Additional Information', {
            'fields': ('current_portfolio_value',),
            'classes': ('collapse',)
        }),
        ('Device Information', {
            'fields': ('device_info',),
            'classes': ('collapse',)
        }),
    )

    def is_online_display(self, obj):
        return obj.is_online()
    is_online_display.short_description = 'Online'
    is_online_display.boolean = True


@admin.register(TypingIndicator)
class TypingIndicatorAdmin(admin.ModelAdmin):
    list_display = ['user', 'room', 'is_typing', 'updated_at', 'is_expired_display']
    list_filter = ['is_typing', 'updated_at']
    search_fields = ['user__email', 'room__name']
    readonly_fields = ['updated_at']
    raw_id_fields = ['room', 'user']

    def is_expired_display(self, obj):
        return obj.is_expired()
    is_expired_display.short_description = 'Expired'
    is_expired_display.boolean = True


@admin.register(MessageMention)
class MessageMentionAdmin(admin.ModelAdmin):
    list_display = ['mentioned_user', 'message', 'is_read', 'created_at']
    list_filter = ['is_read', 'created_at']
    search_fields = ['mentioned_user__email', 'message__content']
    readonly_fields = ['created_at']
    raw_id_fields = ['message', 'mentioned_user']


@admin.register(MessageDelivery)
class MessageDeliveryAdmin(admin.ModelAdmin):
    list_display = ['message', 'user', 'is_delivered', 'is_read', 'delivered_at', 'read_at']
    list_filter = ['is_delivered', 'is_read', 'delivery_method']
    search_fields = ['message__id', 'user__email']
    readonly_fields = ['created_at']


@admin.register(RoomInvitation)
class RoomInvitationAdmin(admin.ModelAdmin):
    list_display = ['room', 'invited_user', 'invited_by', 'status', 'expires_at']
    list_filter = ['status', 'invited_role']
    search_fields = ['room__name', 'invited_user__email', 'invited_by__email']
    readonly_fields = ['created_at', 'responded_at']


@admin.register(RoomSettings)
class RoomSettingsAdmin(admin.ModelAdmin):
    list_display = ['user', 'room', 'notifications_enabled']
    list_filter = ['notifications_enabled']
    search_fields = ['user__email', 'room__name']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(MessageArchive)
class MessageArchiveAdmin(admin.ModelAdmin):
    list_display = ['original_message_id', 'room', 'sender', 'archived_at', 'archived_reason']
    list_filter = ['archived_reason', 'message_type']
    search_fields = ['content', 'sender__email', 'room__name']
    readonly_fields = ['archived_at']


@admin.register(UserRateLimit)
class UserRateLimitAdmin(admin.ModelAdmin):
    list_display = ['user', 'room', 'message_count', 'is_rate_limited', 'violation_count']
    list_filter = ['is_rate_limited']
    search_fields = ['user__email', 'room__name']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(ScheduledMessage)
class ScheduledMessageAdmin(admin.ModelAdmin):
    list_display = ['room', 'sender', 'scheduled_for', 'is_sent', 'message_type']
    list_filter = ['is_sent', 'message_type', 'is_recurring']
    search_fields = ['content', 'sender__email', 'room__name']
    readonly_fields = ['created_at', 'updated_at', 'sent_at']


@admin.register(ModerationLog)
class ModerationLogAdmin(admin.ModelAdmin):
    list_display = ['action_type', 'moderator', 'target_user', 'room', 'created_at']
    list_filter = ['action_type']
    search_fields = ['reason', 'moderator__email', 'target_user__email', 'room__name']
    readonly_fields = ['created_at']


@admin.register(WebSocketConnection)
class WebSocketConnectionAdmin(admin.ModelAdmin):
    list_display = ['user', 'connection_id', 'room', 'is_active', 'connection_type', 'last_ping']
    list_filter = ['is_active', 'connection_type']
    search_fields = ['user__email', 'connection_id']
    readonly_fields = ['connected_at', 'last_ping', 'disconnected_at']


@admin.register(MessageEncryption)
class MessageEncryptionAdmin(admin.ModelAdmin):
    list_display = ['message', 'encryption_algorithm', 'is_end_to_end', 'encrypted_at']
    list_filter = ['encryption_algorithm', 'is_end_to_end']
    readonly_fields = ['encrypted_at']


@admin.register(VoiceMessage)
class VoiceMessageAdmin(admin.ModelAdmin):
    list_display = ['message', 'duration_seconds', 'audio_format', 'processing_status', 'is_transcribed']
    list_filter = ['audio_format', 'processing_status', 'is_transcribed']
    readonly_fields = ['created_at']


@admin.register(MessagePriority)
class MessagePriorityAdmin(admin.ModelAdmin):
    list_display = ['message', 'priority_level', 'auto_escalate', 'created_at']
    list_filter = ['priority_level', 'auto_escalate']
    readonly_fields = ['created_at', 'escalated_at']


@admin.register(MessageAnalytics)
class MessageAnalyticsAdmin(admin.ModelAdmin):
    list_display = ['room', 'date', 'total_messages', 'active_users', 'total_replies']
    list_filter = ['date']
    search_fields = ['room__name']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(MessageTemplate)
class MessageTemplateAdmin(admin.ModelAdmin):
    list_display = ['name', 'template_type', 'organization', 'created_by', 'is_active']
    list_filter = ['template_type', 'is_active', 'is_public']
    search_fields = ['name', 'content', 'organization__name']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(RoomBookmark)
class RoomBookmarkAdmin(admin.ModelAdmin):
    list_display = ['user', 'message', 'created_at']
    search_fields = ['user__email', 'note', 'message__content']
    readonly_fields = ['created_at']


# ============================================================================
# FASTAPI-OWNED MESSAGING MIRRORS (read-only)
# ============================================================================
# Calls, call intelligence, polls, guest invitations, delivery acks and the
# outbox are written by the FastAPI messaging service. Registered read-only so
# support can inspect them without racing the writer. See models.py.
# ============================================================================
from .models import (
    AccessRequest, Call, CallParticipant, CallRecording, CallTranscript,
    GuestInvitation, MessageAck, Outbox, Poll, PollVote,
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


@admin.register(AccessRequest)
class AccessRequestAdmin(ReadOnlyMirrorAdmin):
    """`messaging_accessrequest` - written by the FastAPI client, read-only here."""
    list_display = ['status', 'created_at', 'room_id', 'user_id', 'message', 'decided_by', 'decided_at']
    list_filter = ['status', 'created_at']
    date_hierarchy = 'created_at'


@admin.register(Call)
class CallAdmin(ReadOnlyMirrorAdmin):
    """`messaging_call` - written by the FastAPI client, read-only here."""
    list_display = ['status', 'created_at', 'room_id', 'initiator_id', 'mode', 'started_at', 'answered_at']
    list_filter = ['status', 'created_at']
    date_hierarchy = 'created_at'


@admin.register(CallParticipant)
class CallParticipantAdmin(ReadOnlyMirrorAdmin):
    """`messaging_callparticipant` - written by the FastAPI client, read-only here."""
    list_display = ['call_id', 'user_id', 'invited_at', 'joined_at', 'left_at', 'duration_seconds', 'outcome']


@admin.register(CallRecording)
class CallRecordingAdmin(ReadOnlyMirrorAdmin):
    """`messaging_call_recording` - written by the FastAPI client, read-only here."""
    list_display = ['organization', 'created_at', 'call', 'room', 'started_by', 'storage_path', 'mime']
    list_filter = ['created_at']
    date_hierarchy = 'created_at'
    raw_id_fields = ['call', 'organization', 'room', 'started_by']


@admin.register(CallTranscript)
class CallTranscriptAdmin(ReadOnlyMirrorAdmin):
    """`messaging_call_transcript` - written by the FastAPI client, read-only here."""
    list_display = ['status', 'provider', 'created_at', 'updated_at', 'call', 'recording', 'model']
    list_filter = ['status', 'provider', 'created_at']
    date_hierarchy = 'created_at'
    raw_id_fields = ['call', 'recording']


@admin.register(GuestInvitation)
class GuestInvitationAdmin(ReadOnlyMirrorAdmin):
    """`messaging_guestinvitation` - written by the FastAPI client, read-only here."""
    list_display = ['display_name', 'email', 'status', 'created_at', 'token', 'room_id', 'contact_id']
    list_filter = ['status', 'created_at']
    search_fields = ['display_name', 'email', 'token']
    date_hierarchy = 'created_at'


@admin.register(MessageAck)
class MessageAckAdmin(ReadOnlyMirrorAdmin):
    """`messaging_messageack` - written by the FastAPI client, read-only here."""
    list_display = ['message_id', 'user_id', 'acked_at']


@admin.register(Outbox)
class OutboxAdmin(ReadOnlyMirrorAdmin):
    """`messaging_outbox` - written by the FastAPI client, read-only here."""
    list_display = ['status', 'event_type', 'priority', 'created_at', 'updated_at']
    list_filter = ['status', 'event_type', 'priority', 'created_at']
    date_hierarchy = 'created_at'


@admin.register(Poll)
class PollAdmin(ReadOnlyMirrorAdmin):
    """`messaging_poll` - written by the FastAPI client, read-only here."""
    list_display = ['created_at', 'message_id', 'room_id', 'question', 'options', 'allows_multiple', 'is_closed']
    list_filter = ['created_at']
    date_hierarchy = 'created_at'


@admin.register(PollVote)
class PollVoteAdmin(ReadOnlyMirrorAdmin):
    """`messaging_pollvote` - written by the FastAPI client, read-only here."""
    list_display = ['created_at', 'poll', 'option_id', 'user_id']
    list_filter = ['created_at']
    date_hierarchy = 'created_at'
    raw_id_fields = ['poll']
