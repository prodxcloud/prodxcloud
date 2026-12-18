from django.core.management.base import BaseCommand
import uuid
from pathlib import Path


class Command(BaseCommand):
    """Generate a starter Terraform configuration for a new instance.

    The legacy ``Instance`` and ``Infrastructure`` ORM models were removed and
    replaced by ``Workspace``/``CloudOperation``. This command no longer
    persists DB rows; it just emits a Terraform skeleton that the operator
    can wire up to a real workspace afterwards.
    """

    help = "Generate a Terraform skeleton for a new instance configuration."

    def add_arguments(self, parser):
        parser.add_argument('--name', type=str, help='Name of the instance')
        parser.add_argument('--type', type=str, default='t2.micro', help='Instance type')
        parser.add_argument('--environment', type=str, default='development', help='Environment')
        parser.add_argument('--os', type=str, default='Ubuntu 20.04 LTS', help='Operating system')
        parser.add_argument('--volume-size', type=int, default=30, help='Volume size in GB')
        parser.add_argument('--volume-type', type=str, default='gp3', help='Volume type')

    def handle(self, *args, **options):
        infrastructure_id = str(uuid.uuid4())
        name = options['name'] or f"instance-{infrastructure_id[:8]}"
        terraform_dir = Path('infrastructure/generated') / infrastructure_id
        terraform_dir.mkdir(parents=True, exist_ok=True)

        main_tf_content = f'''terraform {{
  required_providers {{
    null = {{
      source  = "hashicorp/null"
      version = "~> 3.2"
    }}
    tls = {{
      source  = "hashicorp/tls"
      version = "~> 4.0"
    }}
    local = {{
      source  = "hashicorp/local"
      version = "~> 2.4"
    }}
    random = {{
      source  = "hashicorp/random"
      version = "~> 3.0"
    }}
  }}
  required_version = ">= 1.0.0"
}}

provider "null" {{}}
provider "tls" {{}}
provider "local" {{}}
provider "random" {{}}

variable "resource_name" {{
  type    = string
  default = "{name}"
}}

variable "tenant_instance_type" {{
  type    = string
  default = "{options['type']}"
}}

variable "tenant_environment" {{
  type    = string
  default = "{options['environment']}"
}}

variable "tenant_os" {{
  type    = string
  default = "{options['os']}"
}}

variable "tenant_instance_volume_size" {{
  type    = number
  default = {options['volume_size']}
}}

variable "tenant_instance_volume_type" {{
  type    = string
  default = "{options['volume_type']}"
}}
'''

        (terraform_dir / 'main.tf').write_text(main_tf_content)

        self.stdout.write(self.style.SUCCESS(
            f'Generated Terraform skeleton for instance "{name}" at {terraform_dir}'
        ))
