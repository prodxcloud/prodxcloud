# Multi-Tenant SaaS Platform

This is a multi-tenant SaaS platform built with Django and Django Rest Framework. It provides a foundation for building and deploying multi-tenant applications, with a focus on scalability, security, and maintainability.

## Architecture

The platform is designed with a modular architecture, with each component encapsulated in its own Django app. This allows for easy development, testing, and deployment of individual components.

### Core Components

- **`internalpanel`**: The core Django project, which contains the main settings, URL configuration, and other project-wide settings.
- **`apps`**: A directory that contains all the Django apps for the platform.
  - **`users`**: Manages user authentication, user profiles, organizations, and related functionalities.
  - **`infrastructure`**: Manages the cloud infrastructure resources of the application, such as virtual machines, storage buckets, and networks.
  - **`subscriptions`**: Manages subscription plans, payments, and the subscription status of users.

### Technology Stack

- **Backend**: Django, Django Rest Framework, PostgreSQL
- **Authentication**: JWT (JSON Web Tokens)
- **Deployment**: Gunicorn, Docker

## Getting Started

To get started with the platform, you will need to have the following installed on your local machine:

- Python 3.10 or higher
- Docker
- Docker Compose

### Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/your-username/multitenant-saas-platform.git
   ```

2. Create a virtual environment and activate it:

   ```bash
   python -m venv venv
   source venv/bin/activate
   ```

3. Install the required Python packages:

   ```bash
   pip install -r requirements.txt
   ```

4. Create a `.env` file in the root directory of the project and add the following environment variables:

   ```
   SECRET_KEY=your-secret-key
   DEBUG=True
   POSTGRES_DB=your-db-name
   POSTGRES_USER=your-db-user
   POSTGRES_PASSWORD=your-db-password
   POSTGRES_HOST=db
   POSTGRES_PORT=5432
   ```

### Running the Application

To run the application, you can use Docker Compose:

```bash
docker-compose up -d
```

This will start the following services:

- `db`: A PostgreSQL database.
- `web`: The Django application.

Once the services are running, you can access the application at `http://localhost:8000`.

### Running the Tests

To run the tests, you can use the following command:

```bash
pytest
```

## API Documentation

The API documentation is available at `http://localhost:8000/doc/v1/swagger/` or `http://localhost:8000/doc/v1/redoc/`. You will need to be logged in as an admin user to access the documentation.


# Infrastructure Module Implementation Summary

## Overview
This document summarizes the implementation of new modules under `apps/infrastructure` following the established patterns for Docker, Network, and Kubernetes implementations.

## Implemented Modules

### 1. Security Module
**Path**: `apps/infrastructure/`
- **Serializer**: `serializers/security_serializers.py`
- **View**: `views/security_views.py` 
- **Service**: `services/infrastructure/security_deployment_service.py`
- **URL**: `/api/v1/services/tenant/provision/security/`

**Features**:
- Web Application Firewall (WAF)
- DDoS Protection
- SSL Certificate Management
- Security Groups & Firewall Rules
- Intrusion Detection Systems
- Vulnerability Scanning
- Compliance Monitoring
- Auto-remediation capabilities

### 2. AI Agents Module
**Path**: `apps/infrastructure/`
- **Serializer**: `serializers/aiagents_serializers.py`
- **View**: `views/aiagents_views.py`
- **Service**: `services/infrastructure/aiagents_deployment_service.py`
- **URL**: `/api/v1/services/tenant/provision/aiagents/`

**Features**:
- Infrastructure Advisor agents
- Cost Optimizer agents
- Security Analyst agents
- Troubleshooter agents
- Compliance Checker agents
- Performance Monitor agents
- Automation Assistant agents
- Chat Assistant agents
- Multi-provider support (OpenAI, Anthropic, Azure OpenAI, Google AI, AWS Bedrock, Local LLM)

### 3. MCP Servers Module
**Path**: `apps/infrastructure/`
- **Serializer**: `serializers/mcpservers_serializers.py`
- **View**: `views/mcpservers_views.py`
- **Service**: `services/infrastructure/mcpservers_deployment_service.py`
- **URL**: `/api/v1/services/tenant/provision/mcpservers/`

**Features**:
- Model Context Protocol server deployment
- Tool and resource registration
- Capability management
- Protocol version support
- Health monitoring
- Authentication configuration
- Scaling support

### 4. Workflow Module
**Path**: `apps/infrastructure/`
- **Serializer**: `serializers/workflow_serializers.py`
- **View**: `views/workflow_views.py`
- **Service**: `services/infrastructure/workflow_deployment_service.py`
- **URL**: `/api/v1/services/tenant/provision/workflow/`

**Features**:
- CI/CD Pipeline automation
- Infrastructure automation workflows
- Data pipeline management
- Monitoring workflows
- Backup workflows
- Deployment workflows
- Security workflows
- Custom workflow support
- Multiple trigger types (manual, schedule, webhook, event-driven)

