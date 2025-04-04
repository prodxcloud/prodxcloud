"""
Infrastructure URLs Module

This module defines the URL patterns for the infrastructure app's API endpoints.
It uses Django REST framework's router to automatically generate URLs for the
ViewSets and includes additional custom endpoints for resource provisioning.

The URLs are organized as follows:
- /workspaces/ - Workspace management endpoints
- /cloud-operations/ - Cloud operation management endpoints
- /deployments/ - Deployment management endpoints

All endpoints require authentication and proper permissions.

URL Patterns:
- /workspaces/ - List and create workspaces
- /workspaces/<uuid>/ - Retrieve, update, and delete specific workspace
- /cloud-operations/ - List and create cloud operations
- /cloud-operations/<uuid>/ - Retrieve, update, and delete specific operation
- /deployments/ - List and create deployments
- /deployments/<uuid>/ - Retrieve, update, and delete specific deployment
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    WorkspaceViewSet,
    CloudOperationViewSet,
    DeploymentViewSet,
    ResourceConnectionView,
    ProvisionS3BucketView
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
    
    # Resource Connections
    path('connections/', ResourceConnectionView.as_view(), name='resource-connections'),
    path('services/s3/', ProvisionS3BucketView.as_view(), name='s3-provision'),
] 