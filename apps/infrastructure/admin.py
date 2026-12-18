"""
Infrastructure Admin Module

This module configures the Django admin interface for the infrastructure app.
It provides admin views for managing workspaces, cloud operations, deployments,
and related models with proper user details linking and filtering.
"""

from django.contrib import admin
from django.utils.html import format_html
from .models import (
    Workspace,
    CloudOperation,
    SiteSettings,
    WorkflowDefinition,
    IaCTemplate,
    BillingSnapshot,
    CloudMetrics,
    WebHosting,
    Namespace,
    DomainRegistrar,
    # AI-related models
    AIAgentQuery,
    AIAgentRecommendation,
    MCPServerRegistry,
    AIAgentConfiguration,
    ChatConversation,
    ChatMessage,
    AgentSession,
    # ProdxAgent 5.2 models
    AgentContext,
    ObservabilityIncident,
    ObservabilityAlert,
    NetworkConfiguration,
    CodeSnippet,
    CloudConversationHistory,
    CloudSolution,
    CloudDeploymentHistory,
    CloudCostTracking,
    ObservabilityQuery,
    ObservabilityMetric,
    AgentConversations,
    # AI Model & Agent Registry tables
    AIModelRegistry,
    AgentDefinition,
    ModelUsageTracking,
    TenantModelPreference,
    VibeCodingSession,
    GenericRecord,
    # Agent Control (Azure AI Foundry-style)
    Tenant,
    AgentControlModel,
    ModelMetadata,
    ModelDeployment,
    Eval,
    RequestLog,
    BenchmarkResult,
    FineTuningJob,
    EvalRun,
    # Agent Control - Migration 003: Agents, Knowledge, Tools, Datasets, WebAssets, Workflows
    AgentControlAgent,
    KnowledgeBase,
    TrainingJob,
    AgentControlTool,
    Dataset,
    WebAsset,
    AgentControlWorkflow,
    # VxChrono - Scheduled Execution Framework
    VxChronoGoal,
    VxChronoSchedule,
    VxChronoRun,
    VxChronoTask,
    VxChronoCheckpoint,
    VxChronoArtifact,
    VxChronoPolicy,
    VxChronoToolInvocation,
    # AGI Universal
    AGIUniversal,
    # New CI/CD & Studio Models
    Pipeline, Build, Deployment, PipelineEnvVar, GitRepository, Webhook, Template, PipelineHistory,
    StudioProject, StudioRuntime, ProjectCollaborator,
    # Previously unregistered models
    WorkflowExecution, NodeExecutionResult, WorkflowValidation, WorkflowTemplate, CredentialConnection,
    # Audit System
    AuditEventAck,
)

@admin.register(Workspace)
class WorkspaceAdmin(admin.ModelAdmin):
    """
    Admin configuration for the Workspace model.
    
    Provides a detailed view of workspaces with user information and
    related deployments.
    """
    
    list_display = ('name', 'user', 'organization', 'created_at', 'is_active')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'user__email', 'organization__name')
    readonly_fields = ('id', 'created_at', 'updated_at')
    
    def get_insta_node(self, obj):
        """Display InstaNodeBox with link to admin"""
        if obj.insta_node:
            return format_html('<a href="/secure/admin/users/instanodebox/{}/">{}</a>', 
                             obj.insta_node.id, obj.insta_node.hostname or 'Unnamed Box')
        return '-'
    get_insta_node.short_description = 'InstaNodeBox'
    get_insta_node.admin_order_field = 'insta_node__hostname'
    
    def user_email(self, obj):
        """Display user's email with link to user admin"""
        return obj.user.email
    user_email.short_description = 'User Email'
    
    def organization_name(self, obj):
        """Display organization name with link to organization admin"""
        return obj.organization.name if obj.organization else '-'
    organization_name.short_description = 'Organization'

@admin.register(CloudOperation)
class CloudOperationAdmin(admin.ModelAdmin):
    """
    Admin configuration for the CloudOperation model.
    
    Provides a detailed view of cloud operations with workspace and
    user information.
    """
    
    list_display = ('id', 'operation_type', 'status', 'resource_type', 'resource_name', 'environment', 'domain_name', 'created_at')
    list_filter = ('status', 'operation_type', 'resource_type', 'environment', 'cloud_provider')
    search_fields = ('resource_name', 'domain_name', 'id', 'session_id')
    readonly_fields = ('id', 'created_at', 'updated_at')
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'workspace', 'operation_type', 'status', 'resource_type', 'resource_name', 'session_id', 'message', 'current_step')
        }),
        ('Environment and Domain Configuration', {
            'fields': (
                'environment',
                'domain_name',
                'custom_domain_name',
                'alternate_domain_names',
                'application_files_storage',
                'ssl_certificate_arn',
                'ssl_certificate_status',
                'dns_records',
                'dns_provider',
                'dns_zone_id'
            ),
            'classes': ('collapse',)
        }),
        ('Workflow Information', {
            'fields': ('workflow', 'workflow_state'),
            'classes': ('collapse',)
        }),
        ('Cloud Provider Information', {
            'fields': ('cloud_provider', 'cloud_region', 'cloud_account_id'),
            'classes': ('collapse',)
        }),
        ('Kubernetes Configuration', {
            'fields': ('kubernetes_namespace', 'kubernetes_cluster', 'kubernetes_context'),
            'classes': ('collapse',)
        }),
        ('State Management', {
            'fields': ('state_facts', 'state_path', 'state_backend', 'state_bucket', 'state_key'),
            'classes': ('collapse',)
        }),
        ('Source Code', {
            'fields': ('source_code', 'source_code_hash', 'source_code_format')
            ,
            'classes': ('collapse',)
        }),
        ('AI-Powered Insights', {
            'fields': (
                'ai_risk_assessment',
                'ai_completion_prediction',
                'ai_code_adopted',
                'user_modification_details',
                'query_terms',
                'inputs',
                'search_keys',
                'search_results',
                'ai_model_editable_field_1',
                'ai_model_editable_field_2',
                'ai_model_editable_field_3',
                'ai_model_editable_field_4',
                'ai_model_editable_field_5',
                'ai_model_editable_field_6'
            ),
            'classes': ('collapse',)
        }),
        ('Web Hosting Parameters', {
            'fields': (
                'web_hosting_params_1',
                'web_hosting_params_2',
                'web_hosting_params_3',
                'web_hosting_params_6'
            ),
            'classes': ('collapse',)
        }),
        ('Configuration', {
            'fields': ('configuration', 'error_message'),
            'classes': ('collapse',)
        }),
        ('Extended Fields', {
            'fields': (
                'extended_editable_field_1', 'extended_editable_field_2', 'extended_editable_field_3',
                'extended_editable_field_4', 'extended_editable_field_5',
                'extended_boolean_field_1', 'extended_boolean_field_2', 'extended_boolean_field_3',
                'extended_boolean_field_4', 'extended_boolean_field_5',
                'extended_json_field_1', 'extended_json_field_2', 'extended_json_field_3', 'extended_json_field_4',
                'extended_json_field_5', 'extended_json_field_6', 'extended_json_field_7', 'extended_json_field_8',
                'extended_json_field_9', 'extended_json_field_10'
            ),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )

@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    """
    Admin configuration for the SiteSettings model.
    
    Provides a detailed view of site settings with workspace information.
    """
    
    list_display = ('workspace_name', 'created_at', 'updated_at')
    list_filter = ('created_at', 'updated_at')
    search_fields = ('workspace__name', 'workspace__user__email')
    readonly_fields = ('id', 'created_at', 'updated_at')
    
    def workspace_name(self, obj):
        """Display workspace name with link to workspace admin"""
        return obj.workspace.name
    workspace_name.short_description = 'Workspace'
    workspace_name.admin_order_field = 'workspace__name'

@admin.register(WorkflowDefinition)
class WorkflowDefinitionAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'version', 'user', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at', 'user')
    search_fields = ('name', 'description', 'user__username', 'user__email', 'session_id')
    readonly_fields = ('id', 'created_at', 'updated_at')
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'name', 'version', 'description', 'user', 'is_active', 'session_id')
        }),
        ('Workflow Definition', {
            'fields': ('nodes', 'edges', 'configuration', 'layout')
        }),
        ('Version Control', {
            'fields': ('git_repository', 'git_branch', 'git_commit')
        }),
        ('AI-Powered Insights', {
            'fields': (
                'ai_workflow_suggestions',
                'ai_design_feedback',
                'ai_workflow_adopted',
                'user_modification_details',
                'query_terms',
                'inputs',
                'search_keys',
                'search_results',
                'ai_model',
                'ai_description',
                'ai_instruction',
                'ai_model_editable_field_1',
                'ai_model_editable_field_2',
                'ai_model_editable_field_3',
                'ai_model_editable_field_4',
                'ai_model_editable_field_5',
                'ai_model_editable_field_6'
            ),
            'classes': ('collapse',)
        }),
        ('System Information', {
            'fields': ('created_at', 'updated_at')
        }),
        ('Extended Fields', {
            'fields': (
                'extended_json_field_1', 'extended_json_field_2',
                'extended_json_field_3', 'extended_json_field_4',
                'extended_json_field_5', 'extended_json_field_6',
                'extended_editable_field_1', 'extended_editable_field_2',
                'extended_editable_field_3', 'extended_editable_field_4',
                'extended_editable_field_5',
                'extended_boolean_field_1', 'extended_boolean_field_2',
                'extended_boolean_field_3', 'extended_boolean_field_4',
                'extended_boolean_field_5',
                'extended_json_field_7', 'extended_json_field_8',
                'extended_json_field_9', 'extended_json_field_10'
            ),
            'classes': ('collapse',)
        })
    )

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user')

    class Meta:
        verbose_name = 'Workflow'
        verbose_name_plural = 'Workflows'

