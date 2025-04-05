import uuid
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.utils import timezone


class Billing(models.Model):
    """
    Billing information for users
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    payment_method = models.CharField(max_length=50, null=True, blank=True)
    usage = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    current_balance = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    credits = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    last_four_digits = models.CharField(max_length=4, null=True, blank=True)
    current_plan = models.CharField(
        max_length=20,
        choices=[
            ('free', 'Free'),
            ('starter', 'Starter'),
            ('basic', 'Basic'),
            ('pro', 'Pro'),
            ('enterprise', 'Enterprise')
        ],
        default='free'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

     # Extended editable fields
    extended_editable_field_1 = models.CharField(max_length=64, null=True, blank=True, default=None)
    extended_editable_field_2 = models.CharField(max_length=64, null=True, blank=True, default=None)
    extended_editable_field_3 = models.CharField(max_length=64, null=True, blank=True, default=None)
    extended_editable_field_4 = models.CharField(max_length=64, null=True, blank=True, default=None)
    extended_editable_field_5 = models.CharField(max_length=64, null=True, blank=True, default=None)
    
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
        return f"Billing {self.id} - {self.current_plan}"

    @property
    def user(self):
        """Get the user associated with this billing record"""
        return self.user_billing.first()


class CustomUserManager(BaseUserManager):
    """
    Custom user manager for handling user creation.
    
    This manager provides methods for creating regular users and superusers,
    with email-based authentication and optional phone number.
    """
    
    def create_user(self, email, phone=None, password=None, **extra_fields):
        """
        Create and save a regular user with the given email and password.
        
        Args:
            email (str): The user's email address
            phone (str, optional): The user's phone number
            password (str, optional): The user's password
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
        
        # Create billing record
        from .models import Billing
        billing = Billing.objects.create(
            current_plan='free',
            payment_method=None,
            usage=0.00,
            current_balance=0.00,
            credits=0.00,
            last_four_digits=None
        )
        user.billing = billing
        
        # Create organization if not provided
        if not user.organization:
            org = Organization.objects.create(
                name=user.username or email.split('@')[0],
                tenant_subscription_id=f"sub_{str(uuid.uuid4())[:8]}"  # More reliable UUID formatting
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


def get_default_package_plan():
    return {
        'plan': 'free',
        'features': [],
        'limits': {},
        'expiry_date': None
    }

class Organization(models.Model):
    """
    Represents a company or organization that can have multiple users and workspaces.
    
    Attributes:
        name (str): The name of the organization
        created_at (datetime): When the organization was created
        updated_at (datetime): When the organization was last updated
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Tenant-specific fields
    tenant_subscription_id = models.CharField(max_length=255, null=True, blank=True)
    tenant_primary_node_host = models.CharField(max_length=255, null=True, blank=True)
    tenant_primary_domain = models.CharField(max_length=255, null=True, blank=True)
    tenant_node_details = models.TextField(null=True, blank=True)
    tenants_users_list = models.JSONField(null=True, blank=True, default=dict)
    tenant_alternatives_host = models.JSONField(null=True, blank=True, default=dict)
    
    # Extended editable fields
    extended_editable_field_1 = models.CharField(max_length=64, null=True, blank=True, default=None)
    extended_editable_field_2 = models.CharField(max_length=64, null=True, blank=True, default=None)
    extended_editable_field_3 = models.CharField(max_length=64, null=True, blank=True, default=None)
    extended_editable_field_4 = models.CharField(max_length=64, null=True, blank=True, default=None)
    extended_editable_field_5 = models.CharField(max_length=64, null=True, blank=True, default=None)
    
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
    # Revert back to default AutoField ID
    id = models.BigAutoField(primary_key=True, auto_created=True)
    email = models.EmailField(unique=True, null=True, blank=True)
    phone = models.CharField(max_length=15, unique=True, null=True, blank=True)
    last_otp_secret = models.CharField(
        max_length=32,
        default="DEFAULT_SECRET"
    )
    is_verified = models.BooleanField(
        default=False,
        help_text="Indicates whether the user's email has been verified"
    )
    
    # Extended editable fields
    extended_editable_field_1 = models.CharField(max_length=64, null=True, blank=True, default=None)
    extended_editable_field_2 = models.CharField(max_length=64, null=True, blank=True, default=None)
    extended_editable_field_3 = models.CharField(max_length=64, null=True, blank=True, default=None)
    extended_editable_field_4 = models.CharField(max_length=64, null=True, blank=True, default=None)
    extended_editable_field_5 = models.CharField(max_length=64, null=True, blank=True, default=None)
    
    # Boolean fields
    extended_boolean_field_1 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_2 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_3 = models.BooleanField(null=True, blank=True, default=True)
    
    # JSON fields
    extended_json_field_1 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_2 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_3 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_4 = models.JSONField(null=True, blank=True, default=None)
    
    # New fields
    is_restricted = models.BooleanField(default=False)
    social_google = models.CharField(max_length=255, null=True, blank=True)
    social_microsoft = models.CharField(max_length=255, null=True, blank=True)
    social_github = models.CharField(max_length=255, null=True, blank=True)
    kyc_completed = models.BooleanField(default=False)
    package_plan = models.JSONField(default=get_default_package_plan)
    custom_notification = models.TextField(null=True, blank=True)
    billing = models.ForeignKey(
        Billing,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='user_billing'
    )
    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name='users',
        null=True,
        blank=True
    )
    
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
        
        # Create organization for new users
        if is_new and not self.organization:
            org = Organization.objects.create(
                name=self.username,
                tenant_subscription_id=f"sub_{str(uuid.uuid4())[:8]}"  # More reliable UUID formatting
            )
            self.organization = org
            self.save(update_fields=['organization'])
            
            # Create InstaNodeBox for new users
            InstaNodeBox.objects.create(
                user=self,
                organization=org,
                hostname=f"{self.username}-node",
                root_username=self.username
            )

class InstaNodeBox(models.Model):
    """
    Represents an InstaNodeBox instance linked to an organization.
    """
    id = models.BigAutoField(primary_key=True, auto_created=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="instanodeboxes")
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="instanodeboxes")

    ip_address = models.CharField(max_length=255, unique=True, null=True, blank=True)
    ssh_key = models.TextField(null=True, blank=True)  # Store securely/encrypted
    root_username = models.CharField(max_length=100, null=True, blank=True)
    root_password = models.CharField(max_length=255, null=True, blank=True)  # Secure this field

    hostname = models.CharField(max_length=255, unique=True, null=True, blank=True)
    os_type = models.CharField(max_length=50, default="linux", null=True, blank=True)
    status = models.CharField(max_length=50, default="active", null=True, blank=True)
    is_default_node = models.BooleanField(default=True)

    box_type = models.CharField(max_length=100, default="standard", null=True, blank=True)
    storage_gb = models.FloatField(default=50.0, null=True, blank=True)

    category = models.CharField(max_length=100, default="general", null=True, blank=True)
    license = models.CharField(max_length=100, default="community", null=True, blank=True)
    custom_message = models.TextField(null=True, blank=True)

    last_seen = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(default=timezone.now)

     # Extended editable fields
    extended_editable_field_1 = models.CharField(max_length=64, null=True, blank=True, default=None)
    extended_editable_field_2 = models.CharField(max_length=64, null=True, blank=True, default=None)
    extended_editable_field_3 = models.CharField(max_length=64, null=True, blank=True, default=None)
    extended_editable_field_4 = models.CharField(max_length=64, null=True, blank=True, default=None)
    extended_editable_field_5 = models.CharField(max_length=64, null=True, blank=True, default=None)
    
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

    def __str__(self):
        return f"{self.hostname or self.organization.name} - {self.organization.name}"

    def save(self, *args, **kwargs):
        if not self.hostname and self.organization:
            # Use organization name as base hostname
            base_hostname = self.organization.name.lower().replace(' ', '-')
            hostname = base_hostname
            counter = 1
            # Keep trying until we find a unique hostname
            while InstaNodeBox.objects.filter(hostname=hostname).exists():
                hostname = f"{base_hostname}-{counter}"
                counter += 1
            self.hostname = hostname

        # Generate unique subdomain for ip_address if not set
        if not self.ip_address:
            import uuid
            base_subdomain = self.hostname.lower().replace(' ', '-') if self.hostname else str(uuid.uuid4())[:8]
            subdomain = f"{base_subdomain}.prodxcloud.io"
            counter = 1
            while InstaNodeBox.objects.filter(ip_address=subdomain).exists():
                subdomain = f"{base_subdomain}-{counter}.prodxcloud.io"
                counter += 1
            self.ip_address = subdomain
        
        # If this is being set as default, unset other defaults for this organization
        if self.is_default_node:
            InstaNodeBox.objects.filter(
                organization=self.organization,
                is_default_node=True
            ).exclude(id=self.id).update(is_default_node=False)
            
        super().save(*args, **kwargs)