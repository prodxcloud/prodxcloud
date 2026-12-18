"""
Storage Deployment Service Module

This module provides a service layer for managing cloud storage (e.g., S3 bucket) deployments
through the terminal server API. It handles storage provisioning, deletion,
status monitoring, and other storage-related operations with comprehensive error handling and logging.

The service uses a RESTful API to communicate with the terminal server and
maintains authentication state through the Django request context.

Key Features:
------------
1. Storage Resource Management:
   - Storage provisioning and deletion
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
    >>> from services.infrastructure.storage_deployment_service import MultiCloudStorageDeploymentService
    >>> service = MultiCloudStorageDeploymentService(request)
    >>> result = service.provision_storage_bucket_for_tenant(user, 'my-bucket', ...)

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

class MultiCloudStorageDeploymentService:
    """
    Service class for managing cloud storage deployments through the terminal server.

    This class provides methods for provisioning and managing storage resources such as S3 buckets.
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
        self.logger.info(f"Initialized StorageDeploymentService for user: {self.user.username}")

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

    def provision_storage_bucket_for_tenant(self, user, bucket_name, tags=None, session_id=None, cloud_provider=None, resource_type=None):
        """
        Provision a storage bucket (e.g., S3) for a tenant via the terminal server (Go backend).

        Args:
            user (User): The user object requesting the bucket
            bucket_name (str): The name for the new storage bucket
            tags (dict, optional): Tags to assign to the bucket
            session_id (str, optional): Session ID for tracking the operation
            cloud_provider (str, optional): Cloud provider (AWS, Azure, etc.)
            resource_type (str, optional): Resource type identifier

        Returns:
            dict: The response from the Go backend

        Raises:
            Exception: If the provisioning fails
        """
        try:
            self.logger.info(f"Starting storage bucket provisioning for user: {user.username}, bucket_name: {bucket_name}")
            data = {
                'username': user.username,
                'bucket_name': bucket_name,
                'tags': tags or {},
                'session_id': session_id or str(uuid.uuid4()),
                'cloud_provider': cloud_provider,
                'resource_type': resource_type or 'storage',
            }
            result = self._make_api_request(
                endpoint=self.endpoints['s3_tenant_provision'],
                data=data
            )
            self.logger.info(f"Successfully received response for storage bucket provisioning: {bucket_name}")
            self.logger.debug(f"Storage bucket provisioning result: {result}")
            return result
        except Exception as e:
            self.logger.error(f"Failed to provision storage bucket - Bucket: {bucket_name}, User: {user.username}, Error: {str(e)}")
            self.logger.error(f"Endpoint: {self.base_url}{self.endpoints['s3_tenant_provision']}")
            raise