@admin.register(IaCTemplate)
class IaCTemplateAdmin(admin.ModelAdmin):
    list_display = ('name', 'version', 'format', 'is_active', 'created_at')
    list_filter = ('format', 'is_active', 'created_at')
    search_fields = ('name', 'description')
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'version', 'description', 'format', 'is_active')
        }),
        ('Source Code', {
            'fields': ('source_code',)
        }),
        ('Storage', {
            'fields': ('storage_backend', 'storage_bucket', 'storage_path', 'storage_url')
        }),
        ('Version Control', {
            'fields': ('git_repository', 'git_branch', 'git_commit', 'default_branch')
        }),
        ('Metadata', {
            'fields': ('cloud_provider', 'tags', 'parameters', 'outputs')
        }),
        ('AI-Powered Insights', {
            'fields': (
                'ai_compliance_score',
                'ai_security_vulnerabilities',
                'ai_template_adopted',
                'user_modification_details',
                'query_terms',
                'inputs',
                'search_keys',
                'search_results',
                'ai_model',
                'ai_description',
                'ai_instruction',
                'ai_model_editable_field_1',
                'ai_model_editable_field_2',
                'ai_model_editable_field_3',
                'ai_model_editable_field_4',
                'ai_model_editable_field_5',
                'ai_model_editable_field_6'
            ),
            'classes': ('collapse',)
        }),
        ('System Information', {
            'fields': ('created_at', 'updated_at')
        }),
        ('Extended Fields', {
            'fields': (
                'extended_json_field_1', 'extended_json_field_2',
                'extended_editable_field_1', 'extended_editable_field_2',
                'extended_editable_field_3', 'extended_editable_field_4',
                'extended_editable_field_5',
                'extended_boolean_field_1', 'extended_boolean_field_2',
                'extended_boolean_field_3', 'extended_boolean_field_4',
                'extended_boolean_field_5',
                'extended_json_field_3', 'extended_json_field_4',
                'extended_json_field_5', 'extended_json_field_6',
                'extended_json_field_7', 'extended_json_field_8',
                'extended_json_field_9', 'extended_json_field_10'
            ),
            'classes': ('collapse',)
        })
    )

    class Meta:
        verbose_name = 'IaC Template'
        verbose_name_plural = 'IaC Templates'

@admin.register(BillingSnapshot)
class BillingSnapshotAdmin(admin.ModelAdmin):
    """
    Admin configuration for the BillingSnapshot model.
    
    Provides a detailed view of billing snapshots with workspace and
    user information.
    """
    
    list_display = ('workspace_name', 'provider', 'snapshot_date', 'total_cost', 'currency', 'billing_status', 'created_at')
    list_filter = ('provider', 'billing_status', 'snapshot_date', 'created_at')
    search_fields = ('workspace__name', 'workspace__user__email', 'invoice_number', 'payment_reference')
    readonly_fields = ('id', 'created_at', 'updated_at')
    
    def workspace_name(self, obj):
        """Display workspace name with link to workspace admin"""
        return format_html('<a href="/secure/admin/infrastructure/workspace/{}/">{}</a>', 
                         obj.workspace.id, obj.workspace.name)
    workspace_name.short_description = 'Workspace'
    workspace_name.admin_order_field = 'workspace__name'
    
    def user_email(self, obj):
        """Display user's email with link to user admin"""
        return format_html('<a href="/secure/admin/users/user/{}/">{}</a>', 
                         obj.workspace.user.id, obj.workspace.user.email)
    user_email.short_description = 'User Email'
    
    def organization_name(self, obj):
        """Display organization name with link to organization admin"""
        if obj.workspace.organization:
            return format_html('<a href="/secure/admin/users/organization/{}/">{}</a>', 
                             obj.workspace.organization.id, obj.workspace.organization.name)
        return '-'
    organization_name.short_description = 'Organization'
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'workspace', 'provider', 'snapshot_date', 'total_cost', 'currency')
        }),
        ('Billing Details', {
            'fields': (
                'billing_period_start',
                'billing_period_end',
                'billing_status',
                'payment_method',
                'invoice_number',
                'payment_due_date',
                'payment_date',
                'payment_reference'
            )
        }),
        ('Cost Analysis', {
            'fields': ('breakdown', 'cost_allocation_tags', 'optimization_recommendations')
        }),
        ('AI-Powered Insights', {
            'fields': (
                'ai_savings_estimate',
                'ai_cost_forecasting',
                'ai_recommendation_accepted',
                'ai_output_impact',
                'user_modification_details',
                'query_terms',
                'inputs',
                'search_keys',
                'search_results'
            ),
            'classes': ('collapse',)
        }),
        ('System Information', {
            'fields': ('created_at', 'updated_at')
        })
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            'workspace',
            'workspace__user',
            'workspace__organization'
        )

