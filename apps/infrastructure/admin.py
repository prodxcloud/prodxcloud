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
    CloudOperation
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
    
    list_display = ('operation_type', 'resource_type', 'resource_name', 'status', 'created_at')
    list_filter = ('operation_type', 'status', 'created_at')
    search_fields = ('resource_name', 'resource_type')
    readonly_fields = ('id', 'created_at', 'updated_at')
    
    def workspace_name(self, obj):
        """Display workspace name with link to workspace admin"""
        return obj.workspace.name
    workspace_name.short_description = 'Workspace'

