"""
Infrastructure URLs Module

This module defines the URL patterns for the infrastructure app's API endpoints.
It uses Django REST framework's router to automatically generate URLs for the
ViewSets and includes additional custom endpoints for resource provisioning.

The URLs are organized as follows:
- /workspaces/ - Workspace management endpoints
- /cloud-operations/ - Cloud operation management endpoints
- /deployments/ - Deployment management endpoints
- /s3/provision/ - S3 bucket provisioning endpoint
- /ec2/provision/ - EC2 instance provisioning endpoint
- /vpc/provision/ - VPC provisioning endpoint

All endpoints require authentication and proper permissions.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    WorkspaceViewSet,
    CloudOperationViewSet,
    S3ProvisionView,
    EC2ProvisionView,
    VPCProvisionView,
    ResourceConnectionView,
    DeploymentStatusView,
    DeploymentViewSet
)

app_name = 'infrastructure'

# Create a router for ViewSet endpoints
router = DefaultRouter()
router.register(r'workspaces', WorkspaceViewSet, basename='workspace')
router.register(r'cloud-operations', CloudOperationViewSet, basename='cloud-operation')
router.register(r'deployments', DeploymentViewSet, basename='deployment')

# Define URL patterns
urlpatterns = [
    # Workspace and Cloud Operations
    path('', include(router.urls)),
    
    # Resource Provisioning
    path('s3/provision/', S3ProvisionView.as_view(), name='s3-provision'),
    path('ec2/provision/', EC2ProvisionView.as_view(), name='ec2-provision'),
    path('vpc/provision/', VPCProvisionView.as_view(), name='vpc-provision'),
    
    # Resource Connections
    path('connections/', ResourceConnectionView.as_view(), name='resource-connection'),
    
    # Deployment Status
    path('deployments/<str:deployment_id>/status/', DeploymentStatusView.as_view(), name='deployment-status'),
] 