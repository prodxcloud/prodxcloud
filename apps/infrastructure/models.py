"""
Infrastructure Management System - Django Models

This module defines the core data models for a comprehensive cloud infrastructure management platform.
The system provides enterprise-grade capabilities for multi-cloud operations, AI-driven automation,
and intelligent resource management across AWS, Azure, GCP, and other cloud providers.

========================================
SYSTEM ARCHITECTURE OVERVIEW
========================================

Core Components:
1. **Workspace Management**: Isolated environments for teams and projects
2. **Cloud Operations**: Multi-cloud resource provisioning and management
3. **AI-Powered Automation**: Intelligent recommendations and automated workflows
4. **Real-time Monitoring**: Performance metrics, billing, and health tracking
5. **Security & Compliance**: RBAC, audit trails, and policy enforcement
6. **Communication Hub**: ChatGPT-like interface for infrastructure management

========================================
KEY FEATURES
========================================

Multi-Cloud Support:
- AWS, Azure, Google Cloud, DigitalOcean, Linode integration
- Unified API for cross-cloud operations
- Provider-agnostic resource management
- Cloud-native service provisioning

AI Agent Ecosystem:
- Specialized agents for different infrastructure domains
- Natural language processing for infrastructure queries
- Automated cost optimization recommendations
- Intelligent troubleshooting and problem resolution
- Model Context Protocol (MCP) server integration

Infrastructure as Code:
- HashiCorp Terraform integration
- GitOps workflows and version control
- Template-based provisioning
- State management and drift detection

Real-time Operations:
- Live metrics and performance monitoring
- Automated alerting and incident response
- Real-time cost tracking and optimization
- Dynamic scaling and load balancing

Security & Governance:
- Role-based access control (RBAC)
- Comprehensive audit logging
- Compliance monitoring and reporting
- Encrypted credential management

========================================
MODEL CATEGORIES
========================================

1. **Core Infrastructure Models**:
   - Workspace: Project isolation and team collaboration
   - CloudOperation: Multi-cloud resource operations
   - KubernetesCluster: Container orchestration management
   - NetworkConfiguration: Network topology and security

2. **Domain & Web Services**:
   - DomainRegistrar: Domain management and DNS configuration
   - WebHosting: Web application hosting and deployment
   - SSLCertificate: Certificate lifecycle management

3. **AI & Automation Models**:
   - AIAgentQuery: Natural language infrastructure queries
   - AIAgentRecommendation: AI-generated optimization suggestions
   - AIAgentConfiguration: System-wide AI agent settings
   - MCPServerRegistry: Model Context Protocol server management

4. **Communication & Chat**:
   - ChatConversation: Multi-turn conversations with AI agents
   - ChatMessage: Individual messages with rich content support
   - AgentSession: Real-time agent session management

5. **Monitoring & Analytics**:
   - CloudMetrics: Performance and resource utilization data
   - BillingSnapshot: Cost tracking and financial analytics
   - SecurityAssessment: Security posture and vulnerability tracking

6. **Integration & Extensions**:
   - Namespace: Kubernetes namespace management
   - APIEndpoint: External service integration
   - WorkflowAutomation: Custom automation pipelines

========================================
DESIGN PRINCIPLES
========================================

Scalability:
- UUID-based primary keys for distributed systems
- JSON fields for flexible schema evolution
- Optimized database indexes for performance
- Horizontal scaling support

Extensibility:
- Extended editable fields for custom requirements
- JSON metadata fields for flexible data storage
- Plugin architecture for custom integrations
- API-first design for third-party extensions

Reliability:
- Comprehensive error handling and logging
- State management and recovery mechanisms
- Backup and disaster recovery capabilities
- High availability and fault tolerance

Security:
- Encrypted sensitive data storage
- Audit trails for all operations
- Role-based access control
- Compliance with industry standards

========================================
USAGE PATTERNS
========================================

The system supports various usage patterns:
- DevOps teams managing multi-cloud infrastructure
- Platform engineers building internal developer platforms
- SRE teams monitoring and optimizing production systems
- Security teams ensuring compliance and governance
- Cost management teams optimizing cloud spending
- AI-driven automation for routine operations

Each model includes comprehensive metadata, audit trails, and extensibility points
to support enterprise requirements and future growth.
"""

from django.db import models
import uuid
from django.utils import timezone
from apps.users.models import User, InstaNodeBox, Organization


