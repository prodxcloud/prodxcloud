import uuid
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from datetime import timedelta
from django.core.exceptions import ValidationError


def default_node_configuration():
    return {
        "node": {
            "hostname": "",
            "local_ipv4s": [],
            "local_ipv6s": [],
            "public_ip": ""
        },
        "system": {
            "os_name": "Ubuntu",
            "os_version": "22.04",
            "kernel_version": "",
            "cpu_cores": 1,
            "ram_gb": 1,
            "disk_gb": 50
        },
        "network": {
            "ssh_port": 22,
            "http_port": 80,
            "https_port": 443,
            "open_ports": [22, 80, 443],
            "firewall_enabled": True
        },
        "applications": {
            "installed": ["docker", "nginx"],
            "auto_start": ["docker", "nginx"]
        },
        "backup": {
            "enabled": False,
            "schedule": "daily",
            "retention_days": 7
        }
    }


def default_installation_checklist():
    return [
        {"name": "SSL Certificate", "status": "not_done", "notes": ""},
        {"name": "Tenant API Backend", "status": "not_done", "notes": ""},
        {"name": "OpenClaw", "status": "not_done", "notes": ""},
        {"name": "Claude AI", "status": "not_done", "notes": ""},
        {"name": "CloudIDE", "status": "not_done", "notes": ""},
        {"name": "Docker", "status": "not_done", "notes": ""},
        {"name": "Nginx", "status": "not_done", "notes": ""},
        {"name": "Monitoring Agent", "status": "not_done", "notes": ""},
    ]

# =============================================================================
# OAUTH ACCOUNT MODEL - Social Login Provider Accounts
# =============================================================================

