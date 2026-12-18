"""
Core Provisioner Configuration Module

This module defines the configuration for all infrastructure provisioning endpoints,
including S3 buckets, EC2 instances, and other cloud resources.
"""

# Base URL for the provisioning service
INFRASTRUCTURE_CORE_PROVISIONNER_URL = "https://cloud.vxcloud.io"  # Updated to match Go backend port

# Terraform API configuration
TERRAFORM_API = {
    'headers': {
        'Content-Type': 'application/json',
        'Accept': 'application/json'
    }
}

# VM States
VM_STATES = {
    'active': 'active',
    'inactive': 'inactive',
    'stopped': 'stopped',
    'failed': 'failed',
    'pending': 'pending',
    'terminated': 'terminated'
}

# Helper function for command output formatting
def format_command_output(message: str, status: str = 'info') -> str:
    """Format command output with status and message."""
    return f"[{status.upper()}] {message}"

# Common endpoint configurations
ENDPOINTS = {}
INFRASTRUCTURE_CORE_PROVISIONNER_API_BASE_URL = {}

# HashiCorp Terraform Cloud Workspace Endpoint
HASHICORP_WORKSPACE_ENDPOINT = {
    'url': '/api/v2/setup/workspace',
    'method': 'POST',
    'description': 'Create a new HashiCorp Terraform Cloud workspace',
    'request_schema': {
        'username': str,  # Username for workspace identification
        'workspace_id': str,  # UUID for the workspace
        'organization_id': str,  # Organization ID
        'organization': str,  # Organization name
        'workspace_name': str,  # Name of the workspace
        'terraform_version': str,  # Terraform version to use
        'working_directory': str,  # Working directory for Terraform
        'auto_apply': bool,  # Whether to auto-apply changes
        'execution_mode': str,  # Execution mode (remote/local)
    },
    'required_fields': [
        'username',
        'workspace_id',
        'organization_id',
        'organization',
        'workspace_name'
    ]
}


# EC2 Instance Management Endpoints
EC2_PROVISION_ENDPOINT = {
    'url': '/api/v2/provision/vm',
    'method': 'POST',
    'description': 'Provision a new VM instance',
    'request_schema': {
        'username': str,  # Username for workspace identification
        'instance_name': str,  # Name of the EC2 instance
        'instance_type': str,  # AWS instance type (e.g., t2.micro)
        'region': str,  # AWS region for deployment
        'environment': str,  # Environment tag (dev/prod)
        'os': str,  # Operating system for the instance
        'company_name': str,  # Company name for tagging
        'volume_size': int,  # Size of the root volume in GB
        'volume_type': str,  # EBS volume type (gp2, gp3, etc.)
        'tags': dict,  # Custom tags for the instance
        'create_vpc': bool,  # Whether to create new VPC
        'existing_vpc_id': str,  # Optional: Existing VPC ID
        'existing_public_subnet': str,  # Optional: Existing public subnet ID
        'existing_private_subnet': str,  # Optional: Existing private subnet ID
        'existing_security_group': str,  # Optional: Existing security group ID
    },
    'required_fields': [
        'username',
        'instance_name',
        'instance_type',
        'region',
        'environment',
        'os',
        'company_name',
        'volume_size',
        'volume_type'
    ]
}

EC2_STATUS_ENDPOINT = {
    'url': '/api/v2/provision/vm/status',
    'method': 'POST',
    'description': 'Get status and details of an EC2 instance',
    'request_schema': {
        'username': str,  # Username for workspace identification
        'instance_id': str,  # AWS EC2 instance ID
        'instance_name': str,  # Name of the instance
    },
    'required_fields': [
        'username',
        'instance_id',
        'instance_name'
    ]
}

EC2_ACTION_ENDPOINT = {
    'url': '/api/v2/provision/vm/action',
    'method': 'POST',
    'description': 'Perform actions (stop/terminate) on an EC2 instance',
    'request_schema': {
        'username': str,  # Username for workspace identification
        'instance_id': str,  # AWS EC2 instance ID
        'instance_name': str,  # Name of the instance
        'action': str,  # Action to perform: "stop" or "terminate"
    },
    'required_fields': [
        'username',
        'instance_id',
        'instance_name',
        'action'
    ],
    'allowed_actions': ['stop', 'terminate']
}

