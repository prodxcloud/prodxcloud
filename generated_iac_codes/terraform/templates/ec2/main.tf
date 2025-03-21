terraform {
  required_version = ">= 1.0"
  
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }

  backend "s3" {}
}

provider "aws" {
  region = var.region
}

# Security Group
resource "aws_security_group" "instance" {
  name        = "${var.instance_name}-sg"
  description = "Security group for ${var.instance_name}"
  vpc_id      = var.vpc_id

  dynamic "ingress" {
    for_each = var.ingress_rules
    content {
      from_port   = ingress.value.from_port
      to_port     = ingress.value.to_port
      protocol    = ingress.value.protocol
      cidr_blocks = ingress.value.cidr_blocks
      description = ingress.value.description
    }
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
    description = "Allow all outbound traffic"
  }

  tags = merge(
    {
      Name = "${var.instance_name}-sg"
    },
    var.tags
  )
}

# EC2 Instance
resource "aws_instance" "main" {
  ami           = var.ami_id
  instance_type = var.instance_type
  subnet_id     = var.subnet_id

  vpc_security_group_ids = concat([aws_security_group.instance.id], var.additional_security_group_ids)
  key_name              = var.key_name

  root_block_device {
    volume_size = var.root_volume_size
    volume_type = "gp3"
    encrypted   = true
    tags        = var.tags
  }

  user_data = var.user_data

  tags = merge(
    {
      Name = var.instance_name
    },
    var.tags
  )
}

# Elastic IP (optional)
resource "aws_eip" "instance" {
  count    = var.create_eip ? 1 : 0
  instance = aws_instance.main.id
  domain   = "vpc"

  tags = merge(
    {
      Name = "${var.instance_name}-eip"
    },
    var.tags
  )
}

# Outputs
output "instance_id" {
  description = "The ID of the instance"
  value       = aws_instance.main.id
}

output "private_ip" {
  description = "The private IP address of the instance"
  value       = aws_instance.main.private_ip
}

output "public_ip" {
  description = "The public IP address of the instance"
  value       = var.create_eip ? aws_eip.instance[0].public_ip : aws_instance.main.public_ip
}

output "security_group_id" {
  description = "The ID of the security group"
  value       = aws_security_group.instance.id
} 