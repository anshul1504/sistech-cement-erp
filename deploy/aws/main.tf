# Sistech ERP on AWS (Mumbai by default):
#   VPC (2 public + 2 private subnets) → EC2 (Docker: web + scheduler + Caddy HTTPS) with Elastic IP
#   RDS PostgreSQL 16 (private, encrypted, daily backups) · ECR for images · Secrets Manager for runtime config
#   CloudWatch logs + alarms · GitHub Actions deploys through OIDC (no AWS keys in GitHub) and SSM (no SSH).

terraform {
  required_version = ">= 1.6"
  required_providers {
    aws    = { source = "hashicorp/aws", version = "~> 5.70" }
    random = { source = "hashicorp/random", version = "~> 3.6" }
  }
  # State holds the generated passwords: keep it in an encrypted, private S3 bucket (see docs/DEPLOY.md), e.g.
  # backend "s3" { bucket = "<your-state-bucket>" key = "sistech-erp/terraform.tfstate" region = "ap-south-1" encrypt = true }
}

provider "aws" {
  region = var.region
  default_tags {
    tags = { Project = var.project, ManagedBy = "terraform" }
  }
}

data "aws_availability_zones" "available" { state = "available" }
data "aws_caller_identity" "current" {}

locals {
  azs          = slice(data.aws_availability_zones.available.names, 0, 2)
  log_group    = "/${var.project}/app"
  erp_base_url = var.domain != "" ? "https://${var.domain}" : ""
  apk_url      = "https://github.com/${var.github_repo}/releases/latest/download/sistech-erp.apk"
}
