"""
Infrastructure Deployment Service Module

This module provides a service layer for managing cloud infrastructure deployments
through the terminal server API. It handles EC2 instance provisioning, S3 bucket management,
and other infrastructure operations with comprehensive error handling and logging.

The service uses a RESTful API to communicate with the terminal server and
maintains authentication state through the Django request context.

Key Features:
------------
1. EC2 Instance Management:
   - Instance provisioning and termination
   - Status monitoring and health checks
   - State management (start/stop)

2. S3 Bucket Management:
   - Bucket provisioning and configuration
   - Tag management
   - Access control setup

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
    >>> from services.infrastructure.deployment_service import DeploymentService
    >>> service = DeploymentService(request)
    >>> result = service.provision_s3_bucket('my-bucket', {'env': 'prod'})
    >>> instance = service.deploy_ec2_instance_for_tenant(user, 'my-instance')

Attributes:
    logger: Logger instance for tracking service operations
    INSTANODE_BOX_URL: Base URL for the terminal server API
    INSTANODE_BOX_ENDPOINTS: Dictionary of available API endpoints
    API_HEADERS: Standard headers for API requests
"""

import logging
import requests
from typing import Dict, Any, Optional
from config.tenant_instanodebox_config import INSTANODE_BOX_URL, INSTANODE_BOX_ENDPOINTS, API_HEADERS
from django.contrib.auth.models import User
import datetime
import uuid
import time


# Configure logger
logger = logging.getLogger(__name__)

