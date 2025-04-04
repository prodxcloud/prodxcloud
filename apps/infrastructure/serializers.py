from rest_framework import serializers
from .models import Workspace, CloudOperation, Deployment, ResourceConnection, DeploymentActivity

class WorkspaceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Workspace
        fields = [
            'id', 'name', 'user', 'organization', 'created_at', 
            'updated_at', 'is_active', 'session_id', 'configuration',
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
        read_only_fields = ['id', 'created_at', 'updated_at', 'session_id']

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