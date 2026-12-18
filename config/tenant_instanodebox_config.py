"""
Tenant InstaNodeBox VM Server Configuration Module

This module defines the configuration settings for interacting with the terminal server,
which handles infrastructure provisioning and management operations. It provides
centralized configuration for API endpoints, authentication, and request formatting.

The terminal server is a critical component that executes infrastructure-as-code
operations, including:
    - S3 bucket provisioning and management
    - EC2 instance lifecycle management
    - VPC network configuration
    - Deployment status tracking

Configuration Structure:
    - INSTANODE_BOX_URL: Base URL for all terminal server API requests
    - INSTANODE_BOX_ENDPOINTS: Dictionary mapping operation names to API endpoints
    - API_HEADERS: Standard headers required for all API requests

Example:
    To use the terminal server configuration:
    >>> from config.terminal import INSTANODE_BOX_URL, INSTANODE_BOX_ENDPOINTS
    >>> endpoint = INSTANODE_BOX_ENDPOINTS['s3_tenant_provision']
    >>> url = f"{INSTANODE_BOX_URL}{endpoint}"

Note:
    All API endpoints are versioned (v2) and follow RESTful conventions.
    The terminal server expects JSON requests and returns JSON responses.
"""

# Base URL for the terminal server
# This server handles all infrastructure provisioning operations
INSTANODE_BOX_URL = 'http://localhost:8744'

# Mapping of operation names to their corresponding API endpoints
# All endpoints are versioned and follow RESTful conventions
INSTANODE_BOX_ENDPOINTS = {
    # S3 bucket provisioning endpoint for tenant
    # Handles creation, configuration, and initial setup of S3 buckets
    # Method: POST, Expects: {bucket_name: str, tags: Dict[str, str]}
    's3_tenant_provision': '/api/v2/tenant/provision/storage',
    # EC2 instance provisioning endpoint for tenant
    # Handles creation, configuration, and initial setup of EC2 instances
    # Method: POST, Expects: {instance_type: str, ami_id: str, ...}
    'ec2_tenant_provision': '/api/v2/tenant/provision/vm', 
    'docker_tenant_provision': '/api/v2/tenant/provision/docker',
    # Network resource provisioning endpoint for tenant
    # Handles creation, configuration, and initial setup of network resources (VPC, VNet, Subnets)
    # Method: POST, Expects: {cloud_provider: str, resource_type: str, resource_name: str, configuration: dict}
    'network_tenant_provision': '/api/v2/tenant/provision/networks',
    # Network resource deletion endpoint for tenant
    # Handles deletion and cleanup of network resources
    # Method: POST, Expects: {session_id: str, cloud_provider: str, resource_type: str}
    'network_tenant_destroy': '/api/v2/tenant/provision/networks/destroy',
    # Network resource status endpoint for tenant
    # Retrieves current status of network resources
    # Method: POST, Expects: {session_id: str, cloud_provider: str, resource_type: str}
    'network_tenant_status': '/api/v2/tenant/provision/networks/status',
    # Network resource list endpoint for tenant
    # Lists all network resources for a user
    # Method: POST, Expects: {username: str, cloud_provider: str (optional)}
    'network_tenant_list': '/api/v2/tenant/provision/networks/list',
    # EC2 instance status endpoint
    # Retrieves current status of EC2 instances
    # Method: POST, Expects: {instance_id: str, action: str}
    'ec2_tenant_status': '/api/v2/tenant/provision/vm/status',
    # EC2 instance action endpoint
    # Performs actions on EC2 instances (start, stop, terminate)
    # Method: POST, Expects: {instance_id: str, action: str}
    'ec2_tenant_action': '/api/v2/tenant/provision/vm/action',
    # Deployment status check endpoint
    # Retrieves current status of ongoing deployments
    # Method: GET, Format: /api/v2/deployments/{deployment_id}/status
    'deployment_status': '/api/v2/deployments/{deployment_id}/status',
    'kubernetes_tenant_provision': '/api/v2/tenant/provision/kubernetes',
    'kubernetes_tenant_status': '/api/v2/tenant/provision/kubernetes/status',
    'kubernetes_tenant_action': '/api/v2/tenant/provision/kubernetes/action',
    'serverless_tenant_provision': '/api/v2/tenant/provision/serverless',
    'serverless_tenant_status': '/api/v2/tenant/provision/serverless/status',
    'serverless_tenant_action': '/api/v2/tenant/provision/serverless/action',
}

# Standard headers required for all API requests to the terminal server
# These ensure proper content negotiation and response formatting
API_HEADERS = {
    'Content-Type': 'application/json',  # All requests must be JSON formatted
    'Accept': 'application/json',        # All responses will be JSON formatted
} 