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
import uuid
import asyncio
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from .models import Workspace, CloudOperation
import logging
from rest_framework import viewsets, permissions
from .serializers import (
    WorkspaceSerializer, 
    CloudOperationSerializer, 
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

    def get_workspace(self, workspace_id):
        """Get a workspace and verify user access."""
        return get_object_or_404(Workspace, id=workspace_id, user=self.request.user)

 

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

            # Always save the session_id and complete response regardless of status
            operation.session_id = result.get('session_id')
            operation.state_facts = result
            operation.status = 'COMPLETED' if result.get('status') == 'success' else 'FAILED'
            operation.save()

            return Response(result, status=status.HTTP_200_OK)

        except Exception as e:
            error_response = {
                'status': 'failed',
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
            
            if operation:
                # Ensure we save both session_id and state_facts even in error case
                operation.status = 'FAILED'
                operation.state_facts = error_response
                # Try to get session_id from the error response if available
                if isinstance(result, dict):
                    operation.session_id = result.get('session_id')
                operation.save()
                
            return Response(
                error_response,
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            ) 