variable "region" {
  description = "AWS region (ap-south-1 = Mumbai)."
  type        = string
  default     = "ap-south-1"
}

variable "project" {
  description = "Name prefix for every resource."
  type        = string
  default     = "sistech-erp"
}

variable "domain" {
  description = "ERP domain, e.g. erp.sistech.co.in. Leave empty for the first run (plain HTTP on the server IP); set it after the DNS A record points at the Elastic IP, then apply again."
  type        = string
  default     = ""
}

variable "github_repo" {
  description = "owner/name of the GitHub repository allowed to deploy."
  type        = string
  default     = "anshul1504/sistech-cement-erp"
}

variable "github_sub_prefix" {
  description = "Immutable OIDC subject prefix of the repository (gh api repos/<owner>/<repo>/actions/oidc/customization/sub → sub_claim_prefix)."
  type        = string
  default     = "repo:anshul1504@68640682/sistech-cement-erp@1441518500"
}

variable "create_github_oidc_provider" {
  description = "Create the GitHub Actions OIDC provider. Set false if this AWS account already has token.actions.githubusercontent.com."
  type        = bool
  default     = true
}

variable "instance_type" {
  description = "EC2 size for the web server (t3.small = 2 vCPU / 2 GB; t3.medium for 50+ concurrent users)."
  type        = string
  default     = "t3.small"
}

variable "db_instance_class" {
  description = "RDS size (db.t4g.micro to start; db.t4g.small or larger as data grows)."
  type        = string
  default     = "db.t4g.micro"
}

variable "db_allocated_storage" {
  description = "Initial database storage in GB (grows automatically up to db_max_storage)."
  type        = number
  default     = 20
}

variable "db_max_storage" {
  type    = number
  default = 100
}

variable "db_multi_az" {
  description = "Standby database in a second zone (about double the RDS cost; recommended once the ERP is business-critical)."
  type        = bool
  default     = false
}

variable "db_backup_days" {
  description = "Days of automatic RDS backups (point-in-time restore)."
  type        = number
  default     = 14
}

variable "alarm_email" {
  description = "Email for server / database alarms (confirm the subscription mail from AWS). Empty = no email."
  type        = string
  default     = ""
}

variable "default_from_email" {
  description = "Sender for ERP emails (OTP, reminders). SMTP host/user/password are added in Secrets Manager after apply."
  type        = string
  default     = "Sistech ERP <no-reply@sistech.co.in>"
}

variable "db_performance_insights" {
  description = "RDS Performance Insights (not available on the smallest instance classes)."
  type        = bool
  default     = false
}
