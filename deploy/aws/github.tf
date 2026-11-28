# GitHub Actions → AWS without stored keys: the deploy job (GitHub environment "production" of this repository only)
# exchanges its OIDC token for this role. It may push images to ECR and run the deploy command on the ERP server.

resource "aws_iam_openid_connect_provider" "github" {
  count           = var.create_github_oidc_provider ? 1 : 0
  url             = "https://token.actions.githubusercontent.com"
  client_id_list  = ["sts.amazonaws.com"]
  thumbprint_list = ["6938fd4d98bab03faadb97b34396831e3780aea1"] # AWS no longer checks it for GitHub, but the field is required
}

data "aws_iam_openid_connect_provider" "github" {
  count = var.create_github_oidc_provider ? 0 : 1
  url   = "https://token.actions.githubusercontent.com"
}

locals {
  github_oidc_arn = var.create_github_oidc_provider ? aws_iam_openid_connect_provider.github[0].arn : data.aws_iam_openid_connect_provider.github[0].arn
}

resource "aws_iam_role" "github_deploy" {
  name = "${var.project}-github-deploy"
  assume_role_policy = jsonencode({ Version = "2012-10-17", Statement = [{
    Effect    = "Allow"
    Action    = "sts:AssumeRoleWithWebIdentity"
    Principal = { Federated = local.github_oidc_arn }
    Condition = {
      StringEquals = {
        "token.actions.githubusercontent.com:aud" = "sts.amazonaws.com"
        # GitHub sends the immutable form (owner@id/repo@id) when the repository uses immutable subjects; both are pinned.
        "token.actions.githubusercontent.com:sub" = compact([
          "repo:${var.github_repo}:environment:production",
          var.github_sub_prefix != "" ? "${var.github_sub_prefix}:environment:production" : "",
        ])
      }
    }
  }] })
}

resource "aws_iam_role_policy" "github_deploy" {
  name = "${var.project}-github-deploy"
  role = aws_iam_role.github_deploy.id
  policy = jsonencode({ Version = "2012-10-17", Statement = [
    { Effect = "Allow", Action = ["ecr:GetAuthorizationToken"], Resource = "*" },
    {
      Effect = "Allow"
      Action = ["ecr:BatchCheckLayerAvailability", "ecr:InitiateLayerUpload", "ecr:UploadLayerPart", "ecr:CompleteLayerUpload",
      "ecr:PutImage", "ecr:BatchGetImage", "ecr:GetDownloadUrlForLayer", "ecr:DescribeImages"]
      Resource = aws_ecr_repository.app.arn
    },
    {
      Effect   = "Allow"
      Action   = ["ssm:SendCommand"]
      Resource = [aws_instance.web.arn, "arn:aws:ssm:${var.region}::document/AWS-RunShellScript"]
    },
    { Effect = "Allow", Action = ["ssm:GetCommandInvocation", "ssm:ListCommandInvocations"], Resource = "*" },
  ] })
}