class Workspace(models.Model):
    """
    Workspace management model for cloud infrastructure operations.

    Represents a user's workspace with associated cloud resources and configurations.
    Handles workspace lifecycle, state management, and cloud provider integration.

    Key Features:
    - User workspace isolation
    - Cloud provider integration
    - State management
    - Credential storage
    - HashiCorp integration
    - Vault integration

    Fields:
    - id: UUID primary key
    - name: Workspace name
    - user: Associated user
    - organization: Associated organization
    - insta_node: Associated node box
    - configuration: JSON configuration
    - state_management: State tracking
    - cloud_provider: Provider integration
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='workspaces')
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='workspaces')
    insta_node = models.ForeignKey(InstaNodeBox, on_delete=models.SET_NULL, null=True, blank=True, related_name='workspaces')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    is_default_workspace = models.BooleanField(default=True)
    session_id = models.UUIDField(default=uuid.uuid4, editable=False, help_text="Session ID for the workspace itself")
    configuration = models.JSONField(default=dict)

    # HashiCorp Terraform Cloud References
    hashicorp_workspace_id = models.CharField(max_length=64, null=True, blank=True, default=None)
    hashicorp_organization = models.CharField(max_length=64, null=True, blank=True, default=None)
    hashicorp_token = models.CharField(max_length=64, null=True, blank=True, default=None)
    hashicorp_address = models.CharField(max_length=64, null=True, blank=True, default=None)
    hashicorp_token_expiration = models.DateTimeField(null=True, blank=True, default=None)

    # Vault credentials References
    Vault_workspace_id = models.CharField(max_length=64, null=True, blank=True, default=None)
    Vault_organization = models.CharField(max_length=64, null=True, blank=True, default=None)
    Vault_token = models.CharField(max_length=64, null=True, blank=True, default=None)
    Vault_address = models.CharField(max_length=64, null=True, blank=True, default=None)
    Vault_token_expiration = models.DateTimeField(null=True, blank=True, default=None)

    # State Management
    state_facts = models.JSONField(null=True, blank=True, default=dict, help_text='Complete state information from the operation response')
    reports = models.JSONField(null=True, blank=True, default=dict, help_text='Report Card for the operation')
    state_management_storage = models.CharField(max_length=64, null=True, blank=True, default=None)
    state_management_provider = models.CharField(max_length=64, null=True, blank=True, default=None)

    # New AI-related Agents and models fields
    ai_model_editable_field_1 = models.CharField(null=True, blank=True)
    ai_model_editable_field_2 = models.JSONField(null=True, blank=True, default=dict)
    ai_model_editable_field_3 = models.JSONField(null=True, blank=True, default=dict)
    ai_model_editable_field_4 = models.JSONField(null=True, blank=True, default=dict)
    ai_model_editable_field_5 = models.CharField(null=True, blank=True)
    ai_model_editable_field_6 = models.CharField( null=True, blank=True)

    # Extended editable fields
    extended_editable_field_1 = models.CharField(max_length=64, null=True, blank=True, default=None)
    extended_editable_field_2 = models.CharField(max_length=64, null=True, blank=True, default=None)
    extended_editable_field_3 = models.CharField(max_length=64, null=True, blank=True, default=None)
    extended_editable_field_4 = models.CharField(max_length=64, null=True, blank=True, default=None)
    extended_editable_field_5 = models.CharField(max_length=64, null=True, blank=True, default=None)

    # Boolean fields
    extended_boolean_field_1 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_2 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_3 = models.BooleanField(null=True, blank=True, default=True)

    # JSON fields
    extended_json_field_1 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_2 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_3 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_4 = models.JSONField(null=True, blank=True, default=None)

    class Meta:
        ordering = ['-created_at']
        unique_together = ['user', 'name']
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['organization']),
            models.Index(fields=['session_id']),
        ]

    def __str__(self):
        return f"{self.name} - {self.user.email}"


class CloudOperation(models.Model):
    """
    Cloud operation tracking and management model.

    Comprehensive model for tracking cloud infrastructure operations,
    deployments, and resource management across multiple providers.

    Key Features:
    - Operation tracking
    - Resource management
    - State tracking
    - Deployment monitoring
    - Multi-cloud support
    - Workflow integration

    Fields:
    - id: UUID primary key
    - session_id: Operation session
    - workspace: Associated workspace
    - operation_type: Type of operation
    - status: Operation status
    - resource_type: Type of resource
    - configuration: Operation config
    - state_management: State tracking
    - cloud_provider: Provider info
    """
    OPERATION_TYPES = [
        ('PROVISION', 'Provision'),
        ('DEPLOY', 'Deploy'),
        ('SCALE', 'Scale'),
        ('UPDATE', 'Update'),
        ('DELETE', 'Delete'),
        ('BACKUP', 'Backup'),
        ('RESTORE', 'Restore'),
        ('TERMINATE', 'Terminate'),
        ('CICD', 'CI/CD'),
        ('TEST', 'Test'),
        ('MONITOR', 'Monitor'),
        ('ANALYZE', 'Analyze'),
        ('OPTIMIZE', 'Optimize'),
        ('SECURITY', 'Security'),
        ('DEVELOP', 'Develop'),
        ('DESIGN', 'Design'),
        ('DOCUMENT', 'Document'),
        ('MAINTENANCE', 'Maintenance'),
        ('CONFIGURATION', 'Configuration'),
        ('REPORTS', 'Reports'),
        ('AUDIT', 'Audit'),
        ('OTHER', 'Other'),
    ]

    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('IN_PROGRESS', 'In Progress'),
        ('COMPLETED', 'Completed'),
        ('FAILED', 'Failed'),
        ('CANCELLED', 'Cancelled'),
        ('TERMINATED', 'Terminated'),
        ('DELETED', 'Deleted'),
        ('TIMED_OUT', 'Timed Out'),
        ('WAITING', 'Waiting'),
        ('ACTIVATE', 'Active'),
        ('INACTIVE', 'Inactive'),
        ('WAITING_FOR_USER_INPUT', 'Waiting for User Input'),
        ('WAITING_FOR_DEPENDENCY', 'Waiting for Dependency'),
        ('WAITING_FOR_RESOURCE', 'Waiting for Resource')
    ]

    DEPLOYMENT_STEPS = [
        ('INIT', 'Initialization'),
        ('CREDENTIALS', 'Checking Credentials'),
        ('TERRAFORM_INIT', 'Terraform Initialization'),
        ('TERRAFORM_PLAN', 'Terraform Planning'),
        ('TERRAFORM_APPLY', 'Terraform Applying'),
        ('RESOURCE_CREATION', 'Resource Creation'),
        ('VERIFICATION', 'Verification'),
        ('COMPLETED', 'Completed'),
        ('FAILED', 'Failed')
    ]

    CLOUD_PROVIDERS = [
        ('aws', 'aws'),
        ('azure', 'azure'),
        ('gcp', 'gcp'),
        ('oci', 'oci'),
        ('ibm', 'ibm'),
        ('alibaba', 'alibaba'),
        ('other', 'other'),
        ('self-hosted', 'self-hosted'),
        ('on-premise', 'on-premise'),
        ('godaddy', 'godaddy'),
        ('cloudflare', 'cloudflare'),
        ('digitalocean', 'digitalocean'),
        ('linode', 'linode'),
        ('vultr', 'vultr'),
        ('hetzner', 'hetzner'),
        ('upcloud', 'upcloud'),
        ('hostinger', 'hostinger'),
        ('inmotion', 'inmotion'),
        ('a2hosting', 'a2hosting'),
        ('namecheap', 'namecheap'),
        ('vercel', 'vercel'),
        ('netlify', 'netlify'),
        ('zeit', 'zeit'),
        ('gitlab', 'gitlab'),
        ('github', 'github'),
        ('custom', 'custom'),
        ('vxcloud', 'vxcloud'),
    ]

    ENVIRONMENT_CHOICES = [
        ('DEVELOPMENT', 'DEVELOPMENT'),
        ('STAGING', 'STAGING'),
        ('PRODUCTION', 'PRODUCTION'),
        ('UAT', 'UAT'),
        ('DEV', 'DEV'),
        ('TEST', 'TEST'),
        ('QA', 'QA'),
        ('PREPROD', 'PREPROD'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session_id = models.CharField(max_length=255, null=True, blank=True, help_text="Unique session ID for this specific cloud operation")
    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE, related_name='operations')
    operation_type = models.CharField(max_length=50, choices=OPERATION_TYPES, default="PROVISION")
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='PENDING')
    resource_type = models.CharField(max_length=100)
    resource_name = models.CharField(max_length=255)
    configuration = models.JSONField(default=dict)
    error_message = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Workflow Reference
    workflow = models.ForeignKey('WorkflowDefinition', on_delete=models.SET_NULL, null=True, blank=True, related_name='operations', help_text='The workflow definition used for this operation')
    workflow_state = models.JSONField(null=True, blank=True, default=dict, help_text='Current state of the workflow execution')

    # Custom Alert and Messages
    message = models.CharField(max_length=255, null=True, blank=True, help_text='The Provisioning has been initiated, please wait for the operation to complete')
    # Deployment Progress Tracking
    current_step = models.IntegerField(null=True, blank=True, default=15, help_text='Current step 1 in the deployment process (0-100)')
    # Environment and Domain Configuration
    environment = models.CharField(max_length=64, choices=ENVIRONMENT_CHOICES, default='PRODUCTION')
    domain_name = models.CharField(max_length=255, null=True, blank=True, help_text='Primary domain name for the deployment')
    custom_domain_name = models.CharField(max_length=255, null=True, blank=True, help_text='Custom domain name for the deployment')
    alternate_domain_names = models.JSONField(default=list, null=True, blank=True, help_text='List of alternate domain names')
    application_files_storage = models.CharField(max_length=255, null=True, blank=True, help_text='Examples : Website html, css, javascript in s3, github, ...')
    ssl_certificate_arn = models.CharField(max_length=255, null=True, blank=True, help_text='ARN of the SSL certificate')
    ssl_certificate_status = models.CharField(max_length=50, null=True, blank=True, help_text='Status of SSL certificate')
    dns_records = models.JSONField(default=list, null=True, blank=True, help_text='DNS records configuration')
    dns_provider = models.CharField(max_length=50, null=True, blank=True, help_text='DNS provider (e.g., Route53, Cloudflare)')
    dns_zone_id = models.CharField(max_length=255, null=True, blank=True, help_text='DNS zone ID')

    # Cloud Provider Information
    cloud_provider = models.CharField(max_length=20, choices=CLOUD_PROVIDERS, default='vxcloud', null=True, blank=True)
    cloud_region = models.CharField(max_length=50, null=True, blank=True)
    cloud_account_id = models.CharField(max_length=100, null=True, blank=True)

    # Kubernetes Specific Fields
    kubernetes_namespace = models.CharField(max_length=255, null=True, blank=True)
    kubernetes_cluster = models.CharField(max_length=255, null=True, blank=True)
    kubernetes_context = models.CharField(max_length=255, null=True, blank=True)
    kubeernetes_miscelaneous = models.JSONField(default=dict, null=True, blank=True, help_text='Miscellaneous Kubernetes configuration')
    kubernetes_reserved_field_1 = models.TextField(null=True, blank=True, help_text='kubernetes reserved fields')
    kubernetes_reserved_field_2 = models.TextField(null=True, blank=True, help_text='kubernetes reserved fields')
    kubernetes_reserved_field_3 = models.TextField(null=True, blank=True, help_text='kubernetes reserved fields')
    kubernetes_reserved_field_4 = models.TextField(null=True, blank=True, help_text='kubernetes reserved fields')
    kubernetes_reserved_field_5 = models.TextField(null=True, blank=True, help_text='kubernetes reserved fields')

    kubernetes_reserved_list_1 = models.JSONField(default=list, null=True, blank=True, help_text='kubernetes reserved JSON list')
    kubernetes_reserved_list_2 = models.JSONField(default=list, null=True, blank=True, help_text='kubernetes reserved JSON list')
    kubernetes_reserved_list_3 = models.JSONField(default=list, null=True, blank=True, help_text='kubernetes reserved JSON list')
    kubernetes_reserved_list_3 = models.JSONField(default=list, null=True, blank=True, help_text='kubernetes reserved JSON list')

    # State Management
    state_facts = models.JSONField(null=True, blank=True, default=dict, help_text='Complete state information from the operation response')
    reports = models.JSONField(null=True, blank=True, default=dict, help_text='Report Card for the operation')
    state_path = models.CharField(max_length=255, null=True, blank=True, help_text='State path for the operation')
    state_backend = models.CharField(null=True, blank=True, help_text='State backend type (e.g., s3, azure, gcs)')
    state_backend_source = models.JSONField(default=list, null=True, blank=True, help_text='State backend Source code')
    state_bucket = models.CharField(max_length=255, null=True, blank=True, help_text='State bucket name')
    state_key = models.CharField(max_length=255, null=True, blank=True, help_text='State file key')

    # Source Code Management
    source_code = models.TextField(null=True, blank=True, help_text='AI Generated source code for the operation')
    source_code_hash = models.CharField(max_length=64, null=True, blank=True, help_text='SHA-256 hash of the source code')
    source_code_format = models.CharField(null=True, blank=True, help_text='Format of the source code (e.g., terraform, cloudformation)')

    # AI-related fields for enhanced data
    ai_risk_assessment = models.JSONField(default=dict, null=True, blank=True, help_text='AI-generated risk assessment for the operation')
    ai_completion_prediction = models.JSONField(default=dict, null=True, blank=True, help_text='AI-generated prediction for operation completion')
    ai_code_adopted = models.BooleanField(null=True, blank=True, help_text='Indicates if AI-generated source code was adopted/used')
    user_modification_details = models.JSONField(default=dict, null=True, blank=True, help_text='Details of user modifications to AI-generated source code or configurations')

    query_terms = models.JSONField(
        null=True,
        blank=True,
        help_text="Query terms used for AI processing"
    )
    inputs = models.JSONField(
        null=True,
        blank=True,
        help_text="Inputs used for AI processing"
    )
    search_keys = models.JSONField(
        null=True,
        blank=True,
        help_text="Search keys used for AI processing"
    )
    search_results = models.JSONField(
        null=True,
        blank=True,
        help_text="Search results from AI processing"
    )
    # New AI-related Agents and models fields
    ai_model_editable_field_1 = models.CharField(null=True, blank=True)
    ai_model_editable_field_2 = models.JSONField(null=True, blank=True, default=dict)
    ai_model_editable_field_3 = models.JSONField(null=True, blank=True, default=dict)
    ai_model_editable_field_4 = models.JSONField(null=True, blank=True, default=dict)
    ai_model_editable_field_5 = models.CharField(null=True, blank=True)
    ai_model_editable_field_6 = models.CharField( null=True, blank=True)
    # Web Hosting Parameters
    web_hosting_params_1 = models.CharField(null=True, blank=True, help_text='Web Hosting')
    web_hosting_params_2 = models.CharField(null=True, blank=True, help_text='Web Hosting')
    web_hosting_params_3 = models.CharField(null=True, blank=True, help_text='Web Hosting')
    web_hosting_params_6 = models.JSONField(null=True, blank=True, default=dict, help_text='Web Hosting')
    web_hosting_params_9 = models.JSONField(null=True, blank=True, default=dict, help_text='Web Hosting')

    # Extended editable fields
    extended_editable_field_1 = models.CharField(null=True, blank=True, default=None)
    extended_editable_field_2 = models.CharField(null=True, blank=True, default=None)
    extended_editable_field_3 = models.CharField(null=True, blank=True, default=None)
    extended_editable_field_4 = models.CharField(null=True, blank=True, default=None)
    extended_editable_field_5 = models.CharField(null=True, blank=True, default=None)

    # Boolean fields
    extended_boolean_field_1 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_2 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_3 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_4 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_5 = models.BooleanField(null=True, blank=True, default=True)

    # JSON fields
    extended_json_field_1 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_2 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_3 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_4 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_5 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_6 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_7 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_8 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_9 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_10 = models.JSONField(null=True, blank=True, default=None)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['workspace']),
            models.Index(fields=['status']),
            models.Index(fields=['operation_type']),
            models.Index(fields=['cloud_provider']),
            models.Index(fields=['resource_type']),
            models.Index(fields=['environment']),
            models.Index(fields=['domain_name']),
            models.Index(fields=['session_id']),
            models.Index(fields=['source_code_hash']),
        ]

    def __str__(self):
        return f"{self.operation_type} - {self.resource_type} - {self.resource_name} - ({self.status})"


class WorkflowDefinition(models.Model):
    """
    Workflow definition and automation model.

    Manages infrastructure workflow definitions, automation templates,
    and process orchestration across cloud providers.

    You can create a workflow definition
    That workflow can trigger multiple cloud operations
    Each cloud operation is associated with exactly one workflow
    You can access all cloud operations for a workflow using workflow.operations.all()
    You can access the workflow for a cloud operation using cloud_operation.workflow

    Key Features:
    - Workflow templates
    - Process automation
    - Version control
    - State management
    - Visual layout
    - Git integration

    Fields:
    - id: UUID primary key
    - name: Workflow name
    - version: Version number
    - description: Workflow description
    - nodes: Workflow nodes
    - edges: Workflow connections
    - configuration: Workflow config
    - layout: Visual layout
    - error_handling: Error handling strategy
    - timezone: Workflow timezone
    - retry_attempts: Number of retry attempts
    - settings: Additional workflow settings
    """

    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('IN_PROGRESS', 'In Progress'),
        ('COMPLETED', 'Completed'),
        ('FAILED', 'Failed'),
        ('CANCELLED', 'Cancelled'),
        ('TERMINATED', 'Terminated'),
        ('DELETED', 'Deleted'),
        ('ACTIVATE', 'Active'),
        ('INACTIVE', 'Inactive'),
        ('TIMED_OUT', 'Timed Out'),
        ('WAITING', 'Waiting'),
        ('WAITING_FOR_USER_INPUT', 'Waiting for User Input'),
        ('WAITING_FOR_DEPENDENCY', 'Waiting for Dependency'),
        ('WAITING_FOR_RESOURCE', 'Waiting for Resource')
    ]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session_id = models.CharField(max_length=255, null=True, blank=True, help_text="Unique session ID for specifc instance")
    name = models.CharField(max_length=255,  null=True, blank=True, help_text='workflow project name')
    version = models.CharField(max_length=50, default='5.0.0')
    description = models.TextField(blank=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='workflows')

    # Workflow Definition
    nodes = models.JSONField(default=list, null=True, blank=True, help_text='List of workflow nodes')
    edges = models.JSONField(default=list, null=True, blank=True, help_text='List of workflow edges')
    configuration = models.JSONField(default=dict, null=True, blank=True, help_text='Workflow configuration')
    trigger = models.JSONField(default=dict, null=True, blank=True, help_text='Workflow trigger information including type, conditions, and parameters')

    # Workflow Metadata (matches infinity visual_workflow system)
    error_handling = models.CharField(
        max_length=50, 
        default='stop',
        choices=[
            ('stop', 'Stop on Error'),
            ('retry', 'Retry on Error'),
            ('continue', 'Continue on Error')
        ],
        help_text='How to handle errors during workflow execution'
    )
    timezone = models.CharField(max_length=50, default='UTC', help_text='Timezone for workflow execution')
    retry_attempts = models.IntegerField(default=3, help_text='Number of retry attempts for failed nodes')
    settings = models.JSONField(default=dict, null=True, blank=True, help_text='Additional workflow settings')

    # Visual Layout
    layout = models.JSONField(default=dict, null=True, blank=True, help_text='Visual layout of the workflow')

    # State Management
    is_active = models.BooleanField(default=True)
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='PENDING')
    state_facts = models.JSONField(null=True, blank=True, default=dict, help_text='Complete state information from the operation response')
    reports = models.JSONField(null=True, blank=True, default=dict, help_text='Report Card for the operation')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Version Control
    git_repository = models.URLField(max_length=500, null=True, blank=True)
    git_branch = models.CharField(max_length=100, null=True, blank=True)
    git_commit = models.CharField(max_length=100, null=True, blank=True)

    # AI-related fields for enhanced data
    ai_workflow_suggestions = models.JSONField(default=dict, null=True, blank=True, help_text='AI-generated suggestions for workflow design')
    ai_design_feedback = models.JSONField(default=dict, null=True, blank=True, help_text='AI-generated feedback on workflow design')
    ai_workflow_adopted = models.BooleanField(null=True, blank=True, help_text='Indicates if AI-generated workflow suggestion was adopted/used')
    user_modification_details = models.JSONField(default=dict, null=True, blank=True, help_text='Details of user modifications to AI-generated workflows or configurations')

    # AI-related fields
    query_terms = models.JSONField(
        null=True,
        blank=True,
        help_text="Query terms used for AI processing"
    )
    inputs = models.JSONField(
        null=True,
        blank=True,
        help_text="Inputs used for AI processing"
    )
    search_keys = models.JSONField(
        null=True,
        blank=True,
        help_text="Search keys used for AI processing"
    )
    search_results = models.JSONField(
        null=True,
        blank=True,
        help_text="Search results from AI processing"
    )
    # New AI-related Agents and models fields
    ai_model = models.CharField(null=True, blank=True)
    ai_description = models.CharField(null=True, blank=True)
    ai_instruction = models.CharField(null=True, blank=True)
    ai_model_editable_field_1 = models.CharField(null=True, blank=True)
    ai_model_editable_field_2 = models.JSONField(null=True, blank=True, default=dict)
    ai_model_editable_field_3 = models.JSONField(null=True, blank=True, default=dict)
    ai_model_editable_field_4 = models.JSONField(null=True, blank=True, default=dict)
    ai_model_editable_field_5 = models.CharField(null=True, blank=True)
    ai_model_editable_field_6 = models.CharField( null=True, blank=True)
    # Extended editable fields
    extended_editable_field_1 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_2 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_3 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_4 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_5 = models.CharField(max_length=255, null=True, blank=True, default=None)

    # Boolean fields
    extended_boolean_field_1 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_2 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_3 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_4 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_5 = models.BooleanField(null=True, blank=True, default=True)

    # JSON fields
    extended_json_field_1 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_2 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_3 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_4 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_5 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_6 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_7 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_8 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_9 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_10 = models.JSONField(null=True, blank=True, default=None)

    class Meta:
        ordering = ['-updated_at']
        indexes = [
            models.Index(fields=['name']),
            models.Index(fields=['version']),
            models.Index(fields=['is_active']),
            models.Index(fields=['user']),
            models.Index(fields=['session_id'])
        ]
        verbose_name = 'Workflow'
        verbose_name_plural = 'Workflows'

    def __str__(self):
        return self.name


class WorkflowExecution(models.Model):
    """
    Workflow execution record model.
    
    Stores detailed execution records for workflow runs, including timing,
    status, results, and relationships to the workflow definition.
    
    Key Features:
    - Execution tracking
    - Status management
    - Result storage
    - Duration tracking
    - User tracking
    - Session tracking
    
    Fields:
    - id: UUID primary key
    - workflow: ForeignKey to WorkflowDefinition
    - session_id: Unique session identifier
    - status: Execution status
    - start_time: Execution start timestamp
    - end_time: Execution end timestamp
    - duration: Execution duration in seconds
    - result: Execution result details (JSON)
    - error: Error message if failed
    - created_by: User who initiated execution
    """
    
    STATUS_CHOICES = [
        ('RUNNING', 'Running'),
        ('COMPLETED', 'Completed'),
        ('FAILED', 'Failed'),
        ('CANCELLED', 'Cancelled'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    workflow = models.ForeignKey(
        'WorkflowDefinition', 
        on_delete=models.CASCADE, 
        related_name='executions',
        help_text='The workflow definition being executed'
    )
    session_id = models.CharField(
        max_length=255, 
        unique=True, 
        db_index=True,
        help_text='Unique session ID for this execution'
    )
    status = models.CharField(
        max_length=50, 
        choices=STATUS_CHOICES, 
        default='RUNNING',
        db_index=True
    )
    
    # Timing
    start_time = models.DateTimeField(auto_now_add=True)
    end_time = models.DateTimeField(null=True, blank=True)
    duration = models.FloatField(
        default=0.0, 
        help_text='Execution duration in seconds'
    )
    
    # Results
    result = models.JSONField(
        default=dict, 
        null=True, 
        blank=True,
        help_text='Complete execution result with logs, outputs, and node results'
    )
    error = models.TextField(
        null=True, 
        blank=True,
        help_text='Error message if execution failed'
    )
    logs = models.JSONField(
        default=list,
        null=True,
        blank=True,
        help_text='Execution logs'
    )
    
    # Tracking
    created_by = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='workflow_executions'
    )
    
    # Additional metadata
    terraform_config = models.TextField(
        null=True, 
        blank=True,
        help_text='Generated Terraform configuration'
    )
    yaml_config = models.TextField(
        null=True, 
        blank=True,
        help_text='Generated YAML configuration'
    )
    json_config = models.TextField(
        null=True, 
        blank=True,
        help_text='Generated JSON configuration'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-start_time']
        indexes = [
            models.Index(fields=['session_id']),
            models.Index(fields=['status']),
            models.Index(fields=['workflow', 'status']),
            models.Index(fields=['created_by']),
            models.Index(fields=['-start_time']),
        ]
        verbose_name = 'Workflow Execution'
        verbose_name_plural = 'Workflow Executions'
    
    def __str__(self):
        return f"{self.workflow.name} - {self.session_id} ({self.status})"


class NodeExecutionResult(models.Model):
    """
    Individual node execution result model.
    
    Stores detailed results for each node executed within a workflow,
    including timing, output, errors, and logs.
    
    Key Features:
    - Node-level tracking
    - Output storage
    - Error tracking
    - Performance metrics
    - Log storage
    
    Fields:
    - id: UUID primary key
    - workflow_execution: ForeignKey to WorkflowExecution
    - node_id: ID of the executed node
    - node_type: Type of the node
    - success: Whether execution succeeded
    - start_time: Node execution start
    - end_time: Node execution end
    - duration: Execution duration in seconds
    - output: Node output data
    - error: Error message if failed
    - logs: Node execution logs
    """
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    workflow_execution = models.ForeignKey(
        'WorkflowExecution',
        on_delete=models.CASCADE,
        related_name='node_results',
        help_text='The workflow execution this node belongs to'
    )
    node_id = models.CharField(
        max_length=255,
        db_index=True,
        help_text='ID of the node from the workflow definition'
    )
    node_type = models.CharField(
        max_length=100,
        null=True,
        blank=True,
        help_text='Type of node (trigger, action, lambda, s3, etc.)'
    )
    
    # Status
    success = models.BooleanField(default=True)
    
    # Timing
    start_time = models.DateTimeField()
    end_time = models.DateTimeField(null=True, blank=True)
    duration = models.FloatField(
        default=0.0,
        help_text='Node execution duration in seconds'
    )
    
    # Results
    output = models.JSONField(
        default=dict,
        null=True,
        blank=True,
        help_text='Node output data'
    )
    error = models.TextField(
        null=True,
        blank=True,
        help_text='Error message if node failed'
    )
    logs = models.JSONField(
        default=list,
        null=True,
        blank=True,
        help_text='Node execution logs'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['start_time']
        indexes = [
            models.Index(fields=['workflow_execution', 'node_id']),
            models.Index(fields=['node_type']),
            models.Index(fields=['success']),
        ]
        verbose_name = 'Node Execution Result'
        verbose_name_plural = 'Node Execution Results'
    
    def __str__(self):
        status = "Success" if self.success else "Failed"
        return f"Node {self.node_id} - {status}"


class WorkflowValidation(models.Model):
    """
    Workflow validation result model.
    
    Stores validation results for workflows, including errors and warnings
    identified during workflow validation process.
    
    Key Features:
    - Validation tracking
    - Error storage
    - Warning storage
    - Validation history
    
    Fields:
    - id: UUID primary key
    - workflow: ForeignKey to WorkflowDefinition
    - valid: Whether workflow is valid
    - errors: Validation errors (JSON)
    - warnings: Validation warnings (JSON)
    - validated_at: Validation timestamp
    """
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    workflow = models.ForeignKey(
        'WorkflowDefinition',
        on_delete=models.CASCADE,
        related_name='validations',
        help_text='The workflow being validated'
    )
    valid = models.BooleanField(default=True)
    
    # Validation details
    errors = models.JSONField(
        default=list,
        null=True,
        blank=True,
        help_text='List of validation errors'
    )
    warnings = models.JSONField(
        default=list,
        null=True,
        blank=True,
        help_text='List of validation warnings'
    )
    
    # Metadata
    validated_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='workflow_validations'
    )
    validated_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-validated_at']
        indexes = [
            models.Index(fields=['workflow', '-validated_at']),
            models.Index(fields=['valid']),
        ]
        verbose_name = 'Workflow Validation'
        verbose_name_plural = 'Workflow Validations'
    
    def __str__(self):
        status = "Valid" if self.valid else "Invalid"
        return f"{self.workflow.name} - {status}"


class WorkflowTemplate(models.Model):
    """
    Pre-built workflow template model.
    
    Stores reusable workflow templates that users can instantiate
    and customize for common infrastructure patterns.
    
    Key Features:
    - Template management
    - Category organization
    - Tag-based search
    - Version control
    - Usage tracking
    
    Fields:
    - id: UUID primary key
    - name: Template name
    - description: Template description
    - category: Template category
    - tags: Search tags
    - template_data: Complete workflow definition
    - is_public: Whether template is publicly available
    - usage_count: Number of times used
    """
    
    CATEGORY_CHOICES = [
        ('INFRASTRUCTURE', 'Infrastructure'),
        ('SERVERLESS', 'Serverless'),
        ('NETWORKING', 'Networking'),
        ('SECURITY', 'Security'),
        ('DATABASE', 'Database'),
        ('STORAGE', 'Storage'),
        ('INTEGRATION', 'Integration'),
        ('MONITORING', 'Monitoring'),
        ('CICD', 'CI/CD'),
        ('GENERAL', 'General'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    category = models.CharField(
        max_length=50,
        choices=CATEGORY_CHOICES,
        default='GENERAL',
        db_index=True
    )
    
    # Template data
    tags = models.JSONField(
        default=list,
        null=True,
        blank=True,
        help_text='Tags for template search and filtering'
    )
    template_data = models.JSONField(
        default=dict,
        help_text='Complete workflow definition (nodes, edges, metadata)'
    )
    
    # Metadata
    is_public = models.BooleanField(default=False)
    is_featured = models.BooleanField(default=False)
    usage_count = models.IntegerField(default=0)
    
    # Ownership
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='workflow_templates'
    )
    
    # Version
    version = models.CharField(max_length=50, default='1.0.0')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['category']),
            models.Index(fields=['is_public', 'is_featured']),
            models.Index(fields=['-usage_count']),
            models.Index(fields=['created_by']),
        ]
        verbose_name = 'Workflow Template'
        verbose_name_plural = 'Workflow Templates'
    
    def __str__(self):
        return self.name


class CredentialConnection(models.Model):
    """
    Credential connection for third-party services model.
    
    Stores encrypted credentials and connection details for integrating
    with third-party services like AWS, Slack, Discord, Stripe, etc.
    
    Key Features:
    - Credential management
    - Service integration
    - Connection status tracking
    - Last used tracking
    - Encryption support
    
    Fields:
    - id: UUID primary key
    - name: Connection name
    - service: Service type (aws, slack, discord, etc.)
    - connection_type: Type of authentication
    - config: Encrypted configuration data
    - is_active: Whether connection is active
    - last_used: Last usage timestamp
    """
    
    SERVICE_CHOICES = [
        ('AWS', 'Amazon Web Services'),
        ('AZURE', 'Microsoft Azure'),
        ('GCP', 'Google Cloud Platform'),
        ('SLACK', 'Slack'),
        ('DISCORD', 'Discord'),
        ('STRIPE', 'Stripe'),
        ('GITHUB', 'GitHub'),
        ('GITLAB', 'GitLab'),
        ('EMAIL', 'Email'),
        ('WEBHOOK', 'Webhook'),
        ('HTTP', 'HTTP API'),
        ('SNS', 'AWS SNS'),
        ('SQS', 'AWS SQS'),
        ('TELEGRAM', 'Telegram'),
        ('TWITTER', 'Twitter'),
        ('LINKEDIN', 'LinkedIn'),
        ('PAYPAL', 'PayPal'),
        ('OTHER', 'Other'),
    ]
    
    CONNECTION_TYPE_CHOICES = [
        ('API_KEY', 'API Key'),
        ('OAUTH', 'OAuth'),
        ('ACCESS_KEY', 'Access Key'),
        ('TOKEN', 'Token'),
        ('BASIC_AUTH', 'Basic Authentication'),
        ('CERTIFICATE', 'Certificate'),
        ('OTHER', 'Other'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255)
    service = models.CharField(
        max_length=50,
        choices=SERVICE_CHOICES,
        db_index=True
    )
    connection_type = models.CharField(
        max_length=50,
        choices=CONNECTION_TYPE_CHOICES,
        default='API_KEY'
    )
    
    # Configuration (should be encrypted)
    config = models.JSONField(
        default=dict,
        help_text='Encrypted connection configuration including credentials'
    )
    
    # Status
    is_active = models.BooleanField(default=True)
    is_verified = models.BooleanField(default=False)
    
    # Tracking
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='credential_connections'
    )
    last_used = models.DateTimeField(null=True, blank=True)
    usage_count = models.IntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'service']),
            models.Index(fields=['is_active']),
            models.Index(fields=['-last_used']),
        ]
        verbose_name = 'Credential Connection'
        verbose_name_plural = 'Credential Connections'
        unique_together = [['user', 'name', 'service']]
    
    def __str__(self):
        return f"{self.name} ({self.service})"


class IaCTemplate(models.Model):
    """
    Infrastructure as Code template management model.

    Handles IaC templates, their storage, versioning, and deployment
    across multiple cloud providers and formats.

    Key Features:
    - Template management
    - Multi-format support
    - Version control
    - Storage configuration
    - Cloud provider integration
    - Parameter management
    - Outputs management
    """
    TEMPLATE_FORMATS = [
        ('terraform', 'Terraform'),
        ('cloudformation', 'AWS CloudFormation'),
        ('arm', 'Azure ARM'),
        ('heat', 'OpenStack Heat'),
        ('pulumi', 'Pulumi'),
        ('ansible', 'Ansible'),
        ('kubernetes', 'Kubernetes'),
        ('python', 'Python'),
        ('other', 'Other'),
    ]

    STORAGE_BACKENDS = [
        ('s3', 'AWS S3'),
        ('azure_blob', 'Azure Blob Storage'),
        ('gcs', 'Google Cloud Storage'),
        ('local', 'Local Storage'),
        ('git', 'Version Control')
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    format = models.CharField(max_length=20, choices=TEMPLATE_FORMATS, default='terraform')
    source_code = models.TextField(help_text='Stores the actual IaC code')
    version = models.CharField(max_length=50, default='1.0.0')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Storage Configuration
    storage_backend = models.CharField(max_length=20, choices=STORAGE_BACKENDS, default='local')
    storage_bucket = models.CharField(max_length=255, null=True, blank=True)
    storage_path = models.CharField(max_length=255, null=True, blank=True)
    storage_url = models.URLField(max_length=500, null=True, blank=True)
    default_branch = models.CharField(max_length=100, null=True, blank=True, default='master')
    state_facts = models.JSONField(null=True, blank=True, default=dict, help_text='Complete state information from the operation response')
    reports = models.JSONField(null=True, blank=True, default=dict, help_text='Report Card for the operation')

    # Template Metadata
    cloud_provider = models.CharField(max_length=20, choices=CloudOperation.CLOUD_PROVIDERS, null=True, blank=True)
    tags = models.JSONField(default=dict, help_text='Tags for template categorization')
    parameters = models.JSONField(default=dict, help_text='Template parameters and their descriptions')
    outputs = models.JSONField(default=dict, help_text='Template outputs and their descriptions')

    # Version Control
    git_repository = models.URLField(max_length=500, null=True, blank=True)
    git_branch = models.CharField(max_length=100, null=True, blank=True)
    git_commit = models.CharField(max_length=100, null=True, blank=True)

    # AI-related fields for enhanced data
    ai_compliance_score = models.JSONField(default=dict, null=True, blank=True, help_text='AI-generated compliance score for the template')
    ai_security_vulnerabilities = models.JSONField(default=dict, null=True, blank=True, help_text='AI-identified security vulnerabilities in the template')
    ai_template_adopted = models.BooleanField(null=True, blank=True, help_text='Indicates if AI-generated template was adopted/used')
    user_modification_details = models.JSONField(default=dict, null=True, blank=True, help_text='Details of user modifications to AI-generated templates or configurations')

    # AI-related fields
    query_terms = models.JSONField(
        null=True,
        blank=True,
        help_text="Query terms used for AI processing"
    )
    inputs = models.JSONField(
        null=True,
        blank=True,
        help_text="Inputs used for AI processing"
    )
    search_keys = models.JSONField(
        null=True,
        blank=True,
        help_text="Search keys used for AI processing"
    )
    search_results = models.JSONField(
        null=True,
        blank=True,
        help_text="Search results from AI processing"
    )

    # New AI-related Agents and models fields
    ai_model = models.CharField(null=True, blank=True)
    ai_description = models.CharField(null=True, blank=True)
    ai_instruction = models.CharField(null=True, blank=True)
    ai_model_editable_field_1 = models.CharField(null=True, blank=True)
    ai_model_editable_field_2 = models.JSONField(null=True, blank=True, default=dict)
    ai_model_editable_field_3 = models.JSONField(null=True, blank=True, default=dict)
    ai_model_editable_field_4 = models.JSONField(null=True, blank=True, default=dict)
    ai_model_editable_field_5 = models.CharField(null=True, blank=True)
    ai_model_editable_field_6 = models.CharField( null=True, blank=True)
    # Extended editable fields
    extended_editable_field_1 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_2 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_3 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_4 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_5 = models.CharField(max_length=255, null=True, blank=True, default=None)

    # Boolean fields
    extended_boolean_field_1 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_2 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_3 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_4 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_5 = models.BooleanField(null=True, blank=True, default=True)

    # JSON fields
    extended_json_field_1 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_2 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_3 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_4 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_5 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_6 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_7 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_8 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_9 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_10 = models.JSONField(null=True, blank=True, default=None)

    # ForeignKey to CloudOperation to link an IaC template to a specific operation
    # This implies that an IaCTemplate might be generated or specifically associated with a CloudOperation.
    cloud_operation = models.ForeignKey(
        'CloudOperation',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='iac_templates_linked', # Renamed related_name to avoid potential clashes
        help_text='The cloud operation that created or is specifically associated with this IaC template.'
    )

    class Meta:
        ordering = ['-updated_at']
        indexes = [
            models.Index(fields=['format']),
            models.Index(fields=['cloud_provider']),
            models.Index(fields=['is_active']),
            models.Index(fields=['cloud_operation']), # Add index for the new FK
        ]
        verbose_name = 'IaC Template'
        verbose_name_plural = 'IaC Templates'

    def __str__(self):
        return f"{self.name} ({self.get_format_display()})"

    def get_download_url(self):
        """
        Generate a pre-signed URL for downloading the template content
        based on the configured storage backend.
        """
        if self.storage_backend == 'local':
            # Implement local storage URL generation logic here
            return None
        elif self.storage_backend == 's3':
            # Implement S3 pre-signed URL generation logic here
            return None
        elif self.storage_backend == 'azure_blob':
            # Implement Azure Blob Storage SAS URL generation logic here
            return None
        elif self.storage_backend == 'gcs':
            # Implement GCS signed URL generation logic here
            return None
        return None

class SiteSettings(models.Model):
    """
    Site configuration and management model.
    
    Comprehensive model for managing site settings, branding,
    and configuration across workspaces.
    
    Key Features:
    - Site configuration
    - Branding management
    - SEO settings
    - Domain management
    - Media settings
    - Performance config
    - Social integration
    
    Fields:
    - id: UUID primary key
    - workspace: Associated workspace
    - site_identity: Branding settings
    - seo: SEO configuration
    - domain: Domain settings
    - media: Media settings
    - performance: Performance config
    - social_media: Social integration
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE, related_name='site_settings')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Site Identity & Branding
    site_identity = models.JSONField(default=dict, help_text='Site identity and branding settings')
    # SEO Settings
    seo = models.JSONField(default=dict, help_text='SEO settings')
    # Domain & URL Settings
    domain = models.JSONField(default=dict, help_text='Domain and URL settings')
    # Media Settings
    media = models.JSONField(default=dict, help_text='Media settings')
    # Performance Settings
    performance = models.JSONField(default=dict, help_text='Performance settings')
    # Communication Settings
    communication = models.JSONField(default=dict, help_text='Communication settings')
    # Social Media Integration
    social_media = models.JSONField(default=dict, help_text='Social media integration settings')
    # Localization
    localization = models.JSONField(default=dict, help_text='Localization settings')
    # Legal & Compliance
    legal = models.JSONField(default=dict, help_text='Legal and compliance settings')
    # Business Information
    business = models.JSONField(default=dict, help_text='Business information')


     # AI-related fields
    query_terms = models.JSONField(
        null=True,
        blank=True,
        help_text="Query terms used for AI processing"
    )
    inputs = models.JSONField(
        null=True,
        blank=True,
        help_text="Inputs used for AI processing"
    )
    search_keys = models.JSONField(
        null=True,
        blank=True,
        help_text="Search keys used for AI processing"
    )
    search_results = models.JSONField(
        null=True,
        blank=True,
        help_text="Search results from AI processing"
    )
    # Extended editable fields
    extended_editable_field_1 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_2 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_3 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_4 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_5 = models.CharField(max_length=255, null=True, blank=True, default=None)
    
    # Boolean fields
    extended_boolean_field_1 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_2 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_3 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_4 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_5 = models.BooleanField(null=True, blank=True, default=True)
    
    # JSON fields
    extended_json_field_1 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_2 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_3 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_4 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_5 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_6 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_7 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_8 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_9 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_10 = models.JSONField(null=True, blank=True, default=None)
    
    class Meta:
        ordering = ['-updated_at']
        unique_together = ['workspace']
        indexes = [
            models.Index(fields=['workspace']),
        ]
    
    def __str__(self):
        return f"Site Settings - {self.workspace.name}"

