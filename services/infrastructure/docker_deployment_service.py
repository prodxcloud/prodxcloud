"""
Docker Deployment Service Module

This module provides a service layer for managing Docker-based infrastructure deployments
through the terminal server API. It handles Docker service provisioning, deletion,
status monitoring, and other Docker-related operations with comprehensive error handling and logging.

The service uses a RESTful API to communicate with the terminal server and
maintains authentication state through the Django request context.

Key Features:
------------
1. Docker Service Management:
   - Docker service provisioning and termination
   - Status monitoring and health checks
   - State management

2. Error Handling:
   - Comprehensive error catching and logging
   - Detailed error messages
   - State tracking for failed operations

3. Logging:
   - Detailed operation logging
   - State tracking
   - Debug information for troubleshooting

Example:
    To use the deployment service:
    >>> from services.infrastructure.docker_deployment_service import MultiCloudDockerDeploymentService
    >>> service = MultiCloudDockerDeploymentService(request)
    >>> result = service.deploy_docker_instance_for_tenant(user, 'my-docker-service', ...)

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

class MultiCloudDockerDeploymentService:
    """
    Service class for managing Docker-based infrastructure deployments through the terminal server.

    This class provides methods for provisioning and managing Docker services.
    It handles authentication, request formatting, and error handling for all terminal server API interactions.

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

    def deploy_docker_instance_for_tenant(self, user, hostname, ssh_username, key_pair_name, service_type, session_id=None, cloud_provider=None):
        """
        Deploy a Docker-based service for a tenant via the terminal server (Go backend).

        This method sends a request to the docker_tenant_provision endpoint, which handles
        the actual infrastructure and file upload on the Go side.

        Args:
            user (User): The user object requesting the deployment
            hostname (str): The hostname for the Docker service
            ssh_username (str): The SSH username for the Docker service
            key_pair_name (str): The SSH key pair name
            service_type (str): The type of Docker service (webapp, redis, postgres, portainer)
            session_id (str, optional): Session ID for tracking the operation
            cloud_provider (str, optional): Cloud provider (AWS, Azure, etc.)

        Returns:
            dict: The response from the Go backend

        Raises:
            Exception: If the deployment fails
        """
        try:
            self.logger.info(f"Starting Docker service deployment for user: {user.username}, hostname: {hostname}, service_type: {service_type}")
            # Prepare request data
            data = {
                'username': user.username,
                'hostname': hostname,
                'ssh_username': ssh_username,
                'key_pair_name': key_pair_name,
                'service_type': service_type,
                'resource_type': 'docker',
                'session_id': session_id or str(uuid.uuid4()),
                'cloud_provider': cloud_provider or 'vxcloud',
            }
            self.logger.info(f"Initiating Docker deployment request for hostname: {hostname} at endpoint: {self.base_url}{self.endpoints['docker_tenant_provision']}")
            # Make API request
            result = self._make_api_request(
                endpoint=self.endpoints['docker_tenant_provision'],
                data=data
            )
            self.logger.info(f"Successfully received response for Docker deployment: {hostname}")
            self.logger.debug(f"Docker deployment result: {result}")
            return result
        except Exception as e:
            self.logger.error(f"Failed to deploy Docker service - Hostname: {hostname}, User: {user.username}, Error: {str(e)}")
            self.logger.error(f"Endpoint: {self.base_url}{self.endpoints['docker_tenant_provision']}")
            raise
   