@admin.register(CloudMetrics)
class CloudMetricsAdmin(admin.ModelAdmin):
    """
    Admin configuration for the CloudMetrics model.
    
    Provides a detailed view of cloud metrics with workspace and
    user information.
    """
    
    list_display = ('workspace_name', 'provider', 'metric_type', 'resource_type', 'metric_unit', 'timestamp', 'alert_enabled')
    list_filter = ('provider', 'metric_type', 'resource_type', 'alert_enabled', 'timestamp')
    search_fields = ('workspace__name', 'workspace__user__email', 'resource_id', 'metric_type')
    readonly_fields = ('id', 'created_at', 'updated_at')
    
    def workspace_name(self, obj):
        """Display workspace name with link to workspace admin"""
        return format_html('<a href="/secure/admin/infrastructure/workspace/{}/">{}</a>', 
                         obj.workspace.id, obj.workspace.name)
    workspace_name.short_description = 'Workspace'
    workspace_name.admin_order_field = 'workspace__name'
    
    def user_email(self, obj):
        """Display user's email with link to user admin"""
        return format_html('<a href="/secure/admin/users/user/{}/">{}</a>', 
                         obj.workspace.user.id, obj.workspace.user.email)
    user_email.short_description = 'User Email'
    
    def organization_name(self, obj):
        """Display organization name with link to organization admin"""
        if obj.workspace.organization:
            return format_html('<a href="/secure/admin/users/organization/{}/">{}</a>', 
                             obj.workspace.organization.id, obj.workspace.organization.name)
        return '-'
    organization_name.short_description = 'Organization'
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'workspace', 'provider', 'metric_type', 'resource_type', 'resource_id')
        }),
        ('Metric Details', {
            'fields': (
                'metric_unit',
                'aggregation_method',
                'metric_data',
                'metric_tags'
            )
        }),
        ('Alert Configuration', {
            'fields': (
                'alert_enabled',
                'threshold_values',
                'alert_conditions'
            )
        }),
        ('AI-Powered Insights', {
            'fields': (
                'query_terms',
                'inputs',
                'search_keys',
                'search_results'
            ),
            'classes': ('collapse',)
        }),
        ('System Information', {
            'fields': ('created_at', 'updated_at')
        }),
        ('Extended Fields', {
            'fields': (
                'extended_editable_field_1',
                'extended_editable_field_2',
                'extended_editable_field_3',
                'extended_editable_field_4',
                'extended_editable_field_5',
                'extended_boolean_field_1',
                'extended_boolean_field_2',
                'extended_boolean_field_3',
                'extended_boolean_field_4',
                'extended_boolean_field_5',
                'extended_json_field_1',
                'extended_json_field_2',
                'extended_json_field_3',
                'extended_json_field_4',
                'extended_json_field_5'
            ),
            'classes': ('collapse',)
        })
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            'workspace',
            'workspace__user',
            'workspace__organization'
        )

@admin.register(WebHosting)
class WebHostingAdmin(admin.ModelAdmin):
    list_display = ('name', 'workspace', 'hosting_provider', 'domain_name', 'is_active', 'created_at')
    list_filter = ('is_active', 'hosting_provider', 'created_at')
    search_fields = ('name', 'domain_name', 'workspace__name')
    readonly_fields = ('id', 'created_at', 'updated_at')
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'workspace', 'name', 'is_active', 'hosting_provider', 'hosting_plan', 'hosting_region')
        }),
        ('Server Configuration', {
            'fields': ('server_type', 'server_configuration', 'server_os'),
            'classes': ('collapse',)
        }),
        ('Website Configuration', {
            'fields': ('domain_name', 'website_type', 'php_version', 'database_type', 'ssl_enabled', 'ssl_provider', 'ssl_expiry'),
            'classes': ('collapse',)
        }),
        ('Resource Limits', {
            'fields': ('bandwidth_limit', 'storage_limit', 'email_accounts_limit', 'database_limit'),
            'classes': ('collapse',)
        }),
        ('Backup Configuration', {
            'fields': ('backup_enabled', 'backup_frequency', 'backup_retention', 'last_backup'),
            'classes': ('collapse',)
        }),
        ('Security', {
            'fields': ('firewall_enabled', 'firewall_rules', 'ddos_protection', 'waf_enabled'),
            'classes': ('collapse',)
        }),
        ('Monitoring', {
            'fields': ('monitoring_enabled', 'alert_email', 'uptime_monitoring', 'resource_monitoring'),
            'classes': ('collapse',)
        }),
        ('Extended Configuration', {
            'fields': ('custom_configuration', 'environment_variables', 'deployment_hooks'),
            'classes': ('collapse',)
        }),
        ('State and Session', {
            'fields': ('state_facts', 'reports', 'session_id'),
            'classes': ('collapse',)
        }),
        ('AI-Powered Insights', {
            'fields': (
                'query_terms',
                'inputs',
                'search_keys',
                'search_results',
                'ai_model',
                'ai_instruction',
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
                'extended_editable_field_1', 'extended_editable_field_2', 'extended_editable_field_3',
                'extended_editable_field_4', 'extended_editable_field_5',
                'extended_boolean_field_1', 'extended_boolean_field_2', 'extended_boolean_field_3',
                'extended_boolean_field_4', 'extended_boolean_field_5',
                'extended_json_field_1', 'extended_json_field_2', 'extended_json_field_3',
                'extended_json_field_4', 'extended_json_field_5', 'extended_json_field_6',
                'extended_json_field_7', 'extended_json_field_8',
                'extended_json_field_9', 'extended_json_field_10'
            ),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )

@admin.register(Namespace)
class NamespaceAdmin(admin.ModelAdmin):
    list_display = ('name', 'workspace', 'environment', 'is_active', 'created_at')
    list_filter = ('is_active', 'environment', 'created_at')
    search_fields = ('name', 'workspace__name')
    readonly_fields = ('id', 'created_at', 'updated_at')
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'workspace', 'name', 'environment', 'is_active')
        }),
        ('Namespace Configuration', {
            'fields': ('description', 'labels', 'annotations'),
            'classes': ('collapse',)
        }),
        ('Resource Quotas', {
            'fields': ('cpu_limit', 'memory_limit', 'storage_limit', 'pod_limit'),
            'classes': ('collapse',)
        }),
        ('Network Configuration', {
            'fields': ('network_policies', 'ingress_rules', 'egress_rules'),
            'classes': ('collapse',)
        }),
        ('Security', {
            'fields': ('service_accounts', 'rbac_rules', 'pod_security_policies'),
            'classes': ('collapse',)
        }),
        ('Monitoring', {
            'fields': ('monitoring_enabled', 'alert_configuration', 'logging_enabled', 'log_retention_days'),
            'classes': ('collapse',)
        }),
        ('State and Reports', {
            'fields': ('state_facts', 'reports'),
            'classes': ('collapse',)
        }),
        ('AI-Powered Insights', {
            'fields': (
                'query_terms',
                'inputs',
                'search_keys',
                'search_results',
                'ai_model',
                'ai_instruction',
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
                'extended_editable_field_1', 'extended_editable_field_2', 'extended_editable_field_3',
                'extended_editable_field_4', 'extended_editable_field_5',
                'extended_boolean_field_1', 'extended_boolean_field_2', 'extended_boolean_field_3',
                'extended_boolean_field_4', 'extended_boolean_field_5',
                'extended_json_field_1', 'extended_json_field_2', 'extended_json_field_3',
                'extended_json_field_4', 'extended_json_field_5', 'extended_json_field_6',
                'extended_json_field_7', 'extended_json_field_8',
                'extended_json_field_9', 'extended_json_field_10'
            ),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )

@admin.register(DomainRegistrar)
class DomainRegistrarAdmin(admin.ModelAdmin):
    list_display = ('domain_name', 'provider', 'registration_date', 'expiry_date', 'auto_renew', 'is_active', 'created_at')
    list_filter = ('is_active', 'provider', 'auto_renew')
    search_fields = ('domain_name', 'name', 'provider')
    readonly_fields = ('id', 'created_at', 'updated_at')
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'workspace', 'name', 'provider', 'is_active')
        }),
        ('Domain Information', {
            'fields': ('domain_name', 'registration_date', 'expiry_date', 'auto_renew', 'domain_status'),
            'classes': ('collapse',)
        }),
        ('Contact Information', {
            'fields': ('registrant_contact', 'admin_contact', 'technical_contact', 'billing_contact'),
            'classes': ('collapse',)
        }),
        ('DNS Configuration', {
            'fields': ('nameservers', 'dns_records', 'dns_provider'),
            'classes': ('collapse',)
        }),
        ('SSL/TLS Certificates', {
            'fields': ('ssl_certificates', 'ssl_provider', 'ssl_auto_renewal'),
            'classes': ('collapse',)
        }),
        ('Domain Privacy', {
            'fields': ('privacy_protection', 'privacy_provider'),
            'classes': ('collapse',)
        }),
        ('Domain Lock Settings', {
            'fields': ('transfer_lock', 'registrar_lock'),
            'classes': ('collapse',)
        }),
        ('Additional Services', {
            'fields': ('email_forwarding', 'domain_forwarding', 'dnssec_enabled'),
            'classes': ('collapse',)
        }),
        ('State and Reports', {
            'fields': ('state_facts', 'reports'),
            'classes': ('collapse',)
        }),
        ('AI-Powered Insights', {
            'fields': (
                'query_terms',
                'inputs',
                'search_keys',
                'search_results',
                'ai_model',
                'ai_instruction',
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
                'extended_editable_field_1', 'extended_editable_field_2', 'extended_editable_field_3',
                'extended_editable_field_4', 'extended_editable_field_5',
                'extended_boolean_field_1', 'extended_boolean_field_2', 'extended_boolean_field_3',
                'extended_boolean_field_4', 'extended_boolean_field_5',
                'extended_json_field_1', 'extended_json_field_2', 'extended_json_field_3',
                'extended_json_field_4', 'extended_json_field_5', 'extended_json_field_6',
                'extended_json_field_7', 'extended_json_field_8',
                'extended_json_field_9', 'extended_json_field_10'
            ),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )



# ==================== AI-RELATED ADMIN CONFIGURATIONS ====================

@admin.register(AIAgentQuery)
class AIAgentQueryAdmin(admin.ModelAdmin):
    list_display = ('id', 'query_type', 'intent_category', 'priority', 'status', 'ai_model_used', 'ai_processing_time_ms', 'owner_username', 'workspace_name', 'created_at')
    list_filter = ('query_type', 'priority', 'status', 'created_at')
    search_fields = ('query_text', 'owner_username', 'owner_email', 'workspace_name')
    readonly_fields = ('id', 'created_at', 'updated_at', 'processed_at', 'completed_at')

@admin.register(AIAgentRecommendation)
class AIAgentRecommendationAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'recommendation_type', 'confidence_score', 'priority_rank', 'risk_level', 'status', 'estimated_savings', 'created_at')
    list_filter = ('recommendation_type', 'risk_level', 'status', 'created_at')
    search_fields = ('title', 'description')
    readonly_fields = ('id', 'created_at', 'updated_at')

