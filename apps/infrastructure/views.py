from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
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
from .models import Deployment, ResourceConnection, DeploymentActivity
import logging
from .terraform_manager import TerraformManager

logger = logging.getLogger(__name__)

class BaseProvisionView(APIView):
    permission_classes = [AllowAny]  # Allow any request
    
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

    def create_deployment_directory(self, deployment_id):
        """Create a new deployment directory and copy template files"""
        deployment_dir = os.path.join(settings.INFRASTRUCTURE_ROOT, 'workspaces', str(deployment_id))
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

    def prepare_deployment(self, resource_type, resource_name, configuration):
        """Prepare a new deployment"""
        deployment = Deployment.objects.create(
            resource_type=resource_type,
            resource_name=resource_name,
            status='PENDING',
            configuration=configuration
        )
        return deployment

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

class EC2ProvisionView(BaseProvisionView):
    def generate_terraform_code(self, data):
        """Generate Terraform code for EC2 provisioning"""
        ec2_config = {
            'instance_name': data['instance_name'],
            'instance_type': data.get('instance_type', 't3.micro'),
            'ami_id': data.get('ami_id', 'ami-0c55b159cbfafe1f0'),  # Amazon Linux 2 AMI
            'subnet_id': data['subnet_id'],
            'vpc_id': data['vpc_id'],
            'key_name': data.get('key_name', ''),
            'region': 'us-west-2',
            'tags': data.get('tags', {})
        }
        return ec2_config

    def post(self, request, *args, **kwargs):
        try:
            # Validate required fields
            required_fields = ['instance_name', 'subnet_id', 'vpc_id']
            for field in required_fields:
                if field not in request.data:
                    return Response({
                        'error': f'{field} is required'
                    }, status=status.HTTP_400_BAD_REQUEST)

            logger.info(f"Starting EC2 provisioning for {request.data['instance_name']}")
            
            # Create deployment record
            deployment = Deployment.objects.create(
                resource_type='ec2',
                operation='create',
                status='PENDING'
            )
            logger.info(f"[{deployment.deployment_id}] Deployment record created")
            
            # Generate Terraform configuration
            ec2_config = self.generate_terraform_code(request.data)
            logger.info(f"[{deployment.deployment_id}] Generated Terraform configuration")
            
            # Create deployment directory and copy templates
            template_dir = self.get_template_dir('ec2')
            deployment_dir = self.create_deployment_directory(deployment.deployment_id)
            self.copy_template_files(template_dir, deployment_dir)
            logger.info(f"[{deployment.deployment_id}] Template files copied to deployment directory")
            
            # Write variables
            self.write_variables(deployment_dir, ec2_config)
            logger.info(f"[{deployment.deployment_id}] Variables written to deployment directory")
            
            # Run Terraform
            logger.info(f"[{deployment.deployment_id}] Starting Terraform operations")
            self.run_terraform_sync(deployment)
            
            logger.info(f"[{deployment.deployment_id}] EC2 provisioning initiated successfully")
            return Response({
                'deployment_id': str(deployment.deployment_id),
                'status': deployment.status,
                'message': 'EC2 provisioning initiated'
            }, status=status.HTTP_202_ACCEPTED)
            
        except Exception as e:
            error_msg = f"EC2 provisioning failed: {str(e)}"
            logger.error(error_msg)
            return Response({
                'error': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)

class VPCProvisionView(BaseProvisionView):
    def generate_terraform_code(self, data):
        """Generate Terraform code for VPC provisioning"""
        vpc_config = {
            'vpc_name': data['vpc_name'],
            'cidr_block': data.get('cidr_block', '10.0.0.0/16'),
            'region': 'us-west-2',
            'azs': data.get('availability_zones', ['us-west-2a', 'us-west-2b']),
            'private_subnets': data.get('private_subnets', ['10.0.1.0/24', '10.0.2.0/24']),
            'public_subnets': data.get('public_subnets', ['10.0.101.0/24', '10.0.102.0/24']),
            'enable_nat_gateway': data.get('enable_nat_gateway', True),
            'single_nat_gateway': data.get('single_nat_gateway', True),
            'enable_vpn_gateway': data.get('enable_vpn_gateway', False),
            'tags': data.get('tags', {})
        }
        return vpc_config

    def post(self, request, *args, **kwargs):
        try:
            # Validate required fields
            if 'vpc_name' not in request.data:
                logger.error("VPC provisioning failed: vpc_name is required")
                return Response({
                    'error': 'vpc_name is required'
                }, status=status.HTTP_400_BAD_REQUEST)

            logger.info(f"Starting VPC provisioning for {request.data['vpc_name']}")
            
            # Create deployment record
            deployment = self.prepare_deployment(
                resource_type='VPC',
                resource_name=request.data['vpc_name'],
                configuration=request.data
            )
            logger.info(f"[{deployment.deployment_id}] Deployment record created")
            
            # Generate Terraform configuration
            vpc_config = self.generate_terraform_code(request.data)
            logger.info(f"[{deployment.deployment_id}] Generated Terraform configuration")
            
            # Create deployment directory and copy templates
            template_dir = self.get_template_dir('vpc')
            deployment_dir = self.create_deployment_directory(deployment.deployment_id)
            self.copy_template_files(template_dir, deployment_dir)
            logger.info(f"[{deployment.deployment_id}] Template files copied to deployment directory")
            
            # Write variables
            self.write_variables(deployment_dir, vpc_config)
            logger.info(f"[{deployment.deployment_id}] Variables written to deployment directory")
            
            # Run Terraform
            logger.info(f"[{deployment.deployment_id}] Starting Terraform operations")
            self.run_terraform_sync(deployment)
            
            logger.info(f"[{deployment.deployment_id}] VPC provisioning initiated successfully")
            return Response({
                'deployment_id': deployment.deployment_id,
                'status': deployment.status,
                'message': 'VPC provisioning initiated'
            }, status=status.HTTP_202_ACCEPTED)
            
        except Exception as e:
            error_msg = f"VPC provisioning failed: {str(e)}"
            logger.error(error_msg)
            return Response({
                'error': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)

class S3ProvisionView(BaseProvisionView):
    def generate_terraform_code(self, data):
        """Generate Terraform code for S3 bucket provisioning"""
        s3_config = {
            'bucket_name': data['bucket_name'],
            'region': 'us-east-1',
            'versioning_enabled': data.get('versioning_enabled', False),
            'tags': data.get('tags', {})
        }
        return s3_config

    def post(self, request, *args, **kwargs):
        try:
            # Validate required fields
            if 'bucket_name' not in request.data:
                return Response({
                    'error': 'bucket_name is required'
                }, status=status.HTTP_400_BAD_REQUEST)

            logger.info(f"Starting S3 bucket provisioning for {request.data['bucket_name']}")
            
            # Create deployment record
            deployment = Deployment.objects.create(
                resource_type='s3',
                operation='create',
                status='PENDING'
            )
            logger.info(f"[{deployment.deployment_id}] Deployment record created")
            
            # Generate Terraform configuration
            s3_config = self.generate_terraform_code(request.data)
            logger.info(f"[{deployment.deployment_id}] Generated Terraform configuration")
            
            # Create deployment directory and copy templates
            template_dir = self.get_template_dir('s3')
            deployment_dir = self.create_deployment_directory(deployment.deployment_id)
            self.copy_template_files(template_dir, deployment_dir)
            logger.info(f"[{deployment.deployment_id}] Template files copied to deployment directory")
            
            # Write variables
            self.write_variables(deployment_dir, s3_config)
            logger.info(f"[{deployment.deployment_id}] Variables written to deployment directory")
            
            # Run Terraform
            logger.info(f"[{deployment.deployment_id}] Starting Terraform operations")
            self.run_terraform_sync(deployment)
            
            logger.info(f"[{deployment.deployment_id}] S3 bucket provisioning initiated successfully")
            return Response({
                'deployment_id': str(deployment.deployment_id),
                'status': deployment.status,
                'message': 'S3 bucket provisioning initiated'
            }, status=status.HTTP_202_ACCEPTED)
            
        except Exception as e:
            error_msg = f"S3 bucket provisioning failed: {str(e)}"
            logger.error(error_msg)
            return Response({
                'error': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)

class ResourceConnectionView(APIView):
    permission_classes = [AllowAny]  # Allow any request
    
    def post(self, request):
        try:
            source = Deployment.objects.get(deployment_id=request.data['source_id'])
            target = Deployment.objects.get(deployment_id=request.data['target_id'])
            
            connection = ResourceConnection.objects.create(
                source=source,
                target=target,
                connection_type=request.data['connection_type'],
                configuration=request.data.get('configuration', {})
            )
            
            return Response({
                'message': 'Resource connection created',
                'connection_id': str(connection.id)
            }, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            return Response({
                'error': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)

class DeploymentStatusView(APIView):
    permission_classes = [AllowAny]  # Allow any request
    
    def get(self, request, deployment_id):
        try:
            deployment = Deployment.objects.get(deployment_id=deployment_id)
            return Response({
                'deployment_id': deployment.deployment_id,
                'resource_type': deployment.resource_type,
                'operation': deployment.operation,
                'status': deployment.status,
                'error_message': deployment.error_message,
                'created_at': deployment.created_at,
                'updated_at': deployment.updated_at,
                'terraform_state': deployment.terraform_state
            })
        except Deployment.DoesNotExist:
            return Response(
                {'error': f'Deployment {deployment_id} not found'},
                status=status.HTTP_404_NOT_FOUND
            ) 