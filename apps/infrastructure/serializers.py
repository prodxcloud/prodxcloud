from rest_framework import serializers
from .models import Workspace, CloudOperation, Deployment, ResourceConnection, DeploymentActivity
import re

class WorkspaceSerializer(serializers.ModelSerializer):
    organization_name = serializers.CharField(source='organization.name', read_only=True)
    user_email = serializers.EmailField(source='user.email', read_only=True)
    insta_node_hostname = serializers.CharField(source='insta_node.hostname', read_only=True)

    class Meta:
        model = Workspace
        fields = [
            'id', 'name', 'user', 'organization', 'created_at', 
            'updated_at', 'is_active', 'session_id', 'configuration',
            'organization_name', 'user_email', 'insta_node_hostname',
            'insta_node'
        ]
        read_only_fields = [
            'id', 'created_at', 'updated_at', 'session_id', 
            'user', 'organization', 'organization_name', 
            'user_email', 'insta_node_hostname'
        ]

    def validate_name(self, value):
        """
        Validate workspace name.
        - Must be unique per user
        - Only alphanumeric and hyphens
        - Convert to lowercase
        """
        if not re.match(r'^[a-zA-Z0-9-]+$', value):
            raise serializers.ValidationError(
                "Workspace name can only contain letters, numbers, and hyphens"
            )
        
        # Convert to lowercase
        value = value.lower()
        
        # Check uniqueness for this user
        user = self.context['request'].user
        if Workspace.objects.filter(user=user, name=value).exists():
            raise serializers.ValidationError(
                f"Workspace '{value}' already exists for this user"
            )
        
        return value

    def create(self, validated_data):
        request = self.context.get('request')
        if request and hasattr(request, 'user'):
            # Set user and organization
            validated_data['user'] = request.user
            validated_data['organization'] = request.user.organization
            
            # Get default InstaNode for the organization if exists
            from apps.users.models import InstaNodeBox
            default_node = InstaNodeBox.objects.filter(
                organization=request.user.organization,
                is_default_node=True
            ).first()
            if default_node:
                validated_data['insta_node'] = default_node
            
            # Set default configuration if not provided
            if 'configuration' not in validated_data:
                validated_data['configuration'] = {
                    'environment': 'development',
                    'region': 'us-east-1',
                    'created_by': request.user.email,
                    'workspace_type': 'standard'
                }
            
        return super().create(validated_data)

class CloudOperationSerializer(serializers.ModelSerializer):
    workspace = WorkspaceSerializer(read_only=True)
    workspace_id = serializers.UUIDField(write_only=True)

    class Meta:
        model = CloudOperation
        fields = [
            'id', 'workspace', 'workspace_id', 'operation_type', 
            'status', 'resource_type', 'resource_name', 
            'configuration', 'error_message', 'created_at', 'updated_at',
            # Extended editable fields
            'extended_editable_field_1', 'extended_editable_field_2',
            'extended_editable_field_3', 'extended_editable_field_4',
            'extended_editable_field_5',
            # Boolean fields
            'extended_boolean_field_1', 'extended_boolean_field_2',
            'extended_boolean_field_3',
            # JSON fields
            'extended_json_field_1', 'extended_json_field_2',
            'extended_json_field_3', 'extended_json_field_4'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def create(self, validated_data):
        workspace_id = validated_data.pop('workspace_id')
        workspace = Workspace.objects.get(id=workspace_id)
        return CloudOperation.objects.create(workspace=workspace, **validated_data)

# Existing serializers
class DeploymentSerializer(serializers.ModelSerializer):
    workspace = WorkspaceSerializer(read_only=True)
    workspace_id = serializers.UUIDField(write_only=True)

    class Meta:
        model = Deployment
        fields = [
            'deployment_id', 'workspace', 'workspace_id', 'resource_type',
            'operation', 'status', 'error_message', 'created_at', 'updated_at',
            'workspace_path', 'terraform_state',
            # Extended editable fields
            'extended_editable_field_1', 'extended_editable_field_2',
            'extended_editable_field_3', 'extended_editable_field_4',
            'extended_editable_field_5',
            # Boolean fields
            'extended_boolean_field_1', 'extended_boolean_field_2',
            'extended_boolean_field_3',
            # JSON fields
            'extended_json_field_1', 'extended_json_field_2',
            'extended_json_field_3', 'extended_json_field_4'
        ]
        read_only_fields = ['deployment_id', 'created_at', 'updated_at']

    def create(self, validated_data):
        workspace_id = validated_data.pop('workspace_id')
        workspace = Workspace.objects.get(id=workspace_id)
        return Deployment.objects.create(workspace=workspace, **validated_data)

class ResourceConnectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ResourceConnection
        fields = [
            'id', 'source', 'target', 'connection_type',
            'created_at', 'configuration',
            # Extended editable fields
            'extended_editable_field_1', 'extended_editable_field_2',
            'extended_editable_field_3', 'extended_editable_field_4',
            'extended_editable_field_5',
            # Boolean fields
            'extended_boolean_field_1', 'extended_boolean_field_2',
            'extended_boolean_field_3',
            # JSON fields
            'extended_json_field_1', 'extended_json_field_2',
            'extended_json_field_3', 'extended_json_field_4'
        ]
        read_only_fields = ['id', 'created_at']

class DeploymentActivitySerializer(serializers.ModelSerializer):
    class Meta:
        model = DeploymentActivity
        fields = [
            'id', 'deployment', 'activity_type', 'status',
            'message', 'details', 'created_at',
            # Extended editable fields
            'extended_editable_field_1', 'extended_editable_field_2',
            'extended_editable_field_3', 'extended_editable_field_4',
            'extended_editable_field_5',
            # Boolean fields
            'extended_boolean_field_1', 'extended_boolean_field_2',
            'extended_boolean_field_3',
            # JSON fields
            'extended_json_field_1', 'extended_json_field_2',
            'extended_json_field_3', 'extended_json_field_4'
        ]
        read_only_fields = ['id', 'created_at']

class S3BucketProvisionSerializer(serializers.Serializer):
    bucket_name = serializers.CharField(max_length=63, required=True)
    tags = serializers.JSONField(required=False, default={
        "Environment": "prod",
        "Managed_by": "terraform",
        "Project": "prodxcloud"
    })

    def validate_bucket_name(self, value):
        # Basic S3 bucket name validation
        if not re.match(r'^[a-z0-9][a-z0-9.-]*[a-z0-9]$', value):
            raise serializers.ValidationError("Invalid bucket name format")
        if len(value) < 3 or len(value) > 63:
            raise serializers.ValidationError("Bucket name must be between 3 and 63 characters")
        return value 