"""
Infrastructure Views Module

This module contains the view classes for managing cloud infrastructure resources.
It provides REST API endpoints for managing workspaces and deployments.

The views handle:
- User authentication and authorization
- Request validation and error handling
- Workspace and deployment management
"""

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.conf import settings
import os
import json
import shutil
from datetime import datetime
import uuid
import asyncio
import subprocess
import sys
from pathlib import Path
from .models import Deployment, ResourceConnection, DeploymentActivity, Workspace, CloudOperation
import logging
from rest_framework import viewsets, permissions
from .serializers import (
    WorkspaceSerializer, 
    CloudOperationSerializer, 
    DeploymentSerializer, 
    ResourceConnectionSerializer,
    DeploymentActivitySerializer,
    S3BucketProvisionSerializer
)
from django.shortcuts import get_object_or_404
from rest_framework.decorators import action
from services.infrastructure.deployment_service import DeploymentService

logger = logging.getLogger(__name__)

class BaseProvisionView(viewsets.ViewSet):
    """
    Base view for infrastructure provisioning operations.
    Provides common functionality for all provisioning views.
    """
    permission_classes = [IsAuthenticated]

    def log_activity(self, deployment, activity_type, message, status_code='PENDING', details=None):
        """Log message and create deployment activity"""
        logger.info(f"[{deployment.deployment_id}] {activity_type}: {message}")
        
        DeploymentActivity.objects.create(
            deployment=deployment,
            activity_type=activity_type,
            status=status_code,
            message=message,
            details=details
        )

    def log_deployment_error(self, deployment, error_message):
        """Log deployment error and update status"""
        deployment.status = 'FAILED'
        deployment.error_message = error_message
        deployment.save()
        
        DeploymentActivity.objects.create(
            deployment=deployment,
            activity_type='ERROR',
            status='FAILED',
            message=error_message
        )

    def get_workspace(self, workspace_id):
        """Get a workspace and verify user access."""
        return get_object_or_404(Workspace, id=workspace_id, user=self.request.user)

    def prepare_deployment(self, workspace_id, resource_type, resource_name, configuration):
        """Prepare a new deployment"""
        workspace = self.get_workspace(workspace_id)
        deployment = Deployment.objects.create(
            workspace=workspace,
            resource_type=resource_type,
            resource_name=resource_name,
            status='PENDING',
            configuration=configuration
        )
        return deployment

class EC2ProvisionView(APIView):
    """
    API endpoint for provisioning EC2 instances.
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        """
        Create a new EC2 instance.
        
        Request body:
        {
            "workspace_id": "uuid",
            "instance_type": "string",
            "ami_id": "string",
            "key_name": "string",
            "security_groups": ["string"],
            "subnet_id": "string",
            "tags": {
                "key": "value"
            }
        }
        """
        try:
            workspace = Workspace.objects.get(id=request.data.get('workspace_id'))
            if workspace.user != request.user:
                return Response(
                    {"error": "You don't have permission to access this workspace"},
                    status=status.HTTP_403_FORBIDDEN
                )
            
            # Create deployment
            deployment = Deployment.objects.create(
                workspace=workspace,
                resource_type='ec2',
                operation='create',
                status='pending'
            )
            
            return Response(
                {
                    "message": "EC2 instance provisioning started",
                    "deployment_id": str(deployment.id)
                },
                status=status.HTTP_202_ACCEPTED
            )
            
        except Workspace.DoesNotExist:
            return Response(
                {"error": "Workspace not found"},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class WorkspaceViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing workspaces.
    Handles CRUD operations and includes support for extended fields.
    """
    queryset = Workspace.objects.all()
    serializer_class = WorkspaceSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Filter workspaces by user and organization"""
        queryset = super().get_queryset()
        return queryset.filter(user=self.request.user)

    def perform_create(self, serializer):
        """Create workspace with user and handle extended fields"""
        extended_fields = {}
        # Extract extended fields from request data
        for field in serializer.validated_data:
            if field.startswith('extended_'):
                extended_fields[field] = serializer.validated_data[field]
        
        # Create workspace with user and extended fields
        serializer.save(
            user=self.request.user,
            **extended_fields
        )

class CloudOperationViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing cloud operations.
    Handles CRUD operations and includes support for extended fields.
    """
    queryset = CloudOperation.objects.all()
    serializer_class = CloudOperationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Filter operations by user's workspaces"""
        return CloudOperation.objects.filter(workspace__user=self.request.user)

    def perform_create(self, serializer):
        """Create operation with extended fields"""
        extended_fields = {}
        for field in serializer.validated_data:
            if field.startswith('extended_'):
                extended_fields[field] = serializer.validated_data[field]
        
        serializer.save(**extended_fields)

class DeploymentViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing deployments.
    Handles CRUD operations and includes support for extended fields.
    """
    queryset = Deployment.objects.all()
    serializer_class = DeploymentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Filter deployments by user's workspaces"""
        return Deployment.objects.filter(workspace__user=self.request.user)

    def perform_create(self, serializer):
        """Create deployment with extended fields"""
        extended_fields = {}
        for field in serializer.validated_data:
            if field.startswith('extended_'):
                extended_fields[field] = serializer.validated_data[field]
        
        serializer.save(**extended_fields)

class ResourceConnectionView(APIView):
    """
    API endpoint for managing resource connections.
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """
        List all resource connections for the user's workspaces.
        """
        user_workspaces = Workspace.objects.filter(user=request.user)
        connections = ResourceConnection.objects.filter(
            source__workspace__in=user_workspaces
        ).select_related('source', 'target')
        serializer = ResourceConnectionSerializer(connections, many=True)
        return Response(serializer.data)
    
    def post(self, request):
        """
        Create a new resource connection.
        
        Request body:
        {
            "workspace_id": "uuid",
            "source_id": "uuid",
            "target_id": "uuid",
            "connection_type": "string"
        }
        """
        try:
            workspace = Workspace.objects.get(id=request.data.get('workspace_id'))
            if workspace.user != request.user:
                return Response(
                    {"error": "You don't have permission to access this workspace"},
                    status=status.HTTP_403_FORBIDDEN
                )
            
            # Verify source and target deployments belong to the workspace
            source_id = request.data.get('source_id')
            target_id = request.data.get('target_id')
            
            if not all([source_id, target_id]):
                return Response(
                    {"error": "source_id and target_id are required"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Verify deployments exist and belong to the workspace
            source = get_object_or_404(Deployment, deployment_id=source_id, workspace=workspace)
            target = get_object_or_404(Deployment, deployment_id=target_id, workspace=workspace)
            
            connection_data = {
                'source': source.deployment_id,
                'target': target.deployment_id,
                'connection_type': request.data.get('connection_type'),
                'configuration': request.data.get('configuration', {})
            }
            
            serializer = ResourceConnectionSerializer(data=connection_data)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
            
        except Workspace.DoesNotExist:
            return Response(
                {"error": "Workspace not found"},
                status=status.HTTP_404_NOT_FOUND
            )

class DeploymentActivityViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing deployment activities.
    Handles CRUD operations and includes support for extended fields.
    """
    queryset = DeploymentActivity.objects.all()
    serializer_class = DeploymentActivitySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Filter activities by user's deployments"""
        return DeploymentActivity.objects.filter(
            deployment__workspace__user=self.request.user
        )

    def perform_create(self, serializer):
        """Create activity with extended fields"""
        extended_fields = {}
        for field in serializer.validated_data:
            if field.startswith('extended_'):
                extended_fields[field] = serializer.validated_data[field]
        
        serializer.save(**extended_fields)

class ProvisionS3BucketView(APIView):
    permission_classes = [IsAuthenticated]
    serializer_class = S3BucketProvisionSerializer

    def post(self, request):
        serializer = self.serializer_class(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        operation = None  # Initialize operation variable
        try:
            # Get user's workspace
            workspace = request.user.workspaces.first()
            if not workspace:
                return Response(
                    {'error': 'No workspace found for user'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Create cloud operation record
            operation = CloudOperation.objects.create(
                workspace=workspace,
                operation_type='PROVISION',
                resource_type='S3',
                resource_name=serializer.validated_data['bucket_name'],
                status='PENDING',
                configuration={
                    'bucket_name': serializer.validated_data['bucket_name'],
                    'tags': serializer.validated_data['tags']
                }
            )

            # Prepare deployment service with request object
            deployment_service = DeploymentService(request=request)

            # Provision S3 bucket
            result = deployment_service.provision_s3_bucket(
                bucket_name=serializer.validated_data['bucket_name'],
                tags=serializer.validated_data['tags']
            )

            # Update operation status
            operation.status = 'COMPLETED' if result.get('status') == 'success' else 'FAILED'
            operation.configuration.update(result)
            operation.save()

            return Response(result, status=status.HTTP_200_OK)

        except Exception as e:
            if operation:
                operation.status = 'FAILED'
                operation.configuration['error'] = str(e)
                operation.save()
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            ) 