@admin.register(MCPServerRegistry)
class MCPServerRegistryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'server_type', 'endpoint_url', 'protocol_version', 'status', 'is_enabled', 'total_requests', 'created_at')
    list_filter = ('server_type', 'status', 'is_enabled', 'created_at')
    search_fields = ('name', 'endpoint_url', 'description')
    readonly_fields = ('id', 'created_at', 'updated_at')

@admin.register(AIAgentConfiguration)
class AIAgentConfigurationAdmin(admin.ModelAdmin):
    list_display = ('id', 'config_key', 'config_type', 'scope', 'environment', 'is_active', 'ai_model_provider', 'ai_model_name', 'priority', 'created_at')
    list_filter = ('config_type', 'scope', 'environment', 'is_active', 'created_at')
    search_fields = ('config_key', 'description', 'ai_model_name', 'owner_username')
    readonly_fields = ('id', 'created_at', 'updated_at')

@admin.register(ChatConversation)
class ChatConversationAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'conversation_type', 'agent_type', 'status', 'message_count', 'priority_level', 'owner_username', 'created_at')
    list_filter = ('conversation_type', 'agent_type', 'status', 'created_at')
    search_fields = ('title', 'owner_username', 'current_topic')
    readonly_fields = ('id', 'created_at', 'updated_at', 'last_activity')

@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ('id', 'conversation', 'message_type', 'status', 'ai_model_used', 'ai_tokens_used', 'owner_username', 'content_preview', 'created_at')
    list_filter = ('message_type', 'status', 'created_at')
    search_fields = ('content', 'owner_username')
    readonly_fields = ('id', 'created_at', 'updated_at')

    def content_preview(self, obj):
        return (obj.content or '')[:80] + '...' if obj.content and len(obj.content) > 80 else obj.content
    content_preview.short_description = 'Content'

@admin.register(AgentSession)
class AgentSessionAdmin(admin.ModelAdmin):
    list_display = ('id', 'agent_type', 'status', 'session_type', 'created_at', 'last_activity')
    list_filter = ('agent_type', 'status', 'session_type', 'created_at')
    search_fields = ('session_token', 'agent_type')
    readonly_fields = ('id', 'created_at', 'updated_at', 'last_activity')
    fieldsets = (
        ('Session Information', {
            'fields': ('id', 'session_token', 'agent_type', 'status', 'session_type')
        }),
        ('Activity', {
            'fields': ('last_activity', 'expires_at', 'total_requests', 'successful_requests', 'failed_requests')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        })
    )


# =============================================================================
# ProdxAgent 5.2 ADMIN CONFIGURATIONS
# =============================================================================

@admin.register(AgentContext)
class AgentContextAdmin(admin.ModelAdmin):
    """Admin for agent context storage"""
    list_display = ('id', 'get_agent_type', 'context_type', 'updated_at')
    list_filter = ('context_type', 'updated_at')
    search_fields = ('context_type',)
    readonly_fields = ('id', 'created_at', 'updated_at')
    
    def get_agent_type(self, obj):
        return obj.session.agent_type if obj.session else '-'
    get_agent_type.short_description = 'Agent Type'
    get_agent_type.admin_order_field = 'session__agent_type'
    
    fieldsets = (
        ('Context Information', {
            'fields': ('id', 'session', 'context_type', 'context_data')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        })
    )


@admin.register(CloudConversationHistory)
class CloudConversationHistoryAdmin(admin.ModelAdmin):
    """Admin for cloud agent conversations"""
    list_display = ('id', 'session_id_short', 'message_type', 'content_preview', 'created_at')
    list_filter = ('message_type', 'created_at')
    search_fields = ('session_id', 'content')
    readonly_fields = ('id', 'created_at')
    date_hierarchy = 'created_at'
    
    def session_id_short(self, obj):
        return obj.session_id[:16] + '...' if len(obj.session_id) > 16 else obj.session_id
    session_id_short.short_description = 'Session ID'
    
    def content_preview(self, obj):
        return obj.content[:100] + '...' if len(obj.content) > 100 else obj.content
    content_preview.short_description = 'Content'
    
    fieldsets = (
        ('Message Information', {
            'fields': ('id', 'session_id', 'message_type', 'content', 'metadata')
        }),
        ('Timestamps', {
            'fields': ('created_at',)
        })
    )


