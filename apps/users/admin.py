# apps/users/admin.py

import json
import logging
import requests
from django import forms
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.http import JsonResponse
from django.urls import path
from django.utils.html import format_html
from django.utils import timezone
from .models import (
    User, Organization, InstaNodeBox, CoreNodeProvisioner,
    APIKey, OAuthAccount, UserSettings, UserLoginHistory,
    default_node_configuration,
    default_installation_checklist,
)
from apps.infrastructure.models import Workspace


class PrettyJSONWidget(forms.Textarea):
    def format_value(self, value):
        if value is None:
            return None
        if isinstance(value, str):
            try:
                value = json.loads(value)
            except (json.JSONDecodeError, TypeError):
                return value
        return json.dumps(value, indent=2, ensure_ascii=False)


class PrettyJSONFormMixin:
    """Mixin that renders all JSONFields with indented, readable JSON."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if isinstance(field, forms.JSONField):
                field.widget = PrettyJSONWidget(attrs={'rows': 14, 'cols': 80, 'style': 'font-family:monospace;font-size:13px;'})

logger = logging.getLogger(__name__)

class WorkspaceInline(admin.TabularInline):
    model = Workspace
    extra = 0
    fields = ('name', 'is_active', 'created_at')
    readonly_fields = ('created_at',)
    can_delete = False
    show_change_link = True

class InstaNodeBoxInline(admin.TabularInline):
    model = InstaNodeBox
    extra = 0
    fields = ('hostname', 'public_ip', 'status', 'os_type', 'box_type', 'created_at')
    readonly_fields = ('created_at',)
    can_delete = False
    show_change_link = True


class UserSettingsInline(admin.StackedInline):
    """Allow editing per-user settings (theme, language, etc.) directly on the user page."""

    model = UserSettings
    extra = 0
    can_delete = False
    fk_name = 'user'
    fieldsets = (
        (None, {
            'fields': ('theme', 'language', 'timezone'),
        }),
        ('Notifications', {
            'fields': ('receive_marketing_emails', 'receive_product_updates'),
            'classes': ('collapse',),
        }),
        ('AI Preferences', {
            'fields': (
                'ai_default_model',
                ('ai_temperature', 'ai_max_tokens', 'ai_context_window'),
                ('ai_streaming_enabled', 'ai_auto_suggestions', 'ai_code_completion'),
                ('ai_voice_enabled', 'ai_safety_filter'),
                'ai_response_language',
                'ai_custom_instructions',
                'ai_api_key_override',
            ),
            'classes': ('collapse',),
            'description': 'AI-related settings for model selection, behavior, and features.',
        }),
        ('Advanced', {
            'fields': ('extra_preferences',),
            'classes': ('collapse',),
        }),
    )

class APIKeyInline(admin.TabularInline):
    """
    Inline admin for API Keys associated with a user.
    Shows API keys with masked tokens and key statistics.
    """
    model = APIKey
    extra = 0
    fields = ('name', 'environment', 'key_preview', 'is_active', 'usage_count', 'last_used_at', 'created_at')
    readonly_fields = ('key_preview', 'usage_count', 'last_used_at', 'created_at')
    can_delete = True
    show_change_link = True
    
    _ENV_PREFIX = {
        "DEVELOPMENT": "xc_dev",
        "STAGING": "xc_stg",
        "PRODUCTION": "xc_live",
        "SANDBOX": "xc_sbx",
        "PREVIEW": "xc_prev",
    }

    def key_preview(self, obj):
        """Show masked version of API key"""
        if obj.token_hash:
            prefix = self._ENV_PREFIX.get(obj.environment, "xc_dev")
            return f"{prefix}_{'•' * 32}{obj.token_hash[-4:]}"
        return '-'
    key_preview.short_description = 'API Key (Masked)'


class OAuthAccountInline(admin.TabularInline):
    """Inline admin for OAuth/Social login accounts linked to a user."""

    model = OAuthAccount
    extra = 0
    fields = ('provider', 'provider_display', 'email', 'provider_user_id', 'created_at', 'updated_at')
    readonly_fields = ('provider', 'provider_display', 'email', 'provider_user_id', 'created_at', 'updated_at')
    can_delete = True
    show_change_link = True
    verbose_name = "Social Login Account"
    verbose_name_plural = "Social Login Accounts"

    def provider_display(self, obj):
        """Display provider with icon"""
        icons = {
            'google': '🔵',
            'github': '⚫',
            'microsoft': '🟦',
        }
        icon = icons.get(obj.provider, '🔗')
        return f"{icon} {obj.get_provider_display()}"

    provider_display.short_description = 'Provider'

class CoreNodeInstaNodeBoxInline(admin.TabularInline):
    """
    Assign existing InstaNodeBoxes to this provisioner.
    Click the edit link on any row to modify that node's full details.
    """
    model = InstaNodeBox.provisioners.through
    extra = 1
    verbose_name = "Assign Existing VM"
    verbose_name_plural = "Assigned VMs"
    raw_id_fields = ('instanodebox',)
    show_change_link = True

    fields = (
        'instanodebox',
        'get_edit_link',
        'get_hostname',
        'get_public_ip',
        'get_status',
        'get_os_type',
        'get_box_type',
        'get_storage',
        'get_user',
        'get_organization',
    )
    readonly_fields = (
        'get_edit_link',
        'get_hostname',
        'get_public_ip',
        'get_status',
        'get_os_type',
        'get_box_type',
        'get_storage',
        'get_user',
        'get_organization',
    )

    def get_edit_link(self, obj):
        if obj.instanodebox_id:
            url = f'/secure/admin/users/instanodebox/{obj.instanodebox_id}/change/'
            return format_html('<a href="{}" target="_blank">✏ Edit Node</a>', url)
        return '-'
    get_edit_link.short_description = 'Edit'

    def get_hostname(self, obj):
        if obj.instanodebox:
            return obj.instanodebox.hostname or '-'
        return '-'
    get_hostname.short_description = 'Hostname'

    def get_public_ip(self, obj):
        if obj.instanodebox:
            return obj.instanodebox.public_ip or '-'
        return '-'
    get_public_ip.short_description = 'IP Address'

    def get_status(self, obj):
        if obj.instanodebox:
            status = obj.instanodebox.status or 'unknown'
            colors = {'active': '#10b981', 'inactive': '#9ca3af', 'error': '#ef4444', 'provisioning': '#f59e0b'}
            color = colors.get(status, '#6b7280')
            return format_html('<span style="color:{}; font-weight:bold;">{}</span>', color, status)
        return '-'
    get_status.short_description = 'Status'

    def get_os_type(self, obj):
        if obj.instanodebox:
            return obj.instanodebox.os_type or '-'
        return '-'
    get_os_type.short_description = 'OS Type'

    def get_box_type(self, obj):
        if obj.instanodebox:
            return obj.instanodebox.box_type or '-'
        return '-'
    get_box_type.short_description = 'Box Type'

    def get_storage(self, obj):
        if obj.instanodebox:
            return f"{obj.instanodebox.storage_gb}GB"
        return '-'
    get_storage.short_description = 'Storage'

    def get_user(self, obj):
        if obj.instanodebox and obj.instanodebox.user:
            return format_html(
                '<a href="/secure/admin/users/user/{}/" target="_blank">{}</a>',
                obj.instanodebox.user.id,
                obj.instanodebox.user.email,
            )
        return '-'
    get_user.short_description = 'Assigned User'

    def get_organization(self, obj):
        if obj.instanodebox and obj.instanodebox.organization:
            return format_html(
                '<a href="/secure/admin/users/organization/{}/" target="_blank">{}</a>',
                obj.instanodebox.organization.id,
                obj.instanodebox.organization.name,
            )
        return '-'
    get_organization.short_description = 'Organization'

    def has_add_permission(self, request, obj=None):
        return True

    def has_delete_permission(self, request, obj=None):
        return True



class InstaNodeBoxForm(PrettyJSONFormMixin, forms.ModelForm):
    id = forms.IntegerField(
        required=False,
        help_text="Auto-generated. Edit only if you need to reassign the node ID.",
    )

    class Meta:
        model = InstaNodeBox
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields['id'].initial = self.instance.pk

    def save(self, commit=True):
        new_id = self.cleaned_data.get('id')
        instance = super().save(commit=False)
        if new_id and self.instance.pk and new_id != self.instance.pk:
            old_id = self.instance.pk
            from django.db import connection
            with connection.cursor() as cursor:
                cursor.execute(
                    "UPDATE users_instanodebox SET id = %s WHERE id = %s",
                    [new_id, old_id],
                )
            instance.pk = new_id
            instance.id = new_id
        if commit:
            instance.save()
        return instance


@admin.register(InstaNodeBox)
class InstaNodeBoxAdmin(admin.ModelAdmin):
    form = InstaNodeBoxForm
    list_display = (
        'get_node_id', 'hostname', 'user', 'organization', 'source_core_node',
        'public_ip', 'private_ip', 'instance_id',
        'status', 'os_type', 'box_type', 'load_balancer', 'custom_domain_name',
        'ram_gb', 'cpu_cores', 'storage_gb', 'provider_compute_type', 'storage_type',
        'provider_compute_monthly_cost', 'provider_compute_hourly_cost', 'country',
        'is_default_node', 'created_at'
    )
    list_filter = ('status', 'os_type', 'box_type', 'is_default_node', 'provider_compute_type', 'storage_type', 'category', 'license', 'country', 'created_at')
    search_fields = (
        'hostname', 'user__email', 'organization__name', 'public_ip', 'private_ip',
        'instance_id', 'load_balancer', 'custom_domain_name'
    )
    readonly_fields = ('created_at', 'last_seen')

    def get_node_id(self, obj):
        return obj.id
    get_node_id.short_description = 'Node ID'
    get_node_id.admin_order_field = 'id'

    def get_urls(self):
        urls = super().get_urls()
        custom = [
            path(
                'core-node-data/<int:pk>/',
                self.admin_site.admin_view(self.core_node_data_view),
                name='users_instanodebox_core_node_data',
            ),
        ]
        return custom + urls

    def core_node_data_view(self, request, pk):
        try:
            cn = CoreNodeProvisioner.objects.get(pk=pk)
            return JsonResponse({
                'hostname': cn.hostname or '',
                'public_ip': cn.public_ip or '',
                'private_ip': cn.private_ip or '',
                'instance_id': cn.instance_id or '',
                'public_key_ssh': cn.public_key_ssh or '',
                'private_key_ssh': cn.private_key_ssh or '',
                'key_pair_name': cn.key_pair_name or '',
                'root_username': cn.root_username or '',
                'root_password': cn.root_password or '',
                'load_balancer': cn.load_balancer or '',
                'ram_gb': cn.ram_gb or 1.0,
                'cpu_cores': cn.cpu_cores or 1,
                'storage_gb': 50.0,
                'configuration': cn.configuration or {},
                'cloud_provider': cn.cloud_provider or '',
                'country': cn.country or 'usa',
                'provider_compute_monthly_cost': str(cn.provider_compute_monthly_cost or 0),
                'provider_compute_hourly_cost': str(cn.provider_compute_hourly_cost or 0),
                # New fields for auto-populate
                'installation_checklist': cn.installation_checklist or default_installation_checklist(),
                'enabled_features': cn.enabled_features or [],
                'vpn_access_details': cn.vpn_access_details or {},
                'provider_compute_type': cn.provider_compute_type or 'CPU',
                'tunnel_vm': cn.tunnel_vm,
                'storage_type': cn.storage_type or 'ssd',
                'storage_backup_mode': cn.storage_backup_mode or 'none',
                'storage_backup_address': cn.storage_backup_address or '',
            })
        except CoreNodeProvisioner.DoesNotExist:
            return JsonResponse({'error': 'not found'}, status=404)

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == 'source_core_node':
            kwargs['queryset'] = CoreNodeProvisioner.objects.filter(
                status='available', is_occupied=False
            ).order_by('-created_at')
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

    class Media:
        js = ('admin/js/instanodebox_autofill.js',)

    fieldsets = (
        ('Source Core Node', {
            'fields': ('source_core_node',),
            'classes': ('wide',),
            'description': 'Select an available CoreNodeProvisioner. '
                           'Fields below will auto-fill from the selected node. '
                           'You only need to set User and Organization.',
        }),
        ('Node Identification', {
            'fields': ('id', 'hostname', 'instance_id'),
            'classes': ('wide',)
        }),
        ('User & Organization', {
            'fields': ('user', 'organization', 'is_default_node'),
            'classes': ('wide',)
        }),
        ('Network Configuration', {
            'fields': ('public_ip', 'private_ip', 'load_balancer', 'custom_domain_name'),
            'classes': ('wide',)
        }),
        ('System Configuration', {
            'fields': ('status', 'os_type', 'box_type', ('ram_gb', 'cpu_cores', 'storage_gb'), 'category', 'license'),
            'classes': ('wide',)
        }),
        ('Pricing (snapshot at purchase)', {
            'fields': (('provider_compute_monthly_cost', 'provider_compute_hourly_cost'),),
            'classes': ('wide',),
            'description': 'Pricing paid for this node at provisioning time. Kept here so per-node '
                           'billing reflects the user-paid price even if the source CoreNodeProvisioner '
                           'list price changes later.'
        }),
        ('Data Residency', {
            'fields': ('country',),
            'classes': ('wide',),
            'description': 'Country where this node is hosted (e.g. usa, china, germany). '
                           'Used for data-residency and regulatory filtering when users request '
                           'nodes from a specific jurisdiction.'
        }),
        ('SSH & Security', {
            'fields': ('public_key_ssh', 'private_key_ssh', 'key_pair_name', 'root_username', 'root_password'),
            'classes': ('collapse',),
            'description': 'SSH access and security credentials for the node'
        }),
        ('IDE Access', {
            'fields': (
                'ide_type',
                'ide_connection_token',
                'ssl_enabled',
            ),
            'description': (
                'IDE type defaults to openvscode-server. '
                'Connection token set manually per-install — '
                'IDE URL: https://&lt;custom_domain_name&gt;:8443/?tkn=&lt;ide_connection_token&gt;. '
                'ssl_enabled controls whether TLS is active on this node (default True).'
            ),
        }),
        ('Agent 1 Configuration', {
            'fields': (
                'agent1_connection_name',
                'agent1_connection_token',
                'agent1_connection_url',
                'agent1_default_model',
                'agent1_api_key',
                'agent1_enabled',
            ),
            'classes': ('collapse',),
            'description': (
                'Primary agent on this node (e.g. devops agent, LLM worker). '
                'Set name, auth token, base URL/endpoint, default AI model (e.g. claude-opus-4-7, gpt-5), '
                'and optional API key. All fields optional.'
            ),
        }),
        ('Agent 2 Configuration', {
            'fields': (
                'agent2_connection_name',
                'agent2_connection_token',
                'agent2_connection_url',
                'agent2_default_model',
                'agent2_api_key',
                'agent2_enabled',
            ),
            'classes': ('collapse',),
            'description': 'Secondary agent on this node. Same structure as Agent 1. All fields optional.',
        }),
        ('Agent 3 Configuration', {
            'fields': (
                'agent3_connection_name',
                'agent3_connection_token',
                'agent3_connection_url',
                'agent3_default_model',
                'agent3_api_key',
                'agent3_enabled',
            ),
            'classes': ('collapse',),
            'description': 'Agent 3 slot — e.g. a specialized tool-use agent or RAG worker. All fields optional.',
        }),
        ('Agent 4 Configuration', {
            'fields': (
                'agent4_connection_name',
                'agent4_connection_token',
                'agent4_connection_url',
                'agent4_default_model',
                'agent4_api_key',
                'agent4_enabled',
            ),
            'classes': ('collapse',),
            'description': 'Agent 4 slot. All fields optional.',
        }),
        ('Agent 5 Configuration', {
            'fields': (
                'agent5_connection_name',
                'agent5_connection_token',
                'agent5_connection_url',
                'agent5_default_model',
                'agent5_api_key',
                'agent5_enabled',
            ),
            'classes': ('collapse',),
            'description': 'Agent 5 slot. All fields optional.',
        }),
        ('Channel 1 Configuration', {
            'fields': (
                'channel1_connection_name',
                'channel1_connection_token',
                'channel1_connection_url',
                'channel1_default_model',
                'channel1_webhook_url',
                'channel1_enabled',
            ),
            'classes': ('collapse',),
            'description': (
                'Channel 1 on this node (e.g. Telegram bot, Discord webhook). '
                'Set name, auth token, base URL, default AI model, and inbound webhook URL. All optional.'
            ),
        }),
        ('Channel 2 Configuration', {
            'fields': (
                'channel2_connection_name',
                'channel2_connection_token',
                'channel2_connection_url',
                'channel2_default_model',
                'channel2_webhook_url',
                'channel2_enabled',
            ),
            'classes': ('collapse',),
            'description': (
                'Channel 2 on this node (e.g. Slack bot, custom integration). '
                'Same structure as Channel 1. All optional.'
            ),
        }),
        ('Node Agent Bundles (JSON)', {
            'fields': ('nodesagents1', 'nodesagents2'),
            'classes': ('collapse',),
            'description': (
                'Expandable JSON bundles that hold the full structured config for each agent bundle. '
                'Use these to store additional agent properties without requiring new migrations. '
                'Typical shape: {"agents": [{"name": "...", "model": "...", "endpoint": "..."}]}'
            ),
        }),
        ('Messages & Notes', {
            'fields': ('custom_message', 'message'),
            'classes': ('collapse',)
        }),
        ('Session & State Management', {
            'fields': ('state_facts', 'state_path', 'session_id'),
            'classes': ('collapse',),
            'description': 'Session handling and state information'
        }),
        ('Installation Checklist', {
            'fields': ('installation_checklist',),
            'description': (
                'Track which platform components are installed on this node. '
                'Each item has a status: done, not_done, or in_process. '
                'Pre-populated from the source CoreNode when selected.'
            )
        }),
        ('Features & VPN', {
            'fields': ('enabled_features', 'vpn_access_details'),
            'classes': ('collapse',),
            'description': 'Enabled features and VPN access configuration'
        }),
        ('Compute & Storage', {
            'fields': (
                'provider_compute_type',
                'storage_type',
                ('storage_backup_mode', 'storage_backup_address'),
            ),
            'description': 'Compute type, storage type, and backup configuration'
        }),
        ('Tunnel VM', {
            'fields': ('tunnel_vm',),
            'classes': ('collapse',),
            'description': 'Jump-host / tunnel VM details (JSON). Leave empty if no tunnel.'
        }),
        ('Node Configuration', {
            'fields': ('configuration',),
            'classes': ('collapse',),
            'description': 'JSON configuration including network, system, and application settings'
        }),
        ('Activity Tracking', {
            'fields': ('recent_activities',),
            'classes': ('collapse',),
            'description': 'Recent activities performed on the node'
        }),
        ('AI-Powered Insights', {
            'fields': (
                'ai_health_prediction',
                'ai_performance_bottlenecks',
                'ai_scaling_recommendations',
                'ai_security_vulnerability_score',
                'ai_maintenance_prediction',
            ),
            'classes': ('collapse',),
            'description': 'AI-generated insights and predictions for the node',
        }),
        ('AGI Computation', {
            'fields': (
                'agi_workflow_mode',
                ('agi_context_window_size', 'agi_compute_budget'),
                'agi_memory_backend',
                'agi_orchestration_config',
                'agi_task_queue',
                'agi_execution_logs',
                'agi_model_registry',
                'agi_tool_permissions',
            ),
            'classes': ('collapse',),
            'description': (
                'AGI computation settings and runtime metadata for autonomous AI workloads on or routed '
                'through this node. workflow_mode: autonomous | supervised | collaborative. '
                'memory_backend: redis, pgvector, chromadb, etc. All fields optional.'
            ),
        }),
        ('Extended Fields', {
            'fields': (
                ('extended_editable_field_1', 'extended_editable_field_2'),
                ('extended_editable_field_3', 'extended_editable_field_4'),
                'extended_editable_field_5',
                ('extended_boolean_field_1', 'extended_boolean_field_2', 'extended_boolean_field_3'),
                ('extended_json_field_1', 'extended_json_field_2'),
                ('extended_json_field_3', 'extended_json_field_4')
            ),
            'classes': ('collapse',),
            'description': 'Custom extended fields for additional data storage'
        }),
        ('Timestamps', {
            'fields': ('created_at', 'last_seen'),
            'classes': ('collapse',)
        })
    )

@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ('id', 'account_id', 'name', 'created_at', 'get_users_count')
    list_filter = ('created_at',)
    search_fields = ('name', 'account_id')
    # account_id is minted by a DB trigger on the FastAPI side, never by Django.
    readonly_fields = ('id', 'account_id', 'created_at',)
    fieldsets = (
        (None, {
            'fields': ('id', 'account_id', 'name', 'tenant_primary_domain', 'tenant_alternatives_host')
        }),
        ('AI-Powered Insights', {
            'fields': (
                'ai_growth_prediction',
                'ai_security_posture_score',
                'ai_resource_optimization_potential',
                'ai_onboarding_recommendations'
            ),
            'classes': ('collapse',)
        }),
        ('Important Dates', {
            'fields': ('created_at',)
        }),
        ('Extended Fields', {
            'fields': (
                ('extended_editable_field_1', 'extended_editable_field_2'),
                ('extended_editable_field_3', 'extended_editable_field_4'),
                ('extended_editable_field_5'),
                ('extended_boolean_field_1', 'extended_boolean_field_2'),
                ('extended_boolean_field_3'),
                ('extended_json_field_1', 'extended_json_field_2'),
                ('extended_json_field_3', 'extended_json_field_4')
            ),
            'classes': ('collapse',)
        })
    )

    def get_users_count(self, obj):
        return obj.users.count()
    get_users_count.short_description = 'Users Count'

# Billing model deprecated in favor of subscriptions; admin view removed.

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('email', 'username', 'account_id', 'phone', 'first_name', 'last_name', 'is_verified', 'get_organization', 'get_billing_plan', 'is_active', 'mfa_enabled', 'mfa_setup_completed', 'date_joined', 'get_instanodebox_count')
    # Remove legacy Billing filter which referenced a dropped FK on User. Use subscription-aware filters instead.
    list_filter = ('is_verified', 'is_active', 'is_staff', 'organization', 'mfa_enabled', 'mfa_setup_completed', 'deployed_where')
    search_fields = ('email', 'username', 'phone', 'first_name', 'last_name', 'organization__name', 'account_id')
    ordering = ('-date_joined',)
    filter_horizontal = ('groups', 'user_permissions')
    inlines = [WorkspaceInline, InstaNodeBoxInline, UserSettingsInline, APIKeyInline, OAuthAccountInline]
    
    fieldsets = (
        (None, {
            'fields': ('email', 'username', 'password', 'verification_code', 'coupon_code'),
            'classes': ('wide',)
        }),
        ('Personal Information', {
            'fields': ('first_name', 'last_name', 'phone', 'company_name', 'deployed_where'),
            'classes': ('wide',)
        }),
        ('MFA Settings', {
            'fields': ('mfa_enabled', 'mfa_secret', 'mfa_backup_codes', 'mfa_device_name', 'mfa_setup_completed', 'mfa_last_used', 'mfa_last_verified'),
            'classes': ('collapse',)
        }),
        ('Account Status', {
            'fields': (
                ('is_verified', 'is_active'),
                ('is_staff', 'is_superuser'),
                'kyc_completed',
                'approved',
            )
        }),
        ('Messages', {
            'fields': ('custom_notification', 'message', 'message2'),
            'classes': ('collapse',),
            'description': 'Admin/system messages for this user. All optional.',
        }),
        ('Organization & Billing', {
            'fields': ('organization', 'account_id'),
            'classes': ('wide',),
            'description': (
                'account_id is the 12-digit IAM account number. It is mirrored '
                'from the organization by a database trigger and is read-only here.'
            ),
        }),
        ('Social Authentication', {
            'fields': (
                'social_google',
                'social_microsoft',
                'social_github'
            ),
            'classes': ('collapse',)
        }),
        ('AI-Powered Insights', {
            'fields': (
                'query_terms',
                'inputs',
                'search_keys',
                'search_results',
                'ai_risk_score',
                'ai_sentiment_analysis',
                'ai_recommended_actions',
                'ai_activity_anomaly_detected',
                'user_feedback_on_ai',
                'ai_model_editable_field_1',
                'ai_model_editable_field_2',
                'ai_model_editable_field_3',
                'ai_model_editable_field_4',
                'ai_model_editable_field_5',
                'ai_model_editable_field_6'
            ),
            'classes': ('collapse',)
        }),
        ('Extended Fields', {
            'fields': (
                ('extended_editable_field_1', 'extended_editable_field_2'),
                ('extended_boolean_field_1', 'extended_boolean_field_2'),
                ('extended_json_field_1', 'extended_json_field_2')
            ),
            'classes': ('collapse',)
        }),
        ('Important Dates', {
            'fields': ('last_login', 'date_joined'),
            'classes': ('collapse',)
        }),
        ('Permissions', {
            'fields': ('groups', 'user_permissions'),
            'classes': ('collapse',)
        })
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'username', 'password1', 'password2', 'organization'),
        }),
    )

    # Written by the trg_users_user_account_id trigger on the FastAPI side.
    readonly_fields = ('account_id',)

    def get_organization(self, obj):
        if obj.organization:
            return format_html('<a href="/secure/admin/users/organization/{}/">{}</a>', 
                             obj.organization.id, obj.organization.name)
        return '-'
    get_organization.short_description = 'Organization'
    get_organization.admin_order_field = 'organization__name'

    def get_billing_plan(self, obj):
        return '-'
    get_billing_plan.short_description = 'Subscription Plan'

    def get_instanodebox_count(self, obj):
        count = obj.instanodeboxes.count()
        if count > 0:
            return format_html('<a href="/secure/admin/users/instanodebox/?user__id__exact={}">{}</a>', 
                             obj.id, count)
        return count
    get_instanodebox_count.short_description = 'NodeBoxes'

class CoreNodeProvisionerForm(PrettyJSONFormMixin, forms.ModelForm):
    class Meta:
        model = CoreNodeProvisioner
        fields = '__all__'


@admin.register(CoreNodeProvisioner)
class CoreNodeProvisionerAdmin(admin.ModelAdmin):
    """
    Admin configuration for CoreNodeProvisioner model.
    Includes inline management of associated InstaNodeBoxes for VM provisioning.
    """
    form = CoreNodeProvisionerForm
    list_display = (
        'id', 'hostname', 'public_ip', 'instance_id', 'cloud_provider',
        'ram_gb', 'cpu_cores', 'provider_compute_type', 'storage_type',
        'provider_compute_monthly_cost', 'provider_compute_hourly_cost',
        'country', 'status', 'is_pre_installed', 'is_occupied', 'reserved_by',
        'get_node_count', 'created_at',
    )
    list_filter = ('status', 'is_pre_installed', 'is_occupied', 'cloud_provider', 'provider_compute_type', 'storage_type', 'country', 'created_at')
    search_fields = ('hostname', 'id', 'public_ip', 'private_ip', 'instance_id')
    readonly_fields = ('id', 'created_at', 'updated_at', 'create_new_node_link')
    list_editable = ('status', 'is_pre_installed', 'is_occupied')
    filter_horizontal = ('insta_node_boxes',)
    inlines = [CoreNodeInstaNodeBoxInline]

    fieldsets = (
        (None, {
            'fields': ('hostname', 'status', 'cloud_provider', 'country', 'load_balancer')
        }),
        ('Availability & Reservation', {
            'fields': (
                ('is_pre_installed', 'is_occupied'),
                'reserved_by',
            ),
            'description': 'Track whether this node is available, pre-installed, occupied, or reserved for a specific user.',
        }),
        ('Instance Details', {
            'fields': (
                ('public_ip', 'private_ip'),
                'instance_id',
                ('ram_gb', 'cpu_cores'),
                ('provider_compute_monthly_cost', 'provider_compute_hourly_cost'),
                ('root_username', 'root_password'),
                ('public_key_ssh', 'private_key_ssh'),
                'key_pair_name',
            ),
        }),
        ('Installation Checklist', {
            'fields': ('installation_checklist',),
            'description': (
                'Track which platform components are installed on this core node. '
                'Each item: {"name": "...", "status": "done|not_done|in_process", "notes": ""}. '
                'These values are copied to InstaNodeBoxes when they are provisioned from this node.'
            )
        }),
        ('Features & VPN', {
            'fields': ('enabled_features', 'vpn_access_details'),
            'classes': ('collapse',),
            'description': 'Enabled features and VPN access configuration'
        }),
        ('Compute & Storage', {
            'fields': (
                'provider_compute_type',
                'storage_type',
                ('storage_backup_mode', 'storage_backup_address'),
            ),
            'description': 'Compute type, storage type, and backup configuration'
        }),
        ('Tunnel VM', {
            'fields': ('tunnel_vm',),
            'classes': ('collapse',),
            'description': 'Jump-host / tunnel VM details (JSON). Leave empty if no tunnel.'
        }),
        ('Configuration', {
            'fields': ('configuration',),
        }),
        ('Assign VMs', {
            'fields': ('insta_node_boxes', 'create_new_node_link'),
            'description': (
                'Use the box below to assign existing nodes to this provisioner. '
                'To create a brand-new node and assign it, click the link above.'
            ),
        }),
        ('Node Configuration', {
            'fields': ('rotation_days',),
            'classes': ('collapse',)
        }),
        ('Security & Access', {
            'fields': ('credentials', 'allowed_ips'),
            'classes': ('collapse',)
        }),
        ('Cloud Details', {
            'fields': ('partner_cloud_hosting_details', 'state_facts'),
            'classes': ('collapse',)
        }),
        ('Logs & Monitoring', {
            'fields': ('logs_details',),
            'classes': ('collapse',)
        }),
        ('AI-Powered Insights', {
            'fields': (
                'ai_provisioning_success_prediction',
                'ai_error_prediction',
                'ai_optimal_resource_allocation',
                'ai_security_hardening_recommendations',
                'ai_cost_efficiency_metrics'
            ),
            'classes': ('collapse',)
        }),
        ('Extended Fields', {
            'fields': (
                ('extended_editable_field_1', 'extended_editable_field_2'),
                ('extended_boolean_field_1', 'extended_boolean_field_2'),
                ('extended_json_field_1', 'extended_json_field_2')
            ),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def create_new_node_link(self, obj):
        """Quick link to create a new InstaNodeBox. After saving it, come back and assign it here."""
        base_url = '/secure/admin/users/instanodebox/add/'
        return format_html(
            '<a href="{}" target="_blank" style="'
            'background:#10b981;color:#fff;padding:6px 14px;border-radius:4px;'
            'font-size:12px;font-weight:bold;text-decoration:none;">'
            '+ Create New InstaNodeBox</a>'
            '<span style="color:#9ca3af;font-size:11px;margin-left:10px;">'
            'After saving the new node, return here and assign it using the widget above.</span>',
            base_url,
        )
    create_new_node_link.short_description = 'Create New Node'

    def get_node_count(self, obj):
        count = obj.insta_node_boxes.count()
        if count > 0:
            return format_html('<a href="/secure/admin/users/instanodebox/?provisioners__id__exact={}">{}</a>',
                             obj.id, count)
        return count
    get_node_count.short_description = 'VM Count'


# ============================================================================
# OAUTH / SOCIAL AUTHENTICATION ADMIN CONFIGURATION
# ============================================================================

@admin.register(OAuthAccount)
class OAuthAccountAdmin(admin.ModelAdmin):
    """
    Admin interface for OAuth/Social Login Accounts.
    
    Provides comprehensive management of linked social accounts including:
    - Viewing all connected social accounts across users
    - Filtering by provider, connection date
    - Searching by user email, provider user ID
    - Monitoring OAuth connection status
    """
    
    list_display = [
        'id', 'user_email', 'provider_badge', 'email', 'provider_user_id_short',
        'created_at', 'updated_at'
    ]
    
    list_filter = [
        'provider', 'created_at', 'updated_at'
    ]
    
    search_fields = [
        'user__email', 'user__username', 'email', 'provider_user_id'
    ]
    
    readonly_fields = [
        'id', 'provider_user_id', 'created_at', 'updated_at', 'raw_data_formatted'
    ]
    
    raw_id_fields = ['user']
    
    ordering = ['-created_at']
    
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Account Information', {
            'fields': ('id', 'user', 'provider', 'email'),
            'classes': ('wide',)
        }),
        ('Provider Details', {
            'fields': ('provider_user_id',),
            'classes': ('wide',)
        }),
        ('OAuth Tokens', {
            'fields': ('access_token', 'refresh_token', 'token_expires_at'),
            'classes': ('collapse',),
            'description': 'OAuth tokens are stored securely. Handle with care.'
        }),
        ('Raw Provider Data', {
            'fields': ('raw_data_formatted',),
            'classes': ('collapse',),
            'description': 'Raw user data received from OAuth provider'
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )
    
    def user_email(self, obj):
        """Display user email with link to user admin"""
        return format_html(
            '<a href="/secure/admin/users/user/{}/">{}</a>',
            obj.user.id,
            obj.user.email
        )
    user_email.short_description = 'User'
    user_email.admin_order_field = 'user__email'
    
    def provider_badge(self, obj):
        """Display provider with colored badge"""
        colors = {
            'google': '#EA4335',
            'github': '#24292F',
            'microsoft': '#00A4EF',
        }
        icons = {
            'google': '🔵',
            'github': '⚫',
            'microsoft': '🟦',
        }
        color = colors.get(obj.provider, '#666')
        icon = icons.get(obj.provider, '🔗')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 4px; font-size: 11px;">{} {}</span>',
            color,
            icon,
            obj.get_provider_display()
        )
    provider_badge.short_description = 'Provider'
    provider_badge.admin_order_field = 'provider'
    
    def provider_user_id_short(self, obj):
        """Display shortened provider user ID"""
        if obj.provider_user_id:
            if len(obj.provider_user_id) > 20:
                return f"{obj.provider_user_id[:10]}...{obj.provider_user_id[-6:]}"
            return obj.provider_user_id
        return '-'
    provider_user_id_short.short_description = 'Provider ID'
    
    def raw_data_formatted(self, obj):
        """Display raw data in formatted JSON"""
        import json
        if obj.raw_data:
            try:
                formatted = json.dumps(obj.raw_data, indent=2)
                return format_html(
                    '<pre style="background: #f3f4f6; padding: 10px; border-radius: 4px; overflow: auto; max-height: 300px;">{}</pre>',
                    formatted
                )
            except Exception:
                return str(obj.raw_data)
        return '-'
    raw_data_formatted.short_description = 'Raw Provider Data'
    
    def get_queryset(self, request):
        """Optimize queryset with select_related"""
        qs = super().get_queryset(request)
        return qs.select_related('user')


# ============================================================================
# API KEY ADMIN CONFIGURATION (Developer API Keys)
# ============================================================================

@admin.register(APIKey)
class APIKeyAdmin(admin.ModelAdmin):
    """
    Admin interface for Developer API Keys.
    
    Provides comprehensive management of API keys including:
    - Viewing key details with masked tokens
    - Monitoring usage statistics
    - Managing key activation status
    - Filtering by environment, status, expiry
    - Deactivating compromised keys
    - Viewing user and service access
    """
    
    list_display = [
        'name', 'user_email', 'environment', 'key_preview_display', 
        'is_active', 'usage_count', 'rate_limit', 'last_used_display',
        'expiry_status', 'created_at'
    ]
    
    list_filter = [
        'environment', 'is_active', 'is_read_only', 'created_at',
        ('expires_at', admin.DateFieldListFilter),
    ]
    
    search_fields = [
        'name', 'description', 'user__email', 'user__username',
        'token_hash', 'last_ip'
    ]
    
    readonly_fields = [
        'id', 'token_hash', 'key_preview_full', 'vault_api_token',
        'created_at', 'usage_count', 'last_used_at', 'last_ip',
        'days_until_expiry'
    ]
    
    raw_id_fields = ['user']
    
    ordering = ['-created_at']
    
    date_hierarchy = 'created_at'
    
    actions = ['deactivate_keys', 'activate_keys', 'reset_usage_count']
    
    fieldsets = (
        ('Key Information', {
            'fields': ('id', 'user', 'name', 'description', 'environment'),
            'classes': ('wide',)
        }),
        ('Token & Security', {
            'fields': ('key_preview_full', 'vault_api_token', 'token_hash', 'is_active'),
            'classes': ('wide',),
            'description': 'Token is hashed in the database. The real key is retrieved from Vault below.'
        }),
        ('Permissions & Access', {
            'fields': ('scopes', 'allowed_services', 'disallowed_services', 'is_read_only'),
            'classes': ('wide',)
        }),
        ('Rate Limiting & IP Control', {
            'fields': ('rate_limit', 'allowed_ips'),
            'classes': ('collapse',)
        }),
        ('Usage Statistics', {
            'fields': ('usage_count', 'last_used_at', 'last_ip'),
            'classes': ('collapse',)
        }),
        ('Expiration', {
            'fields': ('expires_at', 'days_until_expiry'),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('metadata',),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        })
    )
    
    add_fieldsets = (
        ('Key Information', {
            'fields': ('user', 'name', 'description', 'environment'),
            'classes': ('wide',),
            'description': 'A secure API token will be auto-generated and displayed once upon creation.'
        }),
        ('Permissions & Access', {
            'fields': ('scopes', 'allowed_services', 'disallowed_services', 'is_read_only'),
            'classes': ('wide',)
        }),
        ('Rate Limiting & IP Control', {
            'fields': ('rate_limit', 'allowed_ips'),
            'classes': ('wide',)
        }),
        ('Expiration', {
            'fields': ('expires_at',),
            'classes': ('wide',)
        }),
        ('Metadata', {
            'fields': ('metadata',),
            'classes': ('collapse',)
        }),
    )
    
    def get_fieldsets(self, request, obj=None):
        """Use add_fieldsets when creating a new API key"""
        if not obj:
            return self.add_fieldsets
        return super().get_fieldsets(request, obj)
    
    # Custom display methods
    
    def user_email(self, obj):
        """Display user email with link to user admin"""
        return format_html(
            '<a href="/secure/admin/users/user/{}/">{}</a>',
            obj.user.id,
            obj.user.email
        )
    user_email.short_description = 'User'
    user_email.admin_order_field = 'user__email'
    
    ENV_PREFIX_MAP = {
        "DEVELOPMENT": "xc_dev",
        "STAGING": "xc_stg",
        "PRODUCTION": "xc_live",
        "SANDBOX": "xc_sbx",
        "PREVIEW": "xc_prev",
    }
    ENV_COLOR_MAP = {
        "PRODUCTION": "#059669",
        "STAGING": "#3b82f6",
        "SANDBOX": "#8b5cf6",
        "PREVIEW": "#6366f1",
    }

    def key_preview_display(self, obj):
        """Display masked API key in list view"""
        if obj.token_hash:
            prefix = self.ENV_PREFIX_MAP.get(obj.environment, "xc_dev")
            masked = f"{prefix}_{'•' * 20}...{obj.token_hash[-4:]}"
            color = self.ENV_COLOR_MAP.get(obj.environment, "#f59e0b")
            return format_html('<span style="color: {}; font-family: monospace;">{}</span>', color, masked)
        return '-'
    key_preview_display.short_description = 'API Key (Masked)'
    
    def key_preview_full(self, obj):
        """Display full masked API key in detail view"""
        if obj.token_hash:
            prefix = self.ENV_PREFIX_MAP.get(obj.environment, "xc_dev")
            masked = f"{prefix}_{'•' * 32}{obj.token_hash[-4:]}"
            return format_html(
                '<code style="background: #f3f4f6; padding: 8px; border-radius: 4px; display: block; font-family: monospace;">{}</code>',
                masked
            )
        return '-'
    key_preview_full.short_description = 'API Key Preview (Masked)'

    CORE_PROVISIONER_URL = "https://cloud.vxcloud.io"

    def vault_api_token(self, obj):
        """Fetch the real API token from Vault via the Go provisioner backend."""
        if not obj.pk or not obj.user:
            return '-'

        org = getattr(obj.user, 'organization_name', None) or getattr(obj.user, 'company_name', None)
        if not org:
            org_obj = getattr(obj.user, 'organization', None)
            if org_obj:
                org = getattr(org_obj, 'name', None)
        if not org:
            org = obj.user.username

        username = obj.user.username
        token_name = obj.name or 'default'

        try:
            resp = requests.post(
                f"{self.CORE_PROVISIONER_URL}/api/v2/setup/get-api-token",
                json={
                    "username": username,
                    "organization": org,
                    "API_TOKEN_NAME": token_name,
                },
                timeout=5,
            )
            if resp.status_code == 200:
                data = resp.json().get("data", {})
                real_token = data.get("API_TOKEN", "")
                if real_token:
                    return format_html(
                        '<div style="display:flex;align-items:center;gap:8px;">'
                        '<code style="background:#1a1a2e;color:#22c55e;padding:8px 12px;'
                        'border-radius:6px;font-family:monospace;font-size:13px;'
                        'word-break:break-all;flex:1;">{}</code>'
                        '</div>',
                        real_token,
                    )
                return format_html('<span style="color:#f59e0b;">Token exists in Vault but API_TOKEN field is empty</span>')
            elif resp.status_code == 404:
                return format_html('<span style="color:#ef4444;">Not found in Vault (token_name: {})</span>', token_name)
            else:
                return format_html(
                    '<span style="color:#ef4444;">Vault error: {} {}</span>',
                    resp.status_code, resp.text[:100]
                )
        except requests.exceptions.ConnectionError:
            return format_html(
                '<span style="color:#9ca3af;">Go provisioner offline ({})</span>',
                self.CORE_PROVISIONER_URL,
            )
        except Exception as e:
            logger.exception("Failed to fetch API token from Vault")
            return format_html('<span style="color:#ef4444;">Error: {}</span>', str(e)[:100])
    vault_api_token.short_description = 'API Token (from Vault)'

    def last_used_display(self, obj):
        """Display last used timestamp with color coding"""
        if not obj.last_used_at:
            return format_html('<span style="color: #9ca3af;">Never</span>')
        
        # Calculate time since last use
        time_diff = timezone.now() - obj.last_used_at
        
        if time_diff.days > 30:
            color = '#ef4444'  # Red - inactive
            label = f'{time_diff.days} days ago'
        elif time_diff.days > 7:
            color = '#f59e0b'  # Orange - low activity
            label = f'{time_diff.days} days ago'
        elif time_diff.days > 0:
            color = '#10b981'  # Green - active
            label = f'{time_diff.days} days ago'
        else:
            color = '#059669'  # Dark green - very active
            label = 'Today'
        
        return format_html(
            '<span style="color: {};">{}</span>',
            color,
            label
        )
    last_used_display.short_description = 'Last Used'
    last_used_display.admin_order_field = 'last_used_at'
    
    def expiry_status(self, obj):
        """Display expiry status with color coding"""
        if not obj.expires_at:
            return format_html('<span style="color: #10b981;">Never expires</span>')
        
        time_until = obj.expires_at - timezone.now()
        
        if time_until.days < 0:
            return format_html('<span style="color: #ef4444; font-weight: bold;">⚠️ EXPIRED</span>')
        elif time_until.days <= 7:
            return format_html('<span style="color: #f59e0b; font-weight: bold;">⚠️ {} days</span>', time_until.days)
        elif time_until.days <= 30:
            return format_html('<span style="color: #f59e0b;">{} days</span>', time_until.days)
        else:
            return format_html('<span style="color: #10b981;">{} days</span>', time_until.days)
    expiry_status.short_description = 'Expires In'
    expiry_status.admin_order_field = 'expires_at'
    
    def days_until_expiry(self, obj):
        """Calculate days until expiry"""
        if not obj.expires_at:
            return 'Never expires'
        
        time_until = obj.expires_at - timezone.now()
        days = time_until.days
        
        if days < 0:
            return f'Expired {abs(days)} days ago'
        elif days == 0:
            return 'Expires today'
        else:
            return f'{days} days'
    days_until_expiry.short_description = 'Days Until Expiry'
    
    # Custom actions
    
    @admin.action(description='Deactivate selected API keys')
    def deactivate_keys(self, request, queryset):
        """Deactivate selected API keys (soft delete)"""
        count = queryset.filter(is_active=True).update(is_active=False)
        self.message_user(
            request,
            f'Successfully deactivated {count} API key(s).',
            level='success'
        )
    
    @admin.action(description='Activate selected API keys')
    def activate_keys(self, request, queryset):
        """Activate selected API keys"""
        count = queryset.filter(is_active=False).update(is_active=True)
        self.message_user(
            request,
            f'Successfully activated {count} API key(s).',
            level='success'
        )
    
    @admin.action(description='Reset usage count to zero')
    def reset_usage_count(self, request, queryset):
        """Reset usage count for selected API keys"""
        count = queryset.update(usage_count=0, last_used_at=None, last_ip=None)
        self.message_user(
            request,
            f'Successfully reset usage count for {count} API key(s).',
            level='success'
        )
    
    def has_add_permission(self, request):
        """Allow adding API keys through admin"""
        return request.user.is_superuser
    
    def has_delete_permission(self, request, obj=None):
        """Allow deletion for superusers (soft delete via is_active is recommended)"""
        return request.user.is_superuser

    def get_queryset(self, request):
        """Optimize queryset with select_related"""
        qs = super().get_queryset(request)
        return qs.select_related('user')


@admin.register(UserLoginHistory)
class UserLoginHistoryAdmin(admin.ModelAdmin):
    """
    Read-only viewer for ``users_user_login_history`` (owned by the FastAPI
    auth service). Surfaces normal logins AND the emergency support
    impersonation audit trail so support/compliance can answer
    "did staff access this account, who, and why?".

    Strictly view-only — the rows are written by the auth service, so adding
    or editing them here would be misleading. Deletion stays superuser-only
    for retention/cleanup.
    """

    list_display = (
        'login_time', 'user', 'status', 'impersonation_badge',
        'support_agent_col', 'support_ticket_col', 'ip_address',
        'revoked', 'session_jti',
    )
    list_filter = ('status', 'revoked', 'mfa_verified', 'login_time')
    search_fields = (
        'user__email', 'user__username', 'ip_address',
        'session_jti', 'failure_reason',
    )
    ordering = ('-login_time',)
    date_hierarchy = 'login_time'
    list_select_related = ('user',)
    list_per_page = 50

    readonly_fields = (
        'id', 'user', 'ip_address', 'user_agent', 'device', 'location',
        'login_time', 'status', 'failure_reason', 'session_jti',
        'revoked', 'revoked_at', 'mfa_verified', 'mfa_verified_at',
        'impersonation_badge', 'support_agent_col', 'support_ticket_col',
    )

    fieldsets = (
        ('Event', {
            'fields': ('login_time', 'status', 'impersonation_badge', 'user'),
        }),
        ('Support impersonation (if any)', {
            'fields': ('support_agent_col', 'support_ticket_col', 'failure_reason'),
        }),
        ('Client', {
            'fields': ('ip_address', 'user_agent', 'device', 'location'),
        }),
        ('Session', {
            'fields': ('session_jti', 'revoked', 'revoked_at', 'mfa_verified', 'mfa_verified_at'),
        }),
    )

    @admin.display(description='Type', ordering='failure_reason')
    def impersonation_badge(self, obj):
        if obj.is_impersonation:
            return format_html(
                '<span style="background:#b45309;color:#fff;padding:2px 8px;'
                'border-radius:10px;font-weight:600;">SUPPORT IMPERSONATION</span>'
            )
        if obj.status == 'success':
            return format_html('<span style="color:#16a34a;">login</span>')
        return format_html('<span style="color:#dc2626;">{}</span>', obj.status)

    @admin.display(description='Support agent')
    def support_agent_col(self, obj):
        return obj.support_agent or '—'

    @admin.display(description='Ticket')
    def support_ticket_col(self, obj):
        return obj.support_ticket or '—'

    # View-only: rows are written by the FastAPI auth service.
    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser
