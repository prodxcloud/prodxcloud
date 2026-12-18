"""
Serverless Deployment Service Module

This module provides a service layer for managing serverless function deployments
through the terminal server API. It handles function provisioning, deletion,
status monitoring, and listing with comprehensive error handling and logging.

The service uses a RESTful API to communicate with the terminal server and
maintains authentication state through the Django request context.

Key Features:
------------
1. Serverless Function Management:
   - Function provisioning and deletion
   - Status monitoring
   - Listing functions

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
    >>> from services.infrastructure.serverless_deployment_service import MultiCloudServerlessDeploymentService
    >>> service = MultiCloudServerlessDeploymentService(request)
    >>> result = service.deploy_serverless_function_for_tenant(user, 'my-function', ...)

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

logger = logging.getLogger(__name__)

class MultiCloudServerlessDeploymentService:
    """
    Service class for managing serverless function deployments through the terminal server.
    """
    def __init__(self, request):
        """
        Initialize the deployment service with request context.
        """
        self.request = request
        self.user = request.user
        self.base_url = INSTANODE_BOX_URL
        self.endpoints = INSTANODE_BOX_ENDPOINTS
        self.headers = API_HEADERS
        self.logger = logging.getLogger(__name__)
        self.logger.info(f"Initialized ServerlessDeploymentService for user: {self.user.username}")

    def _make_api_request(self, endpoint, data, timeout=1800):
        """
        Make API request to the provisioning service.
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

    def deploy_serverless_function_for_tenant(self, user, function_name, source_type, handler_language, runtime, handler, region, environment, company_name, tags=None, session_id=None, cloud_provider=None, resource_type=None, **kwargs):
        """
        Deploy a serverless function for a tenant via the terminal server (Go backend).
        """
        try:
            self.logger.info(f"Starting serverless function deployment for user: {user.username}, function_name: {function_name}")
            data = {
                'username': user.username,
                'function_name': function_name,
                'source_type': source_type,
                'handler_language': handler_language,
                'runtime': runtime,
                'handler': handler,
                'region': region,
                'environment': environment,
                'company_name': company_name,
                'tags': tags or {},
                'session_id': session_id or str(uuid.uuid4()),
                'cloud_provider': cloud_provider,
                'resource_type': resource_type or 'serverless',
            }
            # Add any additional fields from kwargs (e.g., source_url, source_zip, app_files, etc.)
            data.update(kwargs)
            result = self._make_api_request(
                endpoint=self.endpoints['serverless_tenant_provision'],
                data=data
            )
            self.logger.info(f"Successfully received response for serverless deployment: {function_name}")
            self.logger.debug(f"Serverless deployment result: {result}")
            return result
        except Exception as e:
            self.logger.error(f"Failed to deploy serverless function - Function: {function_name}, User: {user.username}, Error: {str(e)}")
            self.logger.error(f"Endpoint: {self.base_url}{self.endpoints['serverless_tenant_provision']}")
            raise

    def delete_serverless_function(self, function_details):
        """
        Delete a serverless function for a tenant.
        """
        try:
            function_name = function_details.get('function_name')
            session_id = function_details.get('session_id')
            data = {
                'function_name': function_name,
                'session_id': session_id,
                'action': 'delete',
            }
            result = self._make_api_request(
                endpoint=self.endpoints['serverless_tenant_action'],
                data=data
            )
            self.logger.info(f"Successfully deleted serverless function: {function_name}")
            return result
        except Exception as e:
            self.logger.error(f"Failed to delete serverless function - Function: {function_name}, Error: {str(e)}")
            raise

    def get_serverless_function_status(self, function_details):
        """
        Get the status of a serverless function for a tenant.
        """
        try:
            function_name = function_details.get('function_name')
            session_id = function_details.get('session_id')
            data = {
                'function_name': function_name,
                'session_id': session_id,
                'action': 'status',
            }
            result = self._make_api_request(
                endpoint=self.endpoints['serverless_tenant_status'],
                data=data
            )
            self.logger.info(f"Successfully retrieved status for serverless function: {function_name}")
            return result
        except Exception as e:
            self.logger.error(f"Failed to get status for serverless function - Function: {function_name}, Error: {str(e)}")
            raise

    def list_serverless_functions(self, user):
        """
        List all serverless functions for a tenant.
        """
        try:
            data = {
                'username': user.username,
            }
            result = self._make_api_request(
                endpoint=self.endpoints['serverless_tenant_status'],
                data=data
            )
            self.logger.info(f"Successfully listed serverless functions for user: {user.username}")
            return result
        except Exception as e:
            self.logger.error(f"Failed to list serverless functions for user: {user.username}, Error: {str(e)}")
            raise
