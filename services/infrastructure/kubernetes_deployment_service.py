"""
Kubernetes Deployment Service Module

This module provides a service layer for managing Kubernetes cluster deployments
through the terminal server API. It handles cluster provisioning, deletion,
status monitoring, and listing with comprehensive error handling and logging.

The service uses a RESTful API to communicate with the terminal server and
maintains authentication state through the Django request context.

Key Features:
------------
1. Kubernetes Cluster Management:
   - Cluster provisioning and deletion
   - Status monitoring
   - Listing clusters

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
    >>> from services.infrastructure.kubernetes_deployment_service import MultiCloudKubernetesDeploymentService
    >>> service = MultiCloudKubernetesDeploymentService(request)
    >>> result = service.deploy_kubernetes_cluster_for_tenant(user, 'my-cluster', ...)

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

class MultiCloudKubernetesDeploymentService:
    """
    Service class for managing Kubernetes cluster deployments through the terminal server.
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
        self.logger.info(f"Initialized KubernetesDeploymentService for user: {self.user.username}")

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

    def deploy_kubernetes_cluster_for_tenant(self, user, cluster_name, node_count, node_type, region, environment, kubernetes_version, company_name, tags=None, create_vpc=True, existing_vpc_id=None, existing_subnet_ids=None, existing_security_group_id=None, session_id=None, cloud_provider=None, resource_type=None):
        """
        Deploy a Kubernetes cluster for a tenant via the terminal server (Go backend).
        """
        try:
            self.logger.info(f"Starting Kubernetes cluster deployment for user: {user.username}, cluster_name: {cluster_name}")
            data = {
                'username': user.username,
                'cluster_name': cluster_name,
                'node_count': node_count,
                'node_type': node_type,
                'region': region,
                'environment': environment,
                'kubernetes_version': kubernetes_version,
                'company_name': company_name,
                'tags': tags or {},
                'create_vpc': create_vpc,
                'existing_vpc_id': existing_vpc_id,
                'existing_subnet_ids': existing_subnet_ids or [],
                'existing_security_group_id': existing_security_group_id,
                'session_id': session_id or str(uuid.uuid4()),
                'cloud_provider': cloud_provider,
                'resource_type': resource_type or 'kubernetes',
            }
            result = self._make_api_request(
                endpoint=self.endpoints['kubernetes_tenant_provision'],
                data=data
            )
            self.logger.info(f"Successfully received response for Kubernetes deployment: {cluster_name}")
            self.logger.debug(f"Kubernetes deployment result: {result}")
            return result
        except Exception as e:
            self.logger.error(f"Failed to deploy Kubernetes cluster - Cluster: {cluster_name}, User: {user.username}, Error: {str(e)}")
            self.logger.error(f"Endpoint: {self.base_url}{self.endpoints['kubernetes_tenant_provision']}")
            raise

    def delete_kubernetes_cluster(self, cluster_details):
        """
        Delete a Kubernetes cluster for a tenant.
        """
        try:
            cluster_name = cluster_details.get('cluster_name')
            session_id = cluster_details.get('session_id')
            data = {
                'cluster_name': cluster_name,
                'session_id': session_id,
                'action': 'delete',
            }
            result = self._make_api_request(
                endpoint=self.endpoints['kubernetes_tenant_action'],
                data=data
            )
            self.logger.info(f"Successfully deleted Kubernetes cluster: {cluster_name}")
            return result
        except Exception as e:
            self.logger.error(f"Failed to delete Kubernetes cluster - Cluster: {cluster_name}, Error: {str(e)}")
            raise

    def get_kubernetes_cluster_status(self, cluster_details):
        """
        Get the status of a Kubernetes cluster for a tenant.
        """
        try:
            cluster_name = cluster_details.get('cluster_name')
            session_id = cluster_details.get('session_id')
            data = {
                'cluster_name': cluster_name,
                'session_id': session_id,
                'action': 'status',
            }
            result = self._make_api_request(
                endpoint=self.endpoints['kubernetes_tenant_status'],
                data=data
            )
            self.logger.info(f"Successfully retrieved status for Kubernetes cluster: {cluster_name}")
            return result
        except Exception as e:
            self.logger.error(f"Failed to get status for Kubernetes cluster - Cluster: {cluster_name}, Error: {str(e)}")
            raise

    def list_kubernetes_clusters(self, user):
        """
        List all Kubernetes clusters for a tenant.
        """
        try:
            data = {
                'username': user.username,
            }
            result = self._make_api_request(
                endpoint=self.endpoints['kubernetes_tenant_status'],
                data=data
            )
            self.logger.info(f"Successfully listed Kubernetes clusters for user: {user.username}")
            return result
        except Exception as e:
            self.logger.error(f"Failed to list Kubernetes clusters for user: {user.username}, Error: {str(e)}")
            raise