@admin.register(CloudSolution)
class CloudSolutionAdmin(admin.ModelAdmin):
    """Admin for cloud solutions"""
    list_display = ('solution_id_short', 'provider', 'solution_type', 'created_at')
    list_filter = ('provider', 'solution_type', 'created_at')
    search_fields = ('solution_id', 'description', 'session_id')
    readonly_fields = ('id', 'created_at', 'updated_at')
    
    def solution_id_short(self, obj):
        return obj.solution_id[:16] + '...' if len(obj.solution_id) > 16 else obj.solution_id
    solution_id_short.short_description = 'Solution ID'
    
    fieldsets = (
        ('Solution Information', {
            'fields': ('id', 'session_id', 'solution_id', 'provider', 'solution_type')
        }),
        ('Code and Description', {
            'fields': ('solution_code', 'description', 'tags', 'metadata')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        })
    )


@admin.register(CloudDeploymentHistory)
class CloudDeploymentHistoryAdmin(admin.ModelAdmin):
    """Admin for cloud deployments"""
    list_display = ('deployment_id_short', 'provider', 'status', 'created_at', 'completed_at')
    list_filter = ('provider', 'status', 'created_at')
    search_fields = ('deployment_id', 'solution_id', 'session_id')
    readonly_fields = ('id', 'created_at')
    date_hierarchy = 'created_at'
    
    def deployment_id_short(self, obj):
        return obj.deployment_id[:16] + '...' if len(obj.deployment_id) > 16 else obj.deployment_id
    deployment_id_short.short_description = 'Deployment ID'
    
    fieldsets = (
        ('Deployment Information', {
            'fields': ('id', 'session_id', 'deployment_id', 'solution_id', 'provider', 'status')
        }),
        ('Configuration and Logs', {
            'fields': ('deployment_config', 'logs')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'completed_at')
        })
    )


@admin.register(CloudCostTracking)
class CloudCostTrackingAdmin(admin.ModelAdmin):
    """Admin for cloud cost tracking"""
    list_display = ('resource_id', 'provider', 'resource_type', 'estimated_cost', 'actual_cost', 'cost_period', 'created_at')
    list_filter = ('provider', 'resource_type', 'cost_period', 'created_at')
    search_fields = ('resource_id', 'session_id')
    readonly_fields = ('id', 'created_at')
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Resource Information', {
            'fields': ('id', 'session_id', 'resource_id', 'provider', 'resource_type')
        }),
        ('Cost Details', {
            'fields': ('estimated_cost', 'actual_cost', 'cost_period', 'metadata')
        }),
        ('Timestamps', {
            'fields': ('created_at',)
        })
    )


@admin.register(ObservabilityQuery)
class ObservabilityQueryAdmin(admin.ModelAdmin):
    """Admin for observability queries"""
    list_display = ('id', 'session_id_short', 'intent', 'query_preview', 'timestamp')
    list_filter = ('intent', 'timestamp')
    search_fields = ('session_id', 'user_query', 'response')
    readonly_fields = ('id', 'timestamp')
    date_hierarchy = 'timestamp'
    
    def session_id_short(self, obj):
        return obj.session_id[:16] + '...' if len(obj.session_id) > 16 else obj.session_id
    session_id_short.short_description = 'Session ID'
    
    def query_preview(self, obj):
        return obj.user_query[:80] + '...' if len(obj.user_query) > 80 else obj.user_query
    query_preview.short_description = 'Query'
    
    fieldsets = (
        ('Query Information', {
            'fields': ('id', 'session_id', 'user_query', 'intent', 'response', 'metadata')
        }),
        ('Timestamps', {
            'fields': ('timestamp',)
        })
    )


@admin.register(ObservabilityIncident)
class ObservabilityIncidentAdmin(admin.ModelAdmin):
    """Admin for observability incidents"""
    list_display = ('incident_id_short', 'title', 'severity', 'status', 'timestamp', 'resolved_at')
    list_filter = ('severity', 'status', 'timestamp')
    search_fields = ('incident_id', 'title', 'description')
    readonly_fields = ('id', 'timestamp')
    date_hierarchy = 'timestamp'
    list_editable = ('status',)
    
    def incident_id_short(self, obj):
        return obj.incident_id[:16] + '...' if len(obj.incident_id) > 16 else obj.incident_id
    incident_id_short.short_description = 'Incident ID'
    
    fieldsets = (
        ('Incident Information', {
            'fields': ('id', 'session', 'incident_id', 'title', 'description', 'severity', 'status')
        }),
        ('Analysis', {
            'fields': ('root_cause', 'resolution', 'metadata')
        }),
        ('Timestamps', {
            'fields': ('timestamp', 'resolved_at')
        })
    )


@admin.register(ObservabilityAlert)
class ObservabilityAlertAdmin(admin.ModelAdmin):
    """Admin for observability alerts"""
    list_display = ('alert_id_short', 'alert_name', 'severity', 'status', 'service', 'timestamp')
    list_filter = ('severity', 'status', 'service', 'timestamp')
    search_fields = ('alert_id', 'alert_name', 'message', 'service')
    readonly_fields = ('id', 'timestamp')
    date_hierarchy = 'timestamp'
    list_editable = ('status',)
    
    def alert_id_short(self, obj):
        return obj.alert_id[:16] + '...' if len(obj.alert_id) > 16 else obj.alert_id
    alert_id_short.short_description = 'Alert ID'
    
    fieldsets = (
        ('Alert Information', {
            'fields': ('id', 'session', 'alert_id', 'alert_name', 'severity', 'status')
        }),
        ('Details', {
            'fields': ('message', 'service', 'incident', 'metadata')
        }),
        ('Timestamps', {
            'fields': ('timestamp', 'resolved_at')
        })
    )


@admin.register(ObservabilityMetric)
class ObservabilityMetricAdmin(admin.ModelAdmin):
    """Admin for observability metrics"""
    list_display = ('id', 'session_id_short', 'metric_name', 'metric_value', 'service', 'timestamp')
    list_filter = ('metric_name', 'service', 'timestamp')
    search_fields = ('session_id', 'metric_name', 'service')
    readonly_fields = ('id', 'timestamp')
    date_hierarchy = 'timestamp'
    
    def session_id_short(self, obj):
        return obj.session_id[:16] + '...' if len(obj.session_id) > 16 else obj.session_id
    session_id_short.short_description = 'Session ID'
    
    fieldsets = (
        ('Metric Information', {
            'fields': ('id', 'session_id', 'metric_name', 'metric_value', 'service', 'metadata')
        }),
        ('Timestamps', {
            'fields': ('timestamp',)
        })
    )


@admin.register(NetworkConfiguration)
class NetworkConfigurationAdmin(admin.ModelAdmin):
    """Admin for network configurations"""
    list_display = ('id', 'get_agent_type', 'config_type', 'description_preview', 'created_at')
    list_filter = ('config_type', 'created_at')
    search_fields = ('configuration', 'description')
    readonly_fields = ('id', 'created_at')
    
    def get_agent_type(self, obj):
        return obj.session.agent_type if obj.session else '-'
    get_agent_type.short_description = 'Agent Type'
    
    def description_preview(self, obj):
        return obj.description[:80] + '...' if obj.description and len(obj.description) > 80 else obj.description
    description_preview.short_description = 'Description'
    
    fieldsets = (
        ('Configuration Information', {
            'fields': ('id', 'session', 'config_type', 'configuration', 'description')
        }),
        ('Metadata', {
            'fields': ('tags', 'metadata')
        }),
        ('Timestamps', {
            'fields': ('created_at',)
        })
    )


