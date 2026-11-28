output "server_ip" {
  description = "Elastic IP of the ERP server. Point the domain's DNS A record here."
  value       = aws_eip.web.public_ip
}

output "github_variables" {
  description = "Add these as GitHub → Settings → Secrets and variables → Actions → Variables."
  value = {
    AWS_REGION          = var.region
    AWS_DEPLOY_ROLE_ARN = aws_iam_role.github_deploy.arn
    ECR_REPOSITORY      = aws_ecr_repository.app.name
    EC2_INSTANCE_ID     = aws_instance.web.id
    ERP_BASE_URL        = local.erp_base_url != "" ? local.erp_base_url : "http://${aws_eip.web.public_ip}"
  }
}

output "smtp_secret_name" {
  description = "Secrets Manager secret to edit for SMTP / email settings (then re-run Deploy)."
  value       = aws_secretsmanager_secret.extra.name
}

output "database_endpoint" {
  value = aws_db_instance.main.address
}

output "apk_download_url" {
  value = local.erp_base_url != "" ? "${local.erp_base_url}/app" : local.apk_url
}