### 5. Integrations Module
**Path**: `apps/infrastructure/`
- **Serializer**: `serializers/integrations_serializers.py`
- **View**: `views/integrations_views.py`
- **Service**: `services/infrastructure/integrations_deployment_service.py`
- **URL**: `/api/v1/services/tenant/provision/integrations/`

**Features**:
- Discord integration
- Slack integration
- Stripe payment processing
- Microsoft Teams integration
- GitHub/GitLab version control
- Jira/Confluence collaboration
- Notion, Zendesk, Salesforce
- Mailchimp, SendGrid, Twilio
- Datadog, New Relic, Splunk monitoring
- Custom integrations

## Implementation Patterns Followed

### 1. Consistent File Structure
```
apps/infrastructure/
├── serializers/
│   ├── security_serializers.py
│   ├── aiagents_serializers.py
│   ├── mcpservers_serializers.py
│   ├── workflow_serializers.py
│   └── integrations_serializers.py
├── views/
│   ├── security_views.py
│   ├── aiagents_views.py
│   ├── mcpservers_views.py
│   ├── workflow_views.py
│   └── integrations_views.py
└── urls.py (updated)

services/infrastructure/
├── security_deployment_service.py
├── aiagents_deployment_service.py
├── mcpservers_deployment_service.py
├── workflow_deployment_service.py
└── integrations_deployment_service.py
```

### 2. Naming Conventions
- **Serializers**: `Tenant{ModuleName}ProvisionSerializer`
- **Views**: `ProvisionTenantMultiCloud{ModuleName}View`
- **Services**: `MultiCloud{ModuleName}DeploymentService`
- **URLs**: `tenant/provision/{modulename}/`

### 3. Common View Structure
- Billing validation
- Serializer validation
- Workspace verification
- CloudOperation record creation
- Service deployment call
- Result handling and response

### 4. Common Service Structure
- Request context initialization
- Deployment method with comprehensive parameters
- Error handling with detailed logging
- Status checking capabilities
- Deletion methods
- Network error handling

### 5. Common Serializer Structure
- Required and optional fields
- Choice fields for standardized options
- Default values for common settings
- Flexible configuration fields (DictField, ListField)
- Session ID and cloud provider fields
- Tags support

## URL Endpoints Added

```python
# Security Services
path('tenant/provision/security/', ProvisionTenantMultiCloudSecurityView.as_view(), name='provision-security'),

# AI Agents
path('tenant/provision/aiagents/', ProvisionTenantMultiCloudAIAgentsView.as_view(), name='provision-aiagents'),

# MCP Servers  
path('tenant/provision/mcpservers/', ProvisionTenantMultiCloudMCPServersView.as_view(), name='provision-mcpservers'),

# Workflow Automation
path('tenant/provision/workflow/', ProvisionTenantMultiCloudWorkflowView.as_view(), name='provision-workflow'),

# Third-party Integrations
path('tenant/provision/integrations/', ProvisionTenantMultiCloudIntegrationsView.as_view(), name='provision-integrations'),
```

## Key Features Maintained

### 1. Multi-Cloud Support
- AWS, Azure, GCP compatibility
- Cloud-agnostic resource management
- Provider-specific configurations

### 2. Authentication & Authorization
- User billing validation
- Trial and subscription checking
- Permission-based access control

### 3. Operation Tracking
- CloudOperation model integration
- Session ID tracking
- Status monitoring
- Error logging

### 4. Error Handling
- Comprehensive exception handling
- Detailed error messages
- Network timeout management
- Graceful failure recovery

### 5. Monitoring & Logging
- Detailed operation logging
- Performance tracking
- Debug information
- Audit trails

## API Request/Response Format

### Request Format (Example - Security)
```json
{
  "security_service_name": "my-waf-service",
  "security_service_type": "waf",
  "security_level": "enterprise",
  "environment": "production",
  "region": "us-east-1",
  "compliance_standards": ["SOC2", "PCI-DSS"],
  "security_policies": {
    "rate_limiting": "enabled",
    "geo_blocking": "enabled"
  },
  "monitoring_enabled": true,
  "auto_remediation": true,
  "tags": {
    "project": "web-app",
    "environment": "prod"
  }
}
```

### Response Format
```json
{
  "status": "success",
  "message": "Security service my-waf-service provisioned successfully",
  "session_id": "uuid-string",
  "result": {
    "service_details": {...},
    "security_config": {...},
    "endpoints": [...],
    "generated_code": "terraform code...",
    "deployment_info": {...}
  }
}
```

## Integration with Existing System

The new modules integrate seamlessly with the existing infrastructure system:

1. **Model Integration**: Uses existing `CloudOperation` and `Workspace` models
2. **Service Layer**: Follows the established terminal server API pattern
3. **Authentication**: Uses the same billing and permission system
4. **Monitoring**: Integrates with existing logging and tracking
5. **URL Structure**: Maintains consistent API versioning and naming

## Future Enhancements

These modules provide a foundation for:
- Advanced AI-driven infrastructure management
- Automated security compliance
- Intelligent workflow orchestration
- Rich third-party service ecosystem
- Enhanced developer productivity tools