@admin.register(CodeSnippet)
class CodeSnippetAdmin(admin.ModelAdmin):
    """Admin for code snippets"""
    list_display = ('id', 'get_agent_type', 'language', 'description_preview', 'created_at')
    list_filter = ('language', 'created_at')
    search_fields = ('code', 'description')
    readonly_fields = ('id', 'created_at')
    date_hierarchy = 'created_at'
    
    def get_agent_type(self, obj):
        return obj.session.agent_type if obj.session else '-'
    get_agent_type.short_description = 'Agent Type'
    
    def description_preview(self, obj):
        return obj.description[:80] + '...' if obj.description and len(obj.description) > 80 else obj.description
    description_preview.short_description = 'Description'
    
    fieldsets = (
        ('Code Information', {
            'fields': ('id', 'session', 'language', 'code', 'description')
        }),
        ('Metadata', {
            'fields': ('tags', 'metadata')
        }),
        ('Timestamps', {
            'fields': ('created_at',)
        })
    )


@admin.register(AgentConversations)
class AgentConversationsAdmin(admin.ModelAdmin):
    """Admin for agent conversations (networking/coding)"""
    list_display = ('id', 'session_id_short', 'message_type', 'content_preview', 'created_at')
    list_filter = ('message_type', 'created_at')
    search_fields = ('session_id', 'content')
    readonly_fields = ('id', 'created_at')
    date_hierarchy = 'created_at'
    
    def session_id_short(self, obj):
        return obj.session_id[:16] + '...' if len(obj.session_id) > 16 else obj.session_id
    session_id_short.short_description = 'Session ID'
    
    def content_preview(self, obj):
        return obj.content[:100] + '...' if len(obj.content) > 100 else obj.content
    content_preview.short_description = 'Content'
    
    fieldsets = (
        ('Message Information', {
            'fields': ('id', 'session_id', 'message_type', 'content', 'metadata')
        }),
        ('Timestamps', {
            'fields': ('created_at',)
        })
    )


@admin.register(AIModelRegistry)
class AIModelRegistryAdmin(admin.ModelAdmin):
    """Admin for AI model registry"""
    list_display = ('model_id', 'name', 'provider', 'model_type', 'is_active', 'created_at')
    list_filter = ('provider', 'model_type', 'is_active')
    search_fields = ('model_id', 'name', 'provider')


@admin.register(AgentDefinition)
class AgentDefinitionAdmin(admin.ModelAdmin):
    """Admin for agent definitions"""
    list_display = ('agent_id', 'name', 'agent_type', 'is_active', 'created_at')
    list_filter = ('agent_type', 'is_system', 'is_active')
    search_fields = ('agent_id', 'name')


@admin.register(ModelUsageTracking)
class ModelUsageTrackingAdmin(admin.ModelAdmin):
    """Admin for model usage tracking"""
    list_display = ('model_id', 'agent_id', 'input_tokens', 'output_tokens', 'tenant_id', 'created_at')
    list_filter = ('agent_id', 'created_at')
    search_fields = ('model_id', 'session_id')
    date_hierarchy = 'created_at'


@admin.register(TenantModelPreference)
class TenantModelPreferenceAdmin(admin.ModelAdmin):
    """Admin for tenant model preferences"""
    list_display = ('agent_id', 'model_id', 'tenant_id', 'priority', 'is_active', 'created_at')
    list_filter = ('agent_id', 'is_active')
    search_fields = ('agent_id', 'model_id')


@admin.register(VibeCodingSession)
class VibeCodingSessionAdmin(admin.ModelAdmin):
    """Admin for vibe coding sessions"""
    list_display = ('id', 'vibe_mode', 'studio_project_id', 'created_at')
    list_filter = ('vibe_mode', 'created_at')
    search_fields = ('active_file_path',)


@admin.register(GenericRecord)
class GenericRecordAdmin(admin.ModelAdmin):
    """Admin for agnostic generic records"""
    list_display = ('id', 'record_type', 'slug', 'label', 'tenant_id', 'is_active', 'created_at')
    list_filter = ('record_type', 'is_active', 'created_at')
    search_fields = ('record_type', 'slug', 'label', 'description', 'value_char', 'value_text')


# --- Agent Control (Azure AI Foundry-style) ---

@admin.register(Tenant)
class TenantAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'is_active', 'tpm_limit', 'rpm_limit', 'created_at')
    list_filter = ('is_active',)
    search_fields = ('id', 'name')


@admin.register(AgentControlModel)
class AgentControlModelAdmin(admin.ModelAdmin):
    list_display = ('id', 'alias', 'tenant_id', 'state', 'source', 'model_type', 'is_deleted', 'created_at')
    list_filter = ('state', 'source', 'model_type', 'is_deleted')
    search_fields = ('id', 'alias', 'tenant_id', 'provider')


@admin.register(ModelMetadata)
class ModelMetadataAdmin(admin.ModelAdmin):
    list_display = ('id', 'model_id', 'ui_config_version', 'supports_streaming', 'supports_function_calling', 'max_tokens')
    list_filter = ('supports_streaming', 'supports_function_calling')
    search_fields = ('id', 'model_id')


@admin.register(ModelDeployment)
class ModelDeploymentAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'tenant_id', 'model_id', 'region', 'status', 'cost_usd', 'created_at')
    list_filter = ('status', 'region')
    search_fields = ('id', 'name', 'tenant_id', 'model_id')


@admin.register(Eval)
class EvalAdmin(admin.ModelAdmin):
    list_display = ('id', 'request_id', 'model_id', 'tenant_id', 'feedback_type', 'created_at')
    list_filter = ('feedback_type',)
    search_fields = ('id', 'request_id', 'model_id')


@admin.register(RequestLog)
class RequestLogAdmin(admin.ModelAdmin):
    list_display = ('id', 'request_id', 'tenant_id', 'endpoint', 'method', 'tokens_used', 'created_at')
    list_filter = ('method',)
    search_fields = ('id', 'request_id', 'tenant_id')


@admin.register(BenchmarkResult)
class BenchmarkResultAdmin(admin.ModelAdmin):
    list_display = ('id', 'model_id', 'benchmark_name', 'generation_quality_score', 'latency_ms', 'created_at')
    list_filter = ('benchmark_name',)
    search_fields = ('id', 'model_id')


@admin.register(FineTuningJob)
class FineTuningJobAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'tenant_id', 'base_model', 'status', 'progress', 'created_at')
    list_filter = ('status',)
    search_fields = ('id', 'name', 'tenant_id')


@admin.register(EvalRun)
class EvalRunAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'tenant_id', 'model_id', 'status', 'total_prompts', 'completed_prompts', 'created_at')
    list_filter = ('status',)
    search_fields = ('id', 'name', 'tenant_id', 'model_id')


# --- Agent Control Migration 003: Agents, Knowledge, Tools, Datasets, WebAssets, Workflows ---

@admin.register(AgentControlAgent)
class AgentControlAgentAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'tenant_id', 'model_id', 'status', 'last_run_at', 'created_at')
    list_filter = ('status',)
    search_fields = ('id', 'name', 'tenant_id', 'model_id')