class OAuthAccount(models.Model):
    """
    Stores OAuth provider accounts linked to users.
    
    This model enables social login functionality by storing the relationship
    between a user and their OAuth provider accounts (Google, GitHub, Microsoft).
    
    Attributes:
        user: Foreign key to the User model
        provider: OAuth provider name (google, github, microsoft)
        provider_user_id: Unique user ID from the OAuth provider
        email: Email address from the provider (may be different from user email)
        access_token: OAuth access token (optional, for API access)
        refresh_token: OAuth refresh token (optional, for token refresh)
        token_expires_at: When the access token expires
        created_at: When this OAuth account was linked
        updated_at: When this OAuth account was last updated
    """
    PROVIDER_CHOICES = [
        ('google', 'Google'),
        ('github', 'GitHub'),
        ('microsoft', 'Microsoft'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        'User',
        on_delete=models.CASCADE,
        related_name='oauth_accounts',
        help_text="User this OAuth account belongs to"
    )
    provider = models.CharField(
        max_length=20,
        choices=PROVIDER_CHOICES,
        help_text="OAuth provider name"
    )
    provider_user_id = models.CharField(
        max_length=255,
        help_text="Unique user ID from the OAuth provider"
    )
    email = models.EmailField(
        null=True,
        blank=True,
        help_text="Email address from the OAuth provider"
    )
    access_token = models.TextField(
        null=True,
        blank=True,
        help_text="OAuth access token (encrypted at rest)"
    )
    refresh_token = models.TextField(
        null=True,
        blank=True,
        help_text="OAuth refresh token (encrypted at rest)"
    )
    token_expires_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When the access token expires"
    )
    raw_data = models.JSONField(
        null=True,
        blank=True,
        default=dict,
        help_text="Raw user data from the OAuth provider"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'oauth_accounts'
        verbose_name = 'OAuth Account'
        verbose_name_plural = 'OAuth Accounts'
        unique_together = [('provider', 'provider_user_id')]
        indexes = [
            models.Index(fields=['provider', 'provider_user_id']),
            models.Index(fields=['user', 'provider']),
        ]
    
    def __str__(self):
        return f"{self.user.email} - {self.get_provider_display()}"


class CustomUserManager(BaseUserManager):
    """
    Custom user manager for handling user creation.
    
    This manager provides methods for creating regular users and superusers,
    with email-based authentication and optional phone number.
    """
    
    def create_user(self, email, phone=None, password=None, organization_name=None, **extra_fields):
        """
        Create and save a regular user with the given email and password.
        
        Args:
            email (str): The user's email address
            phone (str, optional): The user's phone number
            password (str, optional): The user's password
            organization_name (str, optional): The organization name (defaults to "vxcloud")
            **extra_fields: Additional fields to set on the user
            
        Returns:
            User: The created user instance
            
        Raises:
            ValueError: If email and phone are both empty
        """
        if not email and not phone:
            raise ValueError('Required fields cannot be empty')
            
        email = self.normalize_email(email)
        
        # Create user instance
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        
        # Save user to generate ID
        user.save(using=self._db)
        
        # Only create organization and a default subscription if this is called directly
        # (not via serializer). The UserRegistrationSerializer handles registration flow.
        if not hasattr(self, '_skip_additional_setup'):
            # Create organization if not provided
            if not getattr(user, 'organization', None):
                org = Organization.objects.create(
                    name=organization_name or "vxcloud",
                    tenant_subscription_id=f"tenant_subscription_{str(uuid.uuid4())[:12]}"
                )
                user.organization = org

            user.save(using=self._db)
        
        return user

    def create_superuser(self, email, phone=None, password=None, **extra_fields):
        """
        Create and save a superuser with the given email and password.
        
        Args:
            email (str): The superuser's email address
            phone (str, optional): The superuser's phone number
            password (str, optional): The superuser's password
            **extra_fields: Additional fields to set on the superuser
            
        Returns:
            User: The created superuser instance
            
        Raises:
            ValueError: If is_staff or is_superuser is not True
        """
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self.create_user(email=email, password=password, **extra_fields)



class Organization(models.Model):
    """
    Represents a company or organization that can have multiple users and workspaces.
    
    Attributes:
        name (str): The name of the organization
        created_at (datetime): When the organization was created
        updated_at (datetime): When the organization was last updated
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255, default="test_org", editable=True, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # 12-digit IAM account number - the authoritative copy. The column, its
    # unique index and the trigger that mints the value all live in the FastAPI
    # side's raw SQL (vxcloud_fastapiclient/app/data/migrations/001_iam_account_id.sql,
    # function iam_next_account_id / trigger trg_users_organization_account_id),
    # so this field is state-only for Django: see migration 0019.
    account_id = models.CharField(
        max_length=12, unique=True, null=True, blank=True, editable=False,
        help_text="12-digit IAM account number, minted by the DB trigger on insert",
    )

    # Tenant-specific fields
    tenant_subscription_id = models.CharField(max_length=255, null=True, blank=True)
    tenant_primary_node_host = models.CharField(max_length=255, null=True, blank=True)
    tenant_primary_domain = models.CharField(max_length=255, null=True, blank=True)
    tenant_node_details = models.TextField(null=True, blank=True)
    tenants_users_list = models.JSONField(null=True, blank=True, default=dict)
    tenant_alternatives_host = models.JSONField(null=True, blank=True, default=dict)

    # AI-related fields for enhanced data
    ai_growth_prediction = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, help_text='AI-predicted organizational growth rate (e.g., in terms of user count, resource usage)')
    ai_security_posture_score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, help_text='AI-assessed security posture score for the organization')
    ai_resource_optimization_potential = models.JSONField(default=dict, null=True, blank=True, help_text='AI-identified potential for resource optimization across the organization\'s infrastructure')
    ai_onboarding_recommendations = models.JSONField(default=dict, null=True, blank=True, help_text='AI-generated recommendations for improving organization onboarding processes')

    # Extended editable fields
    extended_editable_field_1 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_2 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_3 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_4 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_5 = models.CharField(max_length=255, null=True, blank=True, default=None)
    
    # Boolean fields
    extended_boolean_field_1 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_2 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_3 = models.BooleanField(null=True, blank=True, default=True)
    
    # JSON fields
    extended_json_field_1 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_2 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_3 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_4 = models.JSONField(null=True, blank=True, default=None)
    
    def __str__(self):
        return self.name

class User(AbstractUser):
    """
    Custom User model that extends Django's AbstractUser.
    """
     # Partitioning field for deployment region
    DEPLOYED_WHERE_CHOICES = [
        ("AMERICA-1", "AMERICA-1"),
        ("EUROPE-1", "EUROPE-1"),
        ("AFRICA-1", "AFRICA-1"),
        ("ASIA-1", "ASIA-1"),
        ("AUSTRALIA-1", "AUSTRALIA-1"),
        ("AMERICA-2", "AMERICA-2"),
        ("EUROPE-2", "EUROPE-2"),
        ("AFRICA-2", "AFRICA-2"),
        ("ASIA-2", "ASIA-2"),
        ("AUSTRALIA-2", "AUSTRALIA-2"),
        ("AMERICA-3", "AMERICA-3"),
        ("EUROPE-3", "EUROPE-3"),
        ("AFRICA-3", "AFRICA-3"),
        ("ASIA-3", "ASIA-3"),
        ("AUSTRALIA-3", "AUSTRALIA-3")
    ]
    # Revert back to default AutoField ID
    id = models.BigAutoField(primary_key=True, auto_created=True)
    deployed_where = models.CharField(
        max_length=16,
        choices=DEPLOYED_WHERE_CHOICES,
        default="AMERICA-1",
        null=True,
        blank=True,
        help_text="Geographical region where the user is deployed."
    )
    email = models.EmailField(unique=True, null=True, blank=True)
    phone = models.CharField(max_length=15, unique=True, null=True, blank=True)
    company_name = models.CharField(max_length=255, null=True, blank=True)

    # 12-digit IAM account number, mirrored from the owning organization by the
    # trg_users_user_account_id trigger. NOT unique: every user in an
    # organization shares its account number, the same way an AWS account
    # contains its IAM users. Used to build the vxarn principal, e.g.
    #   vxarn:vxcloud:iam::472910538812:user/35
    # Column + index + trigger are owned by the FastAPI side's raw SQL
    # (app/data/migrations/001_iam_account_id.sql) - state-only here, see 0019.
    account_id = models.CharField(
        max_length=12, null=True, blank=True, editable=False, db_index=True,
        help_text="12-digit IAM account number, synced from the organization by a DB trigger",
    )

    # MFA Related Fields
    mfa_enabled = models.BooleanField(default=False, help_text="Whether MFA is enabled for this user")
    mfa_secret = models.CharField(max_length=32, null=True, blank=True, help_text="TOTP secret key for authenticator app")
    mfa_backup_codes = models.JSONField(null=True, blank=True, help_text="Backup codes for MFA recovery")
    mfa_last_used = models.DateTimeField(null=True, blank=True, help_text="Last time MFA was used")
    mfa_setup_completed = models.BooleanField(default=False, help_text="Whether MFA setup is completed")
    mfa_device_name = models.CharField(max_length=100, null=True, blank=True, help_text="Name of the MFA device/authenticator app")
    mfa_last_verified = models.DateTimeField(null=True, blank=True, help_text="Last time MFA was successfully verified")

    last_otp_secret = models.CharField(
        max_length=32,
        default="0000"
    )
    verification_code = models.CharField(max_length=100, default="LDFTBPN-361", null=True, blank=True)
    coupon_code = models.CharField(max_length=100, default="ASDUEYLL-967", null=True, blank=True)

    is_verified = models.BooleanField(
        default=False,
        help_text="Indicates whether the user's email has been verified"
    )

    # KYC Required fields
    kyc_completed = models.BooleanField(default=True)
    kyc_verified_date = models.DateTimeField(null=True, blank=True)
    kyc_rejected_reason = models.TextField(null=True, blank=True)
    last_kyc_update = models.DateTimeField(auto_now=True, blank=True)
    profile_avatar = models.CharField(max_length=250, null=True, blank=True, default=None)
    nationality = models.CharField(max_length=250, null=True, blank=True, default=None)
    gender = models.CharField(max_length=250, null=True, blank=True, default="Male")
    # Government ID details
    id_type = models.CharField(max_length=250, null=True, blank=True, default="ID Card")  # e.g., passport, driver's license
    id_number = models.CharField(max_length=100, null=True, blank=True)
    id_issuing_country = models.CharField(max_length=100, null=True, blank=True)
    id_issue_date = models.DateField(null=True, blank=True)
    id_expiry_date = models.DateField(null=True, blank=True)
    id_document_front = models.FileField(upload_to='kyc_docs/', null=True, blank=True)
    id_document_back = models.FileField(upload_to='kyc_docs/', null=True, blank=True)
    # Additional often-required fields
    place_of_birth = models.CharField(max_length=255, blank=True, null=True)
    tax_identification_number = models.CharField(max_length=100, blank=True, null=True)  # e.g., SSN, TIN
    occupation = models.CharField(max_length=255, blank=True, null=True)  # Often required
    purpose_of_account = models.TextField(blank=True, null=True)  # Sometimes required

    # Current residential address (often must be verified)
    address_line1 = models.CharField(max_length=255, null=True, blank=True)
    address_line2 = models.CharField(max_length=255, null=True, blank=True)
    city = models.CharField(max_length=100, null=True, blank=True)
    state_province = models.CharField(max_length=100, null=True, blank=True)
    postal_code = models.CharField(max_length=50, null=True, blank=True)
    country = models.CharField(max_length=100, null=True, blank=True)
    address_proof_document = models.FileField(upload_to='address_proof/', null=True, blank=True)  # e.g., utility bill

    # Financial Information
    source_of_funds = models.CharField(max_length=255, null=True, blank=True, default="Business")  # e.g., employment, investments
    estimated_annual_income = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    
    # New fields
    is_restricted = models.BooleanField(default=False)
    social_google = models.CharField(max_length=255, null=True, blank=True)
    social_microsoft = models.CharField(max_length=255, null=True, blank=True)
    social_github = models.CharField(max_length=255, null=True, blank=True)
    custom_notification = models.TextField(null=True, blank=True)
    message  = models.TextField(null=True, blank=True, help_text="General message for this user (admin/system use)")
    message2 = models.TextField(null=True, blank=True, help_text="Secondary message for this user")
    approved = models.BooleanField(null=True, blank=True, default=True, help_text="Whether this user account is approved. Default True.")
    # Legacy Billing FK removed in favor of subscriptions app
    # Keep Billing model in repo for migrations; do not create FK on User anymore.
    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name='users',
        null=True,
        blank=True
    )

    # AI-related fields for enhanced data
    query_terms = models.JSONField(
        null=True,
        blank=True,
        help_text="Query terms used for AI processing"
    )
    inputs = models.JSONField(
        null=True,
        blank=True,
        help_text="Inputs used for AI processing"
    )
    search_keys = models.JSONField(
        null=True,
        blank=True,
        help_text="Search keys used for AI processing"
    )
    search_results = models.JSONField(
        null=True,
        blank=True,
        help_text="Search results from AI processing"
    )
    ai_risk_score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, help_text='AI-assessed overall user risk score (e.g., security, fraud, churn)')
    ai_sentiment_analysis = models.JSONField(default=dict, null=True, blank=True, help_text='AI-generated sentiment analysis from user interactions or feedback')
    ai_recommended_actions = models.JSONField(default=dict, null=True, blank=True, help_text='AI-suggested actions for user engagement or support')
    ai_activity_anomaly_detected = models.BooleanField(default=False, help_text='Flag if AI detects unusual login or activity patterns for the user')
    user_feedback_on_ai = models.JSONField(default=dict, null=True, blank=True, help_text='User feedback on AI interactions or recommendations')

    # New AI-related Agents and models fields
    ai_model_editable_field_1 = models.CharField(null=True, blank=True)
    ai_model_editable_field_2 = models.JSONField(null=True, blank=True, default=dict)
    ai_model_editable_field_3 = models.JSONField(null=True, blank=True, default=dict)
    ai_model_editable_field_4 = models.JSONField(null=True, blank=True, default=dict)
    ai_model_editable_field_5 = models.CharField(null=True, blank=True)
    ai_model_editable_field_6 = models.CharField( null=True, blank=True)

    # Extended editable fields
    extended_editable_field_1 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_2 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_3 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_4 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_5 = models.CharField(max_length=255, null=True, blank=True, default=None)
    # Boolean fields
    extended_boolean_field_1 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_2 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_3 = models.BooleanField(null=True, blank=True, default=True)
    # JSON fields
    extended_json_field_1 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_2 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_3 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_4 = models.JSONField(null=True, blank=True, default=None)

    
    # Use email as the unique identifier for authentication
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]
    
    objects = CustomUserManager()
    
    def __str__(self):
        return self.email or self.phone or self.username
    
    def save(self, *args, **kwargs):
        is_new = self._state.adding
        
        if not self.username:
            self.username = self.email
        if not self.first_name and self.email:
            self.first_name = self.email
            
        # First save the user to generate the ID
        super().save(*args, **kwargs)
        
        # Create organization for new users only if not handled by serializer
        # and if no organization is already assigned
        if (is_new and not self.organization and 
            not hasattr(User.objects, '_skip_additional_setup')):
            org = Organization.objects.create(
                name=self.username,
                tenant_subscription_id=f"tenant_subscription_{str(uuid.uuid4())[:12]}"
            )
            self.organization = org
            self.save(update_fields=['organization'])
    
    @property
    def subscription(self):
        """Subscription data is managed by the billing API (va_infinityai_ai)."""
        return None
            

class APIKey(models.Model):
    """
    Advanced API Key for external developer access.( Developer API )
    - Only a hash of the token is stored (never the plain token).
    - When creating a key, present the token ONCE to the user; it cannot be retrieved again.
    - Use set_token(raw_token) to set the hash, and check_token(raw_token) to verify.
    - allowed_services/disallowed_services are validated against choices and cannot overlap.
    """
    ALLOWED_SERVICES_CHOICES = [
        ("STRIPE", "Stripe Payments"),
        ("PAYPAL", "PayPal Payments"),
        ("INFRASTRUCTURE", "Infrastructure Management"),
        ("SANDBOX", "Sandbox/Test Environment"),
        ("VM", "Virtual Machines"),
        ("PRODUCT_OPTIMIZER", "Product Optimizer"),
        ("GOOGLE_ANALYTICS", "Google Analytics Integration"),
        ("AI_CHAT", "AI Chat Services"),
        ("BACKUP", "Backup Services"),
        ("KUBERNETES", "Kubernetes Management"),
        ("BLOCKCHAIN", "Blockchain Operations"),
        ("EMAIL", "Email Sending"),
        ("SMS", "SMS Sending"),
        # Add more as needed
    ]

    ENVIRON_CHOICES = [
        ("DEVELOPMENT", "Development"),
        ("STAGING", "Staging"),
        ("PRODUCTION", "Production"),
        ("SANDBOX", "Sandbox"),
        ("PREVIEW", "Preview"),
    ]
   
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey('User', on_delete=models.CASCADE, related_name='api_keys', help_text="User who owns this API key")
    environment = models.CharField(max_length=20, choices=ENVIRON_CHOICES, default="DEVELOPMENT", help_text="Environment for which this API key is valid.")
    name = models.CharField(max_length=100, help_text="Label for this API key (e.g., 'Production', 'Dev')")
    description = models.TextField(blank=True, help_text="Optional description for this API key and its intended use.")
    token_hash = models.CharField(max_length=128, unique=True, db_index=True, help_text="Hashed API token (never stored in plain text)")
    allowed_services = models.JSONField(default=list, help_text="List of allowed services for this API key. Each value must be one of the allowed choices.")
    disallowed_services = models.JSONField(default=list, help_text="List of disallowed services for this API key. Each value must be one of the allowed choices.")
    scopes = models.JSONField(default=list, help_text="Optional: fine-grained scopes/permissions for this key (e.g., ['read:products', 'write:payments'])")
    is_read_only = models.BooleanField(default=False, help_text="If true, this key can only perform read operations.")
    rate_limit = models.IntegerField(default=1000, help_text="Max requests per hour allowed for this key.")
    last_ip = models.CharField(max_length=45, blank=True, null=True, help_text="Last IP address that used this key.")
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True, help_text="Expiration date for this API key")
    is_active = models.BooleanField(default=True)
    last_used_at = models.DateTimeField(null=True, blank=True)
    usage_count = models.PositiveIntegerField(default=0)
    allowed_ips = models.JSONField(null=True, blank=True, default=list, help_text="Optional: restrict usage to these IPs")
    metadata = models.JSONField(null=True, blank=True, default=dict, help_text="Optional: extra data for auditing or permissions")

    def set_token(self, raw_token):
        from django.contrib.auth.hashers import make_password
        self.token_hash = make_password(raw_token)

    def check_token(self, raw_token):
        from django.contrib.auth.hashers import check_password
        return check_password(raw_token, self.token_hash)

    def clean(self):
        super().clean()
        allowed_service_values = [choice[0] for choice in self.ALLOWED_SERVICES_CHOICES]
        for service in self.allowed_services:
            if service not in allowed_service_values:
                raise ValidationError(f"'{service}' is not a valid allowed service.")
        for service in self.disallowed_services:
            if service not in allowed_service_values:
                raise ValidationError(f"'{service}' is not a valid disallowed service.")
        # Ensure no overlap between allowed and disallowed
        if set(self.allowed_services).intersection(set(self.disallowed_services)):
            raise ValidationError("A service cannot be both allowed and disallowed.")

    def save(self, *args, **kwargs):
        import secrets
        if not self.token_hash:
            self.token_hash = secrets.token_urlsafe(48)[:128]
        super().save(*args, **kwargs)

    def __str__(self):
        return f"APIKey {self.name} ({'active' if self.is_active else 'inactive'})"
    

class InstaNodeBox(models.Model):
    """
    Represents an InstaNodeBox instance linked to an organization.
    This is Core for registered tenant
    """
    id = models.BigAutoField(primary_key=True, auto_created=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="instanodeboxes")
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="instanodeboxes")
    source_core_node = models.ForeignKey(
        'CoreNodeProvisioner',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_node_boxes',
        help_text="The CoreNodeProvisioner this box was provisioned from"
    )

    # Instance most importants fields
    # NOT unique: nodes behind one NAT gateway or elastic IP share an address.
    public_ip = models.CharField(max_length=255, null=True, blank=True,
                                 help_text="Public IP (can duplicate across nodes behind one gateway)")
    private_ip = models.CharField(max_length=255, null=True, blank=True)  # Add private_ip field
    instance_id = models.CharField(max_length=255, null=True, blank=True)  # Add instance_id field
    public_key_ssh = models.TextField(null=True, blank=True)  # Store securely/encrypted
    private_key_ssh = models.TextField(null=True, blank=True)  # Store securely/encrypted
    key_pair_name = models.TextField(null=True, blank=True)
    root_username = models.CharField(max_length=255, null=True, blank=True)
    root_password = models.CharField(max_length=255, null=True, blank=True)

    # IDE connection token — used by openvscode-server / code-server for browser auth.
    # Matches CONNECTION_TOKEN in
    # va_golang_infra_provisionner/bin/codebaseinstallation/openvscode-server-one-time-installer.sh.
    # IDE URL the user opens: https://{custom_domain_name}:8443/?tkn={ide_connection_token}
    ide_connection_token = models.CharField(
        max_length=64,
        null=True,
        blank=True,
        help_text=(
            "IDE connection token (set manually per-install). The IDE URL is "
            "https://<custom_domain_name>:8443/?tkn=<ide_connection_token>."
        ),
    )
    ide_type = models.CharField(
        max_length=100, null=True, blank=True, default="openvscode-server",
        help_text="IDE type installed on this node (e.g. openvscode-server, code-server, jupyter).",
    )
    ssl_enabled = models.BooleanField(
        null=True, blank=True, default=True,
        help_text="Whether SSL/TLS is enabled on this node. Default True.",
    )

    # ---- Agent / channel configuration ------------------------------------
    # Each slot: name, token, URL endpoint, default AI model, API key, enabled.
    # All fields nullable — populate manually after install.

    # Agent 1 (e.g. devops agent, primary LLM worker)
    agent1_connection_name  = models.TextField(null=True, blank=True, help_text="Agent 1 name (e.g. devops-agent)")
    agent1_connection_token = models.TextField(null=True, blank=True, help_text="Agent 1 auth token")
    agent1_connection_url   = models.TextField(null=True, blank=True, help_text="Agent 1 base URL / endpoint")
    agent1_default_model    = models.CharField(max_length=100, null=True, blank=True, help_text="Agent 1 default AI model (e.g. claude-opus-4-7, gpt-5)")
    agent1_api_key          = models.TextField(null=True, blank=True, help_text="Agent 1 API key")
    agent1_enabled          = models.BooleanField(null=True, blank=True, default=True, help_text="Agent 1 enabled flag")

    # Agent 2 (e.g. openclaw gateway, secondary LLM worker)
    agent2_connection_name  = models.TextField(null=True, blank=True, help_text="Agent 2 name")
    agent2_connection_token = models.TextField(null=True, blank=True, help_text="Agent 2 auth token")
    agent2_connection_url   = models.TextField(null=True, blank=True, help_text="Agent 2 base URL / endpoint")
    agent2_default_model    = models.CharField(max_length=100, null=True, blank=True, help_text="Agent 2 default AI model")
    agent2_api_key          = models.TextField(null=True, blank=True, help_text="Agent 2 API key")
    agent2_enabled          = models.BooleanField(null=True, blank=True, default=True, help_text="Agent 2 enabled flag")

    # Agent 3
    agent3_connection_name  = models.TextField(null=True, blank=True, help_text="Agent 3 name")
    agent3_connection_token = models.TextField(null=True, blank=True, help_text="Agent 3 auth token")
    agent3_connection_url   = models.TextField(null=True, blank=True, help_text="Agent 3 base URL / endpoint")
    agent3_default_model    = models.CharField(max_length=100, null=True, blank=True, help_text="Agent 3 default AI model")
    agent3_api_key          = models.TextField(null=True, blank=True, help_text="Agent 3 API key")
    agent3_enabled          = models.BooleanField(null=True, blank=True, default=True, help_text="Agent 3 enabled flag")

    # Agent 4
    agent4_connection_name  = models.TextField(null=True, blank=True, help_text="Agent 4 name")
    agent4_connection_token = models.TextField(null=True, blank=True, help_text="Agent 4 auth token")
    agent4_connection_url   = models.TextField(null=True, blank=True, help_text="Agent 4 base URL / endpoint")
    agent4_default_model    = models.CharField(max_length=100, null=True, blank=True, help_text="Agent 4 default AI model")
    agent4_api_key          = models.TextField(null=True, blank=True, help_text="Agent 4 API key")
    agent4_enabled          = models.BooleanField(null=True, blank=True, default=True, help_text="Agent 4 enabled flag")

    # Agent 5
    agent5_connection_name  = models.TextField(null=True, blank=True, help_text="Agent 5 name")
    agent5_connection_token = models.TextField(null=True, blank=True, help_text="Agent 5 auth token")
    agent5_connection_url   = models.TextField(null=True, blank=True, help_text="Agent 5 base URL / endpoint")
    agent5_default_model    = models.CharField(max_length=100, null=True, blank=True, help_text="Agent 5 default AI model")
    agent5_api_key          = models.TextField(null=True, blank=True, help_text="Agent 5 API key")
    agent5_enabled          = models.BooleanField(null=True, blank=True, default=True, help_text="Agent 5 enabled flag")

    # Channel 1 (e.g. Telegram bot, Discord webhook)
    channel1_connection_name  = models.TextField(null=True, blank=True, help_text="Channel 1 name (e.g. telegram-bot)")
    channel1_connection_token = models.TextField(null=True, blank=True, help_text="Channel 1 auth token")
    channel1_connection_url   = models.TextField(null=True, blank=True, help_text="Channel 1 base URL / endpoint")
    channel1_default_model    = models.CharField(max_length=100, null=True, blank=True, help_text="Channel 1 default AI model")
    channel1_webhook_url      = models.TextField(null=True, blank=True, help_text="Channel 1 inbound webhook URL")
    channel1_enabled          = models.BooleanField(null=True, blank=True, default=True, help_text="Channel 1 enabled flag")

    # Channel 2 (e.g. Slack bot, custom integration)
    channel2_connection_name  = models.TextField(null=True, blank=True, help_text="Channel 2 name (e.g. slack-bot)")
    channel2_connection_token = models.TextField(null=True, blank=True, help_text="Channel 2 auth token")
    channel2_connection_url   = models.TextField(null=True, blank=True, help_text="Channel 2 base URL / endpoint")
    channel2_default_model    = models.CharField(max_length=100, null=True, blank=True, help_text="Channel 2 default AI model")
    channel2_webhook_url      = models.TextField(null=True, blank=True, help_text="Channel 2 inbound webhook URL")
    channel2_enabled          = models.BooleanField(null=True, blank=True, default=True, help_text="Channel 2 enabled flag")

    # Expandable agent bundle JSON — full structured config per agent bundle
    nodesagents1 = models.JSONField(null=True, blank=True, default=None, help_text="Agent bundle 1: full config for primary node agent(s) — expands without schema changes")
    nodesagents2 = models.JSONField(null=True, blank=True, default=None, help_text="Agent bundle 2: full config for secondary node agent(s) — expands without schema changes")

    # NOT unique: the hostname is what a load balancer answers on, so every
    # node in that pool carries it.
    hostname = models.CharField(max_length=255, null=True, blank=True,
                                help_text="DNS hostname (can duplicate across nodes behind one balancer)")
    load_balancer = models.CharField(max_length=255, null=True, blank=True, help_text="Load balancer for this node (can duplicate across nodes)")
    custom_domain_name = models.CharField(max_length=255, null=True, blank=True, help_text="Custom domain name for this node (can be null)")
    os_type = models.CharField(max_length=50, default="linux", null=True, blank=True)
    status = models.CharField(max_length=50, default="active", null=True, blank=True)
    is_default_node = models.BooleanField(default=True)

    box_type = models.CharField(max_length=100, default="standard", null=True, blank=True)
    storage_gb = models.FloatField(default=50.0, null=True, blank=True)
    ram_gb = models.FloatField(default=1.0, null=True, blank=True, help_text="RAM in GB")
    cpu_cores = models.IntegerField(default=1, null=True, blank=True, help_text="Number of CPU cores")

    # Pricing snapshot captured from the source CoreNodeProvisioner at purchase time.
    # Kept on the box so per-node billing reflects the price the user actually paid,
    # even if the CoreNodeProvisioner's list price changes later.
    provider_compute_monthly_cost = models.DecimalField(
        max_digits=10, decimal_places=2, default=0.00, null=True, blank=True,
        help_text="Monthly compute cost paid for this node (USD)"
    )
    provider_compute_hourly_cost = models.DecimalField(
        max_digits=10, decimal_places=4, default=0.0000, null=True, blank=True,
        help_text="Hourly compute cost paid for this node (USD)"
    )

    # Country of the underlying IP / region. Used for data-residency and regulatory
    # routing (e.g. tenants who must run outside certain jurisdictions).
    country = models.CharField(
        max_length=100, default="usa", null=True, blank=True,
        help_text="Country where this node's IP is hosted (e.g. usa, china, germany). Used for data-residency filtering."
    )

    category = models.CharField(max_length=100, default="general", null=True, blank=True)
    license = models.CharField(max_length=100, default="community", null=True, blank=True)

    custom_message = models.TextField(null=True, blank=True)
    message = models.TextField(null=True, blank=True)

    # Configuration field for node settings and metadata
    configuration = models.JSONField(
        null=True,
        blank=True,
        default=default_node_configuration,
        help_text="Node configuration (pre-filled with a template — edit values as needed)"
    )
    
    # Recent activities tracking
    recent_activities = models.JSONField(
        null=True, 
        blank=True, 
        default=list,
        help_text="""
        List of recent activities performed on the node:
        [
            {
                "timestamp": "2025-07-05T21:25:52Z",
                "activity_type": "ssh_login",
                "user": "root",
                "ip_address": "192.168.1.100",
                "details": "SSH login successful",
                "status": "success"
            },
            {
                "timestamp": "2025-07-05T21:20:15Z",
                "activity_type": "package_install",
                "user": "system",
                "details": "Installed nginx package",
                "status": "completed"
            },
            {
                "timestamp": "2025-07-05T21:15:30Z",
                "activity_type": "service_restart",
                "user": "admin",
                "details": "Restarted docker service",
                "status": "success"
            }
        ]
        """
    )

    last_seen = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(default=timezone.now)
    
    # Session Handling
    state_facts = models.JSONField(null=True, blank=True, default=dict, help_text='Complete state information from the operation response')
    state_path  = models.CharField(max_length=255, null=True, blank=True, default="", help_text='Complete state location file from the operation response')
    session_id = models.CharField(max_length=255, null=True, blank=True)

    # AI-related fields for enhanced data
    ai_health_prediction = models.CharField(max_length=50, null=True, blank=True, help_text='AI-predicted future health status of the node (e.g., healthy, warning, critical)')
    ai_performance_bottlenecks = models.JSONField(default=dict, null=True, blank=True, help_text='AI-identified performance bottlenecks and their root causes')
    ai_scaling_recommendations = models.JSONField(default=dict, null=True, blank=True, help_text='AI-suggested scaling actions (e.g., scale up, scale down, migrate)')
    ai_security_vulnerability_score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, help_text='AI-assessed security vulnerability score for the node')
    ai_maintenance_prediction = models.DateTimeField(null=True, blank=True, help_text='AI-predicted next required maintenance window for the node')

    # ---- AGI computation fields --------------------------------------------
    agi_orchestration_config = models.JSONField(null=True, blank=True, default=None, help_text='High-level orchestration settings for AGI workloads on this node')
    agi_context_window_size  = models.IntegerField(null=True, blank=True, help_text='Max context tokens available per AGI cycle')
    agi_compute_budget       = models.DecimalField(max_digits=12, decimal_places=4, null=True, blank=True, help_text='Per-cycle compute budget (USD)')
    agi_workflow_mode        = models.CharField(max_length=50, null=True, blank=True, default='supervised', help_text='Workflow mode: autonomous, supervised, collaborative')
    agi_memory_backend       = models.CharField(max_length=100, null=True, blank=True, help_text='Memory backend type (redis, pgvector, chromadb, etc.)')
    agi_task_queue           = models.JSONField(null=True, blank=True, default=None, help_text='Pending AGI task queue state')
    agi_execution_logs       = models.JSONField(null=True, blank=True, default=None, help_text='Recent AGI execution logs / trace')
    agi_model_registry       = models.JSONField(null=True, blank=True, default=None, help_text='Registry of models available on / routed through this node')
    agi_tool_permissions     = models.JSONField(null=True, blank=True, default=None, help_text='Allowed tool/function calls for agents running on this node')

    # Installation checklist — tracks which platform components have been installed
    installation_checklist = models.JSONField(
        null=True,
        blank=True,
        default=default_installation_checklist,
        help_text=(
            'List of apps/services to install. Each entry: '
            '{"name": "SSL Certificate", "status": "done|not_done|in_process", "notes": ""}'
        )
    )
    enabled_features = models.JSONField(
        null=True,
        blank=True,
        default=list,
        help_text='List of feature flags / enabled capabilities (e.g. ["vpn", "monitoring", "auto_scaling"])'
    )
    vpn_access_details = models.JSONField(
        null=True,
        blank=True,
        default=dict,
        help_text='VPN connection details: {"server": "", "protocol": "", "port": "", "credentials": {}}'
    )

    COMPUTE_TYPE_CHOICES = [
        ('CPU', 'CPU'),
        ('GPU', 'GPU'),
        ('HPC', 'HPC'),
        ('ARM', 'ARM'),
    ]
    provider_compute_type = models.CharField(
        max_length=20,
        default='CPU',
        choices=COMPUTE_TYPE_CHOICES,
        help_text='Compute type for this node (CPU, GPU, HPC, ARM)'
    )
    tunnel_vm = models.JSONField(
        null=True,
        blank=True,
        default=None,
        help_text='Tunnel / jump-host VM details (JSON). Null when no tunnel is configured.'
    )

    STORAGE_TYPE_CHOICES = [
        ('ssd', 'SSD'),
        ('hdd', 'HDD'),
        ('nvme', 'NVMe'),
        ('network', 'Network Storage'),
    ]
    storage_type = models.CharField(
        max_length=30,
        null=True,
        blank=True,
        default='ssd',
        choices=STORAGE_TYPE_CHOICES,
        help_text='Primary storage type (SSD, HDD, NVMe, Network)'
    )

    BACKUP_MODE_CHOICES = [
        ('none', 'None'),
        ('snapshot', 'Snapshot'),
        ('incremental', 'Incremental'),
        ('full', 'Full'),
        ('continuous', 'Continuous'),
    ]
    storage_backup_mode = models.CharField(
        max_length=30,
        null=True,
        blank=True,
        default='none',
        choices=BACKUP_MODE_CHOICES,
        help_text='Backup strategy (none, snapshot, incremental, full, continuous)'
    )
    storage_backup_address = models.CharField(
        max_length=255,
        null=True,
        blank=True,
        help_text='Remote address / bucket / path where backups are stored'
    )

    # Extended editable fields
    extended_editable_field_1 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_2 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_3 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_4 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_5 = models.CharField(max_length=255, null=True, blank=True, default=None)

    # Boolean fields
    extended_boolean_field_1 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_2 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_3 = models.BooleanField(null=True, blank=True, default=True)

    # JSON fields
    extended_json_field_1 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_2 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_3 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_4 = models.JSONField(null=True, blank=True, default=None)

    class Meta:
        verbose_name = 'InstaNodeBox'
        verbose_name_plural = 'InstaNodeBoxes'
        ordering = ['-created_at']
        # These three used to be enforced by UNIQUE constraints, which was
        # wrong — see the field help_text. They are still the columns the
        # lookups filter on, so they keep an index; it is just not unique.
        indexes = [
            models.Index(fields=['public_ip'], name='ix_instanodebox_public_ip'),
            models.Index(fields=['hostname'], name='ix_instanodebox_hostname'),
            models.Index(fields=['load_balancer'], name='ix_instanodebox_load_balancer'),
        ]

    def __str__(self):
        return f"{self.hostname or self.organization.name} - {self.organization.name}"

    def save(self, *args, **kwargs):
        # If this is being set as default, unset other defaults for this organization
        if self.is_default_node:
            InstaNodeBox.objects.filter(
                organization=self.organization,
                is_default_node=True
            ).exclude(id=self.id).update(is_default_node=False)
        
        # Set default key_pair_name if not provided
        if not self.key_pair_name and self.user:
            self.key_pair_name = f"{self.user.username}.pem"
            
        super().save(*args, **kwargs)

class CoreNodeProvisioner(models.Model):
    """
    CoreNodeProvisioner is the central orchestration system for managing virtual machine provisioning.
    
    This model serves as the core infrastructure component responsible for:
    1. Provisioning InstaNodeBoxes (Ubuntu VMs) for users
    2. Managing cloud resources and provider integrations
    3. Handling VM lifecycle (creation, rotation, updates)
    4. Security and access control for VM instances
    
    Key Features:
    - Automated VM provisioning based on user package/plan
    - Multi-cloud provider support through partner_cloud_hosting_details
    - Secure credential and SSH key management
    - IP allowlisting and access control
    - VM rotation and maintenance scheduling
    - Detailed logging and state tracking
    
    Workflow Integration:
    1. User Registration:
       - User creates account
       - System creates Billing (free plan)
       - System creates Organization
       - CoreNodeProvisioner provisions default InstaNodeBox
    
    2. Package Updates:
       - User upgrades/changes package
       - CoreNodeProvisioner adjusts VM resources
       - Updates billing and provisions new features
    
    3. VM Lifecycle:
       - Handles initial provisioning
       - Manages VM rotation based on rotation_days
       - Tracks VM state and health
       - Manages security and access
    
    Example Usage:
        # Create new provisioner for a user's VM
        provisioner = CoreNodeProvisioner.objects.create(
            hostname="user-vm-1",
            partner_cloud_hosting_details={
                "provider": "aws",
                "region": "us-east-1",
                "instance_type": "t2.micro"
            }
        )
        
        # Provision VM for user
        provisioner.insta_node_boxes.add(user_vm)
        provisioner.provision()
    """
    
    # Core identification and relationship fields
    id = models.BigAutoField(
        primary_key=True, 
        auto_created=True,
        help_text="Unique identifier for the provisioner instance"
    )
    insta_node_boxes = models.ManyToManyField(
        InstaNodeBox,
        related_name='provisioners',
        blank=True,
        help_text="InstaNodeBox instances managed by this provisioner"
    )
    
    # Basic configuration fields
    hostname = models.CharField(
        max_length=255,
        null=True,
        blank=True,
        help_text="Hostname assigned to the provisioner for identification"
    )
    load_balancer = models.CharField(
        max_length=255,
        null=True,
        blank=True,
        help_text="Load balancer configuration for distributed setups"
    )

    # Instance fields (mirrored from InstaNodeBox for provisioner-level tracking)
    # NOT unique: see InstaNodeBox.public_ip.
    public_ip = models.CharField(max_length=255, null=True, blank=True,
                                 help_text="Public IP (can duplicate across provisioners)")
    private_ip = models.CharField(max_length=255, null=True, blank=True)
    instance_id = models.CharField(max_length=255, null=True, blank=True)
    public_key_ssh = models.TextField(null=True, blank=True)
    private_key_ssh = models.TextField(null=True, blank=True)
    key_pair_name = models.TextField(null=True, blank=True)
    root_username = models.CharField(max_length=255, null=True, blank=True)
    root_password = models.CharField(max_length=255, null=True, blank=True)
    ram_gb = models.FloatField(default=1.0, null=True, blank=True, help_text="RAM in GB")
    cpu_cores = models.IntegerField(default=1, null=True, blank=True, help_text="Number of CPU cores")
    provider_compute_monthly_cost = models.DecimalField(
        max_digits=10, decimal_places=2, default=0.00, null=True, blank=True,
        help_text="Monthly compute cost from the cloud provider (USD)"
    )
    provider_compute_hourly_cost = models.DecimalField(
        max_digits=10, decimal_places=4, default=0.0000, null=True, blank=True,
        help_text="Hourly compute cost from the cloud provider (USD)"
    )
    # Country of the underlying IP / region. Used for data-residency and regulatory
    # routing so tenants can pick a provisioner in a specific jurisdiction.
    country = models.CharField(
        max_length=100, default="usa", null=True, blank=True,
        help_text="Country where this provisioner's IP is hosted (e.g. usa, china, germany). Used for data-residency filtering."
    )

    # Configuration
    configuration = models.JSONField(
        null=True,
        blank=True,
        default=default_node_configuration,
        help_text="Node configuration (pre-filled with a template — edit values as needed)"
    )

    # Security and access control
    credentials = models.JSONField(
        null=True,
        blank=True,
        default=dict,
        help_text="Credentials and secrets for integrations (stored encrypted at rest)"
    )
    allowed_ips = models.JSONField(
        null=True,
        blank=True,
        default=dict,
        help_text="""
        IP allowlist configuration:
        {
            "whitelist": ["ip1", "ip2"],
            "blacklist": ["ip3"],
            "rules": {"ssh": ["ip1"], "http": ["ip2"]}
        }
        """
    )
    
    # Cloud provider and hosting details
    partner_cloud_hosting_details = models.JSONField(
        null=True,
        blank=True,
        default=dict,
        help_text="""
        Cloud provider specific details:
        {
            "name": "vxcloud",
            "credits": 100.00,
            "status": "active",
            "regions": ["us-east-1"],
            "instance_types": ["t2.micro"],
            "features": ["auto_scaling"]
        }
        """
    )
    
    # Operational fields
    status = models.CharField(
        max_length=50,
        default='available',
        null=True,
        blank=True,
        choices=[
            ('active', 'Active'),
            ('inactive', 'Inactive'),
            ('available', 'Available'),
            ('unavailable', 'Unavailable'),
            ('provisioning', 'Provisioning'),
            ('error', 'Error'),
            ('maintenance', 'Maintenance'),
        ],
        help_text="Current operational status of the provisioner"
    )
    is_pre_installed = models.BooleanField(
        default=False,
        help_text="Whether the node has been pre-installed with the platform stack"
    )
    is_occupied = models.BooleanField(
        default=False,
        help_text="Whether this node is currently assigned to a tenant"
    )
    reserved_by = models.ForeignKey(
        'User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reserved_core_nodes',
        help_text="User/admin who reserved this node"
    )
    cloud_provider = models.CharField(
        max_length=50,
        null=True,
        blank=True,
        choices=[
            ('vxcloud', 'vxcloud'),
            ('prodxcloud', 'prodxcloud'),
            ('aws', 'AWS'),
            ('gcp', 'GCP'),
            ('azure', 'Azure'),
            ('digitalocean', 'DigitalOcean'),
            ('linode', 'Linode (Akamai)'),
            ('vultr', 'Vultr'),
            ('hetzner', 'Hetzner'),
            ('ovh', 'OVHcloud'),
            ('oracle', 'Oracle Cloud (OCI)'),
            ('ibm', 'IBM Cloud'),
            ('alibaba', 'Alibaba Cloud'),
            ('scaleway', 'Scaleway'),
            ('contabo', 'Contabo'),
            ('upcloud', 'UpCloud'),
            ('other', 'Other'),
        ],
        help_text="Cloud provider where this node was purchased"
    )
    rotation_days = models.IntegerField(
        default=30,
        null=True,
        blank=True,
        help_text="Number of days before VM rotation/refresh"
    )
    state_facts = models.JSONField(
        null=True,
        blank=True,
        help_text="""
        Current state information:
        {
            "last_provision": "timestamp",
            "health_status": "healthy",
            "metrics": {...},
            "last_rotation": "timestamp"
        }
        """
    )
    logs_details = models.JSONField(
        null=True,
        blank=True,
        default=dict,
        help_text="""
        Detailed logging information:
        {
            "provision_logs": [...],
            "error_logs": [...],
            "access_logs": [...],
            "rotation_history": [...]
        }
        """
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Installation checklist — tracks which platform components have been installed
    installation_checklist = models.JSONField(
        null=True,
        blank=True,
        default=default_installation_checklist,
        help_text=(
            'List of apps/services to install. Each entry: '
            '{"name": "SSL Certificate", "status": "done|not_done|in_process", "notes": ""}'
        )
    )
    enabled_features = models.JSONField(
        null=True,
        blank=True,
        default=list,
        help_text='List of feature flags / enabled capabilities (e.g. ["vpn", "monitoring", "auto_scaling"])'
    )
    vpn_access_details = models.JSONField(
        null=True,
        blank=True,
        default=dict,
        help_text='VPN connection details: {"server": "", "protocol": "", "port": "", "credentials": {}}'
    )

    COMPUTE_TYPE_CHOICES = [
        ('CPU', 'CPU'),
        ('GPU', 'GPU'),
        ('HPC', 'HPC'),
        ('ARM', 'ARM'),
    ]
    provider_compute_type = models.CharField(
        max_length=20,
        default='CPU',
        choices=COMPUTE_TYPE_CHOICES,
        help_text='Compute type for this node (CPU, GPU, HPC, ARM)'
    )
    tunnel_vm = models.JSONField(
        null=True,
        blank=True,
        default=None,
        help_text='Tunnel / jump-host VM details (JSON). Null when no tunnel is configured.'
    )

    STORAGE_TYPE_CHOICES = [
        ('ssd', 'SSD'),
        ('hdd', 'HDD'),
        ('nvme', 'NVMe'),
        ('network', 'Network Storage'),
    ]
    storage_type = models.CharField(
        max_length=30,
        null=True,
        blank=True,
        default='ssd',
        choices=STORAGE_TYPE_CHOICES,
        help_text='Primary storage type (SSD, HDD, NVMe, Network)'
    )

    BACKUP_MODE_CHOICES = [
        ('none', 'None'),
        ('snapshot', 'Snapshot'),
        ('incremental', 'Incremental'),
        ('full', 'Full'),
        ('continuous', 'Continuous'),
    ]
    storage_backup_mode = models.CharField(
        max_length=30,
        null=True,
        blank=True,
        default='none',
        choices=BACKUP_MODE_CHOICES,
        help_text='Backup strategy (none, snapshot, incremental, full, continuous)'
    )
    storage_backup_address = models.CharField(
        max_length=255,
        null=True,
        blank=True,
        help_text='Remote address / bucket / path where backups are stored'
    )

    # Extended fields for future expansion
    extended_editable_field_1 = models.CharField(max_length=64, null=True, blank=True, default=None)
    extended_editable_field_2 = models.CharField(max_length=64, null=True, blank=True, default=None)
    extended_editable_field_3 = models.CharField(max_length=64, null=True, blank=True, default=None)
    extended_editable_field_4 = models.CharField(max_length=64, null=True, blank=True, default=None)
    extended_editable_field_5 = models.CharField(max_length=64, null=True, blank=True, default=None)

    extended_boolean_field_1 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_2 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_3 = models.BooleanField(null=True, blank=True, default=True)

    extended_json_field_1 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_2 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_3 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_4 = models.JSONField(null=True, blank=True, default=None)

    # AI-related fields for enhanced data
    ai_provisioning_success_prediction = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, help_text='AI-predicted success rate of a provisioning operation (0-100%)')
    ai_error_prediction = models.JSONField(default=dict, null=True, blank=True, help_text='AI-predicted potential errors and their probable causes during provisioning')
    ai_optimal_resource_allocation = models.JSONField(default=dict, null=True, blank=True, help_text='AI-recommended optimal resource allocation for new provisions based on historical data and user needs')
    ai_security_hardening_recommendations = models.JSONField(default=dict, null=True, blank=True, help_text='AI-generated security hardening recommendations for newly provisioned nodes')
    ai_cost_efficiency_metrics = models.JSONField(default=dict, null=True, blank=True, help_text='AI-evaluated cost efficiency metrics for provisioning operations')

    class Meta:
        verbose_name = 'CoreNodeProvisioner'
        verbose_name_plural = 'CoreNodeProvisioners'
        ordering = ['-created_at']
        # Non-unique on purpose — see the field help_text.
        indexes = [
            models.Index(fields=['public_ip'], name='ix_corenodeprov_public_ip'),
            models.Index(fields=['load_balancer'], name='ix_corenodeprov_load_balancer'),
        ]

    def __str__(self):
        label = self.hostname or 'Unnamed'
        occupied = "Occupied" if self.is_occupied else self.status or 'Unknown'
        return f"[{self.id}] {label} ({occupied})"

    def save(self, *args, **kwargs):
        """Custom save method to handle provisioner initialization and updates."""
        # Generate hostname if not set
        if not self.hostname:
            self.hostname = f"prov-{uuid.uuid4().hex[:8]}"
            
        # Initialize JSON fields with defaults if empty
        if not self.partner_cloud_hosting_details:
            self.partner_cloud_hosting_details = {
                "name": "default",
                "credits": 0.00,
                "status": "inactive"
            }
            
        # Update state facts
        if not self.state_facts:
            self.state_facts = {}
        self.state_facts.update({
            "last_updated": timezone.now().isoformat()
        })
            
        super().save(*args, **kwargs)

    def provision(self, node_box):
        """Provision a new InstaNodeBox instance."""
        try:
            # Implementation would go here
            self.status = 'provisioning'
            self.save()
            return True
        except Exception as e:
            self.status = 'error'
            self.save()
            raise ProvisioningError(f"Failed to provision node: {str(e)}")  # type: ignore

    def rotate(self):
        """Rotate/refresh the VM instance."""
        try:
            # Implementation would go here
            self.status = 'maintenance'
            self.save()
            return True
        except Exception as e:
            self.status = 'error'
            self.save()
            return False


class UserSettings(models.Model):
    """Per-user preferences for frontend behaviour (theme, language, etc.)."""

    THEME_LIGHT = "light"
    THEME_DARK = "dark"
    THEME_SYSTEM = "system"

    THEME_CHOICES = [
        (THEME_LIGHT, "Light"),
        (THEME_DARK, "Dark"),
        (THEME_SYSTEM, "System default"),
    ]

    id = models.BigAutoField(primary_key=True, auto_created=True)
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="settings",
        help_text="User these settings belong to",
    )
    theme = models.CharField(
        max_length=20,
        choices=THEME_CHOICES,
        default=THEME_SYSTEM,
        help_text="Preferred color theme for the frontend",
    )
    language = models.CharField(
        max_length=10,
        default="en",
        help_text="Preferred language (IETF code, e.g. 'en', 'fr', 'de')",
    )
    timezone = models.CharField(
        max_length=64,
        default="UTC",
        help_text="Preferred timezone identifier",
    )
    receive_marketing_emails = models.BooleanField(
        default=True,
        help_text="Whether the user agrees to receive marketing emails",
    )
    receive_product_updates = models.BooleanField(
        default=True,
        help_text="Whether the user wants product update notifications",
    )
    extra_preferences = models.JSONField(
        null=True,
        blank=True,
        default=dict,
        help_text="Additional UI or feature flags coming from the frontend",
    )

    # AI Preferences
    ai_default_model = models.CharField(
        max_length=64, null=True, blank=True, default="gpt-4o",
        help_text="Default AI model for conversations (e.g. gpt-4o, claude-sonnet-4-6)",
    )
    ai_temperature = models.DecimalField(
        max_digits=3, decimal_places=2, null=True, blank=True, default=0.7,
        help_text="AI response temperature (0.00 = deterministic, 1.00 = creative)",
    )
    ai_max_tokens = models.IntegerField(
        null=True, blank=True, default=4096,
        help_text="Maximum tokens per AI response",
    )
    ai_streaming_enabled = models.BooleanField(
        null=True, blank=True, default=True,
        help_text="Enable streaming (token-by-token) AI responses",
    )
    ai_auto_suggestions = models.BooleanField(
        null=True, blank=True, default=True,
        help_text="Enable AI auto-suggestions in the UI",
    )
    ai_code_completion = models.BooleanField(
        null=True, blank=True, default=False,
        help_text="Enable AI-powered code completion",
    )
    ai_voice_enabled = models.BooleanField(
        null=True, blank=True, default=False,
        help_text="Enable AI voice input/output",
    )
    ai_response_language = models.CharField(
        max_length=10, null=True, blank=True, default="en",
        help_text="Preferred language for AI responses (IETF code)",
    )
    ai_custom_instructions = models.TextField(
        null=True, blank=True,
        help_text="Custom system-level instructions for AI conversations",
    )
    ai_api_key_override = models.CharField(
        max_length=256, null=True, blank=True,
        help_text="User-provided API key override for AI services (encrypted at rest)",
    )
    ai_context_window = models.IntegerField(
        null=True, blank=True, default=128000,
        help_text="Context window size for AI model",
    )
    ai_safety_filter = models.BooleanField(
        null=True, blank=True, default=True,
        help_text="Enable AI safety/content filters",
    )

    # Extended fields for future expansion
    extended_editable_field_1 = models.CharField(max_length=64, null=True, blank=True, default=None)
    extended_editable_field_2 = models.CharField(max_length=64, null=True, blank=True, default=None)
    extended_editable_field_3 = models.CharField(max_length=64, null=True, blank=True, default=None)
    extended_editable_field_4 = models.CharField(max_length=64, null=True, blank=True, default=None)
    extended_editable_field_5 = models.CharField(max_length=64, null=True, blank=True, default=None)
    
    extended_boolean_field_1 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_2 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_3 = models.BooleanField(null=True, blank=True, default=True)
    
    extended_json_field_1 = models.JSONField(
        null=True,
        blank=True,
        default=None,
        help_text=(
            "Arbitrary JSON. The auth complete-profile flow stores onboarding under "
            "key 'onboarding_wizard': { team_size, email_notifications, product_updates, saved_at }."
        ),
    )
    extended_json_field_2 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_3 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_4 = models.JSONField(null=True, blank=True, default=None)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "user_settings"
        verbose_name = "User Settings"
        verbose_name_plural = "User Settings"

    def __str__(self) -> str:
        return f"Settings for {self.user_id}"


class UserLoginHistory(models.Model):
    """
    Read-only mirror of ``users_user_login_history``.

    IMPORTANT: this table is OWNED and migrated by the FastAPI auth service
    (vxcloud_fastapiclient/app/auth/auth.py), which creates and ALTERs it
    lazily at runtime. Django maps it as an *unmanaged* model purely so that
    support staff can view login history and — most importantly — the
    emergency support-impersonation audit trail in Django admin.

    Do NOT generate Django migrations for this model: ``managed = False``.
    Keep the columns here in sync with the CREATE TABLE in the FastAPI
    service if that schema changes.

    Impersonation rows are normal ``status='success'`` logins whose
    ``failure_reason`` is tagged
    ``support_impersonation:agent=<agent>:ticket=<ticket>``.
    """

    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(
        "users.User",
        on_delete=models.DO_NOTHING,  # real FK is ON DELETE CASCADE at the DB level
        db_column="user_id",
        related_name="login_history",
        related_query_name="login_history",
    )
    ip_address = models.CharField(max_length=45, null=True, blank=True)
    user_agent = models.TextField(null=True, blank=True)
    device = models.CharField(max_length=255, null=True, blank=True)
    location = models.CharField(max_length=255, null=True, blank=True)
    login_time = models.DateTimeField()
    status = models.CharField(max_length=32)
    failure_reason = models.CharField(max_length=255, null=True, blank=True)
    session_jti = models.CharField(max_length=64, null=True, blank=True)
    revoked = models.BooleanField(default=False)
    revoked_at = models.DateTimeField(null=True, blank=True)
    mfa_verified = models.BooleanField(default=False)
    mfa_verified_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        managed = False
        db_table = "users_user_login_history"
        verbose_name = "Login / Impersonation History"
        verbose_name_plural = "Login / Impersonation History"
        ordering = ["-login_time"]

    def __str__(self) -> str:
        return f"{self.status} · user={self.user_id} · {self.login_time:%Y-%m-%d %H:%M}"

    # --- Impersonation helpers (parse the audit-tagged failure_reason) ------
    IMPERSONATION_PREFIX = "support_impersonation:"

    @property
    def is_impersonation(self) -> bool:
        return bool(self.failure_reason and self.failure_reason.startswith(self.IMPERSONATION_PREFIX))

    def _impersonation_part(self, key: str):
        """Pull agent=… / ticket=… out of the tagged failure_reason."""
        if not self.is_impersonation:
            return None
        body = self.failure_reason[len(self.IMPERSONATION_PREFIX):]
        for chunk in body.split(":"):
            if chunk.startswith(f"{key}="):
                return chunk[len(key) + 1:]
        return None

    @property
    def support_agent(self):
        return self._impersonation_part("agent")

    @property
    def support_ticket(self):
        return self._impersonation_part("ticket")
