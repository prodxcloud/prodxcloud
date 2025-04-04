from rest_framework import serializers
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from .models import User, Organization, Billing, InstaNodeBox

User = get_user_model()

class OrganizationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Organization
        fields = ('id', 'name', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at')

class BillingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Billing
        fields = ('id', 'payment_method', 'usage', 'current_balance', 'credits', 
                 'last_four_digits', 'current_plan', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at')

class UserRegistrationSerializer(serializers.ModelSerializer):
    """
    Serializer for user registration.
    
    Fields:
        email (str): User's email address
        username (str): User's username
        phone (str): User's phone number
        password (str): User's password (write-only)
        first_name (str): User's first name
        last_name (str): User's last name
    """
    password = serializers.CharField(write_only=True, style={'input_type': 'password'})

    class Meta:
        model = User
        fields = ('id', 'email', 'username', 'phone', 'password', 'first_name', 'last_name')
        read_only_fields = ('id',)

    def create(self, validated_data):
        # Create the user
        user = User.objects.create_user(**validated_data)
        
        # Create a default billing record for the user
        billing = Billing.objects.create(
            current_plan='free',
            payment_method=None,
            usage=0.00,
            current_balance=0.00,
            credits=0.00,
            last_four_digits=None
        )
        
        # Link the billing record to the user
        user.billing = billing
        user.save()
        
        return user

class UserSerializer(serializers.ModelSerializer):
    """
    Serializer for the User model.
    
    Fields:
        id (UUID): Unique identifier for the user
        email (str): User's email address
        username (str): User's username
        phone (str): User's phone number
        first_name (str): User's first name
        last_name (str): User's last name
        is_verified (bool): Whether the user's email is verified
        date_joined (datetime): When the user joined
        last_login (datetime): User's last login timestamp
        [New Fields]:
        is_restricted (bool): Whether the user is restricted
        social_google (str): Google social ID
        social_microsoft (str): Microsoft social ID
        social_github (str): GitHub social ID
        kyc_completed (bool): Whether KYC is completed
        package_plan (dict): User's package plan details
        custom_notification (str): Custom notification text
        billing (dict): User's billing information
    """
    organization = OrganizationSerializer(read_only=True)
    organization_id = serializers.IntegerField(write_only=True, required=False)
    billing = BillingSerializer(read_only=True)

    class Meta:
        model = User
        fields = (
            'id', 'email', 'username', 'phone', 'first_name', 'last_name', 
            'is_verified', 'date_joined', 'last_login',
            # Extended fields
            'extended_editable_field_1', 'extended_editable_field_2', 
            'extended_editable_field_3', 'extended_editable_field_4', 
            'extended_editable_field_5',
            # Boolean fields
            'extended_boolean_field_1', 'extended_boolean_field_2', 
            'extended_boolean_field_3',
            # JSON fields
            'extended_json_field_1', 'extended_json_field_2', 
            'extended_json_field_3', 'extended_json_field_4',
            # New fields
            'is_restricted', 'social_google', 'social_microsoft', 
            'social_github', 'kyc_completed', 'package_plan', 
            'custom_notification', 'billing', 'organization', 'organization_id',
            'is_active', 'is_staff', 'is_superuser'
        )
        read_only_fields = ('id', 'date_joined', 'last_login')
        extra_kwargs = {
            'password': {'write_only': True}
        }

    def create(self, validated_data):
        organization_id = validated_data.pop('organization_id', None)
        user = User.objects.create_user(**validated_data)
        
        if organization_id:
            try:
                organization = Organization.objects.get(id=organization_id)
                user.organization = organization
                user.save()
            except Organization.DoesNotExist:
                pass
        
        return user

class MyTokenObtainPairSerializer(TokenObtainPairSerializer):
    """
    Custom token serializer that includes user data.
    
    Fields:
        access (str): JWT access token
        refresh (str): JWT refresh token
        user (dict): Serialized user data including all user fields
    """
    user = UserSerializer(read_only=True)

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        # Add custom claims as needed
        token['email'] = user.email
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        data['user'] = UserSerializer(self.user).data
        return data

class InstaNodeBoxSerializer(serializers.ModelSerializer):
    organization_name = serializers.CharField(source='organization.name', read_only=True)
    organization_id = serializers.UUIDField(source='organization.id', read_only=True)
    user_email = serializers.EmailField(source='user.email', read_only=True)
    user_username = serializers.CharField(source='user.username', read_only=True)
    current_plan = serializers.CharField(source='user.billing.current_plan', read_only=True)

    class Meta:
        model = InstaNodeBox
        fields = [
            'id', 'hostname', 'ip_address', 'os_type', 'status',
            'box_type', 'storage_gb', 'category', 'license',
            'is_default_node', 'last_seen', 'created_at',
            'organization_name', 'organization_id', 
            'user_email', 'user_username', 'current_plan'
        ]
        read_only_fields = ['id', 'created_at', 'last_seen', 'ip_address', 
                           'box_type', 'storage_gb', 'category', 'license']

    def get_plan_defaults(self, user):
        """Get default values based on user's billing plan"""
        plan = user.billing.current_plan if user.billing else 'free'
        
        defaults = {
            'free': {
                'box_type': 't2_micro',
                'storage_gb': 50.0,
                'category': 'general',
                'license': 'community'
            },
            'starter': {
                'box_type': 't2_small',
                'storage_gb': 100.0,
                'category': 'general',
                'license': 'standard'
            },
            'basic': {
                'box_type': 't2_medium',
                'storage_gb': 200.0,
                'category': 'business',
                'license': 'standard'
            },
            'pro': {
                'box_type': 't3_medium',
                'storage_gb': 500.0,
                'category': 'business',
                'license': 'professional'
            },
            'enterprise': {
                'box_type': 't3_large',
                'storage_gb': 1000.0,
                'category': 'enterprise',
                'license': 'enterprise'
            }
        }
        return defaults.get(plan, defaults['free'])

    def create(self, validated_data):
        request = self.context.get('request')
        if request and hasattr(request, 'user'):
            validated_data['user'] = request.user
            validated_data['organization'] = request.user.organization
            
            # Apply plan-based defaults
            plan_defaults = self.get_plan_defaults(request.user)
            for key, value in plan_defaults.items():
                validated_data.setdefault(key, value)
            
        return super().create(validated_data)
