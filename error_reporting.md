## Terraform docker ollama : terraform_docker_linux_ollama
null_resource.check_prerequisites: Creation complete after 2m39s [id=5191876823427169349]
null_resource.start_application: Creating...
2025-08-22T08:11:31.439Z [INFO]  Starting apply for null_resource.start_application
data.local_file.prerequisites_check_results: Reading...
data.local_file.prerequisites_check_results: Read complete after 0s [id=e2c2baf6fb8d54ed5bffbb2053b5aa8a840c44fa]
null_resource.start_application: Provisioning with 'local-exec'...
null_resource.start_application (local-exec): Executing: ["/bin/bash" "-c" "set -e && echo 'Starting application with docker-compose...' && docker-compose -f ./bin/docker-compose-af048a2f-bb55-688f-54d0-e222a3e82fd5.yml up -d --build || (echo 'ERROR: Failed to start containers. Check logs above.' && docker-compose -f ./bin/docker-compose-af048a2f-bb55-688f-54d0-e222a3e82fd5.yml logs --tail=50 && exit 1)"]
null_resource.start_application (local-exec): Starting application with docker-compose...
null_resource.start_application (local-exec): Creating network "bin_ollama-network" with driver "bridge"
null_resource.start_application (local-exec): Creating volume "bin_ollama_data" with local driver
null_resource.start_application (local-exec): Creating volume "bin_webui_data" with local driver
null_resource.start_application (local-exec): Pulling ollama (ollama/ollama:latest)...
null_resource.start_application (local-exec): latest: Pulling from ollama/ollama
null_resource.start_application: Still creating... [00m10s elapsed]
null_resource.start_application: Still creating... [00m20s elapsed]
null_resource.start_application (local-exec): Digest: sha256:1868fd51253099b8f48b89b981e5d8ba23e4db161a501b86e29593071c1c069b
null_resource.start_application (local-exec): Status: Downloaded newer image for ollama/ollama:latest
null_resource.start_application (local-exec): Pulling ollama-webui (ghcr.io/open-webui/open-webui:main)...
null_resource.start_application (local-exec): main: Pulling from open-webui/open-webui
null_resource.start_application: Still creating... [00m30s elapsed]
null_resource.start_application: Still creating... [00m40s elapsed]
null_resource.start_application: Still creating... [00m50s elapsed]
null_resource.start_application: Still creating... [01m00s elapsed]
null_resource.start_application: Still creating... [01m10s elapsed]
null_resource.start_application: Still creating... [01m20s elapsed]
null_resource.start_application: Still creating... [01m30s elapsed]
null_resource.start_application: Still creating... [01m40s elapsed]
null_resource.start_application (local-exec): Digest: sha256:b101231569b46b326f8badfde103aa570fb97d962140a5ef08ee2603d6458be7
null_resource.start_application (local-exec): Status: Downloaded newer image for ghcr.io/open-webui/open-webui:main
null_resource.start_application (local-exec): Pulling nginx (nginx:alpine)...
null_resource.start_application (local-exec): alpine: Pulling from library/nginx
null_resource.start_application (local-exec): Digest: sha256:42a516af16b852e33b7682d5ef8acbd5d13fe08fecadc7ed98605ba5e3b26ab8
null_resource.start_application (local-exec): Status: Downloaded newer image for nginx:alpine
null_resource.start_application (local-exec): Creating dockerapp-server ...
null_resource.start_application (local-exec): Creating dockerapp-server ... error
null_resource.start_application (local-exec): ERROR: for dockerapp-server  Cannot create container for service ollama: unknown or invalid runtime name: nvidia
null_resource.start_application (local-exec): ERROR: for ollama  Cannot create container for service ollama: unknown or invalid runtime name: nvidia
null_resource.start_application (local-exec): Encountered errors while bringing up the project.
null_resource.start_application (local-exec): ERROR: Failed to start containers. Check logs above.
null_resource.start_application (local-exec): Attaching to
2025-08-22T08:13:15.979Z [WARN]  Errors while provisioning null_resource.start_application with "local-exec", so aborting
Error: -22T08:13:15.982Z [ERROR] vertex "null_resource.start_application" error: local-exec provisioner error
╷
│ Error: local-exec provisioner error
│ 
│   with null_resource.start_application,
│   on main.tf line 129, in resource "null_resource" "start_application":
│  129:   provisioner "local-exec" {
│ 
│ Error running command 'set -e && echo 'Starting application with
│ docker-compose...' && docker-compose -f
│ ./bin/docker-compose-af048a2f-bb55-688f-54d0-e222a3e82fd5.yml up -d --build
│ || (echo 'ERROR: Failed to start containers. Check logs above.' &&
│ docker-compose -f
│ ./bin/docker-compose-af048a2f-bb55-688f-54d0-e222a3e82fd5.yml logs
│ --tail=50 && exit 1)': exit status 1. Output: Starting application with
│ docker-compose...
│ Creating network "bin_ollama-network" with driver "bridge"
│ Creating volume "bin_ollama_data" with local driver
│ Creating volume "bin_webui_data" with local driver
│ Pulling ollama (ollama/ollama:latest)...
│ latest: Pulling from ollama/ollama
│ Digest:
│ sha256:1868fd51253099b8f48b89b981e5d8ba23e4db161a501b86e29593071c1c069b
│ Status: Downloaded newer image for ollama/ollama:latest
│ Pulling ollama-webui (ghcr.io/open-webui/open-webui:main)...
│ main: Pulling from open-webui/open-webui
│ Digest:
│ sha256:b101231569b46b326f8badfde103aa570fb97d962140a5ef08ee2603d6458be7
│ Status: Downloaded newer image for ghcr.io/open-webui/open-webui:main
│ Pulling nginx (nginx:alpine)...
│ alpine: Pulling from library/nginx
│ Digest:
│ sha256:42a516af16b852e33b7682d5ef8acbd5d13fe08fecadc7ed98605ba5e3b26ab8
│ Status: Downloaded newer image for nginx:alpine
│ Creating dockerapp-server ... 
│ Creating dockerapp-server ... error
│ 
│ ERROR: for dockerapp-server  Cannot create container for service ollama:
│ unknown or invalid runtime name: nvidia
│ 
│ ERROR: for ollama  Cannot create container for service ollama: unknown or
│ invalid runtime name: nvidia
│ Encountered errors while bringing up the project.
│ ERROR: Failed to start containers. Check logs above.
│ Attaching to 
│ 
╵
2025-08-22T08:13:15.989Z [INFO]  provider: plugin process exited: plugin=.terraform/providers/registry.terraform.io/hashicorp/null/3.2.4/linux_amd64/terraform-provider-null_v3.2.4_x5 id=2033
2025-08-22T08:13:15.990Z [INFO]  provider: plugin process exited: plugin=.terraform/providers/registry.terraform.io/hashicorp/local/2.5.3/linux_amd64/terraform-provider-local_v2.5.3_x5 id=2040
Error: Terraform exited with code 1.
Error: Process completed with exit code 1.