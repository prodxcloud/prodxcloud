from typing import Dict
from fastapi import HTTPException
from pydantic import BaseModel, Field
import requests
from utils import get_terraform_token, get_workspace_id, get_headers, write_tfvars_file, run_command, read_tfstate, parse_terraform_output
from models import ProvisionResponse

class S3ProvisionRequest(BaseModel):
    username: str
    bucket_name: str
    aws_region: str = "us-east-1"
    tags: Dict[str, str] = Field(
        default_factory=lambda: {
            "Environment": "dev",
            "Managed_by": "terraform",
            "Project": "prodxcloud"
        }
    )
    website_enabled: bool = True
    index_document: str = "index.html"
    error_document: str = "error.html"
    enable_public_access: bool = True

    class Config:
        schema_extra = {
            "example": {
                "username": "honder2",
                "bucket_name": "test.prodxcloud.io",
                "aws_region": "us-east-1",
                "tags": {
                    "Environment": "dev",
                    "Managed_by": "terraform",
                    "Project": "prodxcloud"
                },
                "website_enabled": True,
                "index_document": "index.html",
                "error_document": "error.html",
                "enable_public_access": True
            }
        }

@app.post("/api/v2/provision/s3", response_model=ProvisionResponse)
async def provision_s3(request: S3ProvisionRequest):
    try:
        # Get Terraform token
        token = get_terraform_token()
        if not token:
            raise HTTPException(status_code=500, detail="Terraform token not found")

        # Get workspace ID
        workspace_id = get_workspace_id(request.username, token)
        if not workspace_id:
            raise HTTPException(status_code=404, detail=f"Workspace {request.username} not found")

        # Get AWS credentials from workspace variables
        headers = get_headers(token)
        variables_url = f"https://app.terraform.io/api/v2/workspaces/{workspace_id}/vars"
        variables_response = requests.get(variables_url, headers=headers)
        if variables_response.status_code != 200:
            raise HTTPException(status_code=500, detail="Failed to fetch workspace variables")

        variables = variables_response.json()["data"]
        aws_vars = {var["attributes"]["key"]: var["attributes"]["value"] for var in variables}
        
        if "aws_access_key" not in aws_vars or "aws_secret_key" not in aws_vars:
            raise HTTPException(status_code=400, detail="AWS credentials not found in workspace variables")

        # Create tfvars content
        tfvars_content = {
            "bucket_name": request.bucket_name,
            "aws_region": request.aws_region,
            "aws_access_key": aws_vars["aws_access_key"],
            "aws_secret_key": aws_vars["aws_secret_key"],
            "tags": request.tags,
            "website_enabled": request.website_enabled,
            "index_document": request.index_document,
            "error_document": request.error_document,
            "enable_public_access": request.enable_public_access
        }

        # Write tfvars file
        write_tfvars_file(tfvars_content)

        # Run Terraform commands
        try:
            # Initialize Terraform
            init_result = run_command("terraform init")
            if init_result.returncode != 0:
                raise Exception(f"Terraform init failed: {init_result.stderr}")

            # Apply Terraform configuration
            apply_result = run_command("terraform apply -auto-approve")
            if apply_result.returncode != 0:
                raise Exception(f"Terraform apply failed: {apply_result.stderr}")

            # Read Terraform state
            tfstate = read_tfstate()

            # Parse output
            resources, outputs = parse_terraform_output(apply_result.stdout)

            return ProvisionResponse(
                status="success",
                message="S3 bucket provisioned successfully",
                resources_created=resources,
                outputs=outputs,
                tfstate=tfstate
            )

        except Exception as e:
            logger.error(f"Terraform execution failed: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Terraform execution failed: {str(e)}")

    except Exception as e:
        logger.error(f"Error provisioning S3 bucket: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "server:app",
        host="0.0.0.0",
        port=5002,
        reload=True,  # Enable auto-reload
        reload_dirs=[".", "terraform"],  # Watch these directories for changes
        workers=1  # Use single worker in development
    ) 