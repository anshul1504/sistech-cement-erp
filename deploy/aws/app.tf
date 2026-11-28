# ---------- Container registry ----------
resource "aws_ecr_repository" "app" {
  name                 = var.project
  image_tag_mutability = "IMMUTABLE"
  image_scanning_configuration { scan_on_push = true }
  encryption_configuration { encryption_type = "AES256" }
}

resource "aws_ecr_lifecycle_policy" "app" {
  repository = aws_ecr_repository.app.name
  policy = jsonencode({ rules = [{
    rulePriority = 1, description = "Keep the last 30 images"
    selection    = { tagStatus = "any", countType = "imageCountMoreThan", countNumber = 30 }
    action       = { type = "expire" }
  }] })
}

# ---------- Runtime configuration (read by deploy.sh on every deploy) ----------
resource "random_password" "django_secret" {
  length  = 64
  special = false
}

# Terraform-owned settings (database, secret key, domain): updated by `terraform apply`.
resource "aws_secretsmanager_secret" "app" {
  name                    = "${var.project}/app"
  description             = "Sistech ERP settings managed by Terraform (do not edit by hand)."
  recovery_window_in_days = 7
}

resource "aws_secretsmanager_secret_version" "app" {
  secret_id = aws_secretsmanager_secret.app.id
  secret_string = jsonencode({
    DJANGO_SECRET_KEY           = random_password.django_secret.result
    ERP_DOMAIN                  = var.domain
    ERP_BASE_URL                = local.erp_base_url != "" ? local.erp_base_url : "http://${aws_eip.web.public_ip}"
    DJANGO_ALLOWED_HOSTS        = join(",", compact([var.domain, aws_eip.web.public_ip, "localhost", "127.0.0.1"]))
    DJANGO_CSRF_TRUSTED_ORIGINS = join(",", compact([local.erp_base_url, "http://${aws_eip.web.public_ip}"]))
    DB_HOST                     = aws_db_instance.main.address
    DB_PORT                     = tostring(aws_db_instance.main.port)
    DB_NAME                     = aws_db_instance.main.db_name
    DB_USER                     = aws_db_instance.main.username
    DB_PASSWORD                 = random_password.db.result
    DB_SSLMODE                  = "require"
  })
}

# Settings people edit in the AWS console (SMTP, OTP switch, sender). Terraform creates it once and never overwrites it.
# Values here override the Terraform-owned ones. After editing, re-run the "Deploy" workflow.
resource "aws_secretsmanager_secret" "extra" {
  name                    = "${var.project}/app-extra"
  description             = "Sistech ERP settings you edit: SMTP host/user/password, sender, OTP. Re-run Deploy after changes."
  recovery_window_in_days = 7
}

resource "aws_secretsmanager_secret_version" "extra" {
  secret_id = aws_secretsmanager_secret.extra.id
  secret_string = jsonencode({
    EMAIL_OTP_ENABLED    = "1"
    DJANGO_EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
    EMAIL_HOST           = ""
    EMAIL_PORT           = "587"
    EMAIL_USE_TLS        = "1"
    EMAIL_HOST_USER      = ""
    EMAIL_HOST_PASSWORD  = ""
    DEFAULT_FROM_EMAIL   = var.default_from_email
  })
  lifecycle { ignore_changes = [secret_string] }
}

# ---------- Logs ----------
resource "aws_cloudwatch_log_group" "app" {
  name              = local.log_group
  retention_in_days = 90
}

# ---------- Web server ----------
data "aws_ssm_parameter" "al2023" {
  name = "/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64"
}

resource "aws_iam_role" "web" {
  name = "${var.project}-web"
  assume_role_policy = jsonencode({ Version = "2012-10-17", Statement = [{
    Effect = "Allow", Action = "sts:AssumeRole", Principal = { Service = "ec2.amazonaws.com" }
  }] })
}

resource "aws_iam_role_policy_attachment" "ssm" {
  role       = aws_iam_role.web.name
  policy_arn = "arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore"
}

resource "aws_iam_role_policy" "web" {
  name = "${var.project}-web"
  role = aws_iam_role.web.id
  policy = jsonencode({ Version = "2012-10-17", Statement = [
    { Effect = "Allow", Action = ["ecr:GetAuthorizationToken"], Resource = "*" },
    { Effect = "Allow", Action = ["ecr:BatchGetImage", "ecr:GetDownloadUrlForLayer", "ecr:BatchCheckLayerAvailability"], Resource = aws_ecr_repository.app.arn },
    { Effect = "Allow", Action = ["secretsmanager:GetSecretValue"], Resource = [aws_secretsmanager_secret.app.arn, aws_secretsmanager_secret.extra.arn] },
    { Effect = "Allow", Action = ["logs:CreateLogStream", "logs:PutLogEvents", "logs:DescribeLogStreams"], Resource = "${aws_cloudwatch_log_group.app.arn}:*" },
  ] })
}

resource "aws_iam_instance_profile" "web" {
  name = "${var.project}-web"
  role = aws_iam_role.web.name
}

resource "aws_instance" "web" {
  ami                    = data.aws_ssm_parameter.al2023.value
  instance_type          = var.instance_type
  subnet_id              = aws_subnet.public[0].id
  vpc_security_group_ids = [aws_security_group.web.id]
  iam_instance_profile   = aws_iam_instance_profile.web.name

  metadata_options {
    http_tokens                 = "required" # IMDSv2 only
    http_put_response_hop_limit = 2          # containers may read the instance role
  }

  root_block_device {
    volume_size = 30
    volume_type = "gp3"
    encrypted   = true
  }

  user_data = templatefile("${path.module}/user_data.sh", {
    region       = var.region
    secret_id    = aws_secretsmanager_secret.app.arn
    extra_id     = aws_secretsmanager_secret.extra.arn
    log_group    = local.log_group
    ecr_registry = split("/", aws_ecr_repository.app.repository_url)[0]
    apk_url      = local.apk_url
  })
  user_data_replace_on_change = false

  tags = { Name = var.project, Role = "${var.project}-web" }

  lifecycle { ignore_changes = [ami] } # do not rebuild the server when Amazon publishes a new AMI
}

resource "aws_eip" "web" {
  domain = "vpc"
  tags   = { Name = var.project }
}

resource "aws_eip_association" "web" {
  instance_id   = aws_instance.web.id
  allocation_id = aws_eip.web.id
}
