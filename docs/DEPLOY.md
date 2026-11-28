# Going live on AWS

The ERP runs on one EC2 server (Docker: Django + scheduler + Caddy HTTPS) with an RDS PostgreSQL database in AWS Mumbai.
GitHub Actions tests every change and deploys `main` automatically; a version tag builds the signed Android app.

```
GitHub push to main ──► CI: Django tests on SQLite + PostgreSQL, Docker image build, Android build
                     └► Deploy: image → Amazon ECR → AWS SSM runs deploy.sh on the server
                                (migrate → start → health check → automatic rollback if unhealthy) → smoke test
GitHub tag v1.0.1  ──► Android release: signed sistech-erp.apk + .aab on a GitHub release, served at https://<domain>/app
```

| Piece | AWS service | Notes |
| --- | --- | --- |
| Web + scheduler + HTTPS | EC2 t3.small, Elastic IP, Amazon Linux 2023 | No SSH port; administration through Systems Manager. Weekly security updates. Auto-recovery on hardware failure. |
| Database | RDS PostgreSQL 16, db.t4g.micro | Private subnet, encrypted, SSL enforced, 14 days point-in-time backups, deletion protection. |
| Images | ECR | Immutable tags (git commit), scanned on push, last 30 kept. |
| Settings & secrets | Secrets Manager | `sistech-erp/app` (Terraform: DB, secret key, domain) + `sistech-erp/app-extra` (you: SMTP). |
| Logs & alarms | CloudWatch | 90-day logs for web, scheduler, Caddy. Email alarms: server down, CPU, DB CPU, DB storage. |
| CI/CD access | IAM OIDC role | GitHub environment `production` only; no AWS keys stored in GitHub. |

Approximate cost (Mumbai, on-demand): EC2 ≈ $17, disk ≈ $3, public IP ≈ $4, RDS ≈ $16 + storage ≈ $3, Secrets/logs/ECR ≈ $3
→ **about $45–50 per month (≈ ₹4,000)**. Multi-AZ database (`db_multi_az = true`) roughly doubles the RDS part.

Scheduled jobs (IST, in the `scheduler` container): temporary-access expiry every 15 min, unavailable-work handoff every
30 min, auth-limit cleanup 02:30, report packs 07:00, work reminders 09:00, preventive maintenance 06:00 (when
`SCHEDULER_MAINTENANCE_USER` is set in `app-extra`).

---

## One-time setup