@admin.register(KnowledgeBase)
class KnowledgeBaseAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'tenant_id', 'type', 'doc_count', 'size_bytes', 'status', 'created_at')
    list_filter = ('type', 'status')
    search_fields = ('id', 'name', 'tenant_id')


@admin.register(TrainingJob)
class TrainingJobAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'tenant_id', 'type', 'base_model', 'status', 'progress', 'created_at')
    list_filter = ('type', 'status')
    search_fields = ('id', 'name', 'tenant_id', 'base_model')


@admin.register(AgentControlTool)
class AgentControlToolAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'tenant_id', 'type', 'enabled', 'created_at')
    list_filter = ('type', 'enabled')
    search_fields = ('id', 'name', 'tenant_id')


@admin.register(Dataset)
class DatasetAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'tenant_id', 'type', 'format', 'row_count', 'size_bytes', 'status', 'created_at')
    list_filter = ('type', 'format', 'status')
    search_fields = ('id', 'name', 'tenant_id')


@admin.register(WebAsset)
class WebAssetAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'tenant_id', 'type', 'agent_id', 'views', 'interactions', 'status', 'created_at')
    list_filter = ('type', 'status')
    search_fields = ('id', 'name', 'tenant_id', 'agent_id')


@admin.register(AgentControlWorkflow)
class AgentControlWorkflowAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'tenant_id', 'status', 'trigger', 'created_at')
    list_filter = ('status',)
    search_fields = ('id', 'name', 'tenant_id')


# --- VxChrono: Scheduled Execution Framework ---

@admin.register(VxChronoGoal)
class VxChronoGoalAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'owner_user_id', 'mode', 'status', 'priority', 'continuous_enabled', 'is_paused', 'next_run_at', 'created_at')
    list_filter = ('mode', 'status', 'priority', 'continuous_enabled', 'is_paused')
    search_fields = ('id', 'name', 'owner_user_id', 'workspace_id', 'organization_id')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(VxChronoSchedule)
class VxChronoScheduleAdmin(admin.ModelAdmin):
    list_display = ('id', 'goal', 'schedule_type', 'status', 'timezone', 'cron_expr', 'next_run_at', 'last_triggered_at')
    list_filter = ('schedule_type', 'status', 'timezone')
    search_fields = ('id', 'goal__name', 'cron_expr', 'event_name')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(VxChronoRun)
class VxChronoRunAdmin(admin.ModelAdmin):
    list_display = ('id', 'goal', 'trigger_type', 'status', 'current_iteration', 'max_iterations', 'continuous_mode', 'started_at', 'completed_at')
    list_filter = ('trigger_type', 'status', 'continuous_mode')
    search_fields = ('id', 'goal__name', 'requested_by')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(VxChronoTask)
class VxChronoTaskAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'run', 'task_type', 'status', 'priority', 'assigned_agent', 'execution_backend', 'attempt_count', 'max_attempts')
    list_filter = ('status', 'priority', 'task_type', 'execution_backend')
    search_fields = ('id', 'name', 'run__id', 'assigned_agent', 'assigned_model')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(VxChronoCheckpoint)
class VxChronoCheckpointAdmin(admin.ModelAdmin):
    list_display = ('id', 'run', 'task', 'checkpoint_type', 'created_at')
    list_filter = ('checkpoint_type',)
    search_fields = ('id', 'run__id', 'task__id')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(VxChronoArtifact)
class VxChronoArtifactAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'artifact_type', 'goal', 'run', 'source_backend', 'status', 'created_at')
    list_filter = ('artifact_type', 'status', 'source_backend')
    search_fields = ('id', 'name', 'goal__name', 'run__id')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(VxChronoPolicy)
class VxChronoPolicyAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'goal', 'approval_mode', 'max_parallel_tasks', 'max_runtime_minutes', 'allow_git_push', 'allow_deploy', 'require_human_approval')
    list_filter = ('approval_mode', 'allow_git_push', 'allow_deploy', 'require_human_approval')
    search_fields = ('id', 'name', 'goal__name')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(VxChronoToolInvocation)
class VxChronoToolInvocationAdmin(admin.ModelAdmin):
    list_display = ('id', 'tool_name', 'run', 'task', 'backend', 'status', 'latency_ms', 'created_at')
    list_filter = ('status', 'backend')
    search_fields = ('id', 'tool_name', 'run__id', 'task__id', 'backend')
    readonly_fields = ('created_at', 'updated_at')


# --- AGI Universal ---

@admin.register(AGIUniversal)
class AGIUniversalAdmin(admin.ModelAdmin):
    list_display = ('id', 'entity_type', 'entity_subtype', 'title', 'tenant_id', 'owner_id', 'status', 'version', 'created_at')
    list_filter = ('entity_type', 'entity_subtype', 'status', 'version')
    search_fields = ('id', 'title', 'content', 'entity_type', 'entity_subtype', 'tenant_id', 'owner_id')
    readonly_fields = ('id', 'created_at', 'updated_at')
    fieldsets = (
        ('Identity', {
            'fields': ('id', 'tenant_id', 'owner_id', 'entity_type', 'entity_subtype')
        }),
        ('Content', {
            'fields': ('title', 'content', 'data')
        }),
        ('Relationships', {
            'fields': ('parent_id', 'related_ids')
        }),
        ('Lifecycle', {
            'fields': ('status', 'tags', 'context', 'version')
        }),
        ('AI Reserved', {
            'classes': ('collapse',),
            'fields': (
                'ai_model_editable_field_1', 'ai_model_editable_field_2',
                'ai_model_editable_field_3', 'ai_model_editable_field_4',
                'ai_model_editable_field_5', 'ai_model_editable_field_6',
            )
        }),
        ('Extended & Dynamic', {
            'classes': ('collapse',),
            'fields': ('extended_text_fields', 'extended_boolean_fields', 'extended_json_fields', 'dynamic_fields')
        }),
        ('Embedding', {
            'classes': ('collapse',),
            'fields': ('embedding',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at', 'deleted_at')
        }),
    )


# =============================================================================
# CI/CD & STUDIO ADMIN CONFIGURATIONS
# =============================================================================

@admin.register(Pipeline)
class PipelineAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'provider', 'repository_url', 'status', 'framework', 'created_at')
    list_filter = ('provider', 'status', 'framework', 'created_at')
    search_fields = ('name', 'slug', 'repository_url', 'repository_id')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Build)
class BuildAdmin(admin.ModelAdmin):
    list_display = ('id', 'pipeline', 'status', 'branch', 'build_number', 'duration_fmt', 'created_at')
    list_filter = ('status', 'branch', 'created_at')
    search_fields = ('commit_sha', 'commit_message', 'pipeline__name')
    readonly_fields = ('created_at', 'build_started_at', 'build_completed_at')
    
    def duration_fmt(self, obj):
        return f"{obj.build_duration}s" if obj.build_duration else "-"
    duration_fmt.short_description = "Duration"


@admin.register(Deployment)
class DeploymentAdmin(admin.ModelAdmin):
    list_display = ('id', 'pipeline', 'environment', 'status', 'deployment_target', 'deployed_at')
    list_filter = ('environment', 'status', 'deployment_target')
    search_fields = ('deployment_url', 'pipeline__name')
    readonly_fields = ('created_at', 'deployed_at')


