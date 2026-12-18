terraform {
  required_providers {
    null = {
      source  = "hashicorp/null"
      version = "~> 3.2"
    }
    tls = {
      source  = "hashicorp/tls"
      version = "~> 4.0"
    }
    local = {
      source  = "hashicorp/local"
      version = "~> 2.4"
    }
    random = {
      source  = "hashicorp/random"
      version = "~> 3.0"
    }
  }
  required_version = ">= 1.0.0"
}

provider "null" {}
provider "tls" {}
provider "local" {}
provider "random" {}

variable "resource_name" {
  type    = string
  default = "zz-test-instance"
}

variable "tenant_instance_type" {
  type    = string
  default = "t3.small"
}

variable "tenant_environment" {
  type    = string
  default = "staging"
}

variable "tenant_os" {
  type    = string
  default = "Ubuntu 20.04 LTS"
}

variable "tenant_instance_volume_size" {
  type    = number
  default = 30
}

variable "tenant_instance_volume_type" {
  type    = string
  default = "gp3"
}
