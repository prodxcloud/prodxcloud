import os
import json
import shutil
import subprocess
import logging
from django.conf import settings
from pathlib import Path

logger = logging.getLogger(__name__)

class TerraformManager:
    """
    Manager class for handling Terraform operations.
    """
    def __init__(self):
        self.base_dir = settings.INFRASTRUCTURE_ROOT
        self.workspaces_dir = os.path.join(self.base_dir, 'workspaces')
        self.templates_dir = os.path.join(self.base_dir, 'templates')
        
        # Create directories if they don't exist
        os.makedirs(self.workspaces_dir, exist_ok=True)
        os.makedirs(self.templates_dir, exist_ok=True)

    def create_workspace(self, deployment_id, resource_type, variables):
        """
        Create a new Terraform workspace for a deployment.
        """
        workspace_path = os.path.join(self.workspaces_dir, str(deployment_id))
        os.makedirs(workspace_path, exist_ok=True)
        
        # Write variables to a file
        with open(os.path.join(workspace_path, 'terraform.tfvars.json'), 'w') as f:
            json.dump(variables, f, indent=2)
            
        return workspace_path

    def generate_config(self, workspace_path, template_path, variables):
        """
        Generate Terraform configuration files in the workspace.
        """
        # Copy template files to workspace
        template_dir = os.path.join(self.templates_dir, template_path)
        if not os.path.exists(template_dir):
            logger.error(f"Template directory not found: {template_dir}")
            raise FileNotFoundError(f"Template directory not found: {template_dir}")
            
        for item in os.listdir(template_dir):
            s = os.path.join(template_dir, item)
            d = os.path.join(workspace_path, item)
            if os.path.isfile(s):
                shutil.copy2(s, d)
            else:
                shutil.copytree(s, d, dirs_exist_ok=True)

    def init(self, workspace_path):
        """
        Initialize Terraform in the workspace.
        """
        result = subprocess.run(
            ['terraform', 'init'],
            cwd=workspace_path,
            capture_output=True,
            text=True
        )
        
        if result.returncode != 0:
            logger.error(f"Terraform init failed: {result.stderr}")
            raise Exception(f"Terraform init failed: {result.stderr}")
        
        return result.stdout

    def apply(self, workspace_path, auto_approve=False):
        """
        Apply Terraform configuration.
        """
        cmd = ['terraform', 'apply']
        if auto_approve:
            cmd.append('-auto-approve')
            
        result = subprocess.run(
            cmd,
            cwd=workspace_path,
            capture_output=True,
            text=True
        )
        
        if result.returncode != 0:
            logger.error(f"Terraform apply failed: {result.stderr}")
            raise Exception(f"Terraform apply failed: {result.stderr}")
        
        return result.stdout

    def destroy(self, workspace_path, auto_approve=False):
        """
        Destroy Terraform-managed infrastructure.
        """
        cmd = ['terraform', 'destroy']
        if auto_approve:
            cmd.append('-auto-approve')
            
        result = subprocess.run(
            cmd,
            cwd=workspace_path,
            capture_output=True,
            text=True
        )
        
        if result.returncode != 0:
            logger.error(f"Terraform destroy failed: {result.stderr}")
            raise Exception(f"Terraform destroy failed: {result.stderr}")
        
        return result.stdout

    def get_output(self, workspace_path):
        """
        Get Terraform outputs.
        """
        result = subprocess.run(
            ['terraform', 'output', '-json'],
            cwd=workspace_path,
            capture_output=True,
            text=True
        )
        
        if result.returncode != 0:
            logger.error(f"Failed to get Terraform output: {result.stderr}")
            raise Exception(f"Failed to get Terraform output: {result.stderr}")
        
        return json.loads(result.stdout) 