"""
Infrastructure Networks Deployment Service Module

This module provides a service layer for managing cloud network infrastructure deployments
through the terminal server API. It handles VPC/VNet provisioning, subnet management,
and other network operations with comprehensive error handling and logging.

The service uses a RESTful API to communicate with the terminal server and
maintains authentication state through the Django request context.

Key Features:
------------
1. Network Resource Management:
   - VPC/VNet provisioning and configuration
   - Subnet creation and management
   - Network security group setup
   - Route table configuration

2. Multi-Cloud Support:
   - AWS VPC and subnet provisioning
   - Azure VNet and subnet provisioning
   - GCP VPC and subnet provisioning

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
    >>> from services.infrastructure.networks_deployment_service import MultiCloudNetworkDeploymentService
    >>> service = MultiCloudNetworkDeploymentService(request)
    >>> result = service.provision_network_resource(user, 'my-vpc', 'aws', 'vpc', config)
    >>> network = service.get_network_resource_status(network_details)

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

class MultiCloudNetworkDeploymentService:
    
    """
    Service class for managing network infrastructure deployments through the terminal server.
    
    This class provides methods for provisioning and managing cloud network infrastructure
    resources such as VPCs, VNets, subnets, and network security groups. It handles authentication,
    request formatting, and error handling for all terminal server API interactions.
    
    Key Components:
    --------------
    1. Request Handling:
       - Standardized HTTP communication with terminal server
       - Error handling and logging
       - Request validation
    
    2. Network Infrastructure Management:
       - VPC/VNet lifecycle management
       - Subnet provisioning
       - Network security group configuration
       - Route table setup
    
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
        self.logger.info(f"Initialized NetworkDeploymentService for user: {self.user.username}")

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

    def provision_network_resource(self, user, resource_name, cloud_provider, resource_type, configuration=None, session_id=None):
        """
        Creates a new network resource for a user using the specified cloud provider.
        
        This method orchestrates the complete network resource provisioning workflow,
        including VPC/VNet creation, subnet configuration, and security setup.
        
        Args:
            user (User): The user object requesting the resource
            resource_name (str): The name for the new network resource
            cloud_provider (str): The cloud provider ('aws', 'azure', 'gcp')
            resource_type (str): The type of resource ('vpc', 'vnet', 'subnet')
            configuration (dict, optional): Configuration for the resource
            session_id (str, optional): Session ID for tracking the operation
            
        Returns:
            dict: A dictionary containing the provisioning result
            
        Raises:
            Exception: If provisioning fails or validation errors occur
        """
        try:
            self.logger.info(f"Starting network resource deployment for user: {user.username}, resource: {resource_name}, provider: {cloud_provider}, type: {resource_type}")
            self.logger.debug(f"Configuration: {configuration}")
            
            # Initialize state facts
            state_facts = {
                'request_start_time': datetime.datetime.now().isoformat(),
                'session_id': session_id or str(uuid.uuid4()),  # Use provided session_id or generate new one
                'user': user.username,
                'action': 'provision_network_resource',
                'cloud_provider': cloud_provider,
                'resource_type': resource_type
            }
            
            # Prepare request data
            request_data = {
                'username': user.username,
                'cloud_provider': cloud_provider,
                'resource_type': resource_type,
                'resource_name': resource_name,
                'session_id': state_facts['session_id'],  # Include session_id in request data
                'configuration': configuration or {},
                'tags': configuration.get('tags', {}) if configuration else {}
            }

            # Make request to network service with increased timeout and retries
            max_retries = 1
            retry_delay = 1  # seconds
            last_error = None
            
            for attempt in range(max_retries):
                try:
                    self.logger.info(f"Making network provisioning request (attempt {attempt + 1}/{max_retries})")
                    response = self._make_api_request(
                        INSTANODE_BOX_ENDPOINTS['network_tenant_provision'],  # Network provisioning endpoint
                        request_data,
                        timeout=1800  # Increased timeout to 30 minutes (1800 seconds)
                    )
                    
                    if response.get('status') == 'success':
                        self.logger.info(f"Network resource provisioning successful for resource: {resource_name}")
                        outputs = response.get('terraform_output', {})
                        
                        # Update state facts with all relevant information
                        state_facts.update({
                            'session_id': response.get('session_id'),
                            'state_path': response.get('state_path'),
                            'hashicorp_workspace_id': response.get('hashicorp_workspace_id'),
                            'organization_id': response.get('organization_id'),
                            'execution_time': response.get('execution_time'),
                            'cloud_provider': cloud_provider,
                            'resource_type': resource_type,
                            'resource_name': resource_name
                        })

                        result = {
                            'status': 'success',
                            'message': response.get('message', 'Network resource provisioned successfully'),
                            'network': outputs,  # this is what is needed for the frontend
                            'resources_created': response.get('resources_created', {}),
                            'terraform_output': response.get('terraform_output', {}),
                            'hashicorp_workspace_id': response.get('hashicorp_workspace_id'),
                            'organization_id': response.get('organization_id'),
                            'execution_time': response.get('execution_time'),
                            'session_id': response.get('session_id'),
                            'state_path': response.get('state_path'),
                            'state_facts': state_facts,
                            'cloud_provider': cloud_provider,
                            'resource_type': resource_type,
                            'resource_name': resource_name
                        }

                        # Log session_id at the end
                        self.logger.info(f"Deployment completed - Session ID: {result['session_id']}")
                        
                        return result
                    else:
                        error_msg = response.get('message', 'Failed to provision network resource')
                        self.logger.error(f"Network provisioning failed: {error_msg}")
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
            self.logger.error(f"Error deploying network resource: {str(e)}")
            self.logger.exception("Full traceback:")
            raise

    def delete_network_resource(self, network_details):
        """
        Deletes a network resource and cleans up associated resources.
        
        This method handles the complete network resource deletion workflow, including:
        1. Resource termination
        2. Resource cleanup
        3. State updates
        4. Logging
        
        Args:
            network_details (dict): Dictionary containing network resource details
                Required fields:
                - session_id: The session ID for the network resource
                - cloud_provider: The cloud provider ('aws', 'azure', 'gcp')
                - resource_type: The type of resource ('vpc', 'vnet', 'subnet')
            
        Returns:
            dict: Status message containing:
                - status: 'success' or 'error'
                - message: Description of the operation result
            
        Raises:
            Exception: If deletion fails or resource not found
            
        Example:
            >>> result = service.delete_network_resource({
            ...     'session_id': 'session-uuid',
            ...     'cloud_provider': 'aws',
            ...     'resource_type': 'vpc'
            ... })
            
        Note:
            The method ensures proper cleanup of all associated resources
            and maintains detailed logs of the deletion process.
        """
        try:
            session_id = network_details.get('session_id')
            cloud_provider = network_details.get('cloud_provider')
            resource_type = network_details.get('resource_type')
            
            self.logger.info(f"Starting network resource deletion for session_id: {session_id}, provider: {cloud_provider}, type: {resource_type}")
            
            # Prepare request data
            request_data = {
                'username': self.user.username,
                'session_id': session_id,
                'cloud_provider': cloud_provider,
                'resource_type': resource_type
            }
            self.logger.debug(f"Prepared request data: {request_data}")
            
            # Make request to network service
            self.logger.info(f"Making network deletion request to endpoint: {INSTANODE_BOX_ENDPOINTS['network_tenant_destroy']}")
            response = self._make_api_request(
                INSTANODE_BOX_ENDPOINTS['network_tenant_destroy'],
                request_data
            )
            
            if response.get('status') == 'success':
                self.logger.info(f"Successfully deleted network resource {session_id}")
                return {'status': 'success', 'message': 'Network resource deleted successfully'}
            else:
                error_msg = response.get('message', 'Failed to delete network resource')
                self.logger.error(f"Network deletion failed: {error_msg}")
                raise Exception(error_msg)
                
        except Exception as e:
            self.logger.error(f"Error deleting network resource: {str(e)}")
            self.logger.exception("Full traceback:")
            raise

    def get_network_resource_status(self, network_details):
        """
        Gets detailed status information for a specific network resource.
        
        This method provides comprehensive status information by:
        1. Checking resource state
        2. Retrieving network details
        3. Getting resource utilization
        4. Monitoring health status
        
        Args:
            network_details (dict): Dictionary containing network resource details
                Required fields:
                - session_id: The session ID for the network resource
                - cloud_provider: The cloud provider ('aws', 'azure', 'gcp')
                - resource_type: The type of resource ('vpc', 'vnet', 'subnet')
            
        Returns:
            dict: Status information including:
                - status: 'success' or 'error'
                - response: Detailed network resource information
                    - state: Current resource state
                    - vpc_id/vnet_id: Network resource ID
                    - cidr_block: Network CIDR block
                    - subnets: Associated subnets
                    - tags: Resource tags
            
        Raises:
            Exception: If status check fails or resource not found
            
        Example:
            >>> status = service.get_network_resource_status({
            ...     'session_id': 'session-uuid',
            ...     'cloud_provider': 'aws',
            ...     'resource_type': 'vpc'
            ... })
            
        Note:
            The method provides real-time status information and
            includes detailed logging for monitoring purposes.
        """
        try:
            session_id = network_details.get('session_id')
            cloud_provider = network_details.get('cloud_provider')
            resource_type = network_details.get('resource_type')
            
            self.logger.info(f"Getting status for network resource: {session_id}, provider: {cloud_provider}, type: {resource_type}")
            
            # Prepare request data
            request_data = {
                'username': self.user.username,
                'session_id': session_id,
                'cloud_provider': cloud_provider,
                'resource_type': resource_type
            }
            self.logger.debug(f"Prepared request data: {request_data}")
            
            # Make request to network service
            self.logger.info(f"Making network status request to endpoint: {INSTANODE_BOX_ENDPOINTS['network_tenant_status']}")
            response = self._make_api_request(
                INSTANODE_BOX_ENDPOINTS['network_tenant_status'],
                request_data
            )
            
            if response.get('status') == 'success':
                self.logger.info(f"Successfully retrieved status for network resource {session_id}")
                self.logger.debug(f"Network data: {response.get('response', {})}")
                return {
                    'status': 'success',
                    'response': response.get('response', {})
                }
            else:
                error_msg = response.get('message', 'Failed to get network resource status')
                self.logger.error(f"Network status check failed: {error_msg}")
                return {
                    'status': 'error',
                    'message': error_msg
                }
                
        except Exception as e:
            self.logger.error(f"Error getting network resource status: {str(e)}")
            self.logger.exception("Full traceback:")
            return {
                'status': 'error',
                'message': str(e)
            }

    def list_network_resources(self, cloud_provider=None):
        """
        Lists all network resources for the current user.
        
        This method provides a comprehensive list of all network resources
        associated with the current user, optionally filtered by cloud provider.
        
        Args:
            cloud_provider (str, optional): Filter by cloud provider ('aws', 'azure', 'gcp')
            
        Returns:
            dict: List of network resources including:
                - status: 'success' or 'error'
                - resources: List of network resource details
                    - session_id: Session ID for the resource
                    - cloud_provider: Cloud provider
                    - resource_type: Type of resource
                    - resource_name: Name of the resource
                    - state: Current state
                    - created_at: Creation timestamp
            
        Raises:
            Exception: If listing fails
            
        Example:
            >>> resources = service.list_network_resources(cloud_provider='aws')
            
        Note:
            The method provides a comprehensive view of all network resources
            and includes detailed logging for monitoring purposes.
        """
        try:
            self.logger.info(f"Listing network resources for user: {self.user.username}, provider filter: {cloud_provider}")
            
            # Prepare request data
            request_data = {
                'username': self.user.username
            }
            
            if cloud_provider:
                request_data['cloud_provider'] = cloud_provider
                
            self.logger.debug(f"Prepared request data: {request_data}")
            
            # Make request to network service
            self.logger.info(f"Making network list request to endpoint: {INSTANODE_BOX_ENDPOINTS['network_tenant_list']}")
            response = self._make_api_request(
                INSTANODE_BOX_ENDPOINTS['network_tenant_list'],
                request_data
            )
            
            if response.get('status') == 'success':
                self.logger.info(f"Successfully retrieved network resources list")
                self.logger.debug(f"Resources data: {response.get('resources', [])}")
                return {
                    'status': 'success',
                    'resources': response.get('resources', [])
                }
            else:
                error_msg = response.get('message', 'Failed to list network resources')
                self.logger.error(f"Network listing failed: {error_msg}")
                return {
                    'status': 'error',
                    'message': error_msg
                }
                
        except Exception as e:
            self.logger.error(f"Error listing network resources: {str(e)}")
            self.logger.exception("Full traceback:")
            return {
                'status': 'error',
                'message': str(e)
            }
