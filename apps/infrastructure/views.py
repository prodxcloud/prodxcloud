"""
Infrastructure Views Module

This module contains the view classes for managing cloud infrastructure resources.
It provides REST API endpoints for provisioning and managing AWS resources through
the terminal server, as well as managing workspaces and deployments.

The views handle:
- User authentication and authorization
- Request validation and error handling
- Resource provisioning through the deployment service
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
    DeploymentActivitySerializer
)
from services.infrastructure.deployment_service import DeploymentService
from django.shortcuts import get_object_or_404
from rest_framework.decorators import action

logger = logging.getLogger(__name__)

class BaseProvisionView(viewsets.ViewSet):
    """
    Base view for provisioning cloud resources.
    
    This class provides common functionality for provisioning different types
    of cloud resources through the terminal server API.
    """
    
    permission_classes = [IsAuthenticated]
    deployment_service = DeploymentService()
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.terraform_path = self.get_terraform_path()

    def get_terraform_path(self):
        """Get the Terraform executable path"""
        # First check if path is configured in settings
        if settings.TERRAFORM_PATH and os.path.isfile(settings.TERRAFORM_PATH):
            return settings.TERRAFORM_PATH

        if sys.platform == "win32":
            terraform_cmd = "terraform.exe"
            # Common installation paths on Windows
            common_paths = [
                os.path.expanduser("~\\AppData\\Local\\Microsoft\\WindowsApps\\terraform.exe"),
                "C:\\Program Files\\Terraform\\terraform.exe",
                "C:\\terraform\\terraform.exe",
                "C:\\Windows\\System32\\terraform.exe",
                os.path.expanduser("~\\terraform.exe"),
                os.path.expanduser("~\\bin\\terraform.exe"),
                os.path.expanduser("~\\AppData\\Roaming\\terraform.exe"),
                os.path.expanduser("~\\AppData\\Local\\terraform.exe"),
                os.path.expanduser("~\\scoop\\shims\\terraform.exe"),
                os.path.expanduser("~\\scoop\\apps\\terraform\\current\\terraform.exe"),
                os.path.expanduser("~\\chocolatey\\bin\\terraform.exe"),
                "D:\\terraform\\terraform.exe",
                "E:\\terraform\\terraform.exe"
            ]
        else:
            terraform_cmd = "terraform"
            common_paths = [
                "/usr/local/bin/terraform",
                "/usr/bin/terraform",
                os.path.expanduser("~/terraform"),
                "/opt/terraform/terraform",
                "/snap/bin/terraform"
            ]

        # Check if terraform is in PATH
        from shutil import which
        terraform_path = which(terraform_cmd)
        if terraform_path:
            return terraform_path

        # Check common installation paths
        for path in common_paths:
            if os.path.isfile(path):
                return path

        # If not found, provide detailed error message
        raise Exception(
            "Terraform not found. Please ensure Terraform is installed and "
            "available in your system PATH or in common installation locations. "
            "You can also set the TERRAFORM_PATH environment variable in your .env file "
            "to point to your Terraform executable."
        )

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

    def run_terraform_command(self, command, cwd, deployment=None):
        """Run a Terraform command with proper error handling"""
        try:
            cmd_str = ' '.join([self.terraform_path] + command)
            logger.info(f"[{deployment.deployment_id if deployment else 'NO_ID'}] Running Terraform command: {cmd_str}")
            
            # Set environment variables to disable prompts
            env = os.environ.copy()
            env['TF_INPUT'] = '0'
            env['TF_IN_AUTOMATION'] = 'true'
            
            process = subprocess.run(
                [self.terraform_path] + command,
                cwd=cwd,
                capture_output=True,
                text=True,
                env=env
            )
            
            # Log command output
            if process.stdout:
                logger.info(f"[{deployment.deployment_id if deployment else 'NO_ID'}] Command output:\n{process.stdout}")
            
            if process.returncode != 0:
                error_msg = f"Terraform command failed: {process.stderr}"
                logger.error(f"[{deployment.deployment_id if deployment else 'NO_ID'}] {error_msg}")
                if deployment:
                    self.log_deployment_error(deployment, error_msg)
                raise Exception(error_msg)
            
            logger.info(f"[{deployment.deployment_id if deployment else 'NO_ID'}] Command completed successfully")
            return process
            
        except Exception as e:
            error_msg = f"Error running Terraform command: {str(e)}"
            logger.error(f"[{deployment.deployment_id if deployment else 'NO_ID'}] {error_msg}")
            if deployment:
                deployment.status = 'FAILED'
                deployment.error_message = str(e)
                deployment.save()
            raise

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

    def get_template_dir(self, resource_type):
        """Get the template directory for a specific resource type"""
        return os.path.join(settings.INFRASTRUCTURE_ROOT, 'templates', resource_type.lower())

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

    def create_deployment_directory(self, deployment_id, workspace_id):
        """Create a new deployment directory and copy template files"""
        workspace = self.get_workspace(workspace_id)
        deployment_dir = os.path.join(
            settings.INFRASTRUCTURE_ROOT, 
            'workspaces', 
            str(workspace.id),
            str(deployment_id)
        )
        os.makedirs(deployment_dir, exist_ok=True)
        return deployment_dir

    def copy_template_files(self, template_dir, deployment_dir):
        """Copy template files to deployment directory"""
        if not os.path.exists(template_dir):
            raise FileNotFoundError(f"Template directory not found: {template_dir}")
            
        for item in os.listdir(template_dir):
            s = os.path.join(template_dir, item)
            d = os.path.join(deployment_dir, item)
            if os.path.isdir(s):
                shutil.copytree(s, d, dirs_exist_ok=True)
            else:
                shutil.copy2(s, d)

    def generate_backend_config(self, deployment_id, workspace):
        """Generate backend configuration for Terraform"""
        return {
            'bucket': settings.TERRAFORM_STATE_BUCKET,
            'key': f'infra/{workspace}/{deployment_id}/terraform.tfstate',
            'region': settings.AWS_REGION,
            'encrypt': 'false'  # Set encryption to false as string for HCL
        }

    def write_variables(self, deployment_dir, variables):
        """Write variables to terraform.tfvars.json"""
        with open(os.path.join(deployment_dir, 'terraform.tfvars.json'), 'w') as f:
            json.dump(variables, f, indent=2)

    def write_backend_config(self, deployment_dir, config):
        """Write backend configuration with proper boolean handling"""
        backend_file = os.path.join(deployment_dir, 'backend.hcl')
        with open(backend_file, 'w') as f:
            for key, value in config.items():
                # Write the value directly without quotes for specific keys
                if key in ['encrypt']:
                    f.write(f'{key} = {value}\n')
                else:
                    f.write(f'{key} = "{value}"\n')

    def capture_terraform_state(self, deployment_dir, deployment):
        """Capture and store Terraform state"""
        try:
            # Get state in JSON format
            process = subprocess.run(
                [self.terraform_path, 'show', '-json'],
                cwd=deployment_dir,
                capture_output=True,
                text=True
            )
            
            if process.returncode == 0:
                state = json.loads(process.stdout)
                deployment.terraform_state = state
                deployment.save()
                
                self.log_activity(
                    deployment,
                    'STATE',
                    'Terraform state captured successfully',
                    'COMPLETED',
                    {'state_summary': self.summarize_state(state)}
                )
            else:
                logger.warning(f"[{deployment.deployment_id}] Failed to capture Terraform state: {process.stderr}")
        
        except Exception as e:
            logger.error(f"[{deployment.deployment_id}] Error capturing Terraform state: {str(e)}")

    def summarize_state(self, state):
        """Create a summary of the Terraform state"""
        try:
            resources = state.get('values', {}).get('root_module', {}).get('resources', [])
            summary = {
                'resource_count': len(resources),
                'resources': [
                    {
                        'type': r.get('type', ''),
                        'name': r.get('name', ''),
                        'provider': r.get('provider_name', '')
                    }
                    for r in resources
                ]
            }
            return summary
        except Exception as e:
            return {'error': f"Failed to summarize state: {str(e)}"}

    def read_tfstate(self, deployment_dir):
        """Read the Terraform state file"""
        try:
            # Run terraform show to get formatted state
            process = subprocess.run(
                [self.terraform_path, 'show', '-json'],
                cwd=deployment_dir,
                capture_output=True,
                text=True
            )
            
            if process.returncode == 0 and process.stdout:
                state_json = json.loads(process.stdout)
                return state_json
            else:
                logger.warning("Failed to read state file using 'terraform show'")
                return None
                
        except Exception as e:
            logger.error(f"Error reading tfstate: {str(e)}")
            return None

    def run_terraform_sync(self, deployment):
        """Run Terraform commands synchronously"""
        deployment_dir = os.path.join(settings.INFRASTRUCTURE_ROOT, 'workspaces', str(deployment.deployment_id))
        workspace = deployment.resource_type.lower()
        
        try:
            logger.info(f"[{deployment.deployment_id}] Starting Terraform deployment")
            
            # Generate backend config
            backend_config = self.generate_backend_config(deployment.deployment_id, workspace)
            self.write_backend_config(deployment_dir, backend_config)
            
            # Initialize Terraform with backend config
            logger.info(f"[{deployment.deployment_id}] Initializing Terraform...")
            init_result = self.run_terraform_command(
                ['init', '-input=false', '-backend=true', '-backend-config=backend.hcl', '-no-color'],
                deployment_dir,
                deployment
            )
            logger.info(f"[{deployment.deployment_id}] Terraform initialization completed")
            
            # Run Terraform apply directly with auto-approve and no color
            deployment.status = 'APPLYING'
            deployment.save()
            logger.info(f"[{deployment.deployment_id}] Starting Terraform apply...")
            
            apply_result = self.run_terraform_command(
                ['apply', '-auto-approve', '-input=false', '-no-color'],
                deployment_dir,
                deployment
            )
            
            # Log apply output
            if apply_result.stdout:
                logger.info(f"[{deployment.deployment_id}] Apply output:\n{apply_result.stdout}")
            
            # Read and log the state file
            logger.info(f"[{deployment.deployment_id}] Reading Terraform state...")
            state = self.read_tfstate(deployment_dir)
            if state:
                # Store state in deployment record
                deployment.terraform_state = state
                deployment.save()
                
                # Log state summary
                resources = state.get('values', {}).get('root_module', {}).get('resources', [])
                logger.info(f"[{deployment.deployment_id}] Terraform state summary:")
                logger.info(f"[{deployment.deployment_id}] Total resources: {len(resources)}")
                for resource in resources:
                    logger.info(f"[{deployment.deployment_id}] - {resource.get('type', '')}.{resource.get('name', '')}")
            
            # Update deployment status
            deployment.status = 'COMPLETED'
            deployment.save()
            logger.info(f"[{deployment.deployment_id}] Deployment completed successfully")
            
        except Exception as e:
            error_msg = f"Deployment failed: {str(e)}"
            logger.error(f"[{deployment.deployment_id}] {error_msg}")
            deployment.status = 'FAILED'
            deployment.error_message = str(e)
            deployment.save()
            raise e

    def create(self, request, *args, **kwargs):
        """
        Create a new resource provisioning deployment.
        
        Args:
            request: HTTP request object containing provisioning configuration
            
        Returns:
            Response: JSON response with deployment information or error
        """
        workspace_id = request.data.get('workspace_id')
        if not workspace_id:
            return Response({'error': 'workspace_id is required'}, status=status.HTTP_400_BAD_REQUEST)

        workspace = self.get_workspace(workspace_id)
        config = request.data.copy()
        config['username'] = request.user.username

        # Create deployment record
        deployment = Deployment.objects.create(
            workspace=workspace,
            resource_type=self.resource_type,
            operation='create',
            status='pending'
        )

        try:
            # Call the appropriate provisioning method
            result = getattr(self.deployment_service, f'provision_{self.resource_type.lower()}')(config)
            
            if 'error' in result:
                deployment.status = 'failed'
                deployment.error_message = result['error']
                deployment.save()
                return Response(result, status=status.HTTP_400_BAD_REQUEST)

            deployment.status = 'in_progress'
            deployment.save()
            return Response({
                'status': 'success',
                'deployment_id': str(deployment.id),
                'response': result['response']
            })

        except Exception as e:
            deployment.status = 'failed'
            deployment.error_message = str(e)
            deployment.save()
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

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
            
            # Start deployment
            deployment_service = DeploymentService()
            deployment_service.start_deployment(deployment.id)
            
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

class VPCProvisionView(APIView):
    """
    API endpoint for provisioning VPCs.
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        """
        Create a new VPC.
        
        Request body:
        {
            "workspace_id": "uuid",
            "cidr_block": "string",
            "enable_dns_support": boolean,
            "enable_dns_hostnames": boolean,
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
                resource_type='vpc',
                operation='create',
                status='pending'
            )
            
            # Start deployment
            deployment_service = DeploymentService()
            deployment_service.start_deployment(deployment.id)
            
            return Response(
                {
                    "message": "VPC provisioning started",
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

class S3ProvisionView(APIView):
    """
    API endpoint for provisioning S3 buckets.
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        """
        Create a new S3 bucket.
        
        Request body:
        {
            "workspace_id": "uuid",
            "bucket_name": "string",
            "aws_region": "string",
            "tags": {
                "key": "value"
            },
            "website_enabled": boolean,
            "index_document": "string",
            "error_document": "string",
            "enable_public_access": boolean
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
                resource_type='s3',
                operation='create',
                status='pending'
            )
            
            # Start deployment
            deployment_service = DeploymentService()
            deployment_service.start_deployment(deployment.id)
            
            return Response(
                {
                    "message": "S3 bucket provisioning started",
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

class DeploymentStatusView(APIView):
    """
    API endpoint for checking deployment status.
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request, deployment_id):
        """
        Get the status of a deployment.
        """
        try:
            deployment = Deployment.objects.get(id=deployment_id)
            if deployment.workspace.user != request.user:
                return Response(
                    {"error": "You don't have permission to access this deployment"},
                    status=status.HTTP_403_FORBIDDEN
                )
            
            deployment_service = DeploymentService()
            status = deployment_service.get_deployment_status(deployment.id)
            
            return Response(status)
            
        except Deployment.DoesNotExist:
            return Response(
                {"error": "Deployment not found"},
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
        except Deployment.DoesNotExist:
            return Response(
                {"error": "One or both deployments not found"},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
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