# AWS Variables Endpoint
AWS_VARIABLES_ENDPOINT = {
    'url': '/api/v2/setup/aws-credentials',
    'method': 'POST',
    'description': 'Add AWS credentials to HashiCorp Terraform Cloud workspace',
    'request_schema': {
        'username': str,  # Username for workspace identification
        'AWS_ACCESS_KEY_ID': str,  # AWS access key identifier
        'AWS_SECRET_ACCESS_KEY': str,  # AWS secret access key
        'AWS_REGION': str,  # AWS region for deployment
        'organization': str,  # Organization name
    },
    'required_fields': [
        'username',
        'AWS_ACCESS_KEY_ID',
        'AWS_SECRET_ACCESS_KEY',
        'AWS_REGION'
    ]
}

# Vault Credentials Endpoint
VAULT_CREDENTIALS_ENDPOINT = {
    'url': '/api/v2/setup/get-vault-credentials',
    'method': 'POST',
    'description': 'Get vault credentials for a specific user in an organization',
    'request_schema': {
        'username': str,  # Username for workspace identification
        'workspace_id': str,  # Unique identifier of the workspace
        'organization': str,  # Organization name
    },
    'required_fields': [
        'username',
        'workspace_id',
        'organization'
    ]
}

# Workspace Config Endpoint
WORKSPACE_CONFIG_ENDPOINT = {
    'url': '/api/v2/workspace/config',
    'method': 'POST',
    'description': 'Apply configuration changes to a HashiCorp workspace',
    'request_schema': {
        'username': str,  # Username for workspace identification
        'workspace_id': str,  # Unique identifier of the workspace
        'config_data': dict,  # Configuration changes to apply
    },
    'required_fields': [
        'username',
        'workspace_id',
        'config_data'
    ]
}

# Workspace Status Endpoint
WORKSPACE_STATUS_ENDPOINT = {
    'url': '/api/v2/workspace/status',
    'method': 'POST',
    'description': 'Get status and details of a HashiCorp workspace',
    'request_schema': {
        'username': str,  # Username for workspace identification
        'workspace_id': str,  # Unique identifier of the workspace
    },
    'required_fields': [
        'username',
        'workspace_id'
    ]
}

# Register all endpoints
ENDPOINTS.update({
    'ec2_provision': EC2_PROVISION_ENDPOINT,
    'ec2_status': EC2_STATUS_ENDPOINT,
    'ec2_action': EC2_ACTION_ENDPOINT,
    'hashicorp_workspace': HASHICORP_WORKSPACE_ENDPOINT,
    'aws_variables': AWS_VARIABLES_ENDPOINT,
    'vault_credentials': VAULT_CREDENTIALS_ENDPOINT,
    'workspace_config': WORKSPACE_CONFIG_ENDPOINT,
    'workspace_status': WORKSPACE_STATUS_ENDPOINT
})

# Map endpoints to base URLs
INFRASTRUCTURE_CORE_PROVISIONNER_API_BASE_URL.update({
    'ec2_provision': INFRASTRUCTURE_CORE_PROVISIONNER_URL,
    'ec2_status': INFRASTRUCTURE_CORE_PROVISIONNER_URL,
    'ec2_action': INFRASTRUCTURE_CORE_PROVISIONNER_URL,
    'hashicorp_workspace': INFRASTRUCTURE_CORE_PROVISIONNER_URL,
    'aws_variables': INFRASTRUCTURE_CORE_PROVISIONNER_URL,
    'vault_credentials': INFRASTRUCTURE_CORE_PROVISIONNER_URL,
    'workspace_config': INFRASTRUCTURE_CORE_PROVISIONNER_URL,
    'workspace_status': INFRASTRUCTURE_CORE_PROVISIONNER_URL
})

# Response status codes
STATUS_SUCCESS = "success"
STATUS_ERROR = "error"

# Common error messages
ERROR_MESSAGES = {
    'invalid_request': 'Invalid request format',
    'missing_fields': 'Required fields are missing',
    'invalid_action': 'Invalid action specified',
    'unauthorized': 'Unauthorized access',
    'not_found': 'Resource not found',
    'server_error': 'Internal server error'
} 