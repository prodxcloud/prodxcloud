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
    Deployment,
    ResourceConnection,
    DeploymentActivity
)

@admin.register(Workspace)
class WorkspaceAdmin(admin.ModelAdmin):
    """
    Admin configuration for the Workspace model.
    
    Provides a detailed view of workspaces with user information and
    related deployments.
    """
    
    list_display = ('name', 'user', 'organization', 'get_insta_node', 'is_active', 'created_at')
    list_filter = ('is_active', 'organization', 'created_at', 'insta_node')
    search_fields = ('name', 'user__email', 'organization__name', 'insta_node__hostname')
    readonly_fields = ('created_at',)
    
    def get_insta_node(self, obj):
        """Display InstaNodeBox with link to admin"""
        if obj.insta_node:
            return format_html('<a href="/admin/users/instanodebox/{}/">{}</a>', 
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
    
    list_display = ('operation_type', 'workspace', 'status', 'resource_type', 'created_at')
    list_filter = ('status', 'operation_type', 'resource_type', 'created_at')
    search_fields = ('workspace__name', 'resource_name')
    readonly_fields = ('created_at',)
    
    def workspace_name(self, obj):
        """Display workspace name with link to workspace admin"""
        return obj.workspace.name
    workspace_name.short_description = 'Workspace'

@admin.register(Deployment)
class DeploymentAdmin(admin.ModelAdmin):
    """
    Admin configuration for the Deployment model.
    
    Provides a detailed view of deployments with workspace and
    user information.
    """
    
    list_display = ('workspace', 'resource_type', 'operation', 'status', 'created_at')
    list_filter = ('status', 'resource_type', 'operation', 'created_at')
    search_fields = ('workspace__name', 'resource_name')
    readonly_fields = ('created_at',)
    
    def workspace_name(self, obj):
        """Display workspace name with link to workspace admin"""
        return obj.workspace.name
    workspace_name.short_description = 'Workspace'

@admin.register(ResourceConnection)
class ResourceConnectionAdmin(admin.ModelAdmin):
    """
    Admin configuration for the ResourceConnection model.
    
    Provides a detailed view of resource connections with deployment
    and user information.
    """
    
    list_display = ('source', 'target', 'connection_type', 'created_at')
    list_filter = ('connection_type', 'created_at')
    search_fields = ('source__resource_name', 'target__resource_name')
    readonly_fields = ('created_at',)

@admin.register(DeploymentActivity)
class DeploymentActivityAdmin(admin.ModelAdmin):
    """
    Admin configuration for the DeploymentActivity model.
    
    Provides a detailed view of deployment activities with deployment
    and user information.
    """
    
    list_display = ('deployment', 'activity_type', 'status', 'created_at')
    list_filter = ('activity_type', 'status', 'created_at')
    search_fields = ('deployment__resource_name', 'message')
    readonly_fields = ('created_at',)
    
    def deployment_name(self, obj):
        """Display deployment information with link to deployment admin"""
        return obj.deployment.resource_name
    deployment_name.short_description = 'Deployment'
    
    def user_email(self, obj):
        """Display user's email with link to user admin"""
        return format_html(
            '<a href="/admin/users/user/{}/change/">{}</a>',
            obj.deployment.workspace.user.id,
            obj.deployment.workspace.user.email
        )
    user_email.short_description = 'User Email' 