# these with Nameservers, ssl are simply part optional part of Cloud Operations
# this does not exclude cloud operations from having their own web hosting management
class WebHosting(models.Model):
    """
    Web Hosting management model.
    
    Manages web hosting configurations and resources across different providers.
    
    Key Features:
    - Hosting configuration
    - Provider management
    - Resource allocation
    - Performance monitoring
    - SSL management
    - Backup configuration
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE, related_name='web_hostings')
    name = models.CharField(max_length=255)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Hosting Configuration
    hosting_provider = models.CharField(max_length=50, choices=CloudOperation.CLOUD_PROVIDERS)
    hosting_plan = models.CharField(max_length=100)
    hosting_region = models.CharField(max_length=100)
    
    # Server Configuration
    server_type = models.CharField(max_length=50)  # e.g., 'dedicated', 'shared', 'vps'
    server_configuration = models.JSONField(default=dict)  # CPU, RAM, Storage specs
    server_os = models.CharField(max_length=100)  # e.g., 'Ubuntu 20.04', 'CentOS 7'
    
    # Website Configuration
    domain_name = models.CharField(max_length=255)
    website_type = models.CharField(max_length=50)  # e.g., 'static', 'wordpress', 'custom'
    php_version = models.CharField(max_length=20, null=True, blank=True)
    database_type = models.CharField(max_length=50, null=True, blank=True)  # e.g., 'mysql', 'postgresql'
    ssl_enabled = models.BooleanField(default=True)
    ssl_provider = models.CharField(max_length=100, null=True, blank=True)
    ssl_expiry = models.DateTimeField(null=True, blank=True)
    
    # Resource Limits
    bandwidth_limit = models.BigIntegerField(null=True, blank=True)  # in GB
    storage_limit = models.BigIntegerField(null=True, blank=True)  # in GB
    email_accounts_limit = models.IntegerField(null=True, blank=True)
    database_limit = models.IntegerField(null=True, blank=True)
    
    # Backup Configuration
    backup_enabled = models.BooleanField(default=True)
    backup_frequency = models.CharField(max_length=50, null=True, blank=True)  # e.g., 'daily', 'weekly'
    backup_retention = models.IntegerField(null=True, blank=True)  # number of days
    last_backup = models.DateTimeField(null=True, blank=True)
    
    # Security
    firewall_enabled = models.BooleanField(default=True)
    firewall_rules = models.JSONField(default=list)
    ddos_protection = models.BooleanField(default=True)
    waf_enabled = models.BooleanField(default=True)
    
    # Monitoring
    monitoring_enabled = models.BooleanField(default=True)
    alert_email = models.EmailField(null=True, blank=True)
    uptime_monitoring = models.BooleanField(default=True)
    resource_monitoring = models.BooleanField(default=True)

    # Extended Configuration
    custom_configuration = models.JSONField(default=dict)
    environment_variables = models.JSONField(default=dict)
    deployment_hooks = models.JSONField(default=dict)

    state_facts = models.JSONField(null=True, blank=True, default=dict, help_text='Complete state information from the operation response')
    reports = models.JSONField(null=True, blank=True, default=dict, help_text='Report Card for the operation')
    session_id = models.CharField(max_length=255, null=True, blank=True, help_text="Unique session ID for specific instance")

     # AI-related fields
    query_terms = models.JSONField(
        null=True,
        blank=True,
        help_text="Query terms used for AI processing"
    )
    inputs = models.JSONField(
        null=True,
        blank=True,
        help_text="Inputs used for AI processing"
    )
    search_keys = models.JSONField(
        null=True,
        blank=True,
        help_text="Search keys used for AI processing"
    )
    search_results = models.JSONField(
        null=True,
        blank=True,
        help_text="Search results from AI processing"
    )
    ai_model = models.CharField(null=True, blank=True)
    ai_instruction = models.CharField(null=True, blank=True)
    ai_model_editable_field_1 = models.CharField(null=True, blank=True)
    ai_model_editable_field_2 = models.JSONField(null=True, blank=True, default=dict)
    ai_model_editable_field_3 = models.JSONField(null=True, blank=True, default=dict)
    ai_model_editable_field_4 = models.JSONField(null=True, blank=True, default=dict)
    ai_model_editable_field_5 = models.CharField(null=True, blank=True)
    ai_model_editable_field_6 = models.CharField( null=True, blank=True)

     # Extended editable fields
    extended_editable_field_1 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_2 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_3 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_4 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_5 = models.CharField(max_length=255, null=True, blank=True, default=None)
    
    # Boolean fields
    extended_boolean_field_1 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_2 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_3 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_4 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_5 = models.BooleanField(null=True, blank=True, default=True)
    
    # JSON fields
    extended_json_field_1 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_2 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_3 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_4 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_5 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_6 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_7 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_8 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_9 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_10 = models.JSONField(null=True, blank=True, default=None)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['workspace']),
            models.Index(fields=['hosting_provider']),
            models.Index(fields=['domain_name']),
        ]

    def __str__(self):
        return f"{self.name} - {self.domain_name}"


class Namespace(models.Model):
    """
    Namespace management model.
    
    Manages deployment namespaces and environments.
    
    Key Features:
    - Environment isolation
    - Resource quotas
    - Access control
    - Monitoring
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE, related_name='namespaces')
    name = models.CharField(max_length=255)
    environment = models.CharField(max_length=50, choices=CloudOperation.ENVIRONMENT_CHOICES)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Namespace Configuration
    description = models.TextField(blank=True)
    labels = models.JSONField(default=dict)
    annotations = models.JSONField(default=dict)
    
    # Resource Quotas
    cpu_limit = models.CharField(max_length=20, null=True, blank=True)
    memory_limit = models.CharField(max_length=20, null=True, blank=True)
    storage_limit = models.CharField(max_length=20, null=True, blank=True)
    pod_limit = models.IntegerField(null=True, blank=True)
    
    # Network Configuration
    network_policies = models.JSONField(default=list)
    ingress_rules = models.JSONField(default=list)
    egress_rules = models.JSONField(default=list)
    
    # Security
    service_accounts = models.JSONField(default=list)
    rbac_rules = models.JSONField(default=list)
    pod_security_policies = models.JSONField(default=list)
    
    # Monitoring
    monitoring_enabled = models.BooleanField(default=True)
    alert_configuration = models.JSONField(default=dict)
    logging_enabled = models.BooleanField(default=True)
    log_retention_days = models.IntegerField(default=30)

    state_facts = models.JSONField(null=True, blank=True, default=dict, help_text='Complete state information from the operation response')
    reports = models.JSONField(null=True, blank=True, default=dict, help_text='Report Card for the operation')

     # AI-related fields
    query_terms = models.JSONField(
        null=True,
        blank=True,
        help_text="Query terms used for AI processing"
    )
    inputs = models.JSONField(
        null=True,
        blank=True,
        help_text="Inputs used for AI processing"
    )
    search_keys = models.JSONField(
        null=True,
        blank=True,
        help_text="Search keys used for AI processing"
    )
    search_results = models.JSONField(
        null=True,
        blank=True,
        help_text="Search results from AI processing"
    )
    ai_model = models.CharField(null=True, blank=True)
    ai_instruction = models.CharField(null=True, blank=True)
    ai_model_editable_field_1 = models.CharField(null=True, blank=True)
    ai_model_editable_field_2 = models.JSONField(null=True, blank=True, default=dict)
    ai_model_editable_field_3 = models.JSONField(null=True, blank=True, default=dict)
    ai_model_editable_field_4 = models.JSONField(null=True, blank=True, default=dict)
    ai_model_editable_field_5 = models.CharField(null=True, blank=True)
    ai_model_editable_field_6 = models.CharField( null=True, blank=True)

     # Extended editable fields
    extended_editable_field_1 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_2 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_3 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_4 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_5 = models.CharField(max_length=255, null=True, blank=True, default=None)
    
    # Boolean fields
    extended_boolean_field_1 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_2 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_3 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_4 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_5 = models.BooleanField(null=True, blank=True, default=True)
    
    # JSON fields
    extended_json_field_1 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_2 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_3 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_4 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_5 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_6 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_7 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_8 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_9 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_10 = models.JSONField(null=True, blank=True, default=None)
    
    class Meta:
        ordering = ['-created_at']
        unique_together = ['workspace', 'name', 'environment']
        indexes = [
            models.Index(fields=['workspace']),
            models.Index(fields=['environment']),
        ]

    def __str__(self):
        return f"{self.name} - {self.environment}"


class DomainRegistrar(models.Model):
    """
    Domain registrar management model.
    
    Manages domain registrations and configurations across providers.
    
    Key Features:
    - Domain registration
    - DNS management
    - SSL certificates
    - Domain transfers
    - Renewals
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE, related_name='domain_registrars')
    name = models.CharField(max_length=255)  # Registrar name
    provider = models.CharField(max_length=50, choices=CloudOperation.CLOUD_PROVIDERS)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Domain Information
    domain_name = models.CharField(max_length=255, unique=True)
    registration_date = models.DateTimeField()
    expiry_date = models.DateTimeField()
    auto_renew = models.BooleanField(default=True)
    domain_status = models.CharField(max_length=50)  # e.g., 'active', 'expired', 'pending'
    
    # Contact Information
    registrant_contact = models.JSONField(default=dict)
    admin_contact = models.JSONField(default=dict)
    technical_contact = models.JSONField(default=dict)
    billing_contact = models.JSONField(default=dict)
    
    # DNS Configuration
    nameservers = models.JSONField(default=list)
    dns_records = models.JSONField(default=list)
    dns_provider = models.CharField(max_length=100, null=True, blank=True)
    
    # SSL/TLS Certificates
    ssl_certificates = models.JSONField(default=list)
    ssl_provider = models.CharField(max_length=100, null=True, blank=True)
    ssl_auto_renewal = models.BooleanField(default=True)
    
    # Domain Privacy
    privacy_protection = models.BooleanField(default=True)
    privacy_provider = models.CharField(max_length=100, null=True, blank=True)
    
    # Domain Lock Settings
    transfer_lock = models.BooleanField(default=True)
    registrar_lock = models.BooleanField(default=True)
    
    # Additional Services
    email_forwarding = models.JSONField(default=dict)
    domain_forwarding = models.JSONField(default=dict)
    dnssec_enabled = models.BooleanField(default=False)

    state_facts = models.JSONField(null=True, blank=True, default=dict, help_text='Complete state information from the operation response')
    reports = models.JSONField(null=True, blank=True, default=dict, help_text='Report Card for the operation')

     # AI-related fields
    query_terms = models.JSONField(
        null=True,
        blank=True,
        help_text="Query terms used for AI processing"
    )
    inputs = models.JSONField(
        null=True,
        blank=True,
        help_text="Inputs used for AI processing"
    )
    search_keys = models.JSONField(
        null=True,
        blank=True,
        help_text="Search keys used for AI processing"
    )
    search_results = models.JSONField(
        null=True,
        blank=True,
        help_text="Search results from AI processing"
    )
    ai_model = models.CharField(null=True, blank=True)
    ai_instruction = models.CharField(null=True, blank=True)
    ai_model_editable_field_1 = models.CharField(null=True, blank=True)
    ai_model_editable_field_2 = models.JSONField(null=True, blank=True, default=dict)
    ai_model_editable_field_3 = models.JSONField(null=True, blank=True, default=dict)
    ai_model_editable_field_4 = models.JSONField(null=True, blank=True, default=dict)
    ai_model_editable_field_5 = models.CharField(null=True, blank=True)
    ai_model_editable_field_6 = models.CharField( null=True, blank=True)

     # Extended editable fields
    extended_editable_field_1 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_2 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_3 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_4 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_5 = models.CharField(max_length=255, null=True, blank=True, default=None)
    
    # Boolean fields
    extended_boolean_field_1 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_2 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_3 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_4 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_5 = models.BooleanField(null=True, blank=True, default=True)
    
    # JSON fields
    extended_json_field_1 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_2 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_3 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_4 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_5 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_6 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_7 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_8 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_9 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_10 = models.JSONField(null=True, blank=True, default=None)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['workspace']),
            models.Index(fields=['domain_name']),
            models.Index(fields=['provider']),
        ]

    def __str__(self):
        return f"{self.domain_name} ({self.provider})"

class CloudMetrics(models.Model):
    """
    Cloud metrics and monitoring data model.
    
    Manages cloud resource metrics and monitoring data across providers.
    
    Key Features:
    - Resource metrics tracking
    - Performance monitoring
    - Usage statistics
    - Multi-cloud support
    - Real-time metrics
    - Historical data
    
    Fields:
    - id: UUID primary key
    - workspace: Associated workspace
    - provider: Cloud provider
    - timestamp: Metric timestamp
    - metric_type: Type of metric
    - metric_data: Metric data
    - resource_id: Resource identifier
    - resource_type: Type of resource
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE, related_name='metrics')
    provider = models.CharField(max_length=50, choices=CloudOperation.CLOUD_PROVIDERS)
    timestamp = models.DateTimeField(auto_now_add=True)
    metric_type = models.CharField(max_length=50)  # e.g., 'cpu', 'memory', 'network'
    metric_data = models.JSONField(default=dict)
    resource_id = models.CharField(max_length=255)
    resource_type = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # New fields for enhanced metrics tracking
    metric_unit = models.CharField(max_length=50, null=True, blank=True)  # e.g., 'bytes', 'percentage', 'count'
    aggregation_method = models.CharField(max_length=50, null=True, blank=True)  # e.g., 'average', 'sum', 'max', 'min'
    threshold_values = models.JSONField(default=dict, null=True, blank=True)  # Alert thresholds
    metric_tags = models.JSONField(default=dict, null=True, blank=True)  # Tags/categories for the metric
    alert_enabled = models.BooleanField(default=False)
    alert_conditions = models.JSONField(default=dict, null=True, blank=True)  # Alert conditions and actions

    state_facts = models.JSONField(null=True, blank=True, default=dict, help_text='Complete state information from the operation response')
    reports = models.JSONField(null=True, blank=True, default=dict, help_text='Report Card for the operation')

    # AI-related fields
    query_terms = models.JSONField(
        null=True,
        blank=True,
        help_text="Query terms used for AI processing"
    )
    inputs = models.JSONField(
        null=True,
        blank=True,
        help_text="Inputs used for AI processing"
    )
    search_keys = models.JSONField(
        null=True,
        blank=True,
        help_text="Search keys used for AI processing"
    )
    search_results = models.JSONField(
        null=True,
        blank=True,
        help_text="Search results from AI processing"
    )

    # Extended editable fields
    extended_editable_field_1 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_2 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_3 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_4 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_5 = models.CharField(max_length=255, null=True, blank=True, default=None)

    # Boolean fields
    extended_boolean_field_1 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_2 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_3 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_4 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_5 = models.BooleanField(null=True, blank=True, default=True)

    # JSON fields
    extended_json_field_1 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_2 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_3 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_4 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_5 = models.JSONField(null=True, blank=True, default=None)

    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['workspace', 'provider', 'timestamp']),
            models.Index(fields=['metric_type', 'resource_id']),
            models.Index(fields=['created_at']),
            models.Index(fields=['updated_at']),
            models.Index(fields=['metric_unit']),  # New index
            models.Index(fields=['alert_enabled'])  # New index
        ]
        verbose_name = 'Cloud Metric'
        verbose_name_plural = 'Cloud Metrics'

    def __str__(self):
        return f"{self.metric_type} - {self.resource_id} ({self.provider})"


