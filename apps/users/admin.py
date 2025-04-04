# apps/users/admin.py

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from .models import User, Organization, Billing, InstaNodeBox
from apps.infrastructure.models import Workspace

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
    fields = ('hostname', 'ip_address', 'status', 'os_type', 'box_type', 'created_at')
    readonly_fields = ('created_at',)
    can_delete = False
    show_change_link = True

@admin.register(InstaNodeBox)
class InstaNodeBoxAdmin(admin.ModelAdmin):
    list_display = ('hostname', 'user', 'organization', 'ip_address', 'status', 'os_type', 'box_type', 'created_at')
    list_filter = ('status', 'os_type', 'box_type', 'created_at')
    search_fields = ('hostname', 'user__email', 'organization__name', 'ip_address')
    readonly_fields = ('created_at', 'last_seen')
    
    class Meta:
        verbose_name = 'InstaNodeBox'
        verbose_name_plural = 'InstaNodeBoxes'

@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'created_at', 'get_users_count')
    list_filter = ('created_at',)
    search_fields = ('name',)
    readonly_fields = ('id', 'created_at',)

    def get_users_count(self, obj):
        return obj.users.count()
    get_users_count.short_description = 'Users Count'

@admin.register(Billing)
class BillingAdmin(admin.ModelAdmin):
    list_display = ('get_user_email', 'current_plan', 'current_balance', 'credits', 'created_at')
    list_filter = ('current_plan', 'created_at')
    search_fields = ('user_billing__email',)
    readonly_fields = ('created_at',)

    def get_user_email(self, obj):
        user = obj.user
        if user:
            return format_html('<a href="/admin/users/user/{}/">{}</a>', user.id, user.email)
        return '-'
    get_user_email.short_description = 'User'
    get_user_email.admin_order_field = 'user_billing__email'

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('email', 'username', 'phone', 'is_verified', 'get_organization', 'get_billing_plan', 'is_active', 'date_joined', 'get_instanodebox_count')
    list_filter = ('is_verified', 'is_active', 'is_staff', 'organization', 'billing__current_plan')
    search_fields = ('email', 'username', 'phone', 'first_name', 'last_name', 'organization__name')
    ordering = ('-date_joined',)
    filter_horizontal = ('groups', 'user_permissions')
    inlines = [WorkspaceInline, InstaNodeBoxInline]
    
    def get_organization(self, obj):
        if obj.organization:
            return format_html('<a href="/admin/users/organization/{}/">{}</a>', 
                             obj.organization.id, obj.organization.name)
        return '-'
    get_organization.short_description = 'Organization'
    get_organization.admin_order_field = 'organization__name'

    def get_billing_plan(self, obj):
        if obj.billing:
            return format_html('<a href="/admin/users/billing/{}/">{}</a>', 
                             obj.billing.id, obj.billing.current_plan.upper())
        return '-'
    get_billing_plan.short_description = 'Billing Plan'
    get_billing_plan.admin_order_field = 'billing__current_plan'

    def get_instanodebox_count(self, obj):
        count = obj.instanodeboxes.count()
        if count > 0:
            return format_html('<a href="/admin/users/instanodebox/?user__id__exact={}">{}</a>', 
                             obj.id, count)
        return count
    get_instanodebox_count.short_description = 'NodeBoxes'
    
    fieldsets = (
        (None, {
            'fields': ('email', 'username', 'password'),
            'classes': ('wide',)
        }),
        ('Personal Information', {
            'fields': ('first_name', 'last_name', 'phone'),
            'classes': ('wide',)
        }),
        ('Account Status', {
            'fields': (
                ('is_verified', 'is_active'),
                ('is_staff', 'is_superuser'),
                'kyc_completed'
            )
        }),
        ('Organization & Billing', {
            'fields': ('organization', 'billing'),
            'classes': ('wide',)
        }),
        ('Social Authentication', {
            'fields': (
                'social_google',
                'social_microsoft',
                'social_github'
            ),
            'classes': ('collapse',)
        }),
        ('Package & Features', {
            'fields': ('package_plan', 'is_restricted'),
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