### 1. AWS account and tools (on your computer)
1. AWS account with billing; an IAM user or SSO login with administrator rights for the first setup. Turn on MFA.
2. Install: [AWS CLI v2](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html),
   [Terraform ≥ 1.6](https://developer.hashicorp.com/terraform/install), and the
   [Session Manager plugin](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-working-with-install-plugin.html).
3. `aws configure` (or `aws configure sso`), region `ap-south-1`.

### 2. Terraform state bucket (keeps generated passwords safe)
```bash
aws s3api create-bucket --bucket <unique-name>-tfstate --region ap-south-1 --create-bucket-configuration LocationConstraint=ap-south-1
aws s3api put-bucket-versioning --bucket <unique-name>-tfstate --versioning-configuration Status=Enabled
aws s3api put-public-access-block --bucket <unique-name>-tfstate --public-access-block-configuration BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true
```
Then in `deploy/aws/main.tf` uncomment the `backend "s3"` line and put that bucket name.

### 3. Create the infrastructure
```bash
cd deploy/aws
cp terraform.tfvars.example terraform.tfvars      # set alarm_email; leave domain empty for now
terraform init
terraform apply                                     # ~10–15 minutes (RDS takes the longest)
terraform output                                    # server_ip, github_variables, smtp_secret_name
```
If the account already has a GitHub OIDC provider, set `create_github_oidc_provider = false` in `terraform.tfvars`.

### 4. GitHub settings (repository → Settings)
1. **Environments → New environment → `production`.** Optional: *Required reviewers* to approve each deploy.
2. **Secrets and variables → Actions → Variables**: add every value from `terraform output github_variables`
   (`AWS_REGION`, `AWS_DEPLOY_ROLE_ARN`, `ECR_REPOSITORY`, `EC2_INSTANCE_ID`, `ERP_BASE_URL`).
3. **Actions → Deploy → Run workflow** (or push to `main`). Wait ~10 minutes the first time.
4. Open `http://<server_ip>/` — the sign-in page should load.

### 5. Email (OTP and reminders)
AWS console → Secrets Manager → `sistech-erp/app-extra` → *Retrieve secret value* → *Edit*: fill `EMAIL_HOST`,
`EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` (and `DEFAULT_FROM_EMAIL`). Save, then run the **Deploy** workflow again.
(Amazon SES, Google Workspace or Zoho Mail SMTP all work. Keep `EMAIL_OTP_ENABLED` = `1`.)

### 6. Domain and HTTPS
1. At the domain registrar (or Route 53) create an **A record**: `erp.<your-domain>` → `server_ip`.
2. `terraform.tfvars`: `domain = "erp.<your-domain>"` → `terraform apply` → copy the new `ERP_BASE_URL` (https://…) into the
   GitHub variable → run **Deploy**. Caddy obtains the Let's Encrypt certificate automatically; HTTP redirects to HTTPS.

### 7. First administrator and data
```bash
aws ssm start-session --target <EC2_INSTANCE_ID>
sudo /opt/sistech/manage.sh createsuperuser          # then sign in and set up roles, plants, users
sudo /opt/sistech/manage.sh seed_chart                # chart of accounts, if starting fresh
```
**Moving existing data** from a local SQLite ERP (tested: every table's row count matches after import):
```bash
# on the computer that has db.sqlite3
python manage.py dumpdata --natural-foreign --natural-primary -e contenttypes -e auth.permission -e sessions \
  -e admin.logentry -o erp-data.json
# tunnel to the private database through the server (keep this running in another terminal)
aws ssm start-session --target <EC2_INSTANCE_ID> --document-name AWS-StartPortForwardingSessionToRemoteHost \
  --parameters '{"host":["<database_endpoint>"],"portNumber":["5432"],"localPortNumber":["15432"]}'
# DB password: Secrets Manager → sistech-erp/app → DB_PASSWORD
DB_HOST=127.0.0.1 DB_PORT=15432 DB_PASSWORD='<password>' DB_SSLMODE=require python manage.py loaddata erp-data.json
```
Load into the empty database right after the first deploy (migrations done, before anyone starts working).

### 8. Android app
1. Create the release key **once** and keep it forever (losing it means the app cannot be updated on phones/Play):
   ```bash
   keytool -genkeypair -keystore sistech-release.jks -alias sistech -keyalg RSA -keysize 4096 -validity 10000
   base64 -i sistech-release.jks | pbcopy             # macOS: copies the keystore as text
   ```
   Store the `.jks` and passwords in the company password manager — never in git.
2. GitHub → environment `production` → **Secrets**: `ANDROID_KEYSTORE_BASE64` (pasted text), `ANDROID_KEYSTORE_PASSWORD`,
   `ANDROID_KEY_ALIAS` (`sistech`), `ANDROID_KEY_PASSWORD`.
3. Release: `git tag v1.0.0 && git push origin v1.0.0` (or **Actions → Android release → Run workflow**).
   `ERP_BASE_URL` must be the https:// domain (release builds talk HTTPS only).
4. Phones download from **https://<domain>/app**. For Google Play, upload `sistech-erp.aab` from the release.

---

## Everyday use
- **Release web changes**: merge/push to `main` → tested and live in ~10 minutes. A failed health check rolls back to
  the previous version automatically (database migrations are forward-only: keep them backward compatible).
- **Release a new app version**: tag `v1.0.1`, `v1.0.2`, … (version code increases by itself).
- **Logs**: CloudWatch → Log groups → `/sistech-erp/app` (streams per container).
- **Server shell**: `aws ssm start-session --target <EC2_INSTANCE_ID>`; Django commands via `sudo /opt/sistech/manage.sh …`.
- **Restore the database**: RDS console → `sistech-erp` → *Restore to point in time* (new instance) → point `DB_HOST`
  at it (Terraform or a support request). Practise this once before go-live.
- **Bigger server**: change `instance_type` / `db_instance_class` in `terraform.tfvars` → `terraform apply`
  (short downtime during the resize).

## Security notes
- The GitHub repository is **public**: anyone can read the code. Secrets are never in the repository — they live in AWS
  Secrets Manager and GitHub encrypted secrets — but making the repository **private** is recommended for a company ERP.
- Only ports 80/443 are open. The database is not reachable from the internet. No AWS keys exist in GitHub.
- Drivers' locations are never collected (no GPS tracking — client decision).
