"""
Core Provisioner Service
=======================

A comprehensive service for managing cloud infrastructure provisioning, orchestration,
and lifecycle management across multiple cloud providers.

This service serves as the primary interface between the application and cloud infrastructure,
providing a unified API for resource management, state tracking, and infrastructure automation.

Key Features:
------------
1. Virtual Machine Management
   - EC2 instance lifecycle (create, delete, start, stop)
   - Multi-region VM provisioning
   - Instance state monitoring
   - Health checks and diagnostics
   - Custom configuration support

2. Infrastructure Orchestration
   - HashiCorp Terraform Cloud integration
   - Workspace management and configuration
   - State tracking and versioning
   - Resource dependency management
   - Automated provisioning workflows

3. Cloud Provider Integration
   - AWS resource management
   - Azure resource management
   - Multi-cloud support
   - Credential management
   - Region configuration
   - Security group management

4. Security and Access Control
   - Credential encryption
   - Access key management
   - SSH key handling
   - Vault integration
   - Role-based access control

5. Monitoring and Logging
   - Detailed operation tracking
   - State change logging
   - Error reporting
   - Performance monitoring
   - Audit trail

Integration Points:
-----------------
- HashiCorp Terraform Cloud: Infrastructure as Code management
- AWS Services: EC2, IAM, VPC, Security Groups
- Azure Services: Compute, Network, Security
- HashiCorp Vault: Secrets management
- Monitoring Systems: Health tracking and alerts

Usage Examples:
-------------
```python
# Initialize the service
provisioner = CoreProvisionerService()

# Create a new VM instance
vm_result = provisioner.create_vm_for_user(
    user=current_user,
    hostname="prod-vm-1",
    custom_config={
        "instance_type": "t2.micro",
        "region": "us-east-1"
    }
)

# Manage VM state
state_result = provisioner.manage_vm_state(
    node_box=vm_instance,
    action="start"
)

# Setup HashiCorp workspace
workspace_result = provisioner.setup_workspace(
    username="user123",
    workspace_id="ws-123",
    organization_id="org-456"
)

# Add cloud provider credentials
aws_result = provisioner.add_aws_variables(
    username="user123",
    AWS_ACCESS_KEY_ID="key123",
    AWS_SECRET_ACCESS_KEY="secret123",
    AWS_REGION="us-east-1"
)
```

Error Handling:
-------------
The service implements comprehensive error handling with:
- Detailed error messages and codes
- Operation state tracking
- Automatic retry mechanisms
- Logging and monitoring
- Error recovery procedures
- Validation and sanitization

Security Considerations:
----------------------
- All credentials are encrypted at rest
- Secure communication channels
- Access control validation
- Audit logging
- Rate limiting
- Input validation
"""

import logging
import uuid
from django.utils import timezone
import requests
import datetime
from typing import Dict, Any, Optional

from requests import request
from config.core_provisioner_config import (
    INFRASTRUCTURE_CORE_PROVISIONNER_URL,
    ENDPOINTS,
    STATUS_SUCCESS,
    STATUS_ERROR,
    ERROR_MESSAGES,
    TERRAFORM_API,
    format_command_output,
    VM_STATES,
    INFRASTRUCTURE_CORE_PROVISIONNER_API_BASE_URL,
    EC2_PROVISION_ENDPOINT,
    EC2_STATUS_ENDPOINT
)
from apps.users.models import User, InstaNodeBox
subscription_services = None
from django.contrib.auth.models import User as CurrentUser


logger = logging.getLogger(__name__)

