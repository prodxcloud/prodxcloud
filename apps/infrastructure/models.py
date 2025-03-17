from django.db import models
import uuid
from django.utils import timezone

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
    resource_type = models.CharField(max_length=50, choices=RESOURCE_TYPES)
    operation = models.CharField(max_length=50, choices=OPERATION_CHOICES, default='create')
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='PENDING')
    error_message = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    workspace_path = models.CharField(max_length=255, null=True, blank=True)
    terraform_state = models.JSONField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.resource_type} {self.operation} - {self.status} ({self.deployment_id})"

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

    class Meta:
        unique_together = ('source', 'target', 'connection_type')

    def __str__(self):
        return f"{self.source.resource_type} -> {self.target.resource_type} ({self.connection_type})"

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

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Deployment Activities'

    def __str__(self):
        return f"{self.deployment.resource_type} - {self.activity_type} ({self.status})" 