class BillingSnapshot(models.Model):
    """
    Billing data snapshot model.
    
    Manages cloud billing data and cost tracking across providers.
    
    Key Features:
    - Cost tracking
    - Billing history
    - Cost breakdown
    - Multi-currency support
    - Cost optimization
    - Usage analytics
    
    Fields:
    - id: UUID primary key
    - workspace: Associated workspace
    - provider: Cloud provider
    - snapshot_date: Date of billing snapshot
    - total_cost: Total cost
    - currency: Currency code
    - breakdown: Cost breakdown
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE, related_name='billing_snapshots')
    provider = models.CharField(max_length=50, choices=CloudOperation.CLOUD_PROVIDERS)
    snapshot_date = models.DateField()
    total_cost = models.DecimalField(max_digits=15, decimal_places=2)
    currency = models.CharField(max_length=10, default='USD')
    breakdown = models.JSONField(default=dict)  # Detailed cost breakdown
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # New fields for enhanced billing tracking
    billing_period_start = models.DateField(null=True, blank=True)
    billing_period_end = models.DateField(null=True, blank=True)
    billing_status = models.CharField(max_length=20, default='pending', choices=[
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('overdue', 'Overdue'),
        ('disputed', 'Disputed'),
        ('cancelled', 'Cancelled')
    ])
    payment_method = models.CharField(max_length=50, null=True, blank=True)
    invoice_number = models.CharField(max_length=100, null=True, blank=True)
    cost_allocation_tags = models.JSONField(default=dict, null=True, blank=True)
    optimization_recommendations = models.JSONField(default=dict, null=True, blank=True)
    payment_due_date = models.DateField(null=True, blank=True)
    payment_date = models.DateField(null=True, blank=True)
    payment_reference = models.CharField(max_length=100, null=True, blank=True)

    # AI-related fields for enhanced data
    ai_savings_estimate = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True, help_text='AI-generated estimate of potential cost savings')
    ai_cost_forecasting = models.JSONField(default=dict, null=True, blank=True, help_text='AI-generated cost forecasts')
    ai_recommendation_accepted = models.BooleanField(null=True, blank=True, help_text='Indicates if AI recommendation was accepted by user')
    ai_output_impact = models.JSONField(default=dict, null=True, blank=True, help_text='Actual impact or outcome of AI-generated recommendations')
    user_modification_details = models.JSONField(default=dict, null=True, blank=True, help_text='Details of user modifications to AI-generated outputs')

    query_terms = models.JSONField(
        null=True,
        blank=True,
        help_text="Query terms used for AI processing"
    )
    inputs = models.JSONField(
        null=True,
        blank=True,
        help_text="Inputs used for AI processing"
    )
    search_keys = models.JSONField(
        null=True,
        blank=True,
        help_text="Search keys used for AI processing"
    )
    search_results = models.JSONField(
        null=True,
        blank=True,
        help_text="Search results from AI processing"
    )

    state_facts = models.JSONField(null=True, blank=True, default=dict, help_text='Complete state information from the operation response')
    reports = models.JSONField(null=True, blank=True, default=dict, help_text='Report Card for the operation')

    # Extended editable fields
    extended_editable_field_1 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_2 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_3 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_4 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_5 = models.CharField(max_length=255, null=True, blank=True, default=None)

    # Boolean fields
    extended_boolean_field_1 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_2 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_3 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_4 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_5 = models.BooleanField(null=True, blank=True, default=True)

    # JSON fields
    extended_json_field_1 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_2 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_3 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_4 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_5 = models.JSONField(null=True, blank=True, default=None)

    class Meta:
        ordering = ['-snapshot_date']
        indexes = [
            models.Index(fields=['workspace', 'provider', 'snapshot_date']),
            models.Index(fields=['created_at']),
            models.Index(fields=['updated_at']),
            models.Index(fields=['billing_status']),  # New index
            models.Index(fields=['payment_due_date']),  # New index
            models.Index(fields=['invoice_number'])  # New index
        ]
        verbose_name = 'Billing Snapshot'
        verbose_name_plural = 'Billing Snapshots'

    def __str__(self):
        return f"{self.provider} - {self.snapshot_date} ({self.currency} {self.total_cost})"


# Django model for managing AI agent queries and recommendations

class AIAgentQuery(models.Model):
    """
    AI Agent Query Management model.
    
    Manages user queries to AI agents for infrastructure recommendations,
    provisioning, analysis, and troubleshooting tasks.
    
    Key Features:
    - Query tracking and management
    - Intent categorization
    - Priority management
    - Status tracking
    - Session grouping
    - Flexible metadata storage
    """
    
    QUERY_TYPES = [
        ('recommendation', 'Recommendation'),
        ('provisioning', 'Provisioning'),
        ('analysis', 'Analysis'),
        ('troubleshooting', 'Troubleshooting'),
        ('optimization', 'Optimization'),
        ('monitoring', 'Monitoring'),
        ('security', 'Security'),
        ('cost_analysis', 'Cost Analysis'),
    ]
    
    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
        ('waiting_input', 'Waiting for Input'),
        ('in_review', 'In Review'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session_id = models.UUIDField(null=True, blank=True, help_text="Group related queries in a session")
    query_text = models.TextField(help_text="The user's query or request")
    query_type = models.CharField(max_length=50, choices=QUERY_TYPES, default='recommendation')
    intent_category = models.CharField(max_length=100, null=True, blank=True, help_text="e.g., 'compute', 'storage', 'networking'")
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='medium')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    metadata = models.JSONField(default=dict, help_text="Flexible storage for query-specific data")
    
    # AI Processing Fields
    ai_confidence_score = models.DecimalField(max_digits=3, decimal_places=2, null=True, blank=True, help_text="AI confidence in understanding the query")
    ai_processing_time_ms = models.IntegerField(null=True, blank=True, help_text="Time taken for AI processing")
    ai_model_used = models.CharField(max_length=100, null=True, blank=True, help_text="AI model version used")
    ai_tokens_consumed = models.IntegerField(null=True, blank=True, help_text="Number of tokens used")
    
    # Timing Fields
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    processed_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    # Context and Results
    context_data = models.JSONField(default=dict, null=True, blank=True, help_text="Additional context for the query")
    response_data = models.JSONField(default=dict, null=True, blank=True, help_text="AI response and results")
    error_details = models.JSONField(default=dict, null=True, blank=True, help_text="Error information if processing failed")
    
    # === OWNERSHIP & TENANT FIELDS (without ForeignKey relationships) ===
    # User Information 
    owner_user_id = models.UUIDField(null=True, blank=True, help_text="UUID of the owning user")
    owner_username = models.CharField(max_length=150, null=True, blank=True, help_text="Username of the owner")
    owner_email = models.EmailField(null=True, blank=True, help_text="Email of the owner")
    
    # Workspace Information
    workspace_id = models.UUIDField(null=True, blank=True, help_text="UUID of the associated workspace")
    workspace_name = models.CharField(max_length=255, null=True, blank=True, help_text="Name of the workspace")
    
    # Organization/Tenant Information  
    tenant_id = models.UUIDField(null=True, blank=True, help_text="UUID of the tenant/organization")
    tenant_name = models.CharField(max_length=255, null=True, blank=True, help_text="Name of the tenant/organization")
    tenant_slug = models.SlugField(max_length=100, null=True, blank=True, help_text="Tenant identifier slug")
    
    # Additional Context
    deployment_environment = models.CharField(max_length=50, null=True, blank=True, 
                                            help_text="Environment: dev, staging, prod")
    deployment_region = models.CharField(max_length=100, null=True, blank=True, 
                                       help_text="Deployment region/location")
    
    # Extended editable fields
    extended_editable_field_1 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_2 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_3 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_4 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_5 = models.CharField(max_length=255, null=True, blank=True, default=None)
    
    # Boolean fields
    extended_boolean_field_1 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_2 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_3 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_4 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_5 = models.BooleanField(null=True, blank=True, default=True)
    
    # JSON fields
    extended_json_field_1 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_2 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_3 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_4 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_5 = models.JSONField(null=True, blank=True, default=None)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['session_id']),
            models.Index(fields=['query_type']),
            models.Index(fields=['status']),
            models.Index(fields=['priority']),
            models.Index(fields=['created_at']),
            models.Index(fields=['processed_at']),
            # New indexes for tenant/user fields
            models.Index(fields=['owner_user_id']),
            models.Index(fields=['workspace_id']),
            models.Index(fields=['tenant_id']),
            models.Index(fields=['tenant_slug']),
        ]
        verbose_name = 'AI Agent Query'
        verbose_name_plural = 'AI Agent Queries'
    
    def __str__(self):
        return f"Query {self.id} - {self.query_type} ({self.status})"


class AIAgentRecommendation(models.Model):
    """
    AI Agent Recommendations model.
    
    Stores AI-generated recommendations for infrastructure improvements,
    cost optimizations, service configurations, and other suggestions.
    
    Key Features:
    - Recommendation tracking
    - Confidence scoring
    - Priority ranking
    - Cost and time estimation
    - Risk assessment
    - Implementation tracking
    """
    
    RECOMMENDATION_TYPES = [
        ('service', 'Service Recommendation'),
        ('configuration', 'Configuration Change'),
        ('optimization', 'Optimization'),
        ('cost_saving', 'Cost Saving'),
        ('security', 'Security Enhancement'),
        ('performance', 'Performance Improvement'),
        ('scaling', 'Scaling Recommendation'),
        ('architecture', 'Architecture Change'),
    ]
    
    RISK_LEVELS = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
        ('implemented', 'Implemented'),
        ('partially_implemented', 'Partially Implemented'),
        ('under_review', 'Under Review'),
        ('expired', 'Expired'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    query_id = models.UUIDField(null=True, blank=True, help_text="Related query ID")
    recommendation_type = models.CharField(max_length=50, choices=RECOMMENDATION_TYPES, default='service')
    title = models.CharField(max_length=255, help_text="Recommendation title")
    description = models.TextField(help_text="Detailed recommendation description")
    
    # Scoring and Priority
    confidence_score = models.DecimalField(max_digits=3, decimal_places=2, null=True, blank=True, 
                                         help_text="AI confidence score (0.00 to 1.00)")
    priority_rank = models.IntegerField(null=True, blank=True, help_text="Ranking within the query")
    
    # Cost and Time Estimates
    estimated_cost = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    estimated_savings = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    implementation_time_minutes = models.IntegerField(null=True, blank=True, help_text="Estimated implementation time")
    
    # Risk Assessment
    risk_level = models.CharField(max_length=20, choices=RISK_LEVELS, default='medium')
    risk_details = models.JSONField(default=dict, null=True, blank=True, help_text="Detailed risk analysis")
    
    # Implementation Details
    prerequisites = models.JSONField(default=list, help_text="List of prerequisites")
    implementation_steps = models.JSONField(default=list, help_text="Step-by-step implementation guide")
    rollback_plan = models.JSONField(default=dict, null=True, blank=True, help_text="Rollback procedures")
    
    # Categorization and Metadata
    tags = models.JSONField(default=list, help_text="Tags for categorization")
    metadata = models.JSONField(default=dict, help_text="Additional recommendation metadata")
    
    # Status and Lifecycle
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='pending')
    expires_at = models.DateTimeField(null=True, blank=True, help_text="When this recommendation expires")
    
    # AI Generation Details
    ai_model_version = models.CharField(max_length=100, null=True, blank=True)
    ai_generation_context = models.JSONField(default=dict, null=True, blank=True)
    ai_similar_recommendations = models.JSONField(default=list, null=True, blank=True, help_text="Similar past recommendations")
    
    # Timing Fields
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    implemented_at = models.DateTimeField(null=True, blank=True)
    
    # Results and Feedback
    implementation_results = models.JSONField(default=dict, null=True, blank=True, help_text="Actual results after implementation")
    user_feedback = models.JSONField(default=dict, null=True, blank=True, help_text="User feedback on the recommendation")
    
    # === OWNERSHIP & TENANT FIELDS (without ForeignKey relationships) ===
    # User Information 
    owner_user_id = models.UUIDField(null=True, blank=True, help_text="UUID of the owning user")
    owner_username = models.CharField(max_length=150, null=True, blank=True, help_text="Username of the owner")
    owner_email = models.EmailField(null=True, blank=True, help_text="Email of the owner")
    
    # Workspace Information
    workspace_id = models.UUIDField(null=True, blank=True, help_text="UUID of the associated workspace")
    workspace_name = models.CharField(max_length=255, null=True, blank=True, help_text="Name of the workspace")
    
    # Organization/Tenant Information  
    tenant_id = models.UUIDField(null=True, blank=True, help_text="UUID of the tenant/organization")
    tenant_name = models.CharField(max_length=255, null=True, blank=True, help_text="Name of the tenant/organization")
    tenant_slug = models.SlugField(max_length=100, null=True, blank=True, help_text="Tenant identifier slug")
    
    # Additional Context
    deployment_environment = models.CharField(max_length=50, null=True, blank=True, 
                                            help_text="Environment: dev, staging, prod")
    deployment_region = models.CharField(max_length=100, null=True, blank=True, 
                                       help_text="Deployment region/location")
    
    # Extended editable fields
    extended_editable_field_1 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_2 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_3 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_4 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_5 = models.CharField(max_length=255, null=True, blank=True, default=None)
    
    # Boolean fields
    extended_boolean_field_1 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_2 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_3 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_4 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_5 = models.BooleanField(null=True, blank=True, default=True)
    
    # JSON fields
    extended_json_field_1 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_2 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_3 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_4 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_5 = models.JSONField(null=True, blank=True, default=None)
    
    class Meta:
        ordering = ['-priority_rank', '-confidence_score', '-created_at']
        indexes = [
            models.Index(fields=['query_id']),
            models.Index(fields=['recommendation_type']),
            models.Index(fields=['status']),
            models.Index(fields=['risk_level']),
            models.Index(fields=['confidence_score']),
            models.Index(fields=['priority_rank']),
            models.Index(fields=['created_at']),
            models.Index(fields=['expires_at']),
            # New indexes for tenant/user fields
            models.Index(fields=['owner_user_id']),
            models.Index(fields=['workspace_id']),
            models.Index(fields=['tenant_id']),
            models.Index(fields=['tenant_slug']),
        ]
        verbose_name = 'AI Agent Recommendation'
        verbose_name_plural = 'AI Agent Recommendations'
    
    def __str__(self):
        return f"{self.title} - {self.recommendation_type} (Score: {self.confidence_score})"


class MCPServerRegistry(models.Model):
    """
    Model Context Protocol (MCP) Server Registry model.
    
    Manages registration and lifecycle of MCP servers that provide
    tools and resources for AI agents to interact with various systems.
    
    Key Features:
    - MCP server registration
    - Capability management
    - Connection tracking
    - Health monitoring
    - Authentication management
    - Protocol version support
    """
    
    SERVER_TYPES = [
        ('cloud_provider', 'Cloud Provider'),
        ('monitoring', 'Monitoring'),
        ('database', 'Database'),
        ('security', 'Security'),
        ('infrastructure', 'Infrastructure'),
        ('analytics', 'Analytics'),
        ('communication', 'Communication'),
        ('storage', 'Storage'),
        ('networking', 'Networking'),
        ('custom', 'Custom'),
    ]
    
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('error', 'Error'),
        ('connecting', 'Connecting'),
        ('disconnected', 'Disconnected'),
        ('maintenance', 'Maintenance'),
        ('deprecated', 'Deprecated'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255, unique=True, help_text="Unique server name")
    description = models.TextField(null=True, blank=True, help_text="Server description")
    server_type = models.CharField(max_length=50, choices=SERVER_TYPES, default='custom')
    
    # Connection Details
    connection_string = models.CharField(max_length=1000, help_text="MCP connection details")
    protocol_version = models.CharField(max_length=20, default='2024-11-05', help_text="MCP protocol version")
    endpoint_url = models.URLField(null=True, blank=True, help_text="Server endpoint URL")
    
    # Capabilities and Configuration
    capabilities = models.JSONField(default=dict, help_text="MCP capabilities advertisement")
    configuration = models.JSONField(default=dict, help_text="Server-specific configuration")
    authentication = models.JSONField(default=dict, help_text="Authentication details (encrypted)")
    
    # Status and Health
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='inactive')
    last_heartbeat = models.DateTimeField(null=True, blank=True)
    health_check_url = models.URLField(null=True, blank=True)
    health_check_interval = models.IntegerField(default=300, help_text="Health check interval in seconds")
    
    # Error Handling
    error_message = models.TextField(null=True, blank=True)
    retry_count = models.IntegerField(default=0)
    max_retries = models.IntegerField(default=3)
    retry_delay_seconds = models.IntegerField(default=60)
    
    # Server Management
    is_system = models.BooleanField(default=False, help_text="System vs user-defined servers")
    is_enabled = models.BooleanField(default=True)
    version = models.CharField(max_length=50, null=True, blank=True, help_text="Server version")
    
    # Performance and Usage
    total_requests = models.BigIntegerField(default=0)
    successful_requests = models.BigIntegerField(default=0)
    failed_requests = models.BigIntegerField(default=0)
    average_response_time_ms = models.FloatField(null=True, blank=True)
    
    # Rate Limiting
    rate_limit_per_minute = models.IntegerField(default=60)
    rate_limit_per_hour = models.IntegerField(default=3600)
    current_usage_count = models.IntegerField(default=0)
    
    # Timing Fields
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_accessed = models.DateTimeField(null=True, blank=True)
    
    # Metadata and Tags
    tags = models.JSONField(default=list, help_text="Server tags for categorization")
    metadata = models.JSONField(default=dict, help_text="Additional server metadata")
    
    # Security and Compliance
    security_level = models.CharField(max_length=20, default='standard', 
                                    help_text="Security level: basic, standard, high, critical")
    compliance_requirements = models.JSONField(default=list, help_text="Compliance requirements")
    access_permissions = models.JSONField(default=dict, help_text="Access control permissions")
    
    # === OWNERSHIP & TENANT FIELDS (without ForeignKey relationships) ===
    # User Information 
    owner_user_id = models.UUIDField(null=True, blank=True, help_text="UUID of the owning user")
    owner_username = models.CharField(max_length=150, null=True, blank=True, help_text="Username of the owner")
    owner_email = models.EmailField(null=True, blank=True, help_text="Email of the owner")
    
    # Workspace Information
    workspace_id = models.UUIDField(null=True, blank=True, help_text="UUID of the associated workspace")
    workspace_name = models.CharField(max_length=255, null=True, blank=True, help_text="Name of the workspace")
    
    # Organization/Tenant Information  
    tenant_id = models.UUIDField(null=True, blank=True, help_text="UUID of the tenant/organization")
    tenant_name = models.CharField(max_length=255, null=True, blank=True, help_text="Name of the tenant/organization")
    tenant_slug = models.SlugField(max_length=100, null=True, blank=True, help_text="Tenant identifier slug")
    
    # Additional Context
    deployment_environment = models.CharField(max_length=50, null=True, blank=True, 
                                            help_text="Environment: dev, staging, prod")
    deployment_region = models.CharField(max_length=100, null=True, blank=True, 
                                       help_text="Deployment region/location")
    
    # Extended editable fields
    extended_editable_field_1 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_2 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_3 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_4 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_5 = models.CharField(max_length=255, null=True, blank=True, default=None)
    
    # Boolean fields
    extended_boolean_field_1 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_2 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_3 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_4 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_5 = models.BooleanField(null=True, blank=True, default=True)
    
    # JSON fields
    extended_json_field_1 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_2 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_3 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_4 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_5 = models.JSONField(null=True, blank=True, default=None)
    
    class Meta:
        ordering = ['name']
        indexes = [
            models.Index(fields=['name']),
            models.Index(fields=['server_type']),
            models.Index(fields=['status']),
            models.Index(fields=['is_system']),
            models.Index(fields=['is_enabled']),
            models.Index(fields=['last_heartbeat']),
            models.Index(fields=['created_at']),
            models.Index(fields=['last_accessed']),
            # New indexes for tenant/user fields
            models.Index(fields=['owner_user_id']),
            models.Index(fields=['workspace_id']),
            models.Index(fields=['tenant_id']),
            models.Index(fields=['tenant_slug']),
            models.Index(fields=['deployment_environment']),
        ]
        verbose_name = 'MCP Server Registry'
        verbose_name_plural = 'MCP Server Registries'
    
    def __str__(self):
        return f"{self.name} ({self.server_type}) - {self.status}"


class AIAgentConfiguration(models.Model):
    """
    AI Agent Configuration model.
    
    Manages system-wide and organization-specific configurations for AI agents,
    including model settings, API limits, cost thresholds, security rules,
    and MCP-specific configurations.
    
    Key Features:
    - Hierarchical configuration management
    - AI model configuration
    - API rate limiting
    - Cost management
    - Security policies
    - MCP settings
    - Environment-specific configs
    """
    
    CONFIG_TYPES = [
        ('ai_model', 'AI Model Configuration'),
        ('api_limits', 'API Rate Limits'),
        ('cost_thresholds', 'Cost Thresholds'),
        ('security_rules', 'Security Rules'),
        ('mcp_settings', 'MCP Settings'),
        ('agent_behavior', 'Agent Behavior'),
        ('integration_settings', 'Integration Settings'),
        ('performance_tuning', 'Performance Tuning'),
        ('logging_config', 'Logging Configuration'),
        ('notification_settings', 'Notification Settings'),
        ('workflow_defaults', 'Workflow Defaults'),
        ('resource_limits', 'Resource Limits'),
    ]
    
    SCOPE_CHOICES = [
        ('global', 'Global'),
        ('organization', 'Organization'),
        ('workspace', 'Workspace'),
        ('user', 'User'),
        ('environment', 'Environment'),
    ]
    
    ENVIRONMENT_CHOICES = [
        ('development', 'Development'),
        ('staging', 'Staging'),
        ('production', 'Production'),
        ('testing', 'Testing'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    config_key = models.CharField(max_length=255, help_text="Unique configuration key")
    config_value = models.JSONField(help_text="Configuration value (JSON format)")
    config_type = models.CharField(max_length=50, choices=CONFIG_TYPES, default='ai_model')
    
    # Scope and Hierarchy
    scope = models.CharField(max_length=20, choices=SCOPE_CHOICES, default='global')
    environment = models.CharField(max_length=20, choices=ENVIRONMENT_CHOICES, null=True, blank=True)
    
    # Configuration Metadata
    description = models.TextField(null=True, blank=True, help_text="Configuration description")
    version = models.CharField(max_length=20, default='1.0.0', help_text="Configuration version")
    schema_version = models.CharField(max_length=20, default='1.0', help_text="Schema version for validation")
    
    # State Management
    is_active = models.BooleanField(default=True)
    is_encrypted = models.BooleanField(default=False, help_text="Whether config value is encrypted")
    is_readonly = models.BooleanField(default=False, help_text="Whether config is read-only")
    requires_restart = models.BooleanField(default=False, help_text="Whether changes require service restart")
    
    # Validation and Constraints
    validation_schema = models.JSONField(default=dict, null=True, blank=True, help_text="JSON schema for value validation")
    constraints = models.JSONField(default=dict, null=True, blank=True, help_text="Additional constraints")
    default_value = models.JSONField(null=True, blank=True, help_text="Default value if config is not set")
    
    # Timing and History
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    effective_from = models.DateTimeField(null=True, blank=True, help_text="When config becomes effective")
    effective_until = models.DateTimeField(null=True, blank=True, help_text="When config expires")
    last_applied = models.DateTimeField(null=True, blank=True, help_text="When config was last applied")
    
    # Change Management
    change_reason = models.TextField(null=True, blank=True, help_text="Reason for the configuration change")
    previous_value = models.JSONField(null=True, blank=True, help_text="Previous configuration value")
    rollback_available = models.BooleanField(default=True, help_text="Whether rollback is available")
    
    # Dependencies and Relationships
    depends_on = models.JSONField(default=list, help_text="List of config keys this depends on")
    affects = models.JSONField(default=list, help_text="List of config keys affected by this")
    parent_config = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, 
                                    related_name='child_configs', help_text="Parent configuration")
    
    # Monitoring and Alerts
    monitoring_enabled = models.BooleanField(default=False)
    alert_on_change = models.BooleanField(default=False)
    usage_tracking = models.BooleanField(default=True)
    access_count = models.BigIntegerField(default=0)
    last_accessed = models.DateTimeField(null=True, blank=True)
    
    # Security and Access Control
    access_level = models.CharField(max_length=20, default='standard', 
                                  help_text="Access level: public, standard, restricted, confidential")
    allowed_roles = models.JSONField(default=list, help_text="Roles allowed to modify this config")
    audit_trail = models.JSONField(default=list, help_text="Audit trail of changes")
    
    # AI Model Specific Fields
    ai_model_provider = models.CharField(max_length=100, null=True, blank=True, 
                                       help_text="AI model provider (OpenAI, Anthropic, etc.)")
    ai_model_name = models.CharField(max_length=100, null=True, blank=True, 
                                   help_text="Specific AI model name")
    ai_model_version = models.CharField(max_length=50, null=True, blank=True, 
                                      help_text="AI model version")
    
    # Performance and Resource Management
    cache_ttl_seconds = models.IntegerField(default=300, help_text="Cache TTL in seconds")
    priority = models.IntegerField(default=100, help_text="Configuration priority (1-1000)")
    resource_weight = models.FloatField(default=1.0, help_text="Resource allocation weight")
    
    # Integration Settings
    webhook_url = models.URLField(null=True, blank=True, help_text="Webhook for config changes")
    external_sync = models.BooleanField(default=False, help_text="Sync with external systems")
    sync_frequency = models.IntegerField(default=3600, help_text="Sync frequency in seconds")
    
    # === OWNERSHIP & TENANT FIELDS (without ForeignKey relationships) ===
    # User Information 
    owner_user_id = models.UUIDField(null=True, blank=True, help_text="UUID of the owning user")
    owner_username = models.CharField(max_length=150, null=True, blank=True, help_text="Username of the owner")
    owner_email = models.EmailField(null=True, blank=True, help_text="Email of the owner")
    
    # Workspace Information
    workspace_id = models.UUIDField(null=True, blank=True, help_text="UUID of the associated workspace")
    workspace_name = models.CharField(max_length=255, null=True, blank=True, help_text="Name of the workspace")
    
    # Organization/Tenant Information  
    tenant_id = models.UUIDField(null=True, blank=True, help_text="UUID of the tenant/organization")
    tenant_name = models.CharField(max_length=255, null=True, blank=True, help_text="Name of the tenant/organization")
    tenant_slug = models.SlugField(max_length=100, null=True, blank=True, help_text="Tenant identifier slug")
    
    # Additional Context
    deployment_environment = models.CharField(max_length=50, null=True, blank=True, 
                                            help_text="Environment: dev, staging, prod")
    deployment_region = models.CharField(max_length=100, null=True, blank=True, 
                                       help_text="Deployment region/location")
    
    # Extended editable fields for future flexibility
    extended_editable_field_1 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_2 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_3 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_4 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_5 = models.CharField(max_length=255, null=True, blank=True, default=None)
    
    # Boolean fields
    extended_boolean_field_1 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_2 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_3 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_4 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_5 = models.BooleanField(null=True, blank=True, default=True)
    
    # JSON fields for additional flexibility
    extended_json_field_1 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_2 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_3 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_4 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_5 = models.JSONField(null=True, blank=True, default=None)
    
    class Meta:
        ordering = ['scope', 'config_type', 'config_key']
        indexes = [
            models.Index(fields=['config_key']),
            models.Index(fields=['config_type']),
            models.Index(fields=['scope']),
            models.Index(fields=['environment']),
            models.Index(fields=['is_active']),
            models.Index(fields=['effective_from']),
            models.Index(fields=['effective_until']),
            models.Index(fields=['priority']),
            models.Index(fields=['last_accessed']),
            # New indexes for tenant/user fields
            models.Index(fields=['owner_user_id']),
            models.Index(fields=['workspace_id']),
            models.Index(fields=['tenant_id']),
            models.Index(fields=['tenant_slug']),
        ]
        verbose_name = 'AI Agent Configuration'
        verbose_name_plural = 'AI Agent Configurations'
        constraints = [
            models.UniqueConstraint(
                fields=['config_key', 'scope', 'environment'],
                name='unique_config_key_scope_environment'
            )
        ]
    
    def __str__(self):
        return f"{self.config_key} ({self.scope}) - {self.config_type}"
    
    def get_effective_value(self):
        """
        Get the effective configuration value, considering hierarchy and inheritance.
        """
        if self.is_active and self.is_effective():
            return self.config_value
        return self.default_value
    
    def is_effective(self):
        """
        Check if the configuration is currently effective based on time constraints.
        """
        now = timezone.now()
        if self.effective_from and now < self.effective_from:
            return False
        if self.effective_until and now > self.effective_until:
            return False
        return True
    
    def increment_access_count(self):
        """
        Increment the access count and update last accessed timestamp.
        """
        self.access_count += 1
        self.last_accessed = timezone.now()
        self.save(update_fields=['access_count', 'last_accessed'])
    
    def add_audit_entry(self, action, user_id=None, details=None):
        """
        Add an entry to the audit trail.
        """
        audit_entry = {
            'timestamp': timezone.now().isoformat(),
            'action': action,
            'user_id': user_id,
            'details': details or {}
        }
        
        if not isinstance(self.audit_trail, list):
            self.audit_trail = []
        
        self.audit_trail.append(audit_entry)
        
        # Keep only the last 100 audit entries
        if len(self.audit_trail) > 100:
            self.audit_trail = self.audit_trail[-100:]
        
        self.save(update_fields=['audit_trail'])
    
    def save(self, *args, **kwargs):
        """
        Override save to handle change tracking and validation.
        """
        # Track previous value for audit trail
        if self.pk:
            try:
                old_instance = AIAgentConfiguration.objects.get(pk=self.pk)
                if old_instance.config_value != self.config_value:
                    self.previous_value = old_instance.config_value
            except AIAgentConfiguration.DoesNotExist:
                pass
        
        super().save(*args, **kwargs)


class ChatConversation(models.Model):
    """
    Chat Conversation model for ChatGPT-like interface.
    
    Manages chat sessions between users and AI agents for infrastructure
    management, providing a conversational interface for cloud operations.
    
    Key Features:
    - Multi-turn conversations
    - Context preservation
    - Agent specialization
    - Conversation threading
    - Session management
    """
    
    CONVERSATION_TYPES = [
        ('general', 'General Chat'),
        ('infrastructure', 'Infrastructure Support'),
        ('troubleshooting', 'Troubleshooting'),
        ('provisioning', 'Resource Provisioning'),
        ('monitoring', 'Monitoring & Alerts'),
        ('optimization', 'Performance Optimization'),
        ('security', 'Security Analysis'),
        ('cost_management', 'Cost Management'),
        ('network_analysis', 'Network Analysis'),
        ('automation', 'Workflow Automation'),
    ]
    
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('paused', 'Paused'),
        ('completed', 'Completed'),
        ('archived', 'Archived'),
        ('escalated', 'Escalated'),
        ('timeout', 'Timeout'),
    ]
    
    AGENT_TYPES = [
        ('cloud_agent', 'Cloud Agent'),
        ('network_agent', 'Network Agent'),
        ('security_agent', 'Security Agent'),
        ('cost_agent', 'Cost Optimization Agent'),
        ('general_agent', 'General Infrastructure Agent'),
        ('troubleshooting_agent', 'Troubleshooting Agent'),
        ('automation_agent', 'Automation Agent'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=255, null=True, blank=True, help_text="Conversation title")
    conversation_type = models.CharField(max_length=50, choices=CONVERSATION_TYPES, default='general')
    agent_type = models.CharField(max_length=50, choices=AGENT_TYPES, default='general_agent')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    
    # Context and State
    context_data = models.JSONField(default=dict, help_text="Conversation context and memory")
    conversation_summary = models.TextField(null=True, blank=True, help_text="AI-generated conversation summary")
    current_topic = models.CharField(max_length=255, null=True, blank=True, help_text="Current conversation topic")
    
    # Agent Configuration
    agent_personality = models.JSONField(default=dict, help_text="Agent personality and behavior settings")
    agent_capabilities = models.JSONField(default=list, help_text="Available agent capabilities")
    agent_knowledge_base = models.JSONField(default=dict, help_text="Agent-specific knowledge and context")
    
    # Timing and Lifecycle
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_activity = models.DateTimeField(auto_now=True)
    expires_at = models.DateTimeField(null=True, blank=True, help_text="When conversation expires")
    
    # Metrics and Analytics
    message_count = models.IntegerField(default=0)
    user_satisfaction_score = models.DecimalField(max_digits=3, decimal_places=2, null=True, blank=True)
    resolution_status = models.CharField(max_length=50, null=True, blank=True)
    escalation_reason = models.TextField(null=True, blank=True)
    
    # Integration with Infrastructure
    related_workspace_id = models.UUIDField(null=True, blank=True, help_text="Related workspace")
    related_operations = models.JSONField(default=list, help_text="Related cloud operations")
    related_queries = models.JSONField(default=list, help_text="Related AI queries")
    
    # Advanced Features
    conversation_tags = models.JSONField(default=list, help_text="Tags for categorization")
    bookmarked = models.BooleanField(default=False)
    priority_level = models.CharField(max_length=20, default='normal', 
                                    choices=[('low', 'Low'), ('normal', 'Normal'), ('high', 'High'), ('urgent', 'Urgent')])
    
    # === OWNERSHIP & TENANT FIELDS (without ForeignKey relationships) ===
    # User Information 
    owner_user_id = models.UUIDField(null=True, blank=True, help_text="UUID of the owning user")
    owner_username = models.CharField(max_length=150, null=True, blank=True, help_text="Username of the owner")
    owner_email = models.EmailField(null=True, blank=True, help_text="Email of the owner")
    
    # Workspace Information
    workspace_id = models.UUIDField(null=True, blank=True, help_text="UUID of the associated workspace")
    workspace_name = models.CharField(max_length=255, null=True, blank=True, help_text="Name of the workspace")
    
    # Organization/Tenant Information  
    tenant_id = models.UUIDField(null=True, blank=True, help_text="UUID of the tenant/organization")
    tenant_name = models.CharField(max_length=255, null=True, blank=True, help_text="Name of the tenant/organization")
    tenant_slug = models.SlugField(max_length=100, null=True, blank=True, help_text="Tenant identifier slug")
    
    # Additional Context
    deployment_environment = models.CharField(max_length=50, null=True, blank=True, 
                                            help_text="Environment: dev, staging, prod")
    deployment_region = models.CharField(max_length=100, null=True, blank=True, 
                                       help_text="Deployment region/location")
    
    # Extended editable fields
    extended_editable_field_1 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_2 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_3 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_4 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_5 = models.CharField(max_length=255, null=True, blank=True, default=None)
    
    # Boolean fields
    extended_boolean_field_1 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_2 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_3 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_4 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_5 = models.BooleanField(null=True, blank=True, default=True)
    
    # JSON fields
    extended_json_field_1 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_2 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_3 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_4 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_5 = models.JSONField(null=True, blank=True, default=None)
    
    class Meta:
        ordering = ['-last_activity']
        indexes = [
            models.Index(fields=['conversation_type']),
            models.Index(fields=['agent_type']),
            models.Index(fields=['status']),
            models.Index(fields=['last_activity']),
            models.Index(fields=['created_at']),
            models.Index(fields=['related_workspace_id']),
            models.Index(fields=['priority_level']),
            # New indexes for tenant/user fields
            models.Index(fields=['owner_user_id']),
            models.Index(fields=['workspace_id']),
            models.Index(fields=['tenant_id']),
            models.Index(fields=['tenant_slug']),
        ]
        verbose_name = 'Chat Conversation'
        verbose_name_plural = 'Chat Conversations'
    
    def __str__(self):
        return f"{self.title or f'Conversation {self.id}'} - {self.agent_type}"


class ChatMessage(models.Model):
    """
    Chat Message model for individual messages in conversations.
    
    Stores individual messages, responses, and metadata for ChatGPT-like
    interface including message threading, reactions, and real-time features.
    
    Key Features:
    - Message threading
    - Real-time status tracking
    - Rich content support
    - Message reactions
    - Editing and versioning
    """
    
    MESSAGE_TYPES = [
        ('user_message', 'User Message'),
        ('agent_response', 'Agent Response'),
        ('system_message', 'System Message'),
        ('error_message', 'Error Message'),
        ('notification', 'Notification'),
        ('action_result', 'Action Result'),
        ('file_upload', 'File Upload'),
        ('code_snippet', 'Code Snippet'),
        ('infrastructure_status', 'Infrastructure Status'),
    ]
    
    STATUS_CHOICES = [
        ('sending', 'Sending'),
        ('sent', 'Sent'),
        ('delivered', 'Delivered'),
        ('read', 'Read'),
        ('failed', 'Failed'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
    ]
    
    CONTENT_TYPES = [
        ('text', 'Text'),
        ('markdown', 'Markdown'),
        ('json', 'JSON'),
        ('code', 'Code'),
        ('file', 'File'),
        ('image', 'Image'),
        ('chart', 'Chart'),
        ('table', 'Table'),
        ('infrastructure_diagram', 'Infrastructure Diagram'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    conversation = models.ForeignKey(ChatConversation, on_delete=models.CASCADE, related_name='messages')
    
    # Message Content
    content = models.TextField(help_text="Message content")
    content_type = models.CharField(max_length=30, choices=CONTENT_TYPES, default='text')
    message_type = models.CharField(max_length=30, choices=MESSAGE_TYPES, default='user_message')
    
    # Message Metadata
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='sent')
    is_edited = models.BooleanField(default=False)
    edit_count = models.IntegerField(default=0)
    original_content = models.TextField(null=True, blank=True, help_text="Original content before edits")
    
    # Timing
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    read_at = models.DateTimeField(null=True, blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    
    # AI Processing
    ai_processing_time_ms = models.IntegerField(null=True, blank=True)
    ai_model_used = models.CharField(max_length=100, null=True, blank=True)
    ai_tokens_used = models.IntegerField(null=True, blank=True)
    ai_confidence_score = models.DecimalField(max_digits=3, decimal_places=2, null=True, blank=True)
    
    # Message Threading and Context
    parent_message = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='replies')
    thread_id = models.UUIDField(null=True, blank=True, help_text="Thread identifier")
    sequence_number = models.IntegerField(help_text="Message order in conversation")
    
    # Rich Content and Attachments
    attachments = models.JSONField(default=list, help_text="File attachments and media")
    code_snippets = models.JSONField(default=list, help_text="Code snippets in the message")
    infrastructure_references = models.JSONField(default=list, help_text="Referenced infrastructure components")
    
    # User Interaction
    reactions = models.JSONField(default=dict, help_text="Message reactions (likes, etc.)")
    flagged = models.BooleanField(default=False)
    flagged_reason = models.CharField(max_length=255, null=True, blank=True)
    
    # Action and Tool Integration
    triggered_actions = models.JSONField(default=list, help_text="Actions triggered by this message")
    tool_calls = models.JSONField(default=list, help_text="MCP tool calls made")
    action_results = models.JSONField(default=dict, help_text="Results from triggered actions")
    
    # Context and Memory
    context_used = models.JSONField(default=dict, help_text="Context information used for this message")
    memory_updated = models.JSONField(default=dict, help_text="Memory updates from this message")
    
    # === OWNERSHIP & TENANT FIELDS (without ForeignKey relationships) ===
    # User Information 
    owner_user_id = models.UUIDField(null=True, blank=True, help_text="UUID of the owning user")
    owner_username = models.CharField(max_length=150, null=True, blank=True, help_text="Username of the owner")
    owner_email = models.EmailField(null=True, blank=True, help_text="Email of the owner")
    
    # Workspace Information
    workspace_id = models.UUIDField(null=True, blank=True, help_text="UUID of the associated workspace")
    workspace_name = models.CharField(max_length=255, null=True, blank=True, help_text="Name of the workspace")
    
    # Organization/Tenant Information  
    tenant_id = models.UUIDField(null=True, blank=True, help_text="UUID of the tenant/organization")
    tenant_name = models.CharField(max_length=255, null=True, blank=True, help_text="Name of the tenant/organization")
    tenant_slug = models.SlugField(max_length=100, null=True, blank=True, help_text="Tenant identifier slug")
    
    # Additional Context
    deployment_environment = models.CharField(max_length=50, null=True, blank=True, 
                                            help_text="Environment: dev, staging, prod")
    deployment_region = models.CharField(max_length=100, null=True, blank=True, 
                                       help_text="Deployment region/location")
    
    # Extended editable fields
    extended_editable_field_1 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_2 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_3 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_4 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_5 = models.CharField(max_length=255, null=True, blank=True, default=None)
    
    # Boolean fields
    extended_boolean_field_1 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_2 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_3 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_4 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_5 = models.BooleanField(null=True, blank=True, default=True)
    
    # JSON fields
    extended_json_field_1 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_2 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_3 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_4 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_5 = models.JSONField(null=True, blank=True, default=None)
    
    class Meta:
        ordering = ['sequence_number', 'created_at']
        indexes = [
            models.Index(fields=['conversation', 'sequence_number']),
            models.Index(fields=['message_type']),
            models.Index(fields=['status']),
            models.Index(fields=['created_at']),
            models.Index(fields=['thread_id']),
            models.Index(fields=['parent_message']),
            # New indexes for tenant/user fields
            models.Index(fields=['owner_user_id']),
            models.Index(fields=['workspace_id']),
            models.Index(fields=['tenant_id']),
            models.Index(fields=['tenant_slug']),
        ]
        verbose_name = 'Chat Message'
        verbose_name_plural = 'Chat Messages'
    
    def __str__(self):
        return f"{self.message_type} - {self.content[:50]}..."


class AgentSession(models.Model):
    """
    Agent Session model for managing active agent sessions.
    
    Tracks active agent sessions, their state, and real-time capabilities
    for providing continuous, stateful interactions with users.
    
    Key Features:
    - Session state management
    - Real-time capabilities
    - Resource allocation
    - Performance monitoring
    - Multi-agent coordination
    """
    
    SESSION_TYPES = [
        ('chat', 'Chat Session'),
        ('automation', 'Automation Session'),
        ('monitoring', 'Monitoring Session'),
        ('analysis', 'Analysis Session'),
        ('troubleshooting', 'Troubleshooting Session'),
        ('provisioning', 'Provisioning Session'),
    ]
    
    STATUS_CHOICES = [
        ('initializing', 'Initializing'),
        ('active', 'Active'),
        ('idle', 'Idle'),
        ('busy', 'Busy'),
        ('paused', 'Paused'),
        ('terminated', 'Terminated'),
        ('error', 'Error'),
        ('timeout', 'Timeout'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session_token = models.CharField(max_length=255, unique=True, help_text="Unique session token")
    session_type = models.CharField(max_length=30, choices=SESSION_TYPES, default='chat')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='initializing')
    
    # Agent Configuration
    agent_type = models.CharField(max_length=50, choices=ChatConversation.AGENT_TYPES, default='general_agent')
    agent_version = models.CharField(max_length=50, default='1.0.0')
    agent_capabilities = models.JSONField(default=list, help_text="Active agent capabilities")
    agent_config = models.ForeignKey(AIAgentConfiguration, on_delete=models.SET_NULL, null=True, blank=True)
    
    # Session State
    session_state = models.JSONField(default=dict, help_text="Current session state")
    context_memory = models.JSONField(default=dict, help_text="Session memory and context")
    working_memory = models.JSONField(default=dict, help_text="Temporary working memory")
    
    # Resource Management
    allocated_resources = models.JSONField(default=dict, help_text="Allocated compute resources")
    resource_limits = models.JSONField(default=dict, help_text="Resource usage limits")
    current_usage = models.JSONField(default=dict, help_text="Current resource usage")
    
    # Timing and Lifecycle
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_activity = models.DateTimeField(auto_now=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    
    # Performance Metrics
    total_requests = models.BigIntegerField(default=0)
    successful_requests = models.BigIntegerField(default=0)
    failed_requests = models.BigIntegerField(default=0)
    average_response_time_ms = models.FloatField(null=True, blank=True)
    
    # Real-time Features
    websocket_connections = models.JSONField(default=list, help_text="Active WebSocket connections")
    notification_preferences = models.JSONField(default=dict, help_text="User notification preferences")
    real_time_enabled = models.BooleanField(default=True)
    
    # Multi-agent Coordination
    parent_session = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='child_sessions')
    collaboration_sessions = models.JSONField(default=list, help_text="Connected collaborative sessions")
    handoff_history = models.JSONField(default=list, help_text="Agent handoff history")
    
    # Integration Points
    active_conversations = models.JSONField(default=list, help_text="Active conversation IDs")
    mcp_servers = models.JSONField(default=list, help_text="Connected MCP servers")
    tool_usage = models.JSONField(default=dict, help_text="Tool usage statistics")
    
    # === OWNERSHIP & TENANT FIELDS (without ForeignKey relationships) ===
    # User Information 
    owner_user_id = models.UUIDField(null=True, blank=True, help_text="UUID of the owning user")
    owner_username = models.CharField(max_length=150, null=True, blank=True, help_text="Username of the owner")
    owner_email = models.EmailField(null=True, blank=True, help_text="Email of the owner")
    
    # Workspace Information
    workspace_id = models.UUIDField(null=True, blank=True, help_text="UUID of the associated workspace")
    workspace_name = models.CharField(max_length=255, null=True, blank=True, help_text="Name of the workspace")
    
    # Organization/Tenant Information  
    tenant_id = models.UUIDField(null=True, blank=True, help_text="UUID of the tenant/organization")
    tenant_name = models.CharField(max_length=255, null=True, blank=True, help_text="Name of the tenant/organization")
    tenant_slug = models.SlugField(max_length=100, null=True, blank=True, help_text="Tenant identifier slug")
    
    # Additional Context
    deployment_environment = models.CharField(max_length=50, null=True, blank=True, 
                                            help_text="Environment: dev, staging, prod")
    deployment_region = models.CharField(max_length=100, null=True, blank=True, 
                                       help_text="Deployment region/location")
    
    # Extended editable fields
    extended_editable_field_1 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_2 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_3 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_4 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_5 = models.CharField(max_length=255, null=True, blank=True, default=None)
    
    # Boolean fields
    extended_boolean_field_1 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_2 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_3 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_4 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_5 = models.BooleanField(null=True, blank=True, default=True)
    
    # JSON fields
    extended_json_field_1 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_2 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_3 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_4 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_5 = models.JSONField(null=True, blank=True, default=None)
    
    class Meta:
        ordering = ['-last_activity']
        indexes = [
            models.Index(fields=['session_token']),
            models.Index(fields=['agent_type']),
            models.Index(fields=['status']),
            models.Index(fields=['last_activity']),
            models.Index(fields=['expires_at']),
            models.Index(fields=['session_type']),
            # New indexes for tenant/user fields
            models.Index(fields=['owner_user_id']),
            models.Index(fields=['workspace_id']),
            models.Index(fields=['tenant_id']),
            models.Index(fields=['tenant_slug']),
        ]
        verbose_name = 'Agent Session'
        verbose_name_plural = 'Agent Sessions'
    
    def __str__(self):
        return f"{self.agent_type} Session - {self.status}"
    
    def is_active(self):
        """Check if session is currently active."""
        if self.status not in ['active', 'busy', 'idle']:
            return False
        if self.expires_at and timezone.now() > self.expires_at:
            return False
        return True
    
    def update_activity(self):
        """Update last activity timestamp."""
        self.last_activity = timezone.now()
        self.save(update_fields=['last_activity'])
    
    def increment_request_count(self, success=True):
        """Increment request counters."""
        self.total_requests += 1
        if success:
            self.successful_requests += 1
        else:
            self.failed_requests += 1
        self.save(update_fields=['total_requests', 'successful_requests', 'failed_requests'])


# =============================================================================
# AGENT-SPECIFIC MODELS (Minimal additions for ProdxAgent 5.2s)
# =============================================================================
# These models complement existing infrastructure models
# Existing models (reused): ChatConversation, CloudOperation, CloudMetrics,
# BillingSnapshot, AIAgentQuery, AgentSession
# =============================================================================


class AgentContext(models.Model):
    """
    Store agent-specific context and state data.
    Shared by all AI agents (Cloud, Observability, Networking, Coding).
    
    Complements: AgentSession (tracks sessions), ChatConversation (tracks messages)
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session = models.ForeignKey(AgentSession, on_delete=models.CASCADE, related_name='contexts', 
                                help_text="Associated agent session")
    context_type = models.CharField(max_length=100, help_text="Type of context (e.g., 'user_preferences', 'current_task')")
    context_data = models.JSONField(help_text="Context data storage")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True, db_index=True)
    
    class Meta:
        db_table = 'agent_context'
        ordering = ['-updated_at']
        indexes = [
            models.Index(fields=['session', 'context_type']),
            models.Index(fields=['updated_at']),
        ]
        unique_together = ['session', 'context_type']
        verbose_name = 'Agent Context'
        verbose_name_plural = 'Agent Contexts'
    
    def __str__(self):
        return f"{self.session.agent_type} - {self.context_type}"


