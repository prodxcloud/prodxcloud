"""
AI Agents Deployment Service Module

This module provides a service layer for managing AI agent deployments
through the terminal server API. It handles AI agent provisioning, deletion,
status monitoring, and other AI-related operations with comprehensive error handling and logging.

The service uses a RESTful API to communicate with the terminal server and
maintains authentication state through the Django request context.

Key Features:
------------
1. AI Agent Management:
   - AI agent provisioning and termination
   - Model configuration and optimization
   - Context management
   - Performance monitoring

2. Multi-Provider AI Support:
   - OpenAI GPT models
   - Anthropic Claude models
   - Azure OpenAI Service
   - Google AI Platform
   - AWS Bedrock
   - Local LLM deployments

3. Error Handling:
   - Comprehensive error catching and logging
   - Detailed error messages
   - State tracking for failed operations

4. Logging:
   - Detailed operation logging
   - AI interaction tracking
   - Debug information for troubleshooting

Example:
    To use the deployment service:
    >>> from services.infrastructure.aiagents_deployment_service import MultiCloudAIAgentsDeploymentService
    >>> service = MultiCloudAIAgentsDeploymentService(request)
    >>> result = service.deploy_ai_agent_for_tenant(user, 'my-ai-agent', ...)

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

class MultiCloudAIAgentsDeploymentService:
    """Service for managing multi-cloud AI agent deployments."""

    def __init__(self, request):
        """Initialize the AI agents deployment service with request context."""
        self.request = request
        self.logger = logger

    def deploy_ai_agent_for_tenant(
        self,
        user: User,
        agent_name: str,
        agent_type: str,
        model_provider: str,
        model_name: str,
        model_version: Optional[str],
        capabilities: List[str],
        max_tokens: int,
        temperature: float,
        system_prompt: Optional[str],
        context_window: int,
        deployment_environment: str,
        resource_allocation: Dict[str, Any],
        monitoring_enabled: bool,
        cloud_provider: str,
        session_id: str,
        tags: Dict[str, str]
    ) -> Dict[str, Any]:
        """
        Deploy an AI agent for a tenant.
        
        Args:
            user: Django user object
            agent_name: Name of the AI agent
            agent_type: Type of AI agent (infrastructure_advisor, cost_optimizer, etc.)
            model_provider: AI model provider (openai, anthropic, etc.)
            model_name: Specific model name
            model_version: Model version (optional)
            capabilities: List of agent capabilities
            max_tokens: Maximum tokens per request
            temperature: Model temperature setting
            system_prompt: System prompt for the agent
            context_window: Context window size
            deployment_environment: Deployment environment
            resource_allocation: Resource allocation configuration
            monitoring_enabled: Whether to enable monitoring
            cloud_provider: Target cloud provider
            session_id: Unique session identifier
            tags: Resource tags
            
        Returns:
            Dictionary containing deployment result
        """
        try:
            self.logger.info(f"Starting AI agent deployment for user {user.username}")
            self.logger.info(f"Agent: {agent_name}, Type: {agent_type}, Provider: {model_provider}")

            # Prepare deployment payload
            deployment_payload = {
                'user_id': user.id,
                'username': user.username,
                'agent_name': agent_name,
                'agent_type': agent_type,
                'model_provider': model_provider,
                'model_name': model_name,
                'model_version': model_version,
                'capabilities': capabilities,
                'max_tokens': max_tokens,
                'temperature': temperature,
                'system_prompt': system_prompt,
                'context_window': context_window,
                'deployment_environment': deployment_environment,
                'resource_allocation': resource_allocation,
                'monitoring_enabled': monitoring_enabled,
                'cloud_provider': cloud_provider,
                'session_id': session_id,
                'tags': tags,
                'timestamp': datetime.datetime.now().isoformat()
            }

            # Make API call to terminal server
            endpoint_url = f"{INSTANODE_BOX_URL}{INSTANODE_BOX_ENDPOINTS.get('aiagents_deploy', '/api/v1/aiagents/deploy')}"
            
            response = requests.post(
                endpoint_url,
                json=deployment_payload,
                headers=API_HEADERS,
                timeout=300  # 5 minute timeout
            )

            if response.status_code == 200:
                result = response.json()
                self.logger.info(f"AI agent deployment successful: {agent_name}")
                return {
                    'success': True,
                    'message': f'AI agent {agent_name} deployed successfully',
                    'session_id': session_id,
                    'agent_details': result.get('agent_details', {}),
                    'model_config': result.get('model_config', {}),
                    'endpoints': result.get('endpoints', []),
                    'generated_code': result.get('generated_code', ''),
                    'deployment_info': result.get('deployment_info', {})
                }
            else:
                error_message = f"AI agent deployment failed with status {response.status_code}"
                self.logger.error(error_message)
                return {
                    'success': False,
                    'error': error_message,
                    'session_id': session_id
                }

        except requests.exceptions.RequestException as e:
            error_message = f"Network error during AI agent deployment: {str(e)}"
            self.logger.error(error_message)
            return {
                'success': False,
                'error': error_message,
                'session_id': session_id
            }
        except Exception as e:
            error_message = f"Unexpected error during AI agent deployment: {str(e)}"
            self.logger.error(error_message)
            return {
                'success': False,
                'error': error_message,
                'session_id': session_id
            }

    def delete_ai_agent_for_tenant(
        self,
        user: User,
        agent_name: str,
        session_id: str
    ) -> Dict[str, Any]:
        """
        Delete an AI agent for a tenant.
        
        Args:
            user: Django user object
            agent_name: Name of the AI agent to delete
            session_id: Unique session identifier
            
        Returns:
            Dictionary containing deletion result
        """
        try:
            self.logger.info(f"Starting AI agent deletion for user {user.username}")
            self.logger.info(f"Agent: {agent_name}")

            deletion_payload = {
                'user_id': user.id,
                'username': user.username,
                'agent_name': agent_name,
                'session_id': session_id,
                'timestamp': datetime.datetime.now().isoformat()
            }

            endpoint_url = f"{INSTANODE_BOX_URL}{INSTANODE_BOX_ENDPOINTS.get('aiagents_delete', '/api/v1/aiagents/delete')}"
            
            response = requests.delete(
                endpoint_url,
                json=deletion_payload,
                headers=API_HEADERS,
                timeout=300
            )

            if response.status_code == 200:
                result = response.json()
                self.logger.info(f"AI agent deletion successful: {agent_name}")
                return {
                    'success': True,
                    'message': f'AI agent {agent_name} deleted successfully',
                    'session_id': session_id
                }
            else:
                error_message = f"AI agent deletion failed with status {response.status_code}"
                self.logger.error(error_message)
                return {
                    'success': False,
                    'error': error_message,
                    'session_id': session_id
                }

        except Exception as e:
            error_message = f"Error during AI agent deletion: {str(e)}"
            self.logger.error(error_message)
            return {
                'success': False,
                'error': error_message,
                'session_id': session_id
            }

    def get_ai_agent_status(
        self,
        user: User,
        agent_name: str,
        session_id: str
    ) -> Dict[str, Any]:
        """
        Get the status of an AI agent.
        
        Args:
            user: Django user object
            agent_name: Name of the AI agent
            session_id: Unique session identifier
            
        Returns:
            Dictionary containing agent status
        """
        try:
            status_payload = {
                'user_id': user.id,
                'username': user.username,
                'agent_name': agent_name,
                'session_id': session_id
            }

            endpoint_url = f"{INSTANODE_BOX_URL}{INSTANODE_BOX_ENDPOINTS.get('aiagents_status', '/api/v1/aiagents/status')}"
            
            response = requests.get(
                endpoint_url,
                params=status_payload,
                headers=API_HEADERS,
                timeout=60
            )

            if response.status_code == 200:
                result = response.json()
                return {
                    'success': True,
                    'status': result.get('status', 'unknown'),
                    'details': result.get('details', {}),
                    'session_id': session_id
                }
            else:
                return {
                    'success': False,
                    'error': f"Failed to get AI agent status: {response.status_code}",
                    'session_id': session_id
                }

        except Exception as e:
            return {
                'success': False,
                'error': f"Error getting AI agent status: {str(e)}",
                'session_id': session_id
            }

    def interact_with_ai_agent(
        self,
        user: User,
        agent_name: str,
        message: str,
        context: Dict[str, Any],
        session_id: str
    ) -> Dict[str, Any]:
        """
        Interact with a deployed AI agent.
        
        Args:
            user: Django user object
            agent_name: Name of the AI agent
            message: Message to send to the agent
            context: Additional context for the interaction
            session_id: Unique session identifier
            
        Returns:
            Dictionary containing agent response
        """
        try:
            interaction_payload = {
                'user_id': user.id,
                'username': user.username,
                'agent_name': agent_name,
                'message': message,
                'context': context,
                'session_id': session_id,
                'timestamp': datetime.datetime.now().isoformat()
            }

            endpoint_url = f"{INSTANODE_BOX_URL}{INSTANODE_BOX_ENDPOINTS.get('aiagents_interact', '/api/v1/aiagents/interact')}"
            
            response = requests.post(
                endpoint_url,
                json=interaction_payload,
                headers=API_HEADERS,
                timeout=120
            )

            if response.status_code == 200:
                result = response.json()
                return {
                    'success': True,
                    'response': result.get('response', ''),
                    'metadata': result.get('metadata', {}),
                    'session_id': session_id
                }
            else:
                return {
                    'success': False,
                    'error': f"Failed to interact with AI agent: {response.status_code}",
                    'session_id': session_id
                }

        except Exception as e:
            return {
                'success': False,
                'error': f"Error interacting with AI agent: {str(e)}",
                'session_id': session_id
            }
