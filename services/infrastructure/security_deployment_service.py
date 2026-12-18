"""
Infrastructure Security Deployment Service Module

This module provides a service layer for managing cloud security infrastructure deployments
through the terminal server API. It handles IAM roles, policies, key pairs, secret management,
and other security operations with comprehensive error handling and logging.

The service uses a RESTful API to communicate with the terminal server and
maintains authentication state through the Django request context.

Key Features:
------------
1. Security Resource Management:
   - IAM roles, policies, and users
   - Key pair creation and management
   - Secret management and storage
   - Security group configuration
   - CloudTrail and monitoring setup

2. Multi-Cloud Support:
   - AWS IAM, Key Pairs, Secrets Manager, CloudTrail
   - Azure AD, Key Vault, Role Assignments
   - GCP IAM, Service Accounts, Secret Manager

3. Error Handling:
   - Comprehensive error catching and logging
   - Detailed error messages
   - State tracking for failed operations

4. Logging:
   - Detailed operation logging
   - State tracking
   - Debug information for troubleshooting

Example:
    To use the deployment service:
    >>> from services.infrastructure.security_deployment_service import MultiCloudSecurityDeploymentService
    >>> service = MultiCloudSecurityDeploymentService(request)
    >>> result = service.provision_security_resource(user, 'my-role', 'aws', 'iam', config)

Attributes:
    logger: Logger instance for tracking service operations
    INSTANODE_BOX_URL: Base URL for the terminal server API
    INSTANODE_BOX_ENDPOINTS: Dictionary of available API endpoints
    API_HEADERS: Standard headers for API requests
"""

import logging
import requests
from typing import Dict, Any, Optional, List
from config.tenant_instanodebox_config import INSTANODE_BOX_URL, INSTANODE_BOX_ENDPOINTS, API_HEADERS
from django.contrib.auth.models import User
import datetime
import uuid
import time

# Configure logger
logger = logging.getLogger(__name__)

