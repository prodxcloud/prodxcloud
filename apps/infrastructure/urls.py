from django.urls import path
from .views import (
    EC2ProvisionView,
    VPCProvisionView,
    S3ProvisionView,
    DeploymentStatusView,
    ResourceConnectionView,
)

app_name = 'infrastructure'

urlpatterns = [
    # EC2 provision endpoint
    path('api/v1/infrastructure/provision/ec2', 
         EC2ProvisionView.as_view(), 
         name='ec2-provision'),
    
    # VPC provision endpoint
    path('api/v1/infrastructure/provision/vpc', 
         VPCProvisionView.as_view(), 
         name='vpc-provision'),
    
    # S3 provision endpoint
    path('api/v1/infrastructure/provision/s3', 
         S3ProvisionView.as_view(), 
         name='s3-provision'),
    
    # Resource connection endpoint
    path('api/v1/infrastructure/connections', 
         ResourceConnectionView.as_view(), 
         name='resource-connection'),
    
    # Deployment status endpoint
    path('api/v1/deployments/<str:deployment_id>/status', 
         DeploymentStatusView.as_view(), 
         name='deployment-status'),
] 