class ObservabilityIncident(models.Model):
    """
    Track incidents and root cause analysis for Observability Agent.
    Complements: AIAgentQuery (for queries), CloudMetrics (for metrics)
    """
    
    SEVERITY_CHOICES = [
        ('CRITICAL', 'Critical'),
        ('HIGH', 'High'),
        ('MEDIUM', 'Medium'),
        ('LOW', 'Low'),
        ('INFO', 'Informational'),
    ]
    
    STATUS_CHOICES = [
        ('OPEN', 'Open'),
        ('INVESTIGATING', 'Investigating'),
        ('IDENTIFIED', 'Identified'),
        ('MONITORING', 'Monitoring'),
        ('RESOLVED', 'Resolved'),
        ('CLOSED', 'Closed'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session = models.ForeignKey(AgentSession, on_delete=models.CASCADE, related_name='incidents',
                                help_text="Associated agent session")
    incident_id = models.CharField(max_length=255, unique=True, help_text="Unique incident identifier")
    title = models.CharField(max_length=500)
    description = models.TextField()
    severity = models.CharField(max_length=50, choices=SEVERITY_CHOICES)
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='OPEN')
    root_cause = models.TextField(blank=True, help_text="Root cause analysis")
    resolution = models.TextField(blank=True, help_text="Resolution steps")
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    
    class Meta:
        db_table = 'observability_incidents'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['session', 'status']),
            models.Index(fields=['severity', 'status']),
            models.Index(fields=['incident_id']),
        ]
        verbose_name = 'Observability Incident'
        verbose_name_plural = 'Observability Incidents'
    
    def __str__(self):
        return f"{self.severity} - {self.title[:50]}"


class ObservabilityAlert(models.Model):
    """
    Alert management for Observability Agent.
    Complements: ObservabilityIncident (for incidents), CloudMetrics (for metrics)
    """
    
    SEVERITY_CHOICES = ObservabilityIncident.SEVERITY_CHOICES
    STATUS_CHOICES = [
        ('ACTIVE', 'Active'),
        ('ACKNOWLEDGED', 'Acknowledged'),
        ('RESOLVED', 'Resolved'),
        ('SILENCED', 'Silenced'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session = models.ForeignKey(AgentSession, on_delete=models.CASCADE, related_name='alerts',
                                help_text="Associated agent session")
    alert_id = models.CharField(max_length=255, unique=True, help_text="Unique alert identifier")
    alert_name = models.CharField(max_length=500)
    severity = models.CharField(max_length=50, choices=SEVERITY_CHOICES)
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='ACTIVE')
    message = models.TextField(help_text="Alert message")
    service = models.CharField(max_length=255, blank=True, help_text="Service/component name")
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    
    # Optional link to incident
    incident = models.ForeignKey(ObservabilityIncident, on_delete=models.SET_NULL, null=True, blank=True, related_name='alerts')
    
    class Meta:
        db_table = 'observability_alerts'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['session', 'status']),
            models.Index(fields=['severity', 'status']),
            models.Index(fields=['alert_id']),
            models.Index(fields=['service', 'status']),
        ]
        verbose_name = 'Observability Alert'
        verbose_name_plural = 'Observability Alerts'
    
    def __str__(self):
        return f"{self.severity} - {self.alert_name[:50]}"


class NetworkConfiguration(models.Model):
    """
    Network configuration storage for Networking Agent.
    Complements: Namespace (for K8s), DomainRegistrar (for DNS)
    """
    
    CONFIG_TYPES = [
        ('VPC', 'Virtual Private Cloud'),
        ('SUBNET', 'Subnet Configuration'),
        ('ROUTE_TABLE', 'Route Table'),
        ('SECURITY_GROUP', 'Security Group'),
        ('FIREWALL', 'Firewall Rules'),
        ('LOAD_BALANCER', 'Load Balancer'),
        ('VPN', 'VPN Configuration'),
        ('DNS', 'DNS Configuration'),
        ('CDN', 'CDN Configuration'),
        ('OTHER', 'Other'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session = models.ForeignKey(AgentSession, on_delete=models.CASCADE, related_name='network_configs',
                                help_text="Associated agent session")
    config_type = models.CharField(max_length=50, choices=CONFIG_TYPES)
    configuration = models.TextField(help_text="Network configuration (JSON, YAML, or other format)")
    description = models.TextField(blank=True)
    tags = models.JSONField(default=list, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    
    class Meta:
        db_table = 'network_configurations'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['session', 'config_type']),
            models.Index(fields=['config_type', 'created_at']),
        ]
        verbose_name = 'Network Configuration'
        verbose_name_plural = 'Network Configurations'
    
    def __str__(self):
        return f"{self.config_type} - {self.session.session_token[:8]}"


class CodeSnippet(models.Model):
    """
    Code snippet storage for Coding Agent.
    Complements: IaCTemplate (for infrastructure code)
    """
    
    LANGUAGE_CHOICES = [
        ('PYTHON', 'Python'),
        ('JAVASCRIPT', 'JavaScript'),
        ('TYPESCRIPT', 'TypeScript'),
        ('JAVA', 'Java'),
        ('GO', 'Go'),
        ('RUST', 'Rust'),
        ('C', 'C'),
        ('CPP', 'C++'),
        ('CSHARP', 'C#'),
        ('PHP', 'PHP'),
        ('RUBY', 'Ruby'),
        ('BASH', 'Bash/Shell'),
        ('SQL', 'SQL'),
        ('YAML', 'YAML'),
        ('JSON', 'JSON'),
        ('HTML', 'HTML'),
        ('CSS', 'CSS'),
        ('OTHER', 'Other'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session = models.ForeignKey(AgentSession, on_delete=models.CASCADE, related_name='code_snippets',
                                help_text="Associated agent session")
    language = models.CharField(max_length=50, choices=LANGUAGE_CHOICES)
    code = models.TextField(help_text="Code snippet")
    description = models.TextField(blank=True, help_text="Description or purpose of the code")
    tags = models.JSONField(default=list, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    
    class Meta:
        db_table = 'code_snippets'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['session', 'language']),
            models.Index(fields=['language', 'created_at']),
        ]
        verbose_name = 'Code Snippet'
        verbose_name_plural = 'Code Snippets'
    
    def __str__(self):
        return f"{self.language} - {self.description[:50] if self.description else self.code[:50]}"


# =============================================================================
# CLOUD AGENT TABLES (Match Infinity's exact schema)
# =============================================================================

class CloudConversationHistory(models.Model):
    """
    Cloud agent conversation history.
    Table name matches Infinity's expected 'cloud_conversation_history' table.
    """
    session_id = models.CharField(max_length=255, db_index=True)
    message_type = models.CharField(max_length=50)  # 'human' or 'ai'
    content = models.TextField()
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    
    class Meta:
        db_table = 'cloud_conversation_history'
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['session_id', 'created_at']),
        ]
    
    def __str__(self):
        return f"{self.session_id[:8]} - {self.message_type}"


# =============================================================================
# CI/CD PIPELINE MODELS
# =============================================================================

class Pipeline(models.Model):
    """
    CI/CD Pipeline configuration model.
    
    Represents a continuous integration and deployment pipeline that connects
    a git repository to automated build and deployment workflows.
    
    Key Features:
    - Multi-provider git integration (GitHub, GitLab, Bitbucket)
    - Framework auto-detection and configuration
    - Customizable build and deployment settings
    - Environment-specific configurations
    - Branch-based triggering
    """
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('paused', 'Paused'),
        ('deleted', 'Deleted'),
    ]
    
    PROVIDER_CHOICES = [
        ('github', 'GitHub'),
        ('gitlab', 'GitLab'),
        ('bitbucket', 'Bitbucket'),
        ('docker', 'Docker'),
        ('jenkins', 'Jenkins'),
        ('bash', 'Bash'),
    ]
    
    RUNTIME_CHOICES = [
        ('nodejs', 'Node.js'),
        ('python', 'Python'),
        ('java', 'Java'),
        ('go', 'Go'),
        ('ruby', 'Ruby'),
        ('php', 'PHP'),
        ('dotnet', '.NET'),
        ('rust', 'Rust'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='pipelines')
    organization = models.ForeignKey(
        Organization, 
        on_delete=models.CASCADE, 
        related_name='pipelines',
        null=True,
        blank=True
    )
    
    # Pipeline identity
    name = models.CharField(max_length=255, db_index=True)
    description = models.TextField(blank=True)
    
    # Git repository configuration
    provider = models.CharField(max_length=50, choices=PROVIDER_CHOICES)
    repository_url = models.CharField(max_length=500, blank=True)
    repository_id = models.CharField(max_length=255, blank=True, db_index=True)
    branch = models.CharField(max_length=255, default='main')
    
    # Framework and runtime settings
    framework = models.CharField(max_length=100, blank=True)
    runtime = models.CharField(max_length=50, choices=RUNTIME_CHOICES, blank=True)
    runtime_version = models.CharField(max_length=50, blank=True)
    
    # Build configuration
    build_command = models.TextField(blank=True)
    install_command = models.TextField(blank=True)
    start_command = models.TextField(blank=True)
    build_output_dir = models.CharField(max_length=255, blank=True)
    root_directory = models.CharField(max_length=255, default='/')
    
    # Pipeline status and metadata
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='active')
    config = models.JSONField(default=dict, blank=True)

    # Project association and multi-stage definition (owned by the FastAPI
    # client: vxcloud_fastapiclient/app/orm/cicd.py::Pipeline)
    project_id = models.UUIDField(blank=True, null=True)
    slug = models.CharField(max_length=100, blank=True, null=True)
    stages = models.JSONField(blank=True, null=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'pipelines'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'status']),
            models.Index(fields=['provider', 'repository_id']),
            models.Index(fields=['organization', 'status']),
        ]
        unique_together = ['user', 'name']
    
    def __str__(self):
        return f"{self.name} ({self.provider})"


class Build(models.Model):
    """
    Build execution record model.
    
    Tracks individual build executions for a pipeline, including build status,
    logs, artifacts, and performance metrics.
    
    Key Features:
    - Build lifecycle tracking (pending → running → success/failed)
    - Commit and branch association
    - Build duration and performance metrics
    - Logs and artifacts storage references
    - Error tracking and debugging information
    """
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('running', 'Running'),
        ('success', 'Success'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    pipeline = models.ForeignKey(Pipeline, on_delete=models.CASCADE, related_name='builds')
    
    # Git commit information
    commit_sha = models.CharField(max_length=40, db_index=True)
    commit_message = models.TextField(blank=True)
    commit_author = models.CharField(max_length=255, blank=True)
    branch = models.CharField(max_length=255, db_index=True)
    
    # Build status and timing
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='pending', db_index=True)
    build_started_at = models.DateTimeField(null=True, blank=True)
    build_completed_at = models.DateTimeField(null=True, blank=True)
    build_duration = models.IntegerField(null=True, blank=True, help_text='Duration in seconds')
    
    # Build artifacts and logs
    logs_url = models.CharField(max_length=500, blank=True)
    artifacts_url = models.CharField(max_length=500, blank=True)
    
    # Error tracking
    error_message = models.TextField(blank=True)
    error_details = models.JSONField(default=dict, blank=True)
    
    # Build metadata
    build_number = models.IntegerField(default=0)
    triggered_by = models.CharField(max_length=50, default='webhook', help_text='webhook, manual, scheduled')
    metadata = models.JSONField(default=dict, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    
    class Meta:
        db_table = 'builds'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['pipeline', 'status']),
            models.Index(fields=['commit_sha']),
            models.Index(fields=['build_started_at']),
        ]
    
    def __str__(self):
        return f"Build #{self.build_number} - {self.pipeline.name} ({self.status})"


class Deployment(models.Model):
    """
    Deployment record model.
    
    Tracks deployments of successful builds to various target environments
    and infrastructure resources.
    
    Key Features:
    - Multi-environment support (dev, staging, production)
    - Multiple deployment targets (VM, Docker, Kubernetes, static hosting)
    - Deployment status tracking
    - Rollback capabilities
    - URL and resource mapping
    """
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('deploying', 'Deploying'),
        ('success', 'Success'),
        ('failed', 'Failed'),
        ('rolled_back', 'Rolled Back'),
    ]
    
    ENVIRONMENT_CHOICES = [
        ('development', 'Development'),
        ('staging', 'Staging'),
        ('production', 'Production'),
    ]
    
    TARGET_CHOICES = [
        ('vm', 'Virtual Machine'),
        ('docker', 'Docker'),
        ('kubernetes', 'Kubernetes'),
        ('static', 'Static Hosting'),
        ('serverless', 'Serverless'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    build = models.ForeignKey(Build, on_delete=models.CASCADE, related_name='deployments')
    pipeline = models.ForeignKey(Pipeline, on_delete=models.CASCADE, related_name='deployments')
    
    # Deployment configuration
    environment = models.CharField(max_length=50, choices=ENVIRONMENT_CHOICES, default='production')
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='pending', db_index=True)
    
    # Deployment target
    deployment_target = models.CharField(max_length=100, choices=TARGET_CHOICES)
    target_resource_id = models.CharField(max_length=255, blank=True, help_text='ID of VM, container, or cluster')
    deployment_url = models.CharField(max_length=500, blank=True)
    
    # Deployment metadata
    deployment_config = models.JSONField(default=dict, blank=True)
    deployment_logs = models.TextField(blank=True)
    error_message = models.TextField(blank=True)
    
    # Timestamps
    deployed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    
    class Meta:
        db_table = 'deployments'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['pipeline', 'environment', 'status']),
            models.Index(fields=['build', 'status']),
            models.Index(fields=['deployed_at']),
        ]
    
    def __str__(self):
        return f"Deployment to {self.environment} - {self.pipeline.name} ({self.status})"


class GitRepository(models.Model):
    """
    Git repository connection model.
    
    Manages connections to external git repositories with OAuth tokens
    and webhook configurations.
    
    Key Features:
    - Multi-provider support (GitHub, GitLab, Bitbucket)
    - Encrypted token storage
    - Webhook management
    - Repository metadata
    - Connection status tracking
    """
    PROVIDER_CHOICES = [
        ('github', 'GitHub'),
        ('gitlab', 'GitLab'),
        ('bitbucket', 'Bitbucket'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='git_repositories')
    
    # Repository information
    provider = models.CharField(max_length=50, choices=PROVIDER_CHOICES)
    repository_url = models.CharField(max_length=500)
    repository_id = models.CharField(max_length=255, db_index=True)
    repository_name = models.CharField(max_length=255, blank=True)
    repository_owner = models.CharField(max_length=255, blank=True)
    
    # Authentication (encrypted)
    access_token_encrypted = models.TextField(blank=True, help_text='Encrypted OAuth token')
    
    # Webhook configuration
    webhook_id = models.CharField(max_length=255, blank=True)
    webhook_secret_encrypted = models.TextField(blank=True)
    webhook_url = models.CharField(max_length=500, blank=True)
    
    # Repository metadata
    default_branch = models.CharField(max_length=255, default='main')
    is_private = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    
    # Additional metadata
    metadata = models.JSONField(default=dict, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'git_repositories'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'provider']),
            models.Index(fields=['repository_id']),
        ]
        unique_together = ['user', 'provider', 'repository_id']
    
    def __str__(self):
        return f"{self.provider}: {self.repository_name or self.repository_url}"