class MultiCloudVMDeploymentService:
    
    """
    Service class for managing infrastructure deployments through the terminal server.
    
    This class provides methods for provisioning and managing cloud infrastructure
    resources such as EC2 instances and S3 buckets. It handles authentication,
    request formatting, and error handling for all terminal server API interactions.
    
    Key Components:
    --------------
    1. Request Handling:
       - Standardized HTTP communication with terminal server
       - Error handling and logging
       - Request validation
    
    2. Infrastructure Management:
       - EC2 instance lifecycle management
       - S3 bucket provisioning
       - Resource cleanup
    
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
        """
        Initialize the deployment service with request context.
        
        Sets up the service with user authentication, API configuration,
        and logging for infrastructure operations.
        
        Args:
            request: Django request object containing user authentication
                    and session information.
        
        Attributes Set:
            request: The Django request object
            user: The authenticated user
            base_url: Base URL for API requests
            endpoints: Available API endpoints
            headers: Standard API request headers
            logger: Logger instance for this service
        """
        self.request = request
        self.user = request.user
        self.base_url = INSTANODE_BOX_URL
        self.endpoints = INSTANODE_BOX_ENDPOINTS
        self.headers = API_HEADERS
        self.logger = logging.getLogger(__name__)
        self.logger.info(f"Initialized DeploymentService for user: {self.user.username}")

    def _make_api_request(self, endpoint, data, timeout=1800):
        """
        Make API request to the provisioning service.
        
        Args:
            endpoint: API endpoint configuration
            data: Request payload
            timeout: Request timeout in seconds
            
        Returns:
            Response from the API
            
        Raises:
            Exception: If API request fails
        """
        try:
            url = f"{self.base_url}{endpoint}"
            self.logger.info(f"Making API request to {url}")
            
            response = requests.post(
                url,
                json=data,
                headers=self.headers,
                timeout=timeout
            )
            
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.HTTPError as e:
            self.logger.error(f"API request failed - URL: {url}, Data: {data}, Error: {str(e)}")
            self.logger.error(f"Response Status: {getattr(e.response, 'status_code', 'N/A')}, Response Text: {getattr(e.response, 'text', 'N/A')}")
            
            # If it's a 500 error, try to get more details from the response
            if getattr(e.response, 'status_code', None) == 500:
                try:
                    error_data = e.response.json()
                    if 'details' in error_data:
                        self.logger.error(f"Error details: {error_data['details']}")
                except:
                    pass
            
            raise Exception(f"API request failed: {str(e)}")
            
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Network error during API request: {str(e)}")
            raise Exception(f"Network error during API request: {str(e)}")
            
        except Exception as e:
            self.logger.error(f"Unexpected error during API request: {str(e)}")
            raise Exception(f"Unexpected error during API request: {str(e)}")

    def deploy_vm_instance_for_tenant(self, user, hostname, session_id=None, cloud_provider=None, resource_type=None, custom_config=None):
        """
        Creates a new VM instance for a user using AWS EC2.
        
        This method orchestrates the complete EC2 instance provisioning workflow,
        including instance creation, network configuration, and security setup.
        
        Args:
            user (User): The user object requesting the instance
            hostname (str): The hostname for the new instance
            session_id (str, optional): Session ID for tracking the operation
            custom_config (dict, optional): Custom configuration for the instance
            
        Returns:
            dict: A dictionary containing the provisioning result
            
        Raises:
            Exception: If provisioning fails or validation errors occur
        """
        try:
            self.logger.info(f"Starting EC2 instance deployment for user: {user.username}, hostname: {hostname}")
            self.logger.debug(f"Custom config: {custom_config}")
            
            # Initialize state facts
            state_facts = {
                'request_start_time': datetime.datetime.now().isoformat(),
                'session_id': session_id or str(uuid.uuid4()),  # Use provided session_id or generate new one
                'user': user.username,
                'action': 'deploy_ec2_instance'
            }
            
            # Prepare request data
            request_data = {
                'username': user.username,
                'instance_name': hostname,
                'cloud_provider': cloud_provider,
                'resource_type': resource_type,
                'session_id': state_facts['session_id'],  # Include session_id in request data
                'config': custom_config or {}
            }

            # If key_pair_name is present in custom_config, add it to request_data for downstream services
            key_pair_name = None
            if custom_config and 'key_pair_name' in custom_config and custom_config['key_pair_name']:
                key_pair_name = custom_config['key_pair_name']
                request_data['key_pair_name'] = key_pair_name

            # Make request to EC2 service with increased timeout and retries
            max_retries = 1
            retry_delay = 1  # seconds
            last_error = None
            
            for attempt in range(max_retries):
                try:
                    self.logger.info(f"Making EC2 provisioning request (attempt {attempt + 1}/{max_retries})")
                    response = self._make_api_request(
                        INSTANODE_BOX_ENDPOINTS['ec2_tenant_provision'], # docker_tenant_provision or ec2_tenant_provision or kubernetes_tenant_provision
                        request_data,
                        timeout=1800  # Increased timeout to 30 minutes (1800 seconds)
                    )
                    
                    if response.get('status') == 'success':
                        self.logger.info(f"EC2 instance provisioning successful for hostname: {hostname}")
                        outputs = response.get('outputs', {})
                        
                        # Update state facts with all relevant information
                        state_facts.update({
                            'session_id': response.get('session_id'),
                            'state_path': response.get('state_path'),
                            'state': response.get('state'),
                            'message': response.get('message'),
                            'node': response.get('node'),
                            'hashicorp_workspace_id': response.get('hashicorp_workspace_id'),
                            'organization_id': response.get('organization_id'),
                            'execution_time': response.get('execution_time'),
                            'instance_id': outputs.get('instance_id'),
                            'public_ip': outputs.get('public_ip'),
                            'private_ip': outputs.get('private_ip'),
                            'key_pair_name': outputs.get('key_pair_name') or key_pair_name,
                            'private_key_ssh': outputs.get('private_key_ssh'),
                            'public_key_ssh': outputs.get('public_key_ssh'),  
                        })

                        # Ensure key_pair_name is in outputs and result
                        if key_pair_name:
                            outputs['key_pair_name'] = outputs.get('key_pair_name') or key_pair_name

                        result = {
                            'status': 'success',
                            'message': response.get('message', 'EC2 instance provisioned successfully'),
                            'instance': outputs, # this is what is needed for the frontend
                            'resources_created': response.get('resources_created', {}),
                            'terraform_output': response.get('terraform_output', {}),
                            'hashicorp_workspace_id': response.get('hashicorp_workspace_id'),
                            'organization_id': response.get('organization_id'),
                            'execution_time': response.get('execution_time'),
                            'session_id': response.get('session_id'),
                            'state_path': response.get('state_path'),
                            'state': response.get('state'),
                            'node': response.get('node'),
                            'state_facts': state_facts, 
                        }
                        if key_pair_name:
                            result['key_pair_name'] = key_pair_name

                        # Log session_id at the end
                        self.logger.info(f"Deployment completed - Session ID: {result['session_id']}")
                        
                        return result
                    else:
                        error_msg = response.get('message', 'Failed to provision EC2 instance')
                        self.logger.error(f"EC2 provisioning failed: {error_msg}")
                        last_error = Exception(error_msg)
                        
                except requests.exceptions.Timeout:
                    self.logger.warning(f"Request timed out on attempt {attempt + 1}/{max_retries}")
                    if attempt < max_retries - 1:
                        self.logger.info(f"Retrying in {retry_delay} seconds...")
                        time.sleep(retry_delay)
                        retry_delay *= 2  # Exponential backoff
                    last_error = Exception("Request timed out after multiple retries")
                    
                except Exception as e:
                    self.logger.error(f"Error on attempt {attempt + 1}: {str(e)}")
                    if attempt < max_retries - 1:
                        self.logger.info(f"Retrying in {retry_delay} seconds...")
                        time.sleep(retry_delay)
                        retry_delay *= 2  # Exponential backoff
                    last_error = e
            
            # If we get here, all retries failed
            raise last_error
                
        except Exception as e:
            self.logger.error(f"Error deploying EC2 instance: {str(e)}")
            self.logger.exception("Full traceback:")
            raise

    def delete_ec2_instance(self, node_box):
        """
        Deletes an EC2 instance and cleans up associated resources.
        
        This method handles the complete VM deletion workflow, including:
        1. Instance termination
        2. Resource cleanup
        3. State updates
        4. Logging
        
        Args:
            node_box (dict): Dictionary containing instance details
                Required fields:
                - instance_id: The EC2 instance ID to terminate
            
        Returns:
            dict: Status message containing:
                - status: 'success' or 'error'
                - message: Description of the operation result
            
        Raises:
            Exception: If deletion fails or instance not found
            
        Example:
            >>> result = service.delete_ec2_instance({
            ...     'instance_id': 'i-1234567890abcdef0'
            ... })
            
        Note:
            The method ensures proper cleanup of all associated resources
            and maintains detailed logs of the deletion process.
        """
        try:
            instance_id = node_box.get('instance_id')
            self.logger.info(f"Starting EC2 instance deletion for instance_id: {instance_id}")
            
            # Prepare request data
            request_data = {
                'instance_id': instance_id,
                'action': 'terminate'
            }
            self.logger.debug(f"Prepared request data: {request_data}")
            
            # Make request to EC2 service
            self.logger.info(f"Making EC2 termination request to endpoint: {INSTANODE_BOX_ENDPOINTS['ec2_tenant_action']}")
            response = self._make_api_request(
                INSTANODE_BOX_ENDPOINTS['ec2_tenant_action'],
                request_data
            )
            
            if response.get('status') == 'success':
                self.logger.info(f"Successfully terminated EC2 instance {instance_id}")
                return {'status': 'success', 'message': 'EC2 instance terminated successfully'}
            else:
                error_msg = response.get('message', 'Failed to terminate EC2 instance')
                self.logger.error(f"EC2 termination failed: {error_msg}")
                raise Exception(error_msg)
                
        except Exception as e:
            self.logger.error(f"Error deleting EC2 instance: {str(e)}")
            self.logger.exception("Full traceback:")
            raise

    def get_ec2_instance_status(self, node_box):
        """
        Gets detailed status information for a specific VM instance.
        
        This method provides comprehensive status information by:
        1. Checking instance state
        2. Retrieving network details
        3. Getting resource utilization
        4. Monitoring health status
        
        Args:
            node_box (dict): Dictionary containing instance details
                Required fields:
                - instance_id: The EC2 instance ID to check
            
        Returns:
            dict: Status information including:
                - status: 'success' or 'error'
                - response: Detailed instance information
                    - state: Current instance state
                    - public_ip: Public IP address
                    - private_ip: Private IP address
                    - instance_type: EC2 instance type
                    - launch_time: Instance launch timestamp
                    - tags: Instance tags
            
        Raises:
            Exception: If status check fails or instance not found
            
        Example:
            >>> status = service.get_ec2_instance_status({
            ...     'instance_id': 'i-1234567890abcdef0'
            ... })
            
        Note:
            The method provides real-time status information and
            includes detailed logging for monitoring purposes.
        """
        try:
            instance_id = node_box.get('instance_id')
            self.logger.info(f"Getting status for EC2 instance: {instance_id}")
            
            # Prepare request data
            request_data = {
                'instance_id': instance_id,
                'action': 'status'
            }
            self.logger.debug(f"Prepared request data: {request_data}")
            
            # Make request to EC2 service
            self.logger.info(f"Making EC2 status request to endpoint: {INSTANODE_BOX_ENDPOINTS['ec2_tenant_status']}")
            response = self._make_api_request(
                INSTANODE_BOX_ENDPOINTS['ec2_tenant_status'],
                request_data
            )
            
            if response.get('status') == 'success':
                self.logger.info(f"Successfully retrieved status for EC2 instance {instance_id}")
                self.logger.debug(f"Instance data: {response.get('response', {})}")
                return {
                    'status': 'success',
                    'response': response.get('response', {})
                }
            else:
                error_msg = response.get('message', 'Failed to get EC2 instance status')
                self.logger.error(f"EC2 status check failed: {error_msg}")
                return {
                    'status': 'error',
                    'message': error_msg
                }
                
        except Exception as e:
            self.logger.error(f"Error getting EC2 instance status: {str(e)}")
            self.logger.exception("Full traceback:")
            return {
                'status': 'error',
                'message': str(e)
            } 