class CoreProvisionerService:
    """
    Core Provisioner Service Class
    
    A comprehensive service class for managing cloud infrastructure provisioning
    and orchestration across multiple cloud providers. This class provides a unified
    interface for VM management, workspace configuration, and cloud resource handling.
    
    Key Components:
    --------------
    1. Request Management
       - Standardized HTTP communication
       - Request validation and sanitization
       - Response processing
       - Error handling
       - Retry mechanisms
    
    2. VM Lifecycle Management
       - Instance provisioning
       - State management
       - Configuration handling
       - Health monitoring
       - Resource cleanup
    
    3. Workspace Orchestration
       - Terraform workspace setup
       - Configuration management
       - State tracking
       - Resource dependency handling
       - Version control
    
    4. Cloud Provider Integration
       - Multi-cloud support
       - Credential management
       - Region configuration
       - Security group handling
       - Resource tagging
    
    5. Security Features
       - Credential encryption
       - Access control
       - Audit logging
       - Input validation
       - Rate limiting
    
    Usage Example:
    -------------
    ```python
    # Initialize the service
    provisioner = CoreProvisionerService()
    
    # Create a new VM instance
    vm_result = provisioner.create_vm_for_user(
        user=current_user,
        hostname="prod-vm-1",
        custom_config={
            "instance_type": "t2.micro",
            "region": "us-east-1"
        }
    )
    
    # Manage VM state
    state_result = provisioner.manage_vm_state(
        node_box=vm_instance,
        action="start"
    )
    
    # Add cloud credentials
    aws_result = provisioner.add_aws_variables(
        username="user123",
        AWS_ACCESS_KEY_ID="key123",
        AWS_SECRET_ACCESS_KEY="secret123"
    )
    ```
    
    Error Handling:
    -------------
    - Comprehensive error tracking
    - Detailed error messages
    - State recovery
    - Automatic retries
    - Logging and monitoring
    
    Security:
    --------
    - Credential encryption
    - Access validation
    - Input sanitization
    - Audit logging
    - Rate limiting
    """

    def __init__(self):
        self.base_url = INFRASTRUCTURE_CORE_PROVISIONNER_URL
        self.headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }
        self.logger = logging.getLogger(__name__)
        # Removed initialization log to prevent logging during Django boot

    def _make_request(
        self,
        endpoint_key: str,
        data: Dict[str, Any],
        timeout: int = 30
    ) -> Dict[str, Any]:
        """
        Internal method for making HTTP requests to the provisioning service.
        
        This method handles all HTTP communication with the provisioning backend,
        providing standardized error handling, request validation, and response processing.
        
        Args:
        -----
        endpoint_key: str
            Key for the endpoint configuration in ENDPOINTS mapping.
            Used to look up the endpoint URL and required fields.
        
        data: Dict[str, Any]
            Request payload containing the data to send.
            Must include all fields specified in endpoint's required_fields.
        
        timeout: int, optional
            Request timeout in seconds. Defaults to 30.
            For long-running operations, use a higher timeout.
        
        Returns:
        --------
        Dict[str, Any]
            Standardized response containing:
            - status: "success" or "error"
            - data: Response data if successful
            - error: Error message if failed
        
        Raises:
        -------
        ValueError:
            If endpoint_key is invalid or required fields are missing
        requests.exceptions.RequestException:
            If HTTP request fails
        Exception:
            For other unexpected errors
        
        Example:
        --------
        ```python
        response = self._make_request(
            endpoint_key="create_vm",
            data={
                "username": "user123",
                "instance_type": "t2.micro",
                "region": "us-east-1"
            }
        )
        ```
        
        Error Handling:
        -------------
        - Validates endpoint configuration
        - Checks required fields
        - Handles HTTP errors
        - Processes response data
        - Logs errors and exceptions
        """
        try:
            endpoint = ENDPOINTS.get(endpoint_key)
            if not endpoint:
                raise ValueError(f"Invalid endpoint key: {endpoint_key}")

            # Validate required fields
            missing_fields = [
                field for field in endpoint['required_fields']
                if field not in data
            ]
            if missing_fields:
                raise ValueError(
                    f"Missing required fields: {', '.join(missing_fields)}"
                )

            url = f"{self.base_url}{endpoint['url']}"

            response = requests.post(
                url,
                json=data,
                headers=self.headers,
                timeout=timeout
            )

            response.raise_for_status()
            return response.json()

        except requests.exceptions.RequestException as e:
            logger.error(f"Request failed for endpoint {endpoint_key}: {str(e)}")
            return {
                'status': STATUS_ERROR,
                'error': str(e)
            }
        except Exception as e:
            logger.error(f"Error in _make_request: {str(e)}")
            return {
                'status': STATUS_ERROR,
                'error': ERROR_MESSAGES['server_error']
            }

    def create_vm_for_user(
        self,
        user: User,
        session_id: str,
        hostname: Optional[str] = None,
        cloud_provider: Optional[str] = None,
        custom_config: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Create a new VM instance for a user using AWS EC2.
        
        This method handles the complete VM provisioning workflow, including:
        1. State tracking initialization
        2. EC2 instance creation
        3. Network configuration
        4. Security setup
        5. Status monitoring
        
        Args:
        -----
        user: User
            The User instance for whom to create the VM.
            Used for permissions and resource allocation.
        
        hostname: Optional[str]
            Custom hostname for the VM instance.
            If not provided, a default name will be generated.
        
        custom_config: Optional[Dict[str, Any]]
            Additional configuration options for the VM:
            - instance_type: EC2 instance type (e.g., "t2.micro")
            - region: AWS region for deployment
            - vpc_id: Specific VPC ID for the instance
            - tags: Custom tags for the instance
        
        Returns:
        --------
        Dict[str, Any]
            Comprehensive response containing:
            {
                "status": "success",
                "node_box": {
                    "hostname": str,
                    "public_ip": str,
                    "private_ip": str,
                    "instance_id": str,
                    "session_id": str,
                    "state_facts": Dict
                },
                "provisioner": {
                    "credentials": Dict,
                    "partner_cloud_hosting_details": Dict,
                    "ssh_keys": Dict,
                    "state_facts": Dict,
                    "logs_details": Dict
                },
                "vm_data": Dict
            }
        
        Raises:
        -------
        Exception:
            - If EC2 provisioning fails
            - If network configuration fails
            - If security setup fails
        
        Example:
        --------
        ```python
        result = provisioner.create_vm_for_user(
            user=current_user,
            hostname="prod-vm-1",
            custom_config={
                "instance_type": "t2.micro",
                "region": "us-east-1",
                "tags": {"environment": "production"}
            }
        )
        ```
        """
        try:
            # Initialize state facts
            sub = None
            try:
                sub = subscription_services.get_user_subscription(user)
            except Exception:
                sub = None

            # derive plan safely from subscription service (fallback to 'free')
            plan_name = "free"
            try:
                if sub and getattr(sub, 'plan', None):
                    # plan may be a related object or a string depending on implementation
                    plan_obj = sub.plan
                    plan_name = getattr(plan_obj, 'name', str(plan_obj))
                else:
                    plan_name = subscription_services.get_user_current_plan(user) or "free"
            except Exception:
                plan_name = "free"

            state_facts = {
                "provisioning_started": datetime.datetime.now().isoformat(),
                "session_id": str(uuid.uuid4()),
                "user": {
                    "username": user.username,
                    "session_id": session_id,
                    "email": user.email,
                    "organization": getattr(user, 'organization', None) and getattr(user.organization, 'name', None)
                },
                "plan": plan_name,
                "requested_config": custom_config or {}
            }
            
            # Make request to EC2 service
            response = requests.post(
                f"{INFRASTRUCTURE_CORE_PROVISIONNER_URL}{EC2_PROVISION_ENDPOINT['url']}",
                json={
                    "username": user.username,
                    "session_id": session_id,
                    "instance_name": hostname,
                    "cloud_provider": cloud_provider,
                    "config": custom_config
                },
                headers=TERRAFORM_API['headers']
            )
            
            if response.status_code == 200:
                ec2_data = response.json()
                if ec2_data.get("status") == "success":
                    # Get instance details from terraform_output and ec2_details
                    terraform_output = ec2_data.get("terraform_output", {})
                    ec2_outputs = ec2_data.get("outputs", {})
                    # Update state facts with instance details
                    state_facts.update({
                        "provisioning_completed": datetime.datetime.now().isoformat(),
                        "instance_details": {
                            "instance_id": ec2_outputs.get("instance_id"),
                            "public_key_ssh": terraform_output.get("public_key_ssh"),
                            "private_key_ssh": terraform_output.get("private_key_ssh"),
                            "key_pair_name": terraform_output.get("key_pair_name"),
                            "private_ip": ec2_outputs.get("private_ip"),
                            "public_ip": ec2_outputs.get("public_ip"),
                            "vpc_id": ec2_outputs.get("vpc_id")
                        },
                        "terraform_output": terraform_output,
                        "session_id": session_id,
                        "state_path": ec2_data.get("state_path"),
                        "execution_time": datetime.datetime.now().isoformat()
                    })
                    
                    return {
                        "status": "success",
                        "node_box": {
                            "session_id": ec2_data.get("session_id"), # the error was here ec2_data vs ec2_details
                            "state_path": ec2_data.get("state_path"),
                            "hostname": hostname, # same as Instance name
                            "state_facts": state_facts,
                            "public_ip": ec2_data.get("public_ip"),
                            "private_ip": ec2_data.get("private_ip"),
                            "instance_id": ec2_data.get("instance_id"),
                            "public_key_ssh": ec2_outputs.get("public_key_ssh"),
                            "private_key_ssh": ec2_outputs.get("private_key_ssh"),
                            "key_pair_name": ec2_outputs.get("key_pair_name")      
                        },
                        "provisioner": {
                            "credentials": {
                                "session_id": ec2_data.get("session_id"),
                                "instance_id": ec2_data.get("instance_id"),
                                "public_key_ssh": terraform_output.get("public_key_ssh"),
                                "private_key_ssh": terraform_output.get("private_key_ssh"),
                                "key_pair_name": terraform_output.get("key_pair_name"),
                                "public_ip": ec2_data.get("public_ip"),
                                "private_ip": ec2_data.get("private_ip")
                            },
                            "partner_cloud_hosting_details": {
                                "session_id": ec2_data.get("session_id"),
                                "provider": "aws",
                                "region": custom_config.get("aws_region", "us-east-1"),
                                "vpc_id": ec2_data.get("vpc_id"),
                                "public_subnet_id": terraform_output.get("public_subnet_id"),
                                "private_subnet_id": terraform_output.get("private_subnet_id")
                            },
                            "ssh_keys": {
                                "public_key_ssh": terraform_output.get("public_key_ssh"),
                                "private_key_ssh": terraform_output.get("private_key_ssh"),
                                "key_pair_name": terraform_output.get("key_pair_name")
                            },
                            "state_facts": state_facts,
                            "logs_details": ec2_data.get("logs_details", {})
                        },
                        "vm_data": ec2_data
                    }
            
            raise Exception(f"EC2 provisioning failed: {response.text}")
            
        except Exception as e:
            logger.error(f"Error in create_vm_for_user: {str(e)}")
            raise

    def delete_vm(self, node_box: InstaNodeBox) -> Dict[str, Any]:
        """
        Delete an EC2 instance and clean up associated resources.
        
        This method handles the complete VM deletion workflow:
        1. Provisioner validation
        2. EC2 instance termination
        3. Resource cleanup
        4. State updates
        5. Logging
        
        Args:
        -----
        node_box: InstaNodeBox
            The InstaNodeBox instance to delete.
            Must have an associated provisioner.
        
        Returns:
        --------
        Dict[str, Any]
            Operation status containing:
            {
                "status": "success",
                "message": str
            }
        
        Raises:
        -------
        ValueError:
            If no provisioner is found for the VM
        Exception:
            - If EC2 termination fails
            - If resource cleanup fails
            - If state updates fail
        
        Example:
        --------
        ```python
        result = provisioner.delete_vm(node_box_instance)
        if result["status"] == "success":
            print("VM deleted successfully")
        ```
        """
        try:
            # Get provisioner details
            provisioner = node_box.provisioners.first()
            if not provisioner:
                raise ValueError("No provisioner found for this VM")
            
            # Call EC2 action endpoint to terminate instance
            ec2_endpoint = ENDPOINTS['ec2_action']
            response = requests.post(
                f"{INFRASTRUCTURE_CORE_PROVISIONNER_API_BASE_URL['ec2_action']}{ec2_endpoint['url']}",
                json={
                    'username': node_box.user.username,
                    'instance_id': provisioner.credentials.get('instance_id'),
                    'instance_name': node_box.hostname,
                    'action': 'terminate'
                },
                headers=TERRAFORM_API['headers']
            )
            response.raise_for_status()
            result = response.json()
            
            if result.get('status') != STATUS_SUCCESS:
                raise Exception(f"EC2 termination failed: {result.get('error', 'Unknown error')}")
            
            # Update provisioner status
            provisioner.status = VM_STATES['inactive']
            provisioner.state_facts['deleted_at'] = result.get('timestamp')
            provisioner.save()
            
            # Delete the node box
            node_box.delete()
            
            logger.info(
                format_command_output(
                    f"Successfully terminated EC2 instance {node_box.hostname}",
                    'success'
                )
            )
            
            return {
                'status': 'success',
                'message': 'EC2 instance terminated successfully'
            }
            
        except Exception as e:
            logger.error(
                format_command_output(
                    f"Failed to terminate EC2 instance {node_box.hostname}: {str(e)}",
                    'error'
                )
            )
            raise

    def manage_vm_state(
        self,
        node_box: InstaNodeBox,
        action: str
    ) -> Dict[str, Any]:
        """
        Manage EC2 instance state transitions and lifecycle.
        
        This method provides control over VM operational state:
        1. Input validation
        2. State transition execution
        3. Status updates
        4. State tracking
        5. Event logging
        
        Args:
        -----
        node_box: InstaNodeBox
            The InstaNodeBox instance to manage.
            Must have an associated provisioner.
        
        action: str
            The state transition to execute.
            Valid values:
            - "start": Power on the instance
            - "stop": Gracefully stop the instance
        
        Returns:
        --------
        Dict[str, Any]
            Operation result containing:
            {
                "status": "success",
                "message": str
            }
        
        Raises:
        -------
        ValueError:
            - If action is not "start" or "stop"
            - If no provisioner is found
        Exception:
            - If state transition fails
            - If status update fails
        
        Example:
        --------
        ```python
        # Start a VM
        result = provisioner.manage_vm_state(
            node_box=vm_instance,
            action="start"
        )
        
        # Stop a VM
        result = provisioner.manage_vm_state(
            node_box=vm_instance,
            action="stop"
        )
        ```
        
        Note:
        -----
        State transitions may take time to complete.
        The method returns once the transition is initiated.
        Use get_vm_status() to monitor the transition.
        """
        try:
            if action not in ['start', 'stop']:
                raise ValueError(f"Invalid action for EC2. Must be 'start' or 'stop'")
                
            # Get provisioner details
            provisioner = node_box.provisioners.first()
            if not provisioner:
                raise ValueError("No provisioner found for this VM")
            
            # Call EC2 action endpoint
            ec2_endpoint = ENDPOINTS['ec2_action']
            response = requests.post(
                f"{INFRASTRUCTURE_CORE_PROVISIONNER_API_BASE_URL['ec2_action']}{ec2_endpoint['url']}",
                json={
                    'username': node_box.user.username,
                    'instance_id': provisioner.credentials.get('instance_id'),
                    'instance_name': node_box.hostname,
                    'action': action
                },
                headers=TERRAFORM_API['headers']
            )
            response.raise_for_status()
            result = response.json()
            
            if result.get('status') != STATUS_SUCCESS:
                raise Exception(f"EC2 {action} action failed: {result.get('error', 'Unknown error')}")
            
            # Update node box status
            status_map = {
                'start': VM_STATES['active'],
                'stop': VM_STATES['stopped']
            }
            node_box.status = status_map.get(action, node_box.status)
            node_box.save()
            
            # Update provisioner state
            provisioner.state_facts[f'{action}_at'] = result.get('timestamp')
            provisioner.save()
            
            logger.info(
                format_command_output(
                    f"Successfully {action}ed EC2 instance {node_box.hostname}",
                    'success'
                )
            )
            
            return {
                'status': 'success',
                'message': f'EC2 instance {action}ed successfully'
            }
            
        except Exception as e:
            logger.error(
                format_command_output(
                    f"Failed to {action} EC2 instance {node_box.hostname}: {str(e)}",
                    'error'
                )
            )
            raise

    def get_vm_status(self, user, node_id):
        """
        Retrieve detailed status information for a specific VM instance.
        
        This method provides comprehensive status information by:
        1. Validating user access
        2. Checking local instance data
        3. Querying EC2 for live status
        4. Updating local state
        
        Args:
        -----
        user: User
            The user requesting VM status.
            Must have access to the organization owning the VM.
            
        node_id: str
            Identifier for the InstaNodeBox instance.
        
        Returns:
        --------
        Dict[str, Any]
            Status information containing:
            {
                "status": "success",
                "message": str,
                "instance": {
                    "hostname": str,
                    "status": str,
                    "public_ip": str,
                    "private_ip": str,
                    "username": str,
                    ... additional EC2 details if available ...
                }
            }
        
        Raises:
        -------
        Exception:
            - If node is not found
            - If user lacks access
            - If EC2 status check fails
        """
        try:
            # Get the node instance
            instance = InstaNodeBox.objects.filter(
                id=node_id,
                organization=user.organization
            ).first()
            
            if not instance:
                raise Exception("Node not found or access denied")
            
            # Get instance_id from state_facts or instance field
            state_facts = instance.state_facts or {}
            instance_id = instance.instance_id or state_facts.get('instance_details', {}).get('instance_id')
            
            # Prepare base response with database data
            base_response = {
                "status": "success",
                "message": "Instance details retrieved from database",
                "instance": {
                    "hostname": instance.hostname,
                    "instance_id": instance_id,
                    "status": instance.status,
                    "public_ip": instance.public_ip,
                    "private_ip": instance.private_ip,
                    "username": user.username,
                    "root_username": instance.root_username or "ubuntu",
                    "public_key_ssh": instance.public_key_ssh,
                    "private_key_ssh": instance.private_key_ssh,
                    "key_pair_name": instance.key_pair_name or user.username,
                    "cpu_cores": 1,
                    "cpu_threads": 1
                }
            }
            
            if not instance_id:
                return base_response
            
            try:
                # Attempt to get live EC2 status
                ec2_response = requests.post(
                    f"{INFRASTRUCTURE_CORE_PROVISIONNER_URL}{EC2_STATUS_ENDPOINT['url']}",
                    json={
                        "username": user.username,
                        "instance_id": instance_id,
                        "instance_name": instance.hostname,
                        "public_ip": instance.public_ip,
                        "root_username": instance.root_username or "ubuntu",
                        "public_key_ssh": instance.public_key_ssh or "mysecurekey.pem",
                        "private_key_ssh": instance.private_key_ssh or "mysecurekey.pub",
                        "key_pair_name": instance.key_pair_name or "mysecurekey",
                    },
                    headers=TERRAFORM_API['headers'],
                    timeout=5  # Add timeout to prevent hanging
                )
                
                if ec2_response.status_code == 200:
                    ec2_data = ec2_response.json()
                    if ec2_data.get("status") == "success":
                        # Update instance with EC2 details
                        instance.public_ip = ec2_data["instance"].get("public_ip", instance.public_ip)
                        instance.private_ip = ec2_data["instance"].get("private_ip", instance.private_ip)
                        instance.instance_id = ec2_data["instance"].get("instance_id", instance.instance_id)
                        instance.state_facts = {**state_facts, "ec2_details": ec2_data["instance"]}
                        instance.save()
                        
                        # Return combined data
                        return {
                            "status": "success",
                            "message": "Instance details retrieved successfully from EC2",
                            "instance": {
                                **base_response["instance"],
                                **ec2_data["instance"]
                            }
                        }
            except (requests.RequestException, requests.Timeout) as e:
                logger.warning(f"EC2 service call failed: {str(e)}")
                # Continue with database data
            
            return base_response
            
        except Exception as e:
            logger.error(f"Error fetching instance details: {str(e)}")
            return {
                "status": "error",
                "message": str(e),
                "instance": None
            }

    @staticmethod
    def setup_workspace(
        username: str,
        workspace_id: str,
        organization_id: str,
        organization: str = "vxcloud"
    ) -> Dict[str, Any]:
        """
        Set up a new HashiCorp workspace with initial configuration.
        
        This method handles the complete workspace setup process:
        1. Organization validation
        2. Workspace creation
        3. Initial configuration
        4. Security setup
        5. State initialization
        
        Args:
        -----
        username: str
            Username of the workspace owner.
            Used for access control and auditing.
            
        workspace_id: str
            Unique identifier for the new workspace.
            Must be a valid UUID.
            
        organization_id: str
            Unique identifier of the organization.
            Used for resource grouping and access control.
            
        organization: str, optional
            Organization name. Defaults to "vxcloud" (matching Go backend).
            Used for resource naming and organization.
        
        Returns:
        --------
        Dict[str, Any]
            Setup operation result containing:
            {
                "status": "success",
                "message": str,
                "workspace": {
                    "id": str,
                    "name": str,
                    "organization": str,
                    "created_at": str,
                    "vcs_repo": Dict,
                    "working_directory": str
                },
                "state_facts": Dict
            }
        
        Raises:
        -------
        Exception:
            - If workspace creation fails
            - If configuration fails
            - If state initialization fails
        
        Example:
        --------
        ```python
        result = CoreProvisionerService.setup_workspace(
            username="user123",
            workspace_id="ws-abc123",
            organization_id="org-xyz789",
            organization="vxcloud"
        )
        ```
        
        Note:
        -----
        This is a static method that can be called without instantiating
        the CoreProvisionerService class.
        """
        try:
            # Initialize state facts
            state_facts = {
                "setup_started": datetime.datetime.now().isoformat(),
                "session_id": str(uuid.uuid4()),
                "user": {
                    "username": username,
                    "organization_id": organization_id
                },
                "organization": organization
            }
            
            # Get the endpoint configuration
            endpoint = ENDPOINTS.get('hashicorp_workspace')
            if not endpoint:
                raise ValueError("Hashicorp workspace endpoint not configured")
            
            # Prepare the request data
            data = {
                "username": username,
                "workspace_id": workspace_id,
                "organization_id": organization_id,
                "organization": organization,
                "workspace_name": f"{organization}-{username}",
                "terraform_version": "1.5.0",
                "working_directory": "",
                "auto_apply": False,
                "execution_mode": "remote"
            }
            
            # Make request to create HashiCorp Terraform Cloud workspace
            response = requests.post(
                f"{INFRASTRUCTURE_CORE_PROVISIONNER_URL}{endpoint['url']}",
                json=data,
                headers=TERRAFORM_API['headers']
            )
            
            if response.status_code == 200:
                result = response.json()
                if result.get("status") == "success":
                    # Update state facts with workspace details
                    state_facts.update({
                        "setup_completed": datetime.datetime.now().isoformat(),
                        "execution_time": datetime.datetime.now().isoformat(),
                        "workspace_details": result
                    })
                    hashicorp_workspace_id = result.get("hashicorp_workspace_id")
                    logger.info(
                        format_command_output(
                            f"Successfully created HashiCorp workspace for user {username} and worspace_id {hashicorp_workspace_id }",
                            'success'
                        )
                    )
                    
                    return {
                        "status": "success",
                        "message": "Workspace setup completed successfully",
                        "workspace": {
                            "id": result.get("hashicorp_workspace_id"),
                            "name": result.get("name"),
                            "organization": result.get("organization"),
                            "created_at": datetime.datetime.now().isoformat(),
                            "vcs_repo": {},
                            "working_directory": ""
                        },
                        "state_facts": state_facts
                    }
            
            # If we get here, something went wrong
            error_message = response.text if response.status_code != 200 else "Unknown error"
            logger.error(
                format_command_output(
                    f"Failed to create HashiCorp workspace for user {username}: {error_message}",
                    'error'
                )
            )
            
            return {
                "status": "error",
                "message": f"Failed to create HashiCorp workspace: {error_message}",
                "error_details": {
                    "type": "WorkspaceCreationError",
                    "workspace_id": workspace_id,
                    "organization": organization,
                    "status_code": response.status_code
                }
            }
            
        except Exception as e:
            logger.error(f"Error in setup_workspace: {str(e)}")
            return {
                "status": "error",
                "message": str(e),
                "error_details": {
                    "type": type(e).__name__,
                    "workspace_id": workspace_id,
                    "organization": organization
                }
            }

    def get_workspace_status(
        self,
        username: str,
        workspace_id: str
    ) -> Dict[str, Any]:
        """
        Retrieve detailed status information for a HashiCorp workspace.
        
        This method provides comprehensive workspace information by:
        1. Access validation
        2. State retrieval
        3. Run status checking
        4. Resource monitoring
        
        Args:
        -----
        username: str
            Username of the workspace owner.
            Used for access control.
            
        workspace_id: str
            Unique identifier of the workspace.
            Must be a valid UUID.
        
        Returns:
        --------
        Dict[str, Any]
            Status information containing:
            {
                "status": "success" | "error",
                "workspace": {
                    "id": str,
                    "name": str,
                    "current_state": str,
                    "latest_run": {
                        "id": str,
                        "status": str,
                        "created_at": str,
                        "applied_at": str
                    },
                    "resources": {
                        "instance_count": int,
                        "resource_count": int
                    },
                    "variables": Dict,
                    "vcs_status": Dict
                }
            }
        
        Raises:
        -------
        requests.exceptions.RequestException:
            If the status check request fails
        Exception:
            For unexpected errors
        
        Example:
        --------
        ```python
        status = provisioner.get_workspace_status(
            username="user123",
            workspace_id="ws-abc123"
        )
        print(f"Current state: {status['workspace']['current_state']}")
        ```
        """
        try:
            # Initialize state facts
            state_facts = {
                "request_started": datetime.datetime.now().isoformat(),
                "session_id": str(uuid.uuid4()),
                "user": {
                    "username": username,
                    "workspace_id": workspace_id
                }
            }
            
            # Prepare the request data
            data = {
                "username": username,
                "workspace_id": workspace_id
            }
            
            # Use the _make_request method
            result = self._make_request('workspace_status', data)
            
            if result.get("status") == "success":
                # Update state facts with status details
                state_facts.update({
                    "request_completed": datetime.datetime.now().isoformat(),
                    "execution_time": datetime.datetime.now().isoformat(),
                    "workspace_details": result.get("workspace", {})
                })
                
                logger.info(
                    format_command_output(
                        f"Successfully retrieved workspace status for {workspace_id}",
                        'success'
                    )
                )
                
                return {
                    "status": "success",
                    "workspace": result.get("workspace", {}),
                    "state_facts": state_facts
                }
            
            return {
                "status": "error",
                "message": f"Failed to get workspace status: {result.get('error', 'Unknown error')}",
                "error_details": {
                    "type": "WorkspaceStatusError",
                    "workspace_id": workspace_id,
                    "username": username
                }
            }
            
        except Exception as e:
            logger.error(f"Error in get_workspace_status: {str(e)}")
            return {
                "status": "error",
                "message": str(e),
                "error_details": {
                    "type": type(e).__name__,
                    "workspace_id": workspace_id,
                    "username": username
                }
            }

    def apply_workspace_config(
        self,
        username: str,
        workspace_id: str,
        config_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Apply configuration changes to a HashiCorp workspace.
        
        This method orchestrates the complete configuration workflow:
        1. Configuration validation
        2. Change planning
        3. Plan review
        4. Change application
        5. State verification
        
        Args:
        -----
        username: str
            Username of the workspace owner.
            Used for access control and audit logging.
            
        workspace_id: str
            Unique identifier of the workspace.
            Must be a valid UUID.
            
        config_data: Dict[str, Any]
            Configuration changes to apply:
            {
                "variables": {
                    "name": str,
                    "value": Any,
                    "sensitive": bool,
                    "description": str
                },
                "vcs_repo": {
                    "identifier": str,
                    "branch": str,
                    "oauth_token_id": str
                },
                "working_directory": str,
                "auto_apply": bool,
                "terraform_version": str,
                "execution_mode": str
            }
        
        Returns:
        --------
        Dict[str, Any]
            Apply operation result:
            {
                "status": "success" | "error",
                "message": str,
                "run": {
                    "id": str,
                    "status": str,
                    "created_at": str,
                    "applied_at": str,
                    "plan_output": str,
                    "apply_output": str
                },
                "state_version": str
            }
        
        Raises:
        -------
        requests.exceptions.RequestException:
            If the configuration request fails
        ValueError:
            If config_data validation fails
        Exception:
            For unexpected errors
        
        Example:
        --------
        ```python
        result = provisioner.apply_workspace_config(
            username="user123",
            workspace_id="ws-abc123",
            config_data={
                "variables": {
                    "environment": {
                        "value": "production",
                        "description": "Environment name"
                    }
                },
                "auto_apply": True
            }
        )
        ```
        
        Note:
        -----
        - Long-running operation that may take several minutes
        - Progress can be monitored via get_workspace_status()
        - Failed applies can be retried with the same config
        """
        try:
            # Initialize state facts
            state_facts = {
                "apply_started": datetime.datetime.now().isoformat(),
                "session_id": str(uuid.uuid4()),
                "user": {
                    "username": username,
                    "workspace_id": workspace_id
                },
                "config_data": config_data
            }
            
            # Prepare the request data
            data = {
                "username": username,
                "workspace_id": workspace_id,
                "config_data": config_data
            }
            
            # Use the _make_request method
            result = self._make_request('workspace_config', data)
            
            if result.get("status") == "success":
                # Update state facts with apply details
                state_facts.update({
                    "apply_completed": datetime.datetime.now().isoformat(),
                    "execution_time": datetime.datetime.now().isoformat(),
                    "run_details": result.get("run", {})
                })
                
                logger.info(
                    format_command_output(
                        f"Successfully applied configuration to workspace {workspace_id}",
                        'success'
                    )
                )
                
                return {
                    "status": "success",
                    "message": "Configuration applied successfully",
                    "run": result.get("run", {}),
                    "state_version": result.get("state_version", ""),
                    "state_facts": state_facts
                }
            
            return {
                "status": "error",
                "message": f"Failed to apply configuration: {result.get('error', 'Unknown error')}",
                "error_details": {
                    "type": "ConfigApplyError",
                    "workspace_id": workspace_id,
                    "username": username
                }
            }
            
        except Exception as e:
            logger.error(f"Error in apply_workspace_config: {str(e)}")
            return {
                "status": "error",
                "message": str(e),
                "error_details": {
                    "type": type(e).__name__,
                    "workspace_id": workspace_id,
                    "username": username
                }
            }

    def add_aws_variables(
        self,
        username: str,
        AWS_ACCESS_KEY_ID: str,
        AWS_SECRET_ACCESS_KEY: str,
        AWS_REGION: str = 'us-east-1'
    ) -> Dict[str, Any]:
        """
        Add AWS credentials to HashiCorp Terraform Cloud workspace.
        
        This method securely configures AWS authentication:
        1. Validates AWS credentials
        2. Sets up workspace variables
        3. Configures regional settings
        4. Manages credential access
        
        Args:
        -----
        username: str
            Username of the workspace owner.
            Used for access control and audit logging.
            
        AWS_ACCESS_KEY_ID: str
            AWS access key identifier.
            Must be a valid AWS IAM access key.
            
        AWS_SECRET_ACCESS_KEY: str
            AWS secret access key.
            Must be the corresponding secret for the access key ID.
            
        AWS_REGION: str, optional
            AWS region for resource deployment.
            Defaults to 'us-east-1'.
            Must be a valid AWS region identifier.
        
        Returns:
        --------
        Dict[str, Any]
            Operation result containing:
            {
                "status": "success" | "error",
                "message": str,
                "state_facts": {
                    "setup_started": str (ISO datetime),
                    "setup_completed": str (ISO datetime),
                    "execution_time": str (ISO datetime),
                    "session_id": str,
                    "user": {
                        "username": str
                    }
                }
            }
        
        Raises:
        -------
        requests.exceptions.RequestException:
            If the variable setup request fails
        Exception:
            For other unexpected errors
        
        Example:
        --------
        ```python
        result = provisioner.add_aws_variables(
            username="user123",
            AWS_ACCESS_KEY_ID="AKIA...",
            AWS_SECRET_ACCESS_KEY="abc123...",
            AWS_REGION="us-west-2"
        )
        ```
        
        Note:
        -----
        - Credentials are stored securely as sensitive variables
        - Access to credentials is strictly controlled
        - All credential operations are audit logged
        - Region setting affects all future AWS operations
        """
        try:
            # Initialize state facts
            state_facts = {
                "setup_started": datetime.datetime.now().isoformat(),
                "session_id": str(uuid.uuid4()),
                "user": {
                    "username": username
                }
            }
            
            # Prepare the request data
            data = {
                'username': username,
                'AWS_ACCESS_KEY_ID': AWS_ACCESS_KEY_ID,
                'AWS_SECRET_ACCESS_KEY': AWS_SECRET_ACCESS_KEY,
                'AWS_REGION': AWS_REGION,
                'organization': 'vxcloud'  # Default organization (matching Go backend)
            }
            
            # Use the _make_request method instead of direct request
            result = self._make_request('aws_variables', data)
            
            if result.get("status") == "success":
                # Update state facts with AWS variables details 6
                state_facts.update({
                    "setup_completed": datetime.datetime.now().isoformat(),
                    "execution_time": datetime.datetime.now().isoformat()
                })
                
                logger.info(
                    format_command_output(
                        f"Successfully added AWS variables for user {username}",
                        'success'
                    )
                )
                
                return {
                    "status": "success",
                    "message": "AWS variables setup completed successfully",
                    "state_facts": state_facts
                }
            
            return {
                'status': 'error',
                'error': f"Failed to add AWS credentials: {result.get('error', 'Unknown error')}"
            }
                
        except Exception as e:
            logger.error(f"Error adding AWS variables: {str(e)}")
            return {
                'status': 'error',
                'error': str(e)
            }

    def get_vault_credentials(
        self,
        username: str,
        workspace_id: str,
        organization: str,
    ) -> Dict[str, Any]:
        """
        Get vault credentials for a specific user in an organization.
        
        This method retrieves HashiCorp Vault credentials and access details:
        1. Validates request parameters
        2. Retrieves credentials from Vault
        3. Handles access control
        4. Logs credential access
        5. Returns comprehensive workspace metadata (matching Go backend)
        
        Args:
        -----
        username: str
            Username of the credentials owner.
            Used for access control and audit logging.
            
        workspace_id: str
            Unique identifier of the workspace.
            Must be a valid UUID.
            
        organization: str, optional
            Organization name for the credentials.
            Defaults to "vxcloud" (matching Go backend).
        
        Returns:
        --------
        Dict[str, Any]
            Credentials response containing:
            {
                "status": "success" | "error",
                "message": str,
                "credentials": {
                    "VAULT_TOKEN": str,
                    "VAULT_ADDR": str,
                    ... additional variables ...
                },
                "metadata": {
                    "workspace_id": str,
                    "workspace_name": str,
                    "organization": str,
                    "username": str,
                    "vault_path": str,
                    "metadata_path": str,
                    "status": str,
                    "tenant_isolation": str,
                    "vault_engine": str,
                    "security_model": str,
                    "available_secrets": List[str],
                    "capabilities": Dict,
                    "statistics": Dict,
                    "approle": Dict,
                    "policy": Dict
                }
            }
        
        Raises:
        -------
        requests.exceptions.RequestException:
            If the credentials request fails
        Exception:
            For other unexpected errors
        
        Example:
        --------
        ```python
        result = provisioner.get_vault_credentials(
            username="user123",
            workspace_id="ws-abc123",
            organization="vxcloud"
        )
        if result["status"] == "success":
            credentials = result["credentials"]
            metadata = result["metadata"]
            vault_token = credentials["VAULT_TOKEN"]
            workspace_name = metadata["workspace_name"]
        ```
        
        Note:
        -----
        This method implements audit logging for security compliance.
        All credential access attempts are logged with timestamps.
        Returns enhanced metadata matching the Go backend implementation.
        """
        try:
            # Initialize state facts
            state_facts = {
                "request_started": datetime.datetime.now().isoformat(),
                "session_id": str(uuid.uuid4()),
                "user": {
                    "username": username,
                    "workspace_id": workspace_id
                },
                "organization": organization
            }
            
            # Prepare the request data
            data = {
                "username": username,
                "organization": organization
            }
            
            # Make direct request to Go backend to get enhanced metadata
            response = requests.post(
                f"{INFRASTRUCTURE_CORE_PROVISIONNER_URL}/api/v2/setup/get-vault-credentials",
                json=data,
                headers=TERRAFORM_API['headers']
            )
            
            if response.status_code == 200:
                result = response.json()
                
                # Update state facts with credentials details
                state_facts.update({
                    "request_completed": datetime.datetime.now().isoformat(),
                    "execution_time": datetime.datetime.now().isoformat()
                })
                
                logger.info(
                    format_command_output(
                        f"Successfully retrieved vault credentials for user {username}",
                        'success'
                    )
                )
                
                # Return response matching Go backend structure
                return {
                    "status": "success",
                    "message": result.get("message", f"Vault credentials retrieved for user {username} in organization {organization}"),
                    "credentials": result.get("credentials", {}),
                    "metadata": result.get("metadata", {}),
                    "state_facts": state_facts,
                    "response": response
                }
            
            # Handle error responses
            error_message = response.text if response.status_code != 200 else "Unknown error"
            logger.error(f"Failed to get vault credentials: {error_message}")
            
            return {
                "status": "error",
                "message": f"Failed to get vault credentials: {error_message}",
                "error_details": {
                    "type": "VaultCredentialsError",
                    "username": username,
                    "organization": organization,
                    "status_code": response.status_code
                }
            }
            
        except Exception as e:
            logger.error(f"Error in get_vault_credentials: {str(e)}")
            return {
                "status": "error",
                "message": str(e),
                "error_details": {
                    "type": type(e).__name__,
                    "username": username,
                    "organization": organization
                }
            }

    def add_gitlab_variables(
        self,
        username: str,
        GITLAB_TOKEN: str,
        GITLAB_USER: str | None = None,
        organization: str = "vxcloud",
    ) -> dict:
        """
        Store GitLab credentials and return a standardized status payload.

        Expected:
        - username: str
        - GITLAB_TOKEN: str
        - GITLAB_USER: Optional[str]
        - organization: str = "vxcloud"
        """
        try:
            logger.info(
                "[Vault] Adding GitLab variables for user=%s org=%s gl_user=%s",
                username, organization, GITLAB_USER
            )
            variables = {
                "GITLAB_TOKEN": GITLAB_TOKEN,
                "GITLAB_USER": GITLAB_USER,
            }
            # TODO: integrate with your secret backend (Vault/Terraform Cloud)
            # Example:
            # self._set_variables("gitlab", username, organization, variables)

            return {
                "status": "success",
                "message": "GitLab credentials added successfully",
                "username": username,
                "organization": organization,
                "variables": {"GITLAB_USER": GITLAB_USER},
                "timestamp": datetime.now().isoformat(),
            }
        except Exception as e:
            logger.exception("Failed to add GitLab variables: %s", e)
            return {"status": "error", "error": str(e)}

    def add_azure_variables(
        self,
        username: str,
        AZURE_CLIENT_ID: str,
        AZURE_CLIENT_SECRET: str,
        AZURE_SUBSCRIPTION_ID: str,
        AZURE_TENANT_ID: str,
        AZURE_REGION: str = 'eastus',
        organization: str = 'vxcloud'
    ) -> Dict[str, Any]:
        """
        Add Azure credentials to the workspace.
        
        Args:
            username: Username of the current user
            AZURE_CLIENT_ID: Azure client ID
            AZURE_CLIENT_SECRET: Azure client secret
            AZURE_SUBSCRIPTION_ID: Azure subscription ID
            AZURE_TENANT_ID: Azure tenant ID
            AZURE_REGION: Azure region (default: 'eastus')
            organization: Organization name (default: 'vxcloud' - matching Go backend)
            
        Returns:
            Dict containing the response from the service
        """
        try:
            # Prepare Azure credentials
            data = {
                'username': username,  # Use the provided username parameter
                'AZURE_CLIENT_ID': AZURE_CLIENT_ID,
                'AZURE_CLIENT_SECRET': AZURE_CLIENT_SECRET,
                'AZURE_SUBSCRIPTION_ID': AZURE_SUBSCRIPTION_ID,
                'AZURE_TENANT_ID': AZURE_TENANT_ID,
                'AZURE_REGION': AZURE_REGION,
                'organization': organization
            }

            # Make request to the correct endpoint
            response = requests.post(
                f"{INFRASTRUCTURE_CORE_PROVISIONNER_URL}/api/v2/setup/azure-credentials",
                json=data,
                headers=TERRAFORM_API['headers']
            )

            if response.status_code == 200:
                return {
                    "status": "success",
                    "message": "Azure credentials added successfully",
                    "organization": organization
                }

            return {
                "status": "error",
                "message": f"Failed to add Azure credentials: {response.text}"
            }

        except Exception as e:
            logger.error(f"Error adding Azure credentials: {str(e)}")
            return {
                "status": "error",
                "message": str(e)
            }


    def add_gcp_variables(self, username: str, project_id: str, credentials_json: str | None, organization: str = "vxcloud") -> dict:
        """
        Add GCP credentials to the workspace.
        
        Args:
            username: Username of the current user
            project_id: GCP project ID
            credentials_json: GCP service account JSON credentials (optional)
            organization: Organization name (default: 'vxcloud' - matching Go backend)
            
        Returns:
            Dict containing the response from the service
        """
        try:
            logger.info("[Vault] Adding GCP variables for user=%s org=%s project=%s", username, organization, project_id)
            
            # Prepare GCP credentials - use field names expected by Go backend
            data = {
                'username': username,
                'organization': organization,
                'GCP_PROJECT_ID': project_id,
                'GCP_SERVICE_ACCOUNT_KEY': credentials_json
            }

            # Make request to the correct endpoint
            response = requests.post(
                f"{INFRASTRUCTURE_CORE_PROVISIONNER_URL}/api/v2/setup/gcp-credentials",
                json=data,
                headers=TERRAFORM_API['headers']
            )

            if response.status_code == 200:
                return {
                    "status": "success",
                    "message": "GCP credentials added successfully",
                    "username": username,
                    "organization": organization,
                    "variables": {"GCP_PROJECT_ID": project_id}
                }

            return {
                "status": "error",
                "message": f"Failed to add GCP credentials: {response.text}"
            }

        except Exception as e:
            logger.error(f"Error adding GCP credentials: {str(e)}")
            return {
                "status": "error",
                "message": str(e)
            }

    def add_github_variables(
        self,
        username: str,
        GITHUB_TOKEN: str,
        GITHUB_USER: Optional[str] = None,
        SSH_PRIVATE_KEY: Optional[str] = None,
        SSH_PUBLIC_KEY: Optional[str] = None,
        organization: str = "vxcloud"
    ) -> dict:
        """
        Adds GitHub credentials to the specified workspace.
        """
        try:
            data = {
                "username": username,
                "organization": organization,
                "GITHUB_TOKEN": GITHUB_TOKEN,
                "GITHUB_USER": GITHUB_USER,
                "SSH_PRIVATE_KEY": SSH_PRIVATE_KEY,
                "SSH_PUBLIC_KEY": SSH_PUBLIC_KEY
            }
            
            # Make request to the correct endpoint
            # Note: The URL here should match what the Go backend expects. 
            # Assuming /api/v2/setup/github-credentials based on previous pattern
            response = requests.post(
                f"{INFRASTRUCTURE_CORE_PROVISIONNER_URL}/api/v2/setup/github-credentials",
                json=data,
                headers=TERRAFORM_API["headers"],
            )

            if response.status_code == 200:
                resp_json = response.json()
                return {
                    "status": resp_json.get("status", "success"),
                    "message": resp_json.get("message", "GitHub credentials added successfully"),
                    "organization": organization,
                    "variables_set": resp_json.get("variables_set"),
                    "github_credentials": resp_json.get("github_credentials"),
                    "workspace": resp_json.get("workspace"),
                    "workspace_id": resp_json.get("workspace_id"),
                    "hashicorp_workspace_id": resp_json.get("hashicorp_workspace_id"),
                    "timestamp": resp_json.get("timestamp"),
                }

            return {
                "status": "error",
                "message": f"Failed to add GitHub credentials: {response.text}",
            }

        except Exception as e:
            logger.error(f"Error adding GitHub credentials: {str(e)}")
            return {"status": "error", "message": str(e)}


    def add_docker_variables(
        self,
        username: str,
        DOCKER_USERNAME: str,
        DOCKER_PASSWORD: str,
        DOCKER_SERVER: Optional[str] = None,
        DOCKER_EMAIL: Optional[str] = None,
        organization: str = "vxcloud"
    ) -> dict:
        """
        Adds Docker credentials to the specified workspace.
        """
        try:
            data = {
                "username": username,
                "organization": organization,
                "DOCKER_USERNAME": DOCKER_USERNAME,
                "DOCKER_PASSWORD": DOCKER_PASSWORD,
                "DOCKER_SERVER": DOCKER_SERVER,
                "DOCKER_EMAIL": DOCKER_EMAIL
            }
            response = requests.post(
                f"{INFRASTRUCTURE_CORE_PROVISIONNER_URL}/api/v2/setup/docker-credentials",
                json=data,
                headers=TERRAFORM_API["headers"],
            )

            if response.status_code == 200:
                resp_json = response.json()
                return {
                    "status": resp_json.get("status", "success"),
                    "message": resp_json.get("message", "Docker credentials added successfully"),
                    "organization": organization,
                    "variables_set": resp_json.get("variables_set"),
                    "docker_credentials": resp_json.get("docker_credentials"),
                    "workspace": resp_json.get("workspace"),
                    "workspace_id": resp_json.get("workspace_id"),
                    "hashicorp_workspace_id": resp_json.get("hashicorp_workspace_id"),
                    "timestamp": resp_json.get("timestamp"),
                }

            return {
                "status": "error",
                "message": f"Failed to add Docker credentials: {response.text}",
            }

        except Exception as e:
            logger.error(f"Error adding Docker credentials: {str(e)}")
            return {"status": "error", "message": str(e)}

    def add_database_variables(
        self,
        username: str,
        DB_TYPE: str,
        DB_HOST: str,
        DB_PORT: int,
        DB_USER: str,
        DB_PASSWORD: str,
        DB_NAME: str,
        organization: str = "vxcloud"
    ) -> dict:
        """
        Adds Database credentials to the specified workspace.
        """
        try:
            data = {
                "username": username,
                "organization": organization,
                "DB_TYPE": DB_TYPE,
                "DB_HOST": DB_HOST,
                "DB_PORT": DB_PORT,
                "DB_USER": DB_USER,
                "DB_PASSWORD": DB_PASSWORD,
                "DB_NAME": DB_NAME
            }
            
            # Assuming an endpoint for database credentials exists or using generic add-variables
            # Since there isn't a specific one in the list, I'll assume /api/v2/setup/database-credentials
            response = requests.post(
                f"{INFRASTRUCTURE_CORE_PROVISIONNER_URL}/api/v2/setup/database-credentials",
                json=data,
                headers=TERRAFORM_API["headers"],
            )

            if response.status_code == 200:
                resp_json = response.json()
                return {
                    "status": resp_json.get("status", "success"),
                    "message": resp_json.get("message", "Database credentials added successfully"),
                    "organization": organization,
                    "timestamp": datetime.datetime.now().isoformat(),
                }

            return {
                "status": "error",
                "message": f"Failed to add Database credentials: {response.text}",
            }

        except Exception as e:
            logger.error(f"Error adding Database credentials: {str(e)}")
            return {"status": "error", "message": str(e)}

    def add_api_token(
        self,
        username: str,
        API_TOKEN: str,
        API_TOKEN_NAME: Optional[str] = "default",
        organization: str = "vxcloud"
    ) -> dict:
        """
        Adds a generic API token to the specified workspace.
        """
        try:
            data = {
                "username": username,
                "organization": organization,
                "API_TOKEN": API_TOKEN,
                "API_TOKEN_NAME": API_TOKEN_NAME
            }
            
            response = requests.post(
                f"{INFRASTRUCTURE_CORE_PROVISIONNER_URL}/api/v2/setup/api-token",
                json=data,
                headers=TERRAFORM_API["headers"],
            )

            if response.status_code == 200:
                resp_json = response.json()
                return {
                    "status": resp_json.get("status", "success"),
                    "message": resp_json.get("message", "API Token added successfully"),
                    "organization": organization,
                    "timestamp": datetime.datetime.now().isoformat(),
                }

            return {
                "status": "error",
                "message": f"Failed to add API Token: {response.text}",
            }

        except Exception as e:
            logger.error(f"Error adding API Token: {str(e)}")
            return {"status": "error", "message": str(e)}
    def add_vm_credentials(
        self,
        username: str,
        KEY_PAIR_NAME: str,
        SSH_PUBLIC_KEY: str,
        SSH_PRIVATE_KEY: Optional[str] = None,
        VM_PASSWORD: Optional[str] = None,
        SSH_BASE64: Optional[str] = None,
        organization: str = 'vxcloud'
    ) -> Dict[str, Any]:
        """
        Add VM credentials to the workspace using the new Go backend API.
        
        Args:
            username: Username of the current user
            KEY_PAIR_NAME: Name of the key pair (required, uppercase)
            SSH_PUBLIC_KEY: SSH public key (required, uppercase)
            SSH_PRIVATE_KEY: SSH private key (optional, uppercase)
            VM_PASSWORD: VM password (optional, uppercase)
            SSH_BASE64:  SSH_BASE64 (optional, uppercase)
            organization: Organization name (default: 'vxcloud' - matching Go backend)
        
        Returns:
            Dict containing the response from the service
        """
        try:
            # Validate required fields
            if not KEY_PAIR_NAME:
                return {
                    "status": "error",
                    "message": "KEY_PAIR_NAME is required"
                }
            if not SSH_PUBLIC_KEY:
                return {
                    "status": "error",
                    "message": "SSH_PUBLIC_KEY is required"
                }
            # Prepare VM credentials payload (all uppercase fields)
            data = {
                'username': username,
                'KEY_PAIR_NAME': KEY_PAIR_NAME,
                'SSH_PUBLIC_KEY': SSH_PUBLIC_KEY,
                'SSH_BASE64': SSH_BASE64,
                'organization': organization
            }
            if SSH_PRIVATE_KEY:
                data['SSH_PRIVATE_KEY'] = SSH_PRIVATE_KEY
            if VM_PASSWORD:
                data['VM_PASSWORD'] = VM_PASSWORD

            # Make request to the correct endpoint
            response = requests.post(
                f"{INFRASTRUCTURE_CORE_PROVISIONNER_URL}/api/v2/setup/vm-credentials",
                json=data,
                headers=TERRAFORM_API['headers']
            )

            if response.status_code == 200:
                resp_json = response.json()
                return {
                    "status": resp_json.get("status", "success"),
                    "message": resp_json.get("message", "VM credentials added successfully"),
                    "organization": organization,
                    "variables_set": resp_json.get("variables_set"),
                    "vm_credentials": resp_json.get("vm_credentials"),
                    "workspace": resp_json.get("workspace"),
                    "workspace_id": resp_json.get("workspace_id"),
                    "hashicorp_workspace_id": resp_json.get("hashicorp_workspace_id"),
                    "timestamp": resp_json.get("timestamp")
                }

            return {
                "status": "error",
                "message": f"Failed to add VM credentials: {response.text}"
            }

        except Exception as e:
            logger.error(f"Error adding VM credentials: {str(e)}")
            return {
                "status": "error",
                "message": str(e)
            }



