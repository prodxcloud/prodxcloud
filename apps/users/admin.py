# apps/users/admin.py

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Billing

class BillingAdmin(admin.ModelAdmin):
    """
    Admin interface for the Billing model.
    
    Provides a customized admin interface for managing billing records with:
    - List display showing key billing information
    - Filtering options for plan type
    - Search functionality across multiple fields
    - Organized field sets for billing details
    """
    list_display = ('id', 'get_user_email', 'get_user_username', 'current_plan', 'current_balance', 'credits', 'created_at')
    list_filter = ('current_plan',)
    search_fields = ('id', 'current_plan')
    readonly_fields = ('created_at', 'updated_at', 'get_user_details')
    
    fieldsets = (
        ('User Information', {'fields': ('get_user_details',)}),
        ('Plan Information', {'fields': ('current_plan',)}),
        ('Payment Information', {'fields': ('payment_method', 'last_four_digits')}),
        ('Financial Details', {'fields': ('usage', 'current_balance', 'credits')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at')}),
    )
    
    def get_user_email(self, obj):
        users = User.objects.filter(billing=obj)
        user = users.first()
        return user.email if user else 'No user'
    get_user_email.short_description = 'User Email'

    def get_user_username(self, obj):
        users = User.objects.filter(billing=obj)
        user = users.first()
        return user.username if user else 'No user'
    get_user_username.short_description = 'Username'

    def get_user_details(self, obj):
        users = User.objects.filter(billing=obj)
        user = users.first()
        if user:
            return f"""
            <div>
                <p><strong>Email:</strong> {user.email}</p>
                <p><strong>Username:</strong> {user.username}</p>
                <p><strong>Active:</strong> {user.is_active}</p>
                <p><strong>Staff:</strong> {user.is_staff}</p>
                <p><strong>Verified:</strong> {user.is_verified}</p>
                <p><strong>Date Joined:</strong> {user.date_joined}</p>
            </div>
            """
        return "No user associated"
    get_user_details.short_description = 'User Details'
    get_user_details.allow_tags = True

class UserAdmin(BaseUserAdmin):
    """
    Custom admin interface for the User model.
    
    Provides a customized admin interface for managing users with:
    - List display showing key user information
    - Filtering options for staff and active status
    - Organized field sets for user details
    - Search functionality across multiple fields
    """
    model = User
    list_display = ('email', 'username', 'phone', 'is_staff', 'is_active', 'is_verified', 'kyc_completed', 'get_current_plan')
    list_filter = ('is_staff', 'is_active', 'is_verified', 'kyc_completed', 'is_restricted', 'billing__current_plan')
    search_fields = ('email', 'username', 'phone', 'first_name', 'last_name')
    ordering = ('email',)

    def get_current_plan(self, obj):
        return obj.billing.current_plan if obj.billing else 'No Plan'
    get_current_plan.short_description = 'Current Plan'
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('email', 'username', 'password', 'first_name', 'last_name', 'phone')
        }),
        ('Status & Verification', {
            'fields': ('is_verified', 'kyc_completed', 'is_restricted', 'last_otp_secret')
        }),
        ('Social Accounts', {
            'fields': ('social_google', 'social_microsoft', 'social_github'),
            'classes': ('collapse',)
        }),
        ('Extended Fields', {
            'fields': (
                'extended_editable_field_1', 'extended_editable_field_2',
                'extended_editable_field_3', 'extended_editable_field_4',
                'extended_editable_field_5'
            ),
            'classes': ('collapse',)
        }),
        ('Boolean Fields', {
            'fields': (
                'extended_boolean_field_1', 'extended_boolean_field_2',
                'extended_boolean_field_3'
            ),
            'classes': ('collapse',)
        }),
        ('JSON Fields', {
            'fields': (
                'extended_json_field_1', 'extended_json_field_2',
                'extended_json_field_3', 'extended_json_field_4',
                'package_plan'
            ),
            'classes': ('collapse',)
        }),
        ('Billing & Notifications', {
            'fields': ('billing', 'custom_notification'),
        }),
        ('Permissions', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
        }),
        ('Important dates', {
            'fields': ('last_login', 'date_joined'),
        }),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': (
                'email', 'username', 'phone', 'password1', 'password2',
                'is_staff', 'is_active', 'is_verified', 'kyc_completed'
            )
        }),
    )

    def save_model(self, request, obj, form, change):
        """
        Override save_model to ensure billing record exists
        """
        if not change:  # If this is a new user
            super().save_model(request, obj, form, change)
            # Create billing if it doesn't exist
            if not obj.billing:
                from .models import Billing
                billing = Billing.objects.create()
                obj.billing = billing
                obj.save()
        else:
            super().save_model(request, obj, form, change)

admin.site.register(User, UserAdmin)
admin.site.register(Billing, BillingAdmin)
