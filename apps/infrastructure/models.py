from django.db import models
import uuid
from django.utils import timezone
from apps.users.models import User, InstaNodeBox

class Workspace(models.Model):
    """
    Model to represent a workspace for cloud operations
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='workspaces')
    organization = models.ForeignKey('users.Organization', on_delete=models.CASCADE, related_name='workspaces')
    insta_node = models.ForeignKey(InstaNodeBox, on_delete=models.SET_NULL, null=True, blank=True, related_name='workspaces')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    session_id = models.UUIDField(default=uuid.uuid4, editable=False)
    configuration = models.JSONField(default=dict)
    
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
        ordering = ['-created_at']
        unique_together = ['user', 'name']
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['organization']),
            models.Index(fields=['session_id']),
        ]

    def __str__(self):
        return f"{self.name} - {self.user.email}"

# to be deleted not important
class Deployment(models.Model):
    """
    Model to track infrastructure deployments and their status.
    """
    RESOURCE_TYPES = [
        ('ec2', 'EC2 Instance'),
        ('vpc', 'Virtual Private Cloud'),
        ('s3', 'S3 Bucket'),
    ]

    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('IN_PROGRESS', 'In Progress'),
        ('COMPLETED', 'Completed'),
        ('FAILED', 'Failed'),
    ]

    OPERATION_CHOICES = [
        ('create', 'Create'),
        ('delete', 'Delete'),
        ('update', 'Update'),
    ]

    deployment_id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE, related_name='deployments')
    resource_type = models.CharField(max_length=50, choices=RESOURCE_TYPES)
    operation = models.CharField(max_length=50, choices=OPERATION_CHOICES, default='create')
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='PENDING')
    error_message = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    workspace_path = models.CharField(max_length=255, null=True, blank=True)
    terraform_state = models.JSONField(null=True, blank=True)
    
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
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['workspace']),
            models.Index(fields=['status']),
            models.Index(fields=['resource_type']),
        ]

    def __str__(self):
        return f"{self.resource_type} {self.operation} - {self.status} ({self.deployment_id})"


# Must link to CloudOperation
class DeploymentActivity(models.Model):
    ACTIVITY_TYPES = [
        ('CREATE', 'Resource Creation'),
        ('UPDATE', 'Resource Update'),
        ('DELETE', 'Resource Deletion'),
        ('PLAN', 'Terraform Plan'),
        ('APPLY', 'Terraform Apply'),
        ('DESTROY', 'Terraform Destroy'),
        ('ERROR', 'Error Occurred'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    deployment = models.ForeignKey(Deployment, on_delete=models.CASCADE, related_name='activities')
    activity_type = models.CharField(max_length=50, choices=ACTIVITY_TYPES)
    status = models.CharField(max_length=50, choices=Deployment.STATUS_CHOICES)
    message = models.TextField()
    details = models.JSONField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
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
        ordering = ['-created_at']
        verbose_name_plural = 'Deployment Activities'

    def __str__(self):
        return f"{self.deployment.resource_type} - {self.activity_type} ({self.status})"

# We will need DeploymentActivity to be linked to CloudOperation
class CloudOperation(models.Model):
    """
    Model to track cloud and devops operations
    """
    OPERATION_TYPES = [
        ('PROVISION', 'Provision'),
        ('DEPLOY', 'Deploy'),
        ('SCALE', 'Scale'),
        ('UPDATE', 'Update'),
        ('DELETE', 'Delete'),
        ('BACKUP', 'Backup'),
        ('RESTORE', 'Restore'),
    ]

    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('IN_PROGRESS', 'In Progress'),
        ('COMPLETED', 'Completed'),
        ('FAILED', 'Failed'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE, related_name='operations')
    operation_type = models.CharField(max_length=50, choices=OPERATION_TYPES)
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='PENDING')
    resource_type = models.CharField(max_length=100)  # e.g., 's3', 'ec2', 'lambda'
    resource_name = models.CharField(max_length=255)
    configuration = models.JSONField(default=dict)
    error_message = models.TextField(null=True, blank=True)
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

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['workspace']),
            models.Index(fields=['operation_type']),
            models.Index(fields=['status']),
        ]

    def __str__(self):
        return f"{self.operation_type} {self.resource_type} - {self.status} ({self.id})" 
    

class ResourceConnection(models.Model):
    CONNECTION_TYPES = [
        ('NETWORK', 'Network Connection'),
        ('DEPENDENCY', 'Resource Dependency'),
        ('ASSOCIATION', 'Resource Association'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    source = models.ForeignKey(Deployment, on_delete=models.CASCADE, related_name='outbound_connections')
    target = models.ForeignKey(Deployment, on_delete=models.CASCADE, related_name='inbound_connections')
    connection_type = models.CharField(max_length=50, choices=CONNECTION_TYPES)
    created_at = models.DateTimeField(auto_now_add=True)
    configuration = models.JSONField(default=dict)
    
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
        unique_together = ('source', 'target', 'connection_type')

    def __str__(self):
        return f"{self.source.resource_type} -> {self.target.resource_type} ({self.connection_type})"