class Webhook(models.Model):
    """
    Webhook configuration model.
    
    Manages webhook configurations for triggering pipeline builds
    based on git repository events.
    
    Key Features:
    - Event-based triggering (push, pull_request, tag)
    - Webhook secret management
    - Multiple webhooks per pipeline
    - Event filtering
    - Active/inactive status
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    repository = models.ForeignKey(
        GitRepository, 
        on_delete=models.CASCADE, 
        related_name='webhooks',
        null=True,
        blank=True
    )
    pipeline = models.ForeignKey(Pipeline, on_delete=models.CASCADE, related_name='webhooks')
    
    # Webhook configuration
    webhook_url = models.CharField(max_length=500)
    webhook_secret = models.CharField(max_length=255, blank=True)
    
    # Event configuration
    events = models.JSONField(
        default=list, 
        blank=True,
        help_text='List of events to trigger: push, pull_request, tag, release'
    )
    
    # Filters
    branch_filter = models.JSONField(
        default=list,
        blank=True,
        help_text='List of branches to trigger on'
    )
    
    # Status
    is_active = models.BooleanField(default=True)
    last_triggered = models.DateTimeField(null=True, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'webhooks'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['pipeline', 'is_active']),
            models.Index(fields=['repository']),
        ]
    
    def __str__(self):
        return f"Webhook for {self.pipeline.name}"


class PipelineEnvVar(models.Model):
    """
    Pipeline environment variables model.
    
    Manages environment-specific configuration variables for pipelines
    with encryption support for sensitive values.
    
    Key Features:
    - Environment-specific variables (dev, staging, production)
    - Encrypted storage for secrets
    - Variable versioning
    - Inheritance and override support
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    pipeline = models.ForeignKey(Pipeline, on_delete=models.CASCADE, related_name='env_vars')
    
    # Environment and key
    environment = models.CharField(
        max_length=50, 
        blank=True,
        help_text='Specific environment or blank for all environments'
    )
    key = models.CharField(max_length=255)
    
    # Value (encrypted for secrets)
    value_encrypted = models.TextField()
    is_secret = models.BooleanField(default=False)
    
    # Metadata
    description = models.TextField(blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'pipeline_env_vars'
        ordering = ['key']
        indexes = [
            models.Index(fields=['pipeline', 'environment']),
        ]
        unique_together = ['pipeline', 'environment', 'key']
    
    def __str__(self):
        env_label = self.environment or 'all'
        return f"{self.key} ({env_label})"


class Template(models.Model):
    """
    Pipeline template model.
    
    Provides pre-configured pipeline templates for common frameworks
    and deployment patterns.
    
    Key Features:
    - Framework-specific templates
    - Category-based organization
    - Public and private templates
    - Configuration schema validation
    - Preview images and documentation
    """
    CATEGORY_CHOICES = [
        ('frontend', 'Frontend'),
        ('backend', 'Backend'),
        ('fullstack', 'Full Stack'),
        ('static', 'Static Site'),
        ('mobile', 'Mobile'),
        ('data', 'Data/ML'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Template identity
    name = models.CharField(max_length=255, unique=True)
    description = models.TextField(blank=True)
    
    # Template categorization
    framework = models.CharField(max_length=100)
    category = models.CharField(max_length=100, choices=CATEGORY_CHOICES)
    
    # Template source
    repository_url = models.CharField(max_length=500)
    preview_image_url = models.CharField(max_length=500, blank=True)
    documentation_url = models.CharField(max_length=500, blank=True)
    
    # Configuration
    config_schema = models.JSONField(
        default=dict,
        blank=True,
        help_text='JSON schema for template-specific configuration'
    )
    default_config = models.JSONField(default=dict, blank=True)
    
    # Metadata
    tags = models.JSONField(default=list, blank=True)
    is_public = models.BooleanField(default=True)
    usage_count = models.IntegerField(default=0)
    
    # Author information
    created_by = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True,
        blank=True,
        related_name='pipeline_templates'
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'templates'
        ordering = ['-usage_count', '-created_at']
        indexes = [
            models.Index(fields=['framework', 'category']),
            models.Index(fields=['is_public']),
        ]
    
    def __str__(self):
        return f"{self.name} ({self.framework})"


class PipelineHistory(models.Model):
    """
    Pipeline history and audit log model.
    
    Tracks all significant events in pipeline lifecycle for analytics,
    debugging, and audit purposes.
    
    Key Features:
    - Event-based tracking
    - Build and deployment correlation
    - Detailed event metadata
    - Timeline reconstruction
    - Analytics support
    """
    EVENT_TYPE_CHOICES = [
        ('pipeline_created', 'Pipeline Created'),
        ('pipeline_updated', 'Pipeline Updated'),
        ('pipeline_deleted', 'Pipeline Deleted'),
        ('build_started', 'Build Started'),
        ('build_completed', 'Build Completed'),
        ('build_failed', 'Build Failed'),
        ('deployment_started', 'Deployment Started'),
        ('deployment_completed', 'Deployment Completed'),
        ('deployment_failed', 'Deployment Failed'),
        ('deployment_rolled_back', 'Deployment Rolled Back'),
        ('webhook_triggered', 'Webhook Triggered'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    pipeline = models.ForeignKey(Pipeline, on_delete=models.CASCADE, related_name='history')
    build = models.ForeignKey(
        Build, 
        on_delete=models.SET_NULL, 
        null=True,
        blank=True,
        related_name='history'
    )
    deployment = models.ForeignKey(
        Deployment,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='history'
    )
    
    # Event details
    event_type = models.CharField(max_length=50, choices=EVENT_TYPE_CHOICES)
    event_data = models.JSONField(default=dict, blank=True)
    
    # Actor information
    triggered_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='pipeline_events'
    )
    
    # Timestamp
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    
    class Meta:
        db_table = 'pipeline_history'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['pipeline', 'event_type']),
            models.Index(fields=['build']),
            models.Index(fields=['deployment']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"{self.event_type} - {self.pipeline.name} at {self.created_at}"


class CloudSolution(models.Model):
    """
    Cloud solution templates.
    Table name matches Infinity's expected 'cloud_solutions' table.
    """
    session_id = models.CharField(max_length=255, db_index=True)
    solution_id = models.CharField(max_length=255, unique=True)
    provider = models.CharField(max_length=50)
    solution_type = models.CharField(max_length=100, null=True, blank=True)
    solution_code = models.TextField()
    description = models.TextField(blank=True)
    tags = models.JSONField(default=list, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'cloud_solutions'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['session_id', 'provider']),
            models.Index(fields=['solution_id']),
        ]
    
    def __str__(self):
        return f"{self.provider} - {self.solution_id[:8]}"


class CloudDeploymentHistory(models.Model):
    """
    Cloud deployment tracking.
    Table name matches Infinity's expected 'cloud_deployment_history' table.
    """
    session_id = models.CharField(max_length=255, db_index=True)
    deployment_id = models.CharField(max_length=255, unique=True)
    solution_id = models.CharField(max_length=255)  # References cloud_solutions
    provider = models.CharField(max_length=50)
    status = models.CharField(max_length=50)
    deployment_config = models.JSONField(default=dict, blank=True)
    logs = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'cloud_deployment_history'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['session_id', 'status']),
            models.Index(fields=['deployment_id']),
        ]
    
    def __str__(self):
        return f"{self.provider} - {self.deployment_id[:8]}"


class CloudCostTracking(models.Model):
    """
    Cloud cost tracking.
    Table name matches Infinity's expected 'cloud_cost_tracking' table.
    """
    session_id = models.CharField(max_length=255, db_index=True)
    resource_id = models.CharField(max_length=255)
    provider = models.CharField(max_length=50)
    resource_type = models.CharField(max_length=100)
    estimated_cost = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    actual_cost = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    cost_period = models.CharField(max_length=20, default='monthly')
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    
    class Meta:
        db_table = 'cloud_cost_tracking'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['session_id', 'provider']),
            models.Index(fields=['resource_type']),
        ]
        unique_together = ['session_id', 'resource_id']
    
    def __str__(self):
        return f"{self.provider} - {self.resource_type}"


# =============================================================================
# OBSERVABILITY AGENT TABLES (Match Infinity's exact schema)
# =============================================================================

class ObservabilityQuery(models.Model):
    """
    Observability agent queries.
    Table name matches Infinity's expected 'observability_queries' table.
    """
    session_id = models.CharField(max_length=255, db_index=True)
    user_query = models.TextField()
    intent = models.CharField(max_length=100, null=True, blank=True)
    response = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)
    metadata = models.JSONField(default=dict, blank=True)
    
    class Meta:
        db_table = 'observability_queries'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['session_id', 'timestamp']),
        ]
    
    def __str__(self):
        return f"{self.intent} - {self.user_query[:50]}"


class ObservabilityMetric(models.Model):
    """
    Observability metrics storage.
    Table name matches Infinity's expected 'observability_metrics' table.
    """
    session_id = models.CharField(max_length=255, db_index=True)
    metric_name = models.CharField(max_length=255)
    metric_value = models.FloatField()
    service = models.CharField(max_length=255, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)
    metadata = models.JSONField(default=dict, blank=True)
    
    class Meta:
        db_table = 'observability_metrics'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['session_id', 'metric_name']),
            models.Index(fields=['metric_name', 'timestamp']),
        ]
    
    def __str__(self):
        return f"{self.metric_name} - {self.metric_value}"


# =============================================================================
# NETWORKING/CODING AGENT TABLES (Match Infinity's exact schema)
# =============================================================================

class AgentConversations(models.Model):
    """
    Agent conversations (for networking and coding agents).
    Table name matches Infinity's expected 'agent_conversations' table.
    """
    session_id = models.CharField(max_length=255, db_index=True)
    message_type = models.CharField(max_length=50)
    content = models.TextField()
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    
    class Meta:
        db_table = 'agent_conversations'
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['session_id', 'created_at']),
        ]
    
    def __str__(self):
        return f"{self.session_id[:8]} - {self.message_type}"


# =============================================================================
# STUDIO APPBUILDER / LOW-CODE AGENTIC PLATFORM TABLES
# =============================================================================

class StudioProject(models.Model):
    """
    Studio Project management model for Low-Code Agentic Studio.
    Tracks project metadata, storage paths, and git integration.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='studio_projects')
    workspace = models.ForeignKey(Workspace, on_delete=models.SET_NULL, null=True, blank=True, related_name='studio_projects')
    git_repository = models.ForeignKey(GitRepository, on_delete=models.SET_NULL, null=True, blank=True)
    
    storage_path = models.CharField(max_length=512, help_text="/var/storage/{user_id}/{project_id}/")
    runtime_type = models.CharField(max_length=100, default='nodejs', help_text='nodejs, python, go, etc.')
    is_template = models.BooleanField(default=False)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    # New AI-related Agents and models fields
    ai_model_editable_field_1 = models.CharField(max_length=255, null=True, blank=True)
    ai_model_editable_field_2 = models.JSONField(null=True, blank=True, default=dict)
    ai_model_editable_field_3 = models.JSONField(null=True, blank=True, default=dict)
    ai_model_editable_field_4 = models.JSONField(null=True, blank=True, default=dict)
    ai_model_editable_field_5 = models.CharField(max_length=255, null=True, blank=True)
    ai_model_editable_field_6 = models.CharField(max_length=255, null=True, blank=True)

    # Extended editable fields
    extended_editable_field_1 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_2 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_3 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_4 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_5 = models.CharField(max_length=255, null=True, blank=True, default=None)

    # Boolean fields
    extended_boolean_field_1 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_2 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_3 = models.BooleanField(null=True, blank=True, default=True)

    # JSON fields
    extended_json_field_1 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_2 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_3 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_4 = models.JSONField(null=True, blank=True, default=None)

    class Meta:
        db_table = 'studio_projects'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['owner', 'name']),
            models.Index(fields=['workspace']),
        ]

    def __str__(self):
        return f"{self.name} ({self.owner.email})"


class StudioRuntime(models.Model):
    """
    Studio Runtime tracking for live containers and execution environments.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project = models.OneToOneField(StudioProject, on_delete=models.CASCADE, related_name='runtime')
    
    container_id = models.CharField(max_length=255, blank=True, null=True)
    subdomain = models.CharField(max_length=255, blank=True, null=True, unique=True)
    
    status = models.CharField(max_length=50, default='stopped', choices=[
        ('provisioning', 'Provisioning'),
        ('running', 'Running'),
        ('stopped', 'Stopped'),
        ('crashed', 'Crashed'),
    ])
    
    port_mapping = models.JSONField(default=dict, blank=True)
    cpu_limit = models.FloatField(default=1.0)
    memory_limit_mb = models.IntegerField(default=512)
    
    last_heartbeat = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # New AI-related Agents and models fields
    ai_model_editable_field_1 = models.CharField(max_length=255, null=True, blank=True)
    ai_model_editable_field_2 = models.JSONField(null=True, blank=True, default=dict)
    ai_model_editable_field_3 = models.JSONField(null=True, blank=True, default=dict)
    ai_model_editable_field_4 = models.JSONField(null=True, blank=True, default=dict)

    # JSON fields
    extended_json_field_1 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_2 = models.JSONField(null=True, blank=True, default=None)

    class Meta:
        db_table = 'studio_runtimes'

    def __str__(self):
        return f"Runtime for {self.project.name} ({self.status})"


class ProjectCollaborator(models.Model):
    """
    Project collaborators for shared studio projects.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project = models.ForeignKey(StudioProject, on_delete=models.CASCADE, related_name='collaborators')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='studio_collaborations')
    
    role = models.CharField(max_length=50, choices=[
        ('owner', 'Owner'),
        ('editor', 'Editor'),
        ('viewer', 'Viewer'),
    ], default='viewer')
    
    joined_at = models.DateTimeField(auto_now_add=True)

    # Extended fields
    extended_editable_field_1 = models.CharField(max_length=255, null=True, blank=True)
    extended_json_field_1 = models.JSONField(null=True, blank=True, default=None)

    class Meta:
        db_table = 'project_collaborators'
        unique_together = ['project', 'user']

    def __str__(self):
        return f"{self.user.email} - {self.role} on {self.project.name}"


# =============================================================================
# AI MODEL & AGENT REGISTRY TABLES (No ForeignKeys - Reference by ID/Slug)
# =============================================================================

class AIModelRegistry(models.Model):
    """
    Persistent catalog of AI models for SaaS model management and billing.
    Synced from InfinityAI model_registry; supports multi-tenant overrides.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    model_id = models.CharField(max_length=255, unique=True, db_index=True, help_text="e.g. gpt-4o, qwen3-omni, gemini-3-flash")
    name = models.CharField(max_length=255)
    provider = models.CharField(max_length=50, db_index=True)
    model_type = models.CharField(max_length=50, db_index=True)
    capabilities = models.JSONField(default=dict, blank=True)
    max_context_tokens = models.IntegerField(null=True, blank=True)
    max_output_tokens = models.IntegerField(null=True, blank=True)
    cost_per_1k_input = models.FloatField(null=True, blank=True)
    cost_per_1k_output = models.FloatField(null=True, blank=True)
    api_base_url = models.URLField(max_length=500, null=True, blank=True)
    supports_streaming = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True, db_index=True)
    owner_user_id = models.UUIDField(null=True, blank=True)
    workspace_id = models.UUIDField(null=True, blank=True)
    tenant_id = models.UUIDField(null=True, blank=True)
    tenant_slug = models.SlugField(max_length=100, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # AI/Model reserved fields
    ai_model_editable_field_1 = models.CharField(max_length=255, null=True, blank=True)
    ai_model_editable_field_2 = models.JSONField(null=True, blank=True, default=dict)
    ai_model_editable_field_3 = models.JSONField(null=True, blank=True, default=dict)
    ai_model_editable_field_4 = models.JSONField(null=True, blank=True, default=dict)
    ai_model_editable_field_5 = models.CharField(max_length=255, null=True, blank=True)
    ai_model_editable_field_6 = models.CharField(max_length=255, null=True, blank=True)

    # Extended editable fields
    extended_editable_field_1 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_2 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_3 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_4 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_5 = models.CharField(max_length=255, null=True, blank=True, default=None)

    # Boolean fields
    extended_boolean_field_1 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_2 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_3 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_4 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_5 = models.BooleanField(null=True, blank=True, default=True)

    # JSON fields
    extended_json_field_1 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_2 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_3 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_4 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_5 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_6 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_7 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_8 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_9 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_10 = models.JSONField(null=True, blank=True, default=None)

    class Meta:
        db_table = 'ai_model_registry'
        ordering = ['provider', 'model_id']
        indexes = [
            models.Index(fields=['tenant_id']),
            models.Index(fields=['is_active']),
        ]
        verbose_name = 'AI Model Registry'
        verbose_name_plural = 'AI Model Registries'

    def __str__(self):
        return f"{self.model_id} ({self.provider})"


class AgentDefinition(models.Model):
    """
    Catalog of available AI agents (cloud, coding, cost, kubernetes, etc.)
    for frontend agent selection and default model binding.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    agent_id = models.CharField(max_length=100, unique=True, db_index=True)
    name = models.CharField(max_length=255)
    description = models.TextField(null=True, blank=True)
    agent_type = models.CharField(max_length=50, db_index=True)
    default_model_id = models.CharField(max_length=255, null=True, blank=True, help_text="model_id from AIModelRegistry")
    capabilities = models.JSONField(default=dict, blank=True)
    endpoint_path = models.CharField(max_length=255, null=True, blank=True)
    mcp_servers = models.JSONField(default=list, blank=True)
    is_system = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True, db_index=True)
    tenant_id = models.UUIDField(null=True, blank=True)
    workspace_id = models.UUIDField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # AI reserved fields
    ai_model_editable_field_1 = models.CharField(max_length=255, null=True, blank=True)
    ai_model_editable_field_2 = models.JSONField(null=True, blank=True, default=dict)
    ai_model_editable_field_3 = models.JSONField(null=True, blank=True, default=dict)
    ai_model_editable_field_4 = models.JSONField(null=True, blank=True, default=dict)
    ai_model_editable_field_5 = models.CharField(max_length=255, null=True, blank=True)
    ai_model_editable_field_6 = models.CharField(max_length=255, null=True, blank=True)

    # Extended editable fields
    extended_editable_field_1 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_2 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_3 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_4 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_5 = models.CharField(max_length=255, null=True, blank=True, default=None)

    # Boolean fields
    extended_boolean_field_1 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_2 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_3 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_4 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_5 = models.BooleanField(null=True, blank=True, default=True)

    # JSON fields
    extended_json_field_1 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_2 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_3 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_4 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_5 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_6 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_7 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_8 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_9 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_10 = models.JSONField(null=True, blank=True, default=None)

    class Meta:
        db_table = 'agent_definitions'
        ordering = ['agent_id']
        indexes = [
            models.Index(fields=['tenant_id']),
            models.Index(fields=['is_active']),
        ]
        verbose_name = 'Agent Definition'
        verbose_name_plural = 'Agent Definitions'

    def __str__(self):
        return f"{self.agent_id} ({self.name})"


class ModelUsageTracking(models.Model):
    """
    Per-tenant, per-model token and cost tracking for SaaS billing and quotas.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant_id = models.UUIDField(null=True, blank=True, db_index=True)
    workspace_id = models.UUIDField(null=True, blank=True)
    user_id = models.UUIDField(null=True, blank=True, db_index=True)
    model_id = models.CharField(max_length=255, db_index=True)
    agent_id = models.CharField(max_length=100, null=True, blank=True, db_index=True)
    input_tokens = models.BigIntegerField(default=0)
    output_tokens = models.BigIntegerField(default=0)
    estimated_cost = models.DecimalField(max_digits=12, decimal_places=6, null=True, blank=True)
    session_id = models.CharField(max_length=255, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    # Extended editable fields
    extended_editable_field_1 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_2 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_3 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_4 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_5 = models.CharField(max_length=255, null=True, blank=True, default=None)

    # Boolean fields
    extended_boolean_field_1 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_2 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_3 = models.BooleanField(null=True, blank=True, default=True)

    # JSON fields
    extended_json_field_1 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_2 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_3 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_4 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_5 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_6 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_7 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_8 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_9 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_10 = models.JSONField(null=True, blank=True, default=None)

    class Meta:
        db_table = 'model_usage_tracking'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['tenant_id', 'created_at']),
        ]
        verbose_name = 'Model Usage Tracking'
        verbose_name_plural = 'Model Usage Tracking'

    def __str__(self):
        return f"{self.model_id} - {self.input_tokens + self.output_tokens} tokens"


class TenantModelPreference(models.Model):
    """
    Per-tenant/workspace default model preferences.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant_id = models.UUIDField(null=True, blank=True, db_index=True)
    workspace_id = models.UUIDField(null=True, blank=True)
    agent_id = models.CharField(max_length=100, db_index=True)
    model_id = models.CharField(max_length=255, db_index=True)
    priority = models.IntegerField(default=100)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Extended editable fields
    extended_editable_field_1 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_2 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_3 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_4 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_5 = models.CharField(max_length=255, null=True, blank=True, default=None)

    # Boolean fields
    extended_boolean_field_1 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_2 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_3 = models.BooleanField(null=True, blank=True, default=True)

    # JSON fields
    extended_json_field_1 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_2 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_3 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_4 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_5 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_6 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_7 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_8 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_9 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_10 = models.JSONField(null=True, blank=True, default=None)

    class Meta:
        db_table = 'tenant_model_preferences'
        ordering = ['tenant_id', 'agent_id', 'priority']
        indexes = [
            models.Index(fields=['tenant_id', 'workspace_id', 'agent_id']),
        ]
        verbose_name = 'Tenant Model Preference'
        verbose_name_plural = 'Tenant Model Preferences'

    def __str__(self):
        return f"{self.agent_id} -> {self.model_id}"


class VibeCodingSession(models.Model):
    """
    Vibe-coding context: real-time code generation, file context, IDE integration.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    agent_session_id = models.UUIDField(null=True, blank=True, db_index=True)
    studio_project_id = models.UUIDField(null=True, blank=True, db_index=True)
    active_file_path = models.CharField(max_length=512, null=True, blank=True)
    project_context = models.JSONField(default=dict, blank=True)
    last_code_edit = models.DateTimeField(null=True, blank=True)
    vibe_mode = models.CharField(max_length=50, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # AI reserved fields
    ai_model_editable_field_1 = models.CharField(max_length=255, null=True, blank=True)
    ai_model_editable_field_2 = models.JSONField(null=True, blank=True, default=dict)
    ai_model_editable_field_3 = models.JSONField(null=True, blank=True, default=dict)
    ai_model_editable_field_4 = models.JSONField(null=True, blank=True, default=dict)
    ai_model_editable_field_5 = models.CharField(max_length=255, null=True, blank=True)
    ai_model_editable_field_6 = models.CharField(max_length=255, null=True, blank=True)

    # Extended editable fields
    extended_editable_field_1 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_2 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_3 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_4 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_5 = models.CharField(max_length=255, null=True, blank=True, default=None)

    # Boolean fields
    extended_boolean_field_1 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_2 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_3 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_4 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_5 = models.BooleanField(null=True, blank=True, default=True)

    # JSON fields
    extended_json_field_1 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_2 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_3 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_4 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_5 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_6 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_7 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_8 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_9 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_10 = models.JSONField(null=True, blank=True, default=None)

    class Meta:
        db_table = 'vibe_coding_sessions'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['agent_session_id']),
            models.Index(fields=['studio_project_id']),
        ]
        verbose_name = 'Vibe Coding Session'
        verbose_name_plural = 'Vibe Coding Sessions'

    def __str__(self):
        return f"VibeSession {str(self.id)[:8]} ({self.vibe_mode or 'unknown'})"


# =============================================================================
# AGNOSTIC / GENERIC TABLE - Use by anything, anyone. Maximally extensible.
# =============================================================================

class GenericRecord(models.Model):
    """
    Agnostic, fully extensible table for any use case.
    Contains all common data types and many reserved/extended fields.
    Use record_type and slug to categorize; store arbitrary data in JSON fields.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    record_type = models.CharField(max_length=100, db_index=True, null=True, blank=True, help_text="Category: e.g. config, audit, custom_entity")
    slug = models.SlugField(max_length=200, db_index=True, null=True, blank=True)
    label = models.CharField(max_length=500, null=True, blank=True)
    description = models.TextField(null=True, blank=True)

    # Multi-tenant / ownership (no FKs)
    tenant_id = models.UUIDField(null=True, blank=True, db_index=True)
    workspace_id = models.UUIDField(null=True, blank=True)
    user_id = models.UUIDField(null=True, blank=True, db_index=True)
    organization_id = models.UUIDField(null=True, blank=True)
    owner_user_id = models.UUIDField(null=True, blank=True)

    # Core scalar types
    value_char = models.CharField(max_length=500, null=True, blank=True)
    value_char_long = models.CharField(max_length=2000, null=True, blank=True)
    value_text = models.TextField(null=True, blank=True)
    value_int = models.IntegerField(null=True, blank=True)
    value_bigint = models.BigIntegerField(null=True, blank=True)
    value_float = models.FloatField(null=True, blank=True)
    value_decimal = models.DecimalField(max_digits=20, decimal_places=8, null=True, blank=True)
    value_bool = models.BooleanField(null=True, blank=True)
    value_date = models.DateField(null=True, blank=True)
    value_datetime = models.DateTimeField(null=True, blank=True)
    value_uuid = models.UUIDField(null=True, blank=True)
    value_url = models.URLField(max_length=2000, null=True, blank=True)
    value_email = models.EmailField(max_length=254, null=True, blank=True)
    value_ip = models.GenericIPAddressField(null=True, blank=True)
    value_duration_seconds = models.IntegerField(null=True, blank=True, help_text="Duration in seconds")

    # Primary flexible payload
    payload = models.JSONField(default=dict, blank=True, help_text="Main arbitrary JSON payload")
    metadata = models.JSONField(default=dict, blank=True, help_text="Extra metadata")
    schema_hint = models.CharField(max_length=255, null=True, blank=True, help_text="Optional schema/version hint")

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True, db_index=True)

    # ---- Extended / reserved fields ----
    # Strings
    reserved_char_1 = models.CharField(max_length=255, null=True, blank=True)
    reserved_char_2 = models.CharField(max_length=255, null=True, blank=True)
    reserved_char_3 = models.CharField(max_length=255, null=True, blank=True)
    reserved_char_4 = models.CharField(max_length=255, null=True, blank=True)
    reserved_char_5 = models.CharField(max_length=500, null=True, blank=True)
    reserved_text_1 = models.TextField(null=True, blank=True)
    reserved_text_2 = models.TextField(null=True, blank=True)

    # Numbers
    reserved_int_1 = models.IntegerField(null=True, blank=True)
    reserved_int_2 = models.IntegerField(null=True, blank=True)
    reserved_int_3 = models.IntegerField(null=True, blank=True)
    reserved_bigint_1 = models.BigIntegerField(null=True, blank=True)
    reserved_float_1 = models.FloatField(null=True, blank=True)
    reserved_float_2 = models.FloatField(null=True, blank=True)
    reserved_decimal_1 = models.DecimalField(max_digits=20, decimal_places=8, null=True, blank=True)

    # Boolean
    reserved_bool_1 = models.BooleanField(null=True, blank=True)
    reserved_bool_2 = models.BooleanField(null=True, blank=True)
    reserved_bool_3 = models.BooleanField(null=True, blank=True)
    reserved_bool_4 = models.BooleanField(null=True, blank=True)
    reserved_bool_5 = models.BooleanField(null=True, blank=True)

    # Date/Time
    reserved_date_1 = models.DateField(null=True, blank=True)
    reserved_datetime_1 = models.DateTimeField(null=True, blank=True)
    reserved_datetime_2 = models.DateTimeField(null=True, blank=True)

    # UUID
    reserved_uuid_1 = models.UUIDField(null=True, blank=True)
    reserved_uuid_2 = models.UUIDField(null=True, blank=True)

    # URL / Email
    reserved_url_1 = models.URLField(max_length=2000, null=True, blank=True)
    reserved_email_1 = models.EmailField(max_length=254, null=True, blank=True)

    # JSON (many)
    reserved_json_1 = models.JSONField(null=True, blank=True, default=None)
    reserved_json_2 = models.JSONField(null=True, blank=True, default=None)
    reserved_json_3 = models.JSONField(null=True, blank=True, default=None)
    reserved_json_4 = models.JSONField(null=True, blank=True, default=None)
    reserved_json_5 = models.JSONField(null=True, blank=True, default=None)
    reserved_json_6 = models.JSONField(null=True, blank=True, default=None)
    reserved_json_7 = models.JSONField(null=True, blank=True, default=None)
    reserved_json_8 = models.JSONField(null=True, blank=True, default=None)
    reserved_json_9 = models.JSONField(null=True, blank=True, default=None)
    reserved_json_10 = models.JSONField(null=True, blank=True, default=None)

    # Additional extended (legacy naming for consistency)
    extended_editable_field_1 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_2 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_3 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_4 = models.CharField(max_length=255, null=True, blank=True, default=None)
    extended_editable_field_5 = models.CharField(max_length=255, null=True, blank=True, default=None)

    extended_boolean_field_1 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_2 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_3 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_4 = models.BooleanField(null=True, blank=True, default=True)
    extended_boolean_field_5 = models.BooleanField(null=True, blank=True, default=True)

    extended_json_field_1 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_2 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_3 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_4 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_5 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_6 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_7 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_8 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_9 = models.JSONField(null=True, blank=True, default=None)
    extended_json_field_10 = models.JSONField(null=True, blank=True, default=None)

    class Meta:
        db_table = 'generic_records'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['record_type', 'created_at']),
            models.Index(fields=['tenant_id', 'record_type']),
            models.Index(fields=['slug']),
            models.Index(fields=['is_active']),
        ]
        verbose_name = 'Generic Record'
        verbose_name_plural = 'Generic Records'

    def __str__(self):
        return f"{self.record_type or 'generic'}: {self.label or self.slug or str(self.id)[:8]}"


# =============================================================================
# Agent Control (Azure AI Foundry-style) - same DB, export matches infrastructure_tables.sql
# =============================================================================

class Tenant(models.Model):
    """Multi-tenant isolation for agent_control (table: tenants). Aligned with Go agentcontrol models."""
    id = models.CharField(max_length=255, primary_key=True)
    name = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True, null=True, blank=True)
    is_active = models.BooleanField(default=True, null=True, blank=True)
    tpm_limit = models.IntegerField(default=1000000, null=True, blank=True)
    rpm_limit = models.IntegerField(default=100, null=True, blank=True)

    class Meta:
        db_table = 'tenants'
        ordering = ['name']

    def __str__(self):
        return self.name


class AgentControlModel(models.Model):
    """Model catalog - foundation, custom, fine-tuned (table: models). Aligned with Go agentcontrol + 001 migration."""
    id = models.CharField(max_length=255, primary_key=True)
    tenant_id = models.CharField(max_length=255, db_index=True)
    alias = models.CharField(max_length=255, db_index=True, null=True, blank=True)  # DB allows NULL
    model_path = models.CharField(max_length=255)
    state = models.CharField(max_length=50, default='draft', db_index=True)
    source = models.CharField(max_length=50, default='custom', db_index=True)  # 001 migration
    model_type = models.CharField(max_length=50, default='chat', db_index=True)  # 001 migration
    version = models.CharField(max_length=255)
    description = models.TextField(null=True, blank=True)
    provider = models.CharField(max_length=100, null=True, blank=True)  # 001 migration, max 100
    created_by = models.CharField(max_length=255, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True, null=True, blank=True)
    deleted_at = models.DateTimeField(null=True, blank=True)
    is_deleted = models.BooleanField(default=False, db_index=True)

    # ---- State / configuration / reserved ------------------------------------
    state_facts         = models.JSONField(null=True, blank=True, default=None, help_text='Runtime state snapshot (arbitrary JSON)')
    nodes_configuration = models.JSONField(null=True, blank=True, default=None, help_text='Node-level configuration for this record (arbitrary JSON)')
    reserved_field_1    = models.TextField(null=True, blank=True, help_text='Reserved input field 1')
    reserved_field_2    = models.TextField(null=True, blank=True, help_text='Reserved input field 2')
    reserved_field_3    = models.TextField(null=True, blank=True, help_text='Reserved input field 3')
    reserved_field_4    = models.TextField(null=True, blank=True, help_text='Reserved input field 4')

    class Meta:
        db_table = 'models'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['tenant_id']),
            models.Index(fields=['alias']),
            models.Index(fields=['state']),
            models.Index(fields=['source']),
            models.Index(fields=['model_type']),
            models.Index(fields=['is_deleted']),
        ]

    def __str__(self):
        return f"{self.alias or self.id} ({self.id})"


class ModelMetadata(models.Model):
    """Model metadata - capabilities, UI config (table: model_metadata)."""
    id = models.CharField(max_length=255, primary_key=True)
    model_id = models.CharField(max_length=255, unique=True)
    ui_config_version = models.CharField(max_length=255, default='1.0.0')
    ui_config = models.JSONField(default=dict)
    supports_streaming = models.BooleanField(default=False)
    supports_function_calling = models.BooleanField(default=False)
    max_tokens = models.IntegerField(default=2048)
    temperature_range = models.JSONField(default=dict)
    prompt_fields = models.JSONField(default=list)
    avg_latency_ms = models.FloatField(null=True, blank=True)
    avg_tokens_per_second = models.FloatField(null=True, blank=True)
    accuracy_score = models.FloatField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True, null=True, blank=True)

    # ---- State / configuration / reserved ------------------------------------
    state_facts         = models.JSONField(null=True, blank=True, default=None, help_text='Runtime state snapshot (arbitrary JSON)')
    nodes_configuration = models.JSONField(null=True, blank=True, default=None, help_text='Node-level configuration for this record (arbitrary JSON)')
    reserved_field_1    = models.TextField(null=True, blank=True, help_text='Reserved input field 1')
    reserved_field_2    = models.TextField(null=True, blank=True, help_text='Reserved input field 2')
    reserved_field_3    = models.TextField(null=True, blank=True, help_text='Reserved input field 3')
    reserved_field_4    = models.TextField(null=True, blank=True, help_text='Reserved input field 4')

    class Meta:
        db_table = 'model_metadata'
        ordering = ['model_id']

    def __str__(self):
        return f"metadata_{self.model_id}"


class ModelDeployment(models.Model):
    """Model deployment - endpoint, region, usage (table: model_deployments). Aligned with Go + 002 (target_type, target_resource_id)."""
    id = models.CharField(max_length=255, primary_key=True)
    tenant_id = models.CharField(max_length=255, db_index=True)
    model_id = models.CharField(max_length=255, db_index=True)
    name = models.CharField(max_length=255)
    endpoint_url = models.CharField(max_length=500)  # URLs can be long
    region = models.CharField(max_length=255, db_index=True)
    status = models.CharField(max_length=50, default='pending', db_index=True)
    tokens_used = models.IntegerField(default=0)
    requests_per_minute = models.FloatField(default=0)
    cost_usd = models.FloatField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True, null=True, blank=True)
    last_deployed_at = models.DateTimeField(null=True, blank=True)
    is_custom = models.BooleanField(default=False)
    sku = models.CharField(max_length=255, null=True, blank=True)
    config = models.JSONField(default=dict)
    # 002_deployment_target_infra: link to infra (VM, Kubernetes, Docker)
    target_type = models.CharField(max_length=50, null=True, blank=True)  # 'vm' | 'kubernetes' | 'docker'
    target_resource_id = models.CharField(max_length=255, null=True, blank=True)  # instance_id, cluster_id, container_id

    # ---- State / configuration / reserved ------------------------------------
    state_facts         = models.JSONField(null=True, blank=True, default=None, help_text='Runtime state snapshot (arbitrary JSON)')
    nodes_configuration = models.JSONField(null=True, blank=True, default=None, help_text='Node-level configuration for this record (arbitrary JSON)')
    reserved_field_1    = models.TextField(null=True, blank=True, help_text='Reserved input field 1')
    reserved_field_2    = models.TextField(null=True, blank=True, help_text='Reserved input field 2')
    reserved_field_3    = models.TextField(null=True, blank=True, help_text='Reserved input field 3')
    reserved_field_4    = models.TextField(null=True, blank=True, help_text='Reserved input field 4')

    class Meta:
        db_table = 'model_deployments'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['tenant_id']),
            models.Index(fields=['model_id']),
            models.Index(fields=['status']),
            models.Index(fields=['tenant_id', 'status']),
        ]

    def __str__(self):
        return f"{self.name} ({self.region})"


class Eval(models.Model):
    """Human-in-the-loop feedback (table: evals)."""
    id = models.CharField(max_length=255, primary_key=True)
    request_id = models.CharField(max_length=255, db_index=True)
    model_id = models.CharField(max_length=255, db_index=True)
    tenant_id = models.CharField(max_length=255, db_index=True)
    feedback_type = models.CharField(max_length=50)
    feedback_value = models.IntegerField(null=True, blank=True)
    feedback_text = models.TextField(null=True, blank=True)
    query = models.TextField(null=True, blank=True)
    response = models.TextField(null=True, blank=True)
    prompt = models.TextField(null=True, blank=True)
    eval_metadata = models.JSONField(default=dict)
    response_time_ms = models.FloatField(null=True, blank=True)
    token_count = models.IntegerField(null=True, blank=True)
    reasoning_steps = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    # ---- State / configuration / reserved ------------------------------------
    state_facts         = models.JSONField(null=True, blank=True, default=None, help_text='Runtime state snapshot (arbitrary JSON)')
    nodes_configuration = models.JSONField(null=True, blank=True, default=None, help_text='Node-level configuration for this record (arbitrary JSON)')
    reserved_field_1    = models.TextField(null=True, blank=True, help_text='Reserved input field 1')
    reserved_field_2    = models.TextField(null=True, blank=True, help_text='Reserved input field 2')
    reserved_field_3    = models.TextField(null=True, blank=True, help_text='Reserved input field 3')
    reserved_field_4    = models.TextField(null=True, blank=True, help_text='Reserved input field 4')

    class Meta:
        db_table = 'evals'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.feedback_type} ({self.request_id})"


class RequestLog(models.Model):
    """Request logs for usage tracking (table: request_logs)."""
    id = models.CharField(max_length=255, primary_key=True)
    request_id = models.CharField(max_length=255, unique=True, db_index=True)
    tenant_id = models.CharField(max_length=255, db_index=True)
    model_id = models.CharField(max_length=255, null=True, blank=True, db_index=True)
    deployment_id = models.CharField(max_length=255, null=True, blank=True)
    endpoint = models.CharField(max_length=255)
    method = models.CharField(max_length=255)
    query = models.TextField(null=True, blank=True)
    prompt = models.TextField(null=True, blank=True)
    response = models.TextField(null=True, blank=True)
    tokens_used = models.IntegerField(default=0)
    tokens_input = models.IntegerField(default=0)
    tokens_output = models.IntegerField(default=0)
    latency_ms = models.FloatField(null=True, blank=True)
    status_code = models.IntegerField(null=True, blank=True)
    log_metadata = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    # ---- State / configuration / reserved ------------------------------------
    state_facts         = models.JSONField(null=True, blank=True, default=None, help_text='Runtime state snapshot (arbitrary JSON)')
    nodes_configuration = models.JSONField(null=True, blank=True, default=None, help_text='Node-level configuration for this record (arbitrary JSON)')
    reserved_field_1    = models.TextField(null=True, blank=True, help_text='Reserved input field 1')
    reserved_field_2    = models.TextField(null=True, blank=True, help_text='Reserved input field 2')
    reserved_field_3    = models.TextField(null=True, blank=True, help_text='Reserved input field 3')
    reserved_field_4    = models.TextField(null=True, blank=True, help_text='Reserved input field 4')

    class Meta:
        db_table = 'request_logs'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.request_id}"


class BenchmarkResult(models.Model):
    """Model benchmark metrics (table: benchmark_results)."""
    id = models.CharField(max_length=255, primary_key=True)
    model_id = models.CharField(max_length=255, db_index=True)
    generation_quality_score = models.FloatField(null=True, blank=True)
    cost_index = models.FloatField(null=True, blank=True)
    latency_ms = models.FloatField(null=True, blank=True)
    throughput_tps = models.FloatField(null=True, blank=True)
    benchmark_name = models.CharField(max_length=255, null=True, blank=True)
    benchmark_version = models.CharField(max_length=255, null=True, blank=True)
    metrics = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)

    # ---- State / configuration / reserved ------------------------------------
    state_facts         = models.JSONField(null=True, blank=True, default=None, help_text='Runtime state snapshot (arbitrary JSON)')
    nodes_configuration = models.JSONField(null=True, blank=True, default=None, help_text='Node-level configuration for this record (arbitrary JSON)')
    reserved_field_1    = models.TextField(null=True, blank=True, help_text='Reserved input field 1')
    reserved_field_2    = models.TextField(null=True, blank=True, help_text='Reserved input field 2')
    reserved_field_3    = models.TextField(null=True, blank=True, help_text='Reserved input field 3')
    reserved_field_4    = models.TextField(null=True, blank=True, help_text='Reserved input field 4')

    class Meta:
        db_table = 'benchmark_results'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.benchmark_name or 'benchmark'} ({self.model_id})"


class FineTuningJob(models.Model):
    """Fine-tuning job tracking (table: fine_tuning_jobs)."""
    id = models.CharField(max_length=255, primary_key=True)
    tenant_id = models.CharField(max_length=255, db_index=True)
    name = models.CharField(max_length=255)
    base_model = models.CharField(max_length=255)
    status = models.CharField(max_length=50, default='queued', db_index=True)
    training_file = models.CharField(max_length=255, null=True, blank=True)
    validation_file = models.CharField(max_length=255, null=True, blank=True)
    result_model = models.CharField(max_length=255, null=True, blank=True)
    trained_tokens = models.IntegerField(default=0)
    epochs = models.IntegerField(default=1)
    batch_size = models.IntegerField(default=8)
    learning_rate = models.FloatField(null=True, blank=True)
    progress = models.FloatField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True, null=True, blank=True)
    started_at = models.DateTimeField(null=True, blank=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    error_message = models.TextField(null=True, blank=True)

    # ---- State / configuration / reserved ------------------------------------
    state_facts         = models.JSONField(null=True, blank=True, default=None, help_text='Runtime state snapshot (arbitrary JSON)')
    nodes_configuration = models.JSONField(null=True, blank=True, default=None, help_text='Node-level configuration for this record (arbitrary JSON)')
    reserved_field_1    = models.TextField(null=True, blank=True, help_text='Reserved input field 1')
    reserved_field_2    = models.TextField(null=True, blank=True, help_text='Reserved input field 2')
    reserved_field_3    = models.TextField(null=True, blank=True, help_text='Reserved input field 3')
    reserved_field_4    = models.TextField(null=True, blank=True, help_text='Reserved input field 4')

    class Meta:
        db_table = 'fine_tuning_jobs'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} ({self.status})"


class EvalRun(models.Model):
    """Automated evaluation run (table: eval_runs)."""
    id = models.CharField(max_length=255, primary_key=True)
    tenant_id = models.CharField(max_length=255, db_index=True)
    name = models.CharField(max_length=255, null=True, blank=True)
    model_id = models.CharField(max_length=255, db_index=True)
    evaluator_name = models.CharField(max_length=255, null=True, blank=True)
    status = models.CharField(max_length=50, default='pending', db_index=True)
    metrics = models.JSONField(default=dict)
    total_prompts = models.IntegerField(default=0)
    completed_prompts = models.IntegerField(default=0)
    error_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    # ---- State / configuration / reserved ------------------------------------
    state_facts         = models.JSONField(null=True, blank=True, default=None, help_text='Runtime state snapshot (arbitrary JSON)')
    nodes_configuration = models.JSONField(null=True, blank=True, default=None, help_text='Node-level configuration for this record (arbitrary JSON)')
    reserved_field_1    = models.TextField(null=True, blank=True, help_text='Reserved input field 1')
    reserved_field_2    = models.TextField(null=True, blank=True, help_text='Reserved input field 2')
    reserved_field_3    = models.TextField(null=True, blank=True, help_text='Reserved input field 3')
    reserved_field_4    = models.TextField(null=True, blank=True, help_text='Reserved input field 4')

    class Meta:
        db_table = 'eval_runs'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name or self.id} ({self.status})"


# =============================================================================
# AGENT CONTROL - Migration 003: Agents, Knowledge, Tools, Datasets, WebAssets, Workflows
# =============================================================================

class AgentControlAgent(models.Model):
    """AI Agent configuration (table: agents). Aligned with Go agentcontrol migration 003."""
    id = models.CharField(max_length=255, primary_key=True)
    tenant_id = models.CharField(max_length=255, db_index=True)
    name = models.CharField(max_length=255)
    description = models.TextField(null=True, blank=True)
    model_id = models.CharField(max_length=255, null=True, blank=True, db_index=True)
    status = models.CharField(max_length=50, default='stopped', db_index=True)  # running|stopped|deploying|error
    endpoint = models.CharField(max_length=500, null=True, blank=True)
    system_prompt = models.TextField(null=True, blank=True)
    temperature = models.FloatField(null=True, blank=True)
    max_tokens = models.IntegerField(null=True, blank=True)
    tools = models.JSONField(default=list, blank=True)
    knowledge = models.JSONField(default=list, blank=True)
    config = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True, null=True, blank=True)
    last_run_at = models.DateTimeField(null=True, blank=True)
    created_by = models.CharField(max_length=255, null=True, blank=True)

    # ---- State / configuration / reserved ------------------------------------
    state_facts         = models.JSONField(null=True, blank=True, default=None, help_text='Runtime state snapshot (arbitrary JSON)')
    nodes_configuration = models.JSONField(null=True, blank=True, default=None, help_text='Node-level configuration for this record (arbitrary JSON)')
    reserved_field_1    = models.TextField(null=True, blank=True, help_text='Reserved input field 1')
    reserved_field_2    = models.TextField(null=True, blank=True, help_text='Reserved input field 2')
    reserved_field_3    = models.TextField(null=True, blank=True, help_text='Reserved input field 3')
    reserved_field_4    = models.TextField(null=True, blank=True, help_text='Reserved input field 4')

    class Meta:
        db_table = 'agents'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['tenant_id']),
            models.Index(fields=['status']),
            models.Index(fields=['tenant_id', 'status']),
        ]

    def __str__(self):
        return f"{self.name} ({self.status})"


class KnowledgeBase(models.Model):
    """RAG knowledge store (table: knowledge_bases). Aligned with Go agentcontrol migration 003."""
    id = models.CharField(max_length=255, primary_key=True)
    tenant_id = models.CharField(max_length=255, db_index=True)
    name = models.CharField(max_length=255)
    type = models.CharField(max_length=50, default='documents')  # vector-store|dataset|documents
    size_bytes = models.BigIntegerField(default=0)
    doc_count = models.IntegerField(default=0)
    status = models.CharField(max_length=50, default='ready', db_index=True)  # ready|indexing|error
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True, null=True, blank=True)

    # ---- State / configuration / reserved ------------------------------------
    state_facts         = models.JSONField(null=True, blank=True, default=None, help_text='Runtime state snapshot (arbitrary JSON)')
    nodes_configuration = models.JSONField(null=True, blank=True, default=None, help_text='Node-level configuration for this record (arbitrary JSON)')
    reserved_field_1    = models.TextField(null=True, blank=True, help_text='Reserved input field 1')
    reserved_field_2    = models.TextField(null=True, blank=True, help_text='Reserved input field 2')
    reserved_field_3    = models.TextField(null=True, blank=True, help_text='Reserved input field 3')
    reserved_field_4    = models.TextField(null=True, blank=True, help_text='Reserved input field 4')

    class Meta:
        db_table = 'knowledge_bases'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['tenant_id']),
            models.Index(fields=['status']),
        ]

    def __str__(self):
        return f"{self.name} ({self.type})"


class TrainingJob(models.Model):
    """Model training task (table: training_jobs). Aligned with Go agentcontrol migration 003."""
    id = models.CharField(max_length=255, primary_key=True)
    tenant_id = models.CharField(max_length=255, db_index=True)
    name = models.CharField(max_length=255)
    type = models.CharField(max_length=50, default='fine-tuning')  # fine-tuning|pre-training|rlhf|distillation
    base_model = models.CharField(max_length=255)
    status = models.CharField(max_length=50, default='pending', db_index=True)  # pending|running|completed|failed|paused
    current_epoch = models.IntegerField(default=0)
    total_epochs = models.IntegerField(default=1)
    loss = models.FloatField(null=True, blank=True)
    accuracy = models.FloatField(null=True, blank=True)
    gpu_type = models.CharField(max_length=100, null=True, blank=True)
    dataset_id = models.CharField(max_length=255, null=True, blank=True)
    progress = models.FloatField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True, null=True, blank=True)
    started_at = models.DateTimeField(null=True, blank=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    error_message = models.TextField(null=True, blank=True)

    # ---- State / configuration / reserved ------------------------------------
    state_facts         = models.JSONField(null=True, blank=True, default=None, help_text='Runtime state snapshot (arbitrary JSON)')
    nodes_configuration = models.JSONField(null=True, blank=True, default=None, help_text='Node-level configuration for this record (arbitrary JSON)')
    reserved_field_1    = models.TextField(null=True, blank=True, help_text='Reserved input field 1')
    reserved_field_2    = models.TextField(null=True, blank=True, help_text='Reserved input field 2')
    reserved_field_3    = models.TextField(null=True, blank=True, help_text='Reserved input field 3')
    reserved_field_4    = models.TextField(null=True, blank=True, help_text='Reserved input field 4')

    class Meta:
        db_table = 'training_jobs'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['tenant_id']),
            models.Index(fields=['status']),
        ]

    def __str__(self):
        return f"{self.name} ({self.status})"


class AgentControlTool(models.Model):
    """Agent tool/action definition (table: tools). Aligned with Go agentcontrol migration 003."""
    id = models.CharField(max_length=255, primary_key=True)
    tenant_id = models.CharField(max_length=255, db_index=True)
    name = models.CharField(max_length=255)
    description = models.TextField(null=True, blank=True)
    type = models.CharField(max_length=50, default='function')  # function|api|plugin
    enabled = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True, null=True, blank=True)

    # ---- State / configuration / reserved ------------------------------------
    state_facts         = models.JSONField(null=True, blank=True, default=None, help_text='Runtime state snapshot (arbitrary JSON)')
    nodes_configuration = models.JSONField(null=True, blank=True, default=None, help_text='Node-level configuration for this record (arbitrary JSON)')
    reserved_field_1    = models.TextField(null=True, blank=True, help_text='Reserved input field 1')
    reserved_field_2    = models.TextField(null=True, blank=True, help_text='Reserved input field 2')
    reserved_field_3    = models.TextField(null=True, blank=True, help_text='Reserved input field 3')
    reserved_field_4    = models.TextField(null=True, blank=True, help_text='Reserved input field 4')

    class Meta:
        db_table = 'tools'
        ordering = ['name']
        indexes = [
            models.Index(fields=['tenant_id']),
        ]

    def __str__(self):
        return f"{self.name} ({self.type})"


class Dataset(models.Model):
    """Training/validation dataset (table: datasets). Aligned with Go agentcontrol migration 003."""
    id = models.CharField(max_length=255, primary_key=True)
    tenant_id = models.CharField(max_length=255, db_index=True)
    name = models.CharField(max_length=255)
    type = models.CharField(max_length=50, default='training')  # training|validation|test|fine-tuning
    format = models.CharField(max_length=50, default='jsonl')  # jsonl|csv|parquet|txt
    size_bytes = models.BigIntegerField(default=0)
    row_count = models.IntegerField(default=0)
    status = models.CharField(max_length=50, default='ready', db_index=True)  # ready|processing|error
    tags = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True, null=True, blank=True)

    # ---- State / configuration / reserved ------------------------------------
    state_facts         = models.JSONField(null=True, blank=True, default=None, help_text='Runtime state snapshot (arbitrary JSON)')
    nodes_configuration = models.JSONField(null=True, blank=True, default=None, help_text='Node-level configuration for this record (arbitrary JSON)')
    reserved_field_1    = models.TextField(null=True, blank=True, help_text='Reserved input field 1')
    reserved_field_2    = models.TextField(null=True, blank=True, help_text='Reserved input field 2')
    reserved_field_3    = models.TextField(null=True, blank=True, help_text='Reserved input field 3')
    reserved_field_4    = models.TextField(null=True, blank=True, help_text='Reserved input field 4')

    class Meta:
        db_table = 'datasets'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['tenant_id']),
            models.Index(fields=['status']),
        ]

    def __str__(self):
        return f"{self.name} ({self.type}, {self.format})"


class WebAsset(models.Model):
    """Deployed chatbot/embed widget (table: web_assets). Aligned with Go agentcontrol migration 003."""
    id = models.CharField(max_length=255, primary_key=True)
    tenant_id = models.CharField(max_length=255, db_index=True)
    name = models.CharField(max_length=255)
    type = models.CharField(max_length=50, default='chatbot')  # chatbot|embed|api
    agent_id = models.CharField(max_length=255, null=True, blank=True, db_index=True)
    config = models.JSONField(default=dict, blank=True)
    views = models.IntegerField(default=0)
    interactions = models.IntegerField(default=0)
    status = models.CharField(max_length=50, default='draft', db_index=True)  # active|draft|disabled
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True, null=True, blank=True)

    # ---- State / configuration / reserved ------------------------------------
    state_facts         = models.JSONField(null=True, blank=True, default=None, help_text='Runtime state snapshot (arbitrary JSON)')
    nodes_configuration = models.JSONField(null=True, blank=True, default=None, help_text='Node-level configuration for this record (arbitrary JSON)')
    reserved_field_1    = models.TextField(null=True, blank=True, help_text='Reserved input field 1')
    reserved_field_2    = models.TextField(null=True, blank=True, help_text='Reserved input field 2')
    reserved_field_3    = models.TextField(null=True, blank=True, help_text='Reserved input field 3')
    reserved_field_4    = models.TextField(null=True, blank=True, help_text='Reserved input field 4')

    class Meta:
        db_table = 'web_assets'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['tenant_id']),
            models.Index(fields=['status']),
        ]

    def __str__(self):
        return f"{self.name} ({self.type})"


class AgentControlWorkflow(models.Model):
    """Automation workflow (table: workflows). Aligned with Go agentcontrol migration 003."""
    id = models.CharField(max_length=255, primary_key=True)
    tenant_id = models.CharField(max_length=255, db_index=True)
    name = models.CharField(max_length=255)
    description = models.TextField(null=True, blank=True)
    status = models.CharField(max_length=50, default='draft', db_index=True)  # active|paused|draft
    trigger = models.CharField(max_length=255, null=True, blank=True)
    steps = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True, null=True, blank=True)

    # ---- State / configuration / reserved ------------------------------------
    state_facts         = models.JSONField(null=True, blank=True, default=None, help_text='Runtime state snapshot (arbitrary JSON)')
    nodes_configuration = models.JSONField(null=True, blank=True, default=None, help_text='Node-level configuration for this record (arbitrary JSON)')
    reserved_field_1    = models.TextField(null=True, blank=True, help_text='Reserved input field 1')
    reserved_field_2    = models.TextField(null=True, blank=True, help_text='Reserved input field 2')
    reserved_field_3    = models.TextField(null=True, blank=True, help_text='Reserved input field 3')
    reserved_field_4    = models.TextField(null=True, blank=True, help_text='Reserved input field 4')

    class Meta:
        db_table = 'workflows'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['tenant_id']),
            models.Index(fields=['status']),
        ]

    def __str__(self):
        return f"{self.name} ({self.status})"


# =============================================================================
# VXCHRONO - Scheduled Execution Framework
# =============================================================================

class VxChronoGoal(models.Model):
    """Autonomous goal definition (table: vxchrono_goal). Aligned with Go vxchrono + Python SQLAlchemy ORM."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    owner_user_id = models.CharField(max_length=255, null=True, blank=True, db_index=True)
    workspace_id = models.CharField(max_length=255, null=True, blank=True, db_index=True)
    organization_id = models.CharField(max_length=255, null=True, blank=True, db_index=True)
    name = models.CharField(max_length=255)
    description = models.TextField(null=True, blank=True)
    objective = models.TextField()
    mode = models.CharField(max_length=50, default='manual')  # manual|scheduled|continuous|event
    status = models.CharField(max_length=50, default='active', db_index=True)  # active|paused|stopped|queued|running|completed|failed|cancelled|waiting|pending
    priority = models.CharField(max_length=50, default='normal')
    desired_outcomes = models.JSONField(default=list, blank=True)
    documents = models.JSONField(default=list, blank=True)
    tickets = models.JSONField(default=list, blank=True)
    context_bundle = models.JSONField(default=dict, blank=True)
    preferred_models = models.JSONField(default=list, blank=True)
    preferred_agents = models.JSONField(default=list, blank=True)
    allowed_backends = models.JSONField(default=list, blank=True)
    policy = models.JSONField(default=dict, blank=True)
    schedule_summary = models.JSONField(default=dict, blank=True)
    continuous_enabled = models.BooleanField(default=False)
    is_paused = models.BooleanField(default=False)
    last_run_at = models.DateTimeField(null=True, blank=True)
    next_run_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True, null=True, blank=True)

    class Meta:
        db_table = 'vxchrono_goal'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['owner_user_id']),
            models.Index(fields=['workspace_id']),
            models.Index(fields=['organization_id']),
            models.Index(fields=['status']),
        ]

    def __str__(self):
        return f"{self.name} ({self.status})"