class MultiCloudSecurityDeploymentService:
    
    """
    Service class for managing security infrastructure deployments through the terminal server.
    
    This class provides methods for provisioning and managing cloud security infrastructure
    resources such as IAM roles, policies, key pairs, and secret management. It handles authentication,
    request formatting, and error handling for all terminal server API interactions.
    
    Key Components:
    --------------
    1. Request Handling:
       - Standardized HTTP communication with terminal server
       - Error handling and logging
       - Request validation
    
    2. Security Infrastructure Management:
       - IAM lifecycle management
       - Key pair provisioning
       - Secret management
       - Security policy configuration
       - Monitoring setup
    
    3. Security:
       - Authentication handling
       - Access control
       - Secure communication
    
    4. State Management:
       - Infrastructure state tracking
       - Operation logging
       - Health monitoring
    
    Attributes:
        request: The Django request object containing user context
        user: The authenticated user making the request
        base_url: Base URL for the terminal server API
        endpoints: Dictionary of available API endpoints
        headers: Default headers for API requests
        logger: Logger instance for tracking service operations
    """

    def __init__(self, request):
        """Initialize the security deployment service with request context."""
        self.request = request
        self.logger = logger

    def provision_security_resource(
        self,
        user: User,
        resource_name: str,
        cloud_provider: str,
        resource_type: str,
        configuration: Dict[str, Any],
        session_id: str
    ) -> Dict[str, Any]:
        """
        Provision a security resource.
        
        Args:
            user: Django user object
            resource_name: Name of the security resource
            cloud_provider: Target cloud provider
            resource_type: Type of security resource (iam, policy, role, etc.)
            configuration: Resource-specific configuration
            session_id: Unique session identifier
            
        Returns:
            Dictionary containing provisioning result
        """
        try:
            self.logger.info(f"Starting security resource provisioning for user {user.username}")
            self.logger.info(f"Resource: {resource_name}, Type: {resource_type}, Provider: {cloud_provider}")

            # Prepare deployment payload to match the Go service format
            deployment_payload = {
                'username': user.username,
                'cloud_provider': cloud_provider,
                'resource_type': resource_type,
                'resource_name': resource_name,
                'session_id': session_id,
                'configuration': configuration,
                'tags': configuration.get('tags', {})
            }

            # Make API call to the Go service
            endpoint_url = f"{INSTANODE_BOX_URL}{INSTANODE_BOX_ENDPOINTS.get('security_provision', '/api/v2/tenant/provision/security')}"
            
            response = requests.post(
                endpoint_url,
                json=deployment_payload,
                headers=API_HEADERS,
                timeout=300  # 5 minute timeout
            )

            if response.status_code == 200:
                result = response.json()
                self.logger.info(f"Security resource provisioning successful: {resource_name}")
                return {
                    'status': 'success',
                    'message': result.get('message', f'Security resource {resource_name} provisioned successfully'),
                    'session_id': session_id,
                    'resource_details': result.get('resources_created', []),
                    'terraform_output': result.get('terraform_output', {}),
                    'state_path': result.get('state_path', ''),
                    'execution_time': result.get('execution_time', ''),
                    'cloud_provider': cloud_provider,
                    'resource_type': resource_type,
                    'resource_name': resource_name
                }
            else:
                error_message = f"Security resource provisioning failed with status {response.status_code}"
                try:
                    error_details = response.json()
                    error_message = error_details.get('message', error_message)
                except:
                    pass
                self.logger.error(error_message)
                return {
                    'status': 'failed',
                    'error': error_message,
                    'session_id': session_id
                }

        except requests.exceptions.RequestException as e:
            error_message = f"Network error during security resource provisioning: {str(e)}"
            self.logger.error(error_message)
            return {
                'status': 'failed',
                'error': error_message,
                'session_id': session_id
            }
        except Exception as e:
            error_message = f"Unexpected error during security resource provisioning: {str(e)}"
            self.logger.error(error_message)
            return {
                'status': 'failed',
                'error': error_message,
                'session_id': session_id
            }

    def delete_security_resource(
        self,
        user: User,
        resource_name: str,
        session_id: str
    ) -> Dict[str, Any]:
        """
        Delete a security resource.
        
        Args:
            user: Django user object
            resource_name: Name of the security resource to delete
            session_id: Unique session identifier
            
        Returns:
            Dictionary containing deletion result
        """
        try:
            self.logger.info(f"Starting security resource deletion for user {user.username}")
            self.logger.info(f"Resource: {resource_name}")

            deletion_payload = {
                'username': user.username,
                'resource_name': resource_name,
                'session_id': session_id
            }

            endpoint_url = f"{INSTANODE_BOX_URL}{INSTANODE_BOX_ENDPOINTS.get('security_delete', '/api/v2/tenant/destroy/security')}"
            
            response = requests.delete(
                endpoint_url,
                json=deletion_payload,
                headers=API_HEADERS,
                timeout=300
            )

            if response.status_code == 200:
                result = response.json()
                self.logger.info(f"Security resource deletion successful: {resource_name}")
                return {
                    'status': 'success',
                    'message': f'Security resource {resource_name} deleted successfully',
                    'session_id': session_id
                }
            else:
                error_message = f"Security resource deletion failed with status {response.status_code}"
                self.logger.error(error_message)
                return {
                    'status': 'failed',
                    'error': error_message,
                    'session_id': session_id
                }

        except Exception as e:
            error_message = f"Error during security resource deletion: {str(e)}"
            self.logger.error(error_message)
            return {
                'status': 'failed',
                'error': error_message,
                'session_id': session_id
            }

    def get_security_resource_status(
        self,
        user: User,
        resource_name: str,
        session_id: str
    ) -> Dict[str, Any]:
        """
        Get the status of a security resource.
        
        Args:
            user: Django user object
            resource_name: Name of the security resource
            session_id: Unique session identifier
            
        Returns:
            Dictionary containing resource status
        """
        try:
            status_payload = {
                'username': user.username,
                'resource_name': resource_name,
                'session_id': session_id
            }

            endpoint_url = f"{INSTANODE_BOX_URL}{INSTANODE_BOX_ENDPOINTS.get('security_status', '/api/v2/tenant/status/security')}"
            
            response = requests.get(
                endpoint_url,
                params=status_payload,
                headers=API_HEADERS,
                timeout=60
            )

            if response.status_code == 200:
                result = response.json()
                return {
                    'status': 'success',
                    'resource_status': result.get('status', 'unknown'),
                    'details': result.get('details', {}),
                    'session_id': session_id
                }
            else:
                return {
                    'status': 'failed',
                    'error': f"Failed to get security resource status: {response.status_code}",
                    'session_id': session_id
                }

        except Exception as e:
            return {
                'status': 'failed',
                'error': f"Error getting security resource status: {str(e)}",
                'session_id': session_id
            }