@admin.register(GitRepository)
class GitRepositoryAdmin(admin.ModelAdmin):
    list_display = ('repository_name', 'provider', 'user', 'is_active', 'is_private', 'created_at')
    list_filter = ('provider', 'is_active', 'is_private')
    search_fields = ('repository_name', 'repository_url', 'user__email')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Webhook)
class WebhookAdmin(admin.ModelAdmin):
    list_display = ('pipeline', 'repository', 'is_active', 'last_triggered', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('webhook_url', 'pipeline__name')
    readonly_fields = ('created_at', 'updated_at', 'last_triggered')


@admin.register(PipelineEnvVar)
class PipelineEnvVarAdmin(admin.ModelAdmin):
    list_display = ('key', 'pipeline', 'environment', 'is_secret', 'updated_at')
    list_filter = ('environment', 'is_secret')
    search_fields = ('key', 'pipeline__name')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Template)
class TemplateAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'framework', 'is_public', 'usage_count', 'created_at')
    list_filter = ('category', 'framework', 'is_public')
    search_fields = ('name', 'description')
    readonly_fields = ('created_at', 'updated_at', 'usage_count')


@admin.register(PipelineHistory)
class PipelineHistoryAdmin(admin.ModelAdmin):
    list_display = ('event_type', 'pipeline', 'triggered_by', 'created_at')
    list_filter = ('event_type', 'created_at')
    search_fields = ('pipeline__name', 'triggered_by__email')
    readonly_fields = ('created_at',)


@admin.register(StudioProject)
class StudioProjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'owner', 'workspace', 'runtime_type', 'is_template', 'created_at')
    list_filter = ('runtime_type', 'is_template', 'created_at')
    search_fields = ('name', 'owner__email', 'workspace__name')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(StudioRuntime)
class StudioRuntimeAdmin(admin.ModelAdmin):
    list_display = ('project', 'status', 'container_id', 'subdomain', 'last_heartbeat')
    list_filter = ('status', 'created_at')
    search_fields = ('project__name', 'container_id', 'subdomain')
    readonly_fields = ('created_at', 'updated_at', 'last_heartbeat')


@admin.register(ProjectCollaborator)
class ProjectCollaboratorAdmin(admin.ModelAdmin):
    list_display = ('project', 'user', 'role', 'joined_at')
    list_filter = ('role', 'joined_at')
    search_fields = ('project__name', 'user__email')
    readonly_fields = ('joined_at',)


# =============================================================================
# Previously Unregistered Models
# =============================================================================

@admin.register(WorkflowExecution)
class WorkflowExecutionAdmin(admin.ModelAdmin):
    list_display = ('id', 'workflow', 'session_id', 'status', 'start_time', 'end_time', 'duration', 'created_by')
    list_filter = ('status', 'start_time')
    search_fields = ('session_id', 'workflow__name', 'created_by__email')
    readonly_fields = ('id', 'start_time', 'end_time', 'duration')


@admin.register(NodeExecutionResult)
class NodeExecutionResultAdmin(admin.ModelAdmin):
    list_display = ('id', 'workflow_execution', 'node_id', 'node_type', 'success', 'start_time', 'end_time', 'duration')
    list_filter = ('success', 'node_type', 'start_time')
    search_fields = ('node_id', 'node_type')
    readonly_fields = ('id', 'start_time', 'end_time', 'duration')


@admin.register(WorkflowValidation)
class WorkflowValidationAdmin(admin.ModelAdmin):
    list_display = ('id', 'workflow', 'valid', 'validated_by', 'validated_at')
    list_filter = ('valid', 'validated_at')
    search_fields = ('workflow__name',)
    readonly_fields = ('id', 'validated_at')


@admin.register(WorkflowTemplate)
class WorkflowTemplateAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'version', 'is_public', 'is_featured', 'usage_count', 'created_by', 'created_at')
    list_filter = ('category', 'is_public', 'is_featured', 'created_at')
    search_fields = ('name', 'description')
    readonly_fields = ('id', 'created_at', 'updated_at', 'usage_count')


@admin.register(CredentialConnection)
class CredentialConnectionAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'service', 'connection_type', 'is_active', 'is_verified', 'user', 'usage_count', 'last_used', 'created_at')
    list_filter = ('connection_type', 'is_active', 'is_verified', 'created_at')
    search_fields = ('name', 'service')
    readonly_fields = ('id', 'created_at', 'updated_at')


@admin.register(AuditEventAck)
class AuditEventAckAdmin(admin.ModelAdmin):
    """
    Admin configuration for the AuditEventAck model.
    
    Provides a detailed view of audit event acknowledgements with
    filtering and search capabilities.
    """
    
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
        """Check if acknowledgement has a note"""
        return bool(obj.note)
    has_note.boolean = True
    has_note.short_description = 'Has Note'
    
    def has_context(self, obj):
        """Check if acknowledgement has context data"""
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
    
    def get_queryset(self, request):
        """Optimize queryset"""
        return super().get_queryset(request)
    
    class Meta:
        verbose_name = 'Audit Event Acknowledgement'
        verbose_name_plural = 'Audit Event Acknowledgements'


# ============================================================================
# FASTAPI-OWNED AGENT CONTROL / BILLING MIRRORS (read-only)
# ============================================================================
# Agent memories (Memory Bank), agent traces, prompt versions and per-provider
# cloud billing snapshots are written by the FastAPI client. See models.py.
# ============================================================================
from .models import (
    AgentMemory, AgentMemoryBank, AgentTrace, CloudBillingSnapshot, PromptVersion,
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


@admin.register(AgentMemory)
class AgentMemoryAdmin(ReadOnlyMirrorAdmin):
    """`agent_memory` - written by the FastAPI client, read-only here."""
    list_display = ['role', 'created_at', 'tenant_id', 'agent_id', 'session_id']
    list_filter = ['role', 'created_at']
    date_hierarchy = 'created_at'


@admin.register(AgentMemoryBank)
class AgentMemoryBankAdmin(ReadOnlyMirrorAdmin):
    """`agent_memories` - written by the FastAPI client, read-only here."""
    list_display = ['created_at', 'updated_at', 'tenant_id', 'scope_key', 'user_id', 'topic', 'source_session_id']
    list_filter = ['created_at']
    search_fields = ['topic', 'scope_key']
    date_hierarchy = 'created_at'


@admin.register(AgentTrace)
class AgentTraceAdmin(ReadOnlyMirrorAdmin):
    """`agent_traces` - written by the FastAPI client, read-only here."""
    list_display = ['name', 'kind', 'created_at', 'tenant_id', 'agent_id', 'session_id', 'latency_ms']
    list_filter = ['kind', 'created_at']
    search_fields = ['name']
    date_hierarchy = 'created_at'


@admin.register(CloudBillingSnapshot)
class CloudBillingSnapshotAdmin(ReadOnlyMirrorAdmin):
    """`cloud_billing_snapshots` - written by the FastAPI client, read-only here."""
    list_display = ['provider', 'currency', 'created_at', 'updated_at', 'workspace', 'snapshot_date', 'total_cost']
    list_filter = ['provider', 'currency', 'created_at', 'snapshot_date']
    date_hierarchy = 'created_at'


@admin.register(PromptVersion)
class PromptVersionAdmin(ReadOnlyMirrorAdmin):
    """`prompt_versions` - written by the FastAPI client, read-only here."""
    list_display = ['name', 'is_active', 'created_at', 'updated_at', 'tenant_id', 'version', 'created_by']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name']
    date_hierarchy = 'created_at'