class VxChronoSchedule(models.Model):
    """Goal execution schedule (table: vxchrono_schedule). Aligned with Go vxchrono + Python SQLAlchemy ORM."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    goal = models.ForeignKey(VxChronoGoal, on_delete=models.CASCADE, related_name='schedules')
    schedule_type = models.CharField(max_length=50, default='manual')  # manual|cron|interval|once|event
    status = models.CharField(max_length=50, default='active', db_index=True)
    timezone = models.CharField(max_length=100, default='UTC')
    cron_expr = models.CharField(max_length=255, null=True, blank=True)
    cadence_minutes = models.IntegerField(null=True, blank=True)
    event_name = models.CharField(max_length=255, null=True, blank=True)
    run_at = models.DateTimeField(null=True, blank=True)
    next_run_at = models.DateTimeField(null=True, blank=True, db_index=True)
    last_triggered_at = models.DateTimeField(null=True, blank=True)
    payload = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True, null=True, blank=True)

    class Meta:
        db_table = 'vxchrono_schedule'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['next_run_at']),
        ]

    def __str__(self):
        return f"Schedule {self.schedule_type} for {self.goal.name}"


class VxChronoRun(models.Model):
    """Goal execution instance (table: vxchrono_run). Aligned with Go vxchrono + Python SQLAlchemy ORM."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    goal = models.ForeignKey(VxChronoGoal, on_delete=models.CASCADE, related_name='runs')
    schedule = models.ForeignKey(VxChronoSchedule, on_delete=models.SET_NULL, null=True, blank=True, related_name='runs')
    trigger_type = models.CharField(max_length=50, default='manual')  # manual|cron|interval|event|api
    status = models.CharField(max_length=50, default='queued', db_index=True)  # queued|planning|running|paused|completed|failed|cancelled
    requested_by = models.CharField(max_length=255, null=True, blank=True)
    requested_by_type = models.CharField(max_length=50, null=True, blank=True)
    planning_summary = models.TextField(null=True, blank=True)
    result_summary = models.TextField(null=True, blank=True)
    error_text = models.TextField(null=True, blank=True)
    current_iteration = models.IntegerField(default=0)
    max_iterations = models.IntegerField(default=1)
    continuous_mode = models.BooleanField(default=False)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    last_heartbeat_at = models.DateTimeField(null=True, blank=True)
    current_task_id = models.CharField(max_length=255, null=True, blank=True)
    model_selection = models.JSONField(default=dict, blank=True)
    agent_selection = models.JSONField(default=dict, blank=True)
    run_context = models.JSONField(default=dict, blank=True)
    metrics = models.JSONField(default=dict, blank=True)
    backend_config = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True, null=True, blank=True)

    class Meta:
        db_table = 'vxchrono_run'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status']),
        ]

    def __str__(self):
        return f"Run {self.id} ({self.status})"


class VxChronoTask(models.Model):
    """Task within a run (table: vxchrono_task). Aligned with Go vxchrono + Python SQLAlchemy ORM."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    run = models.ForeignKey(VxChronoRun, on_delete=models.CASCADE, related_name='tasks')
    parent_task = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='subtasks')
    name = models.CharField(max_length=255)
    description = models.TextField(null=True, blank=True)
    task_type = models.CharField(max_length=100)
    status = models.CharField(max_length=50, default='pending', db_index=True)  # pending|running|completed|failed|skipped|blocked
    priority = models.CharField(max_length=50, default='normal')
    assigned_agent = models.CharField(max_length=255, null=True, blank=True)
    assigned_model = models.CharField(max_length=255, null=True, blank=True)
    execution_backend = models.CharField(max_length=50, default='python_agent')  # python_agent|go_agent|go_workflow|cli|shell|human
    depends_on = models.JSONField(default=list, blank=True)
    input_payload = models.JSONField(default=dict, blank=True)
    execution_plan = models.JSONField(default=dict, blank=True)
    output_payload = models.JSONField(default=dict, blank=True)
    success_criteria = models.JSONField(default=dict, blank=True)
    attempt_count = models.IntegerField(default=0)
    max_attempts = models.IntegerField(default=3)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    error_text = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True, null=True, blank=True)

    class Meta:
        db_table = 'vxchrono_task'
        ordering = ['priority', 'created_at']
        indexes = [
            models.Index(fields=['status']),
        ]

    def __str__(self):
        return f"{self.name} ({self.status})"


class VxChronoCheckpoint(models.Model):
    """Execution checkpoint for resumption (table: vxchrono_checkpoint). Aligned with Go vxchrono + Python SQLAlchemy ORM."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    run = models.ForeignKey(VxChronoRun, on_delete=models.CASCADE, related_name='checkpoints')
    task = models.ForeignKey(VxChronoTask, on_delete=models.SET_NULL, null=True, blank=True, related_name='checkpoints')
    checkpoint_type = models.CharField(max_length=100)
    state_snapshot = models.JSONField(default=dict, blank=True)
    memory_snapshot = models.JSONField(default=dict, blank=True)
    artifact_refs = models.JSONField(default=list, blank=True)
    planner_state = models.JSONField(default=dict, blank=True)
    resume_from = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True, null=True, blank=True)

    class Meta:
        db_table = 'vxchrono_checkpoint'
        ordering = ['-created_at']

    def __str__(self):
        return f"Checkpoint {self.checkpoint_type} (run {self.run_id})"


class VxChronoArtifact(models.Model):
    """Generated artifact from a run (table: vxchrono_artifact). Aligned with Go vxchrono + Python SQLAlchemy ORM."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    goal = models.ForeignKey(VxChronoGoal, on_delete=models.SET_NULL, null=True, blank=True, related_name='artifacts')
    run = models.ForeignKey(VxChronoRun, on_delete=models.SET_NULL, null=True, blank=True, related_name='artifacts')
    task = models.ForeignKey(VxChronoTask, on_delete=models.SET_NULL, null=True, blank=True, related_name='artifacts')
    artifact_type = models.CharField(max_length=100)
    name = models.CharField(max_length=255)
    uri = models.TextField(null=True, blank=True)
    content_text = models.TextField(null=True, blank=True)
    source_backend = models.CharField(max_length=100, null=True, blank=True)
    status = models.CharField(max_length=50, default='created', db_index=True)
    metadata_json = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True, null=True, blank=True)

    class Meta:
        db_table = 'vxchrono_artifact'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['goal_id']),
            models.Index(fields=['run_id']),
        ]

    def __str__(self):
        return f"{self.name} ({self.artifact_type})"


class VxChronoPolicy(models.Model):
    """Governance and safety policy (table: vxchrono_policy). Aligned with Go vxchrono + Python SQLAlchemy ORM."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    goal = models.ForeignKey(VxChronoGoal, on_delete=models.CASCADE, related_name='policies')
    name = models.CharField(max_length=255, default='default')
    approval_mode = models.CharField(max_length=50, default='supervised')  # supervised|auto|human_required
    max_parallel_tasks = models.IntegerField(default=1)
    max_runtime_minutes = models.IntegerField(default=180)
    max_continuous_cycles = models.IntegerField(default=1)
    allow_git_push = models.BooleanField(default=False)
    allow_deploy = models.BooleanField(default=False)
    allow_destructive_commands = models.BooleanField(default=False)
    require_human_approval = models.BooleanField(default=True)
    token_budget = models.IntegerField(null=True, blank=True)
    cost_budget_usd = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    allowed_environments = models.JSONField(default=list, blank=True)
    allowed_tools = models.JSONField(default=list, blank=True)
    blocked_tools = models.JSONField(default=list, blank=True)
    model_allowlist = models.JSONField(default=list, blank=True)
    agent_allowlist = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True, null=True, blank=True)

    class Meta:
        db_table = 'vxchrono_policy'
        ordering = ['-created_at']
        verbose_name_plural = 'VxChrono policies'

    def __str__(self):
        return f"{self.name} ({self.approval_mode})"


class VxChronoToolInvocation(models.Model):
    """Tool execution tracking (table: vxchrono_tool_invocation). Aligned with Go vxchrono + Python SQLAlchemy ORM."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    run = models.ForeignKey(VxChronoRun, on_delete=models.CASCADE, related_name='tool_invocations')
    task = models.ForeignKey(VxChronoTask, on_delete=models.SET_NULL, null=True, blank=True, related_name='tool_invocations')
    backend = models.CharField(max_length=100)
    tool_name = models.CharField(max_length=255)
    status = models.CharField(max_length=50, default='started', db_index=True)  # started|completed|failed
    input_payload = models.JSONField(default=dict, blank=True)
    output_payload = models.JSONField(default=dict, blank=True)
    error_text = models.TextField(null=True, blank=True)
    latency_ms = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True, null=True, blank=True)

    class Meta:
        db_table = 'vxchrono_tool_invocation'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.tool_name} ({self.status})"


# =============================================================================
# AGI UNIVERSAL - Hyper-flexible entity table
# =============================================================================

class AGIUniversal(models.Model):
    """
    Single hyper-flexible table for agents, users, code, events, workflows, and
    any future entity type (table: agi_universal).
    Aligned with infinityai SQLAlchemy ORM + MongoDB agi_universal collection.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    # -- tenancy / ownership
    tenant_id = models.UUIDField(null=True, blank=True, db_index=True)
    owner_id = models.UUIDField(null=True, blank=True, db_index=True)

    # -- identity
    entity_type = models.CharField(max_length=100, null=True, blank=True, db_index=True)  # agent|user|code|event|workflow
    entity_subtype = models.CharField(max_length=100, null=True, blank=True, db_index=True)  # chat|script|deployment

    # -- core content
    title = models.TextField(null=True, blank=True)
    content = models.TextField(null=True, blank=True)
    data = models.JSONField(default=dict, blank=True)

    # -- relationships
    parent_id = models.UUIDField(null=True, blank=True, db_index=True)
    related_ids = models.JSONField(default=list, blank=True)  # UUID array stored as JSON list

    # -- semantic / embedding
    embedding = models.JSONField(null=True, blank=True)  # vector(1536) stored as JSON float array

    # -- lifecycle
    status = models.CharField(max_length=50, default='active', db_index=True)
    tags = models.JSONField(default=list, blank=True)  # text array stored as JSON list

    # -- execution / runtime context
    context = models.JSONField(null=True, blank=True)

    # -- AI reserved fields
    ai_model_editable_field_1 = models.TextField(null=True, blank=True)
    ai_model_editable_field_2 = models.JSONField(default=dict, blank=True)
    ai_model_editable_field_3 = models.JSONField(default=dict, blank=True)
    ai_model_editable_field_4 = models.JSONField(default=dict, blank=True)
    ai_model_editable_field_5 = models.TextField(null=True, blank=True)
    ai_model_editable_field_6 = models.TextField(null=True, blank=True)

    # -- extended fields (controlled flexibility)
    extended_text_fields = models.JSONField(default=list, blank=True)  # text array as JSON
    extended_boolean_fields = models.JSONField(default=list, blank=True)  # boolean array as JSON
    extended_json_fields = models.JSONField(null=True, blank=True)

    # -- unlimited flexibility
    dynamic_fields = models.JSONField(null=True, blank=True)

    # -- versioning
    version = models.IntegerField(default=1)

    # -- timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True, null=True, blank=True)
    deleted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'agi_universal'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['tenant_id', 'entity_type']),
            models.Index(fields=['tenant_id', 'status']),
            models.Index(fields=['parent_id']),
        ]

    def __str__(self):
        return f"{self.entity_type}/{self.entity_subtype} - {self.title or self.id} ({self.status})"


# =============================================================================
# AUDIT SYSTEM MODELS
# =============================================================================

class AuditEventAck(models.Model):
    """
    Operator acknowledgement of a synthesised audit event.
    
    This model corresponds to the FastAPI SQLAlchemy model in:
    va_infinityai_ai/app/orm/audit.py
    
    The audit console synthesises events by UNION'ing 6 existing tables
    (request_logs, pipeline_history, infrastructure_workflowexecution,
    infrastructure_cloudoperation, notification_events_log,
    messaging_moderationlog) — no audit events table is created.
    
    This table records operator acknowledgements so they survive restarts
    and are visible across FastAPI workers.
    
    ``event_id`` is the string id returned by ``/api/v3/audit/events``.
    Because each event id is derived from its source table's row id
    (request_logs.id, pipeline_history.id, etc.), it's stable enough to
    key on even though the source row itself lives elsewhere. We do
    NOT add a FK — the source table varies by category.
    
    Note: This table is managed by SQLAlchemy via scripts/database/migration.py
    in the FastAPI application. Django uses managed=False to avoid conflicts.
    """
    
    # Primary Key
    id = models.UUIDField(
        primary_key=True, 
        default=uuid.uuid4, 
        editable=False,
        help_text="Unique identifier for this acknowledgement"
    )
    
    # Event Information
    event_id = models.CharField(
        max_length=255, 
        db_index=True,
        help_text="Event ID from /api/v3/audit/events (derived from source table row ID)"
    )
    
    # Acknowledgement Details
    acknowledged_by = models.CharField(
        max_length=255, 
        db_index=True,
        help_text="Username or identifier of the operator who acknowledged this event"
    )
    
    note = models.TextField(
        null=True, 
        blank=True,
        help_text="Optional note explaining the acknowledgement or action taken"
    )
    
    context = models.JSONField(
        null=True, 
        blank=True,
        help_text="Additional context data (severity, action, metadata, etc.)"
    )
    
    # Timestamps
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="When this acknowledgement was created"
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="When this acknowledgement was last updated"
    )
    
    class Meta:
        db_table = 'audit_event_acks'
        
        # IMPORTANT: managed=False means Django won't create/modify this table
        # The table is managed by SQLAlchemy in the FastAPI application
        managed = False
        
        # Composite index for fast lookup: "has this event been ack'd, by whom, when"
        indexes = [
            models.Index(
                fields=['event_id', 'acknowledged_by'], 
                name='ix_audit_event_lookup'
            ),
        ]
        
        ordering = ['-created_at']
        verbose_name = 'Audit Event Acknowledgement'
        verbose_name_plural = 'Audit Event Acknowledgements'
    
    def __str__(self):
        return f"Ack by {self.acknowledged_by} for event {self.event_id}"
    
    def __repr__(self):
        return f"<AuditEventAck id={self.id} event_id={self.event_id} by={self.acknowledged_by}>"


# ============================================================================
# FASTAPI-OWNED AGENT CONTROL / BILLING TABLES (mirrors)
# ============================================================================
# Created and written by the FastAPI client, not Django:
#
#   agent_memories          app/services/ai/agent_control/memory_bank.py
#                           (the Memory Bank feature: embeddings + consolidation)
#   agent_memory            app/services/ai/agent_control/agent_control_service.py
#   agent_traces            agent run tracing / observability
#   prompt_versions         app/orm/agentcontrol.py (PromptVersion) - prompt
#                           versioning for Agent Control
#   cloud_billing_snapshots app/orm/infrastructure.py (CloudBillingSnapshot) -
#                           per-provider daily cost snapshots
#
# All are `managed = False`. Django mirrors them for admin visibility only.
# Regenerate with `manage.py inspectdb <table>` if the FastAPI side changes.
# ============================================================================


class AgentMemory(models.Model):
    """Mirror of `agent_memory`."""
    id = models.CharField(primary_key=True)
    tenant_id = models.CharField()
    agent_id = models.CharField(blank=True, null=True)
    session_id = models.CharField()
    role = models.CharField()
    content = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'agent_memory'
        ordering = ['-created_at']
        verbose_name = "Agent Memory"
        verbose_name_plural = "Agent Memories"

    def __str__(self):
        return f"AgentMemory {self.pk}"


class AgentMemoryBank(models.Model):
    """Mirror of `agent_memories`."""
    id = models.TextField(primary_key=True)
    tenant_id = models.TextField()
    scope_key = models.TextField()
    user_id = models.TextField(blank=True, null=True)
    topic = models.TextField(blank=True, null=True)
    fact = models.TextField()
    embedding = models.TextField(blank=True, null=True)
    source_session_id = models.TextField(blank=True, null=True)
    revision = models.IntegerField(blank=True, null=True)
    superseded_by = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(blank=True, null=True)
    updated_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'agent_memories'
        ordering = ['-created_at']
        verbose_name = "Agent Memory Bank"
        verbose_name_plural = "Agent Memory Banks"

    def __str__(self):
        return f"AgentMemoryBank {self.pk}"


class AgentTrace(models.Model):
    """Mirror of `agent_traces`."""
    id = models.CharField(primary_key=True)
    tenant_id = models.CharField()
    agent_id = models.CharField(blank=True, null=True)
    session_id = models.CharField(blank=True, null=True)
    kind = models.CharField()
    name = models.CharField(blank=True, null=True)
    input = models.TextField(blank=True, null=True)
    output = models.TextField(blank=True, null=True)
    latency_ms = models.IntegerField(blank=True, null=True)
    tokens = models.IntegerField(blank=True, null=True)
    ok = models.BooleanField(blank=True, null=True)
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'agent_traces'
        ordering = ['-created_at']
        verbose_name = "Agent Trace"
        verbose_name_plural = "Agent Traces"

    def __str__(self):
        return f"{self.name}"


class CloudBillingSnapshot(models.Model):
    """Mirror of `cloud_billing_snapshots`."""
    id = models.UUIDField(primary_key=True)
    workspace = models.CharField(max_length=255)
    provider = models.CharField(max_length=50)
    snapshot_date = models.DateField()
    total_cost = models.DecimalField(max_digits=15, decimal_places=2)
    currency = models.CharField(max_length=10)
    breakdown = models.JSONField(blank=True, null=True)
    exchange_rate = models.DecimalField(max_digits=10, decimal_places=4, blank=True, null=True)
    billing_period_start = models.DateField(blank=True, null=True)
    billing_period_end = models.DateField(blank=True, null=True)
    billing_status = models.CharField(max_length=20, blank=True, null=True)
    created_at = models.DateTimeField(blank=True, null=True)
    updated_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'cloud_billing_snapshots'
        unique_together = (('workspace', 'provider', 'snapshot_date'),)
        ordering = ['-created_at']
        verbose_name = "Cloud Billing Snapshot"
        verbose_name_plural = "Cloud Billing Snapshots"

    def __str__(self):
        return f"{self.provider}"


class PromptVersion(models.Model):
    """Mirror of `prompt_versions`."""
    id = models.CharField(primary_key=True, max_length=255)
    tenant_id = models.CharField(max_length=255)
    name = models.CharField(max_length=255)
    version = models.IntegerField()
    content = models.TextField()
    variables = models.JSONField()
    description = models.TextField(blank=True, null=True)
    is_active = models.BooleanField()
    created_by = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(blank=True, null=True)
    updated_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'prompt_versions'
        unique_together = (('tenant_id', 'name', 'version'),)
        ordering = ['-created_at']
        verbose_name = "Prompt Version"
        verbose_name_plural = "Prompt Versions"

    def __str__(self):
        return f"{self.name}"
