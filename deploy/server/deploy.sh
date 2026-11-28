#!/usr/bin/env bash
# Zero-touch deploy on the EC2 server, run as root by GitHub Actions through AWS Systems Manager (no SSH):
#   deploy.sh <ecr-image-uri>
# 1. writes .env from AWS Secrets Manager   2. copies compose files out of the new image
# 3. runs database migrations               4. starts the new containers
# 5. waits for the health check; if it fails, starts the previous image again and exits non-zero.
set -euo pipefail

IMAGE="${1:?usage: deploy.sh <image>}"
APP_DIR=/opt/sistech
cd "$APP_DIR"
# Non-secret server settings written by Terraform user-data: AWS_REGION, SECRET_ID, EXTRA_SECRET_ID, LOG_GROUP, ECR_REGISTRY, APK_URL.
set -a; source "$APP_DIR/server.env"; set +a

log() { echo "$(date '+%F %T') deploy: $*"; }

# 1. Runtime configuration (DB, secret key, domain, SMTP) from Secrets Manager → .env (root-only file).
umask 077
fetch() { aws secretsmanager get-secret-value --region "$AWS_REGION" --secret-id "$1" --query SecretString --output text; }
fetch "$SECRET_ID" > .secret-main.json
fetch "${EXTRA_SECRET_ID:-$SECRET_ID}" > .secret-extra.json
python3 - .secret-main.json .secret-extra.json > .env.new <<'PY'
import json, sys
data = {}
for path in sys.argv[1:]:          # Terraform-owned settings first, console-edited ones override
    data.update(json.load(open(path)))
for key, value in data.items():
    value = str(value)
    if "\n" in value:
        sys.exit(f"{key} must be a single line")
    # Literal values for Docker Compose: single quotes stop $-interpolation; a value containing ' falls back to $$ escaping.
    print(f"{key}='{value}'" if "'" not in value else f"{key}={value.replace('$', '$$')}")
PY
rm -f .secret-main.json .secret-extra.json
cat >> .env.new <<'EOF'
DJANGO_DEBUG=0
DJANGO_WHITENOISE=1
DJANGO_BEHIND_HTTPS_PROXY=1
DJANGO_LOG_LEVEL=WARNING
EOF
mv .env.new .env
umask 022

ERP_DOMAIN="$(grep -E '^ERP_DOMAIN=' .env | cut -d= -f2- | tr -d "'" || true)"
if [ -n "$ERP_DOMAIN" ]; then SITE_ADDRESS="$ERP_DOMAIN"; else SITE_ADDRESS=":80"; fi
if [ "$SITE_ADDRESS" = ":80" ]; then
  # No domain yet: plain HTTP on the server IP (for first checks only). Cookies stay secure once the domain is set.
  printf "DJANGO_SECURE_SSL_REDIRECT=0\nDJANGO_SECURE_COOKIES=0\nDJANGO_HSTS_SECONDS=0\n" >> .env
fi
export IMAGE SITE_ADDRESS AWS_REGION LOG_GROUP APK_URL

# 2. Compose files travel inside the image, so server and code never drift.
cid="$(docker create "$IMAGE")"
docker cp "$cid:/app/deploy/server/docker-compose.yml" ./docker-compose.yml
docker cp "$cid:/app/deploy/server/Caddyfile" ./Caddyfile
docker rm "$cid" >/dev/null

# Helper for administrators (through an SSM session): sudo /opt/sistech/manage.sh createsuperuser
cat > manage.sh <<'SH'
#!/usr/bin/env bash
# Run a Django management command in the live web container, e.g.  sudo /opt/sistech/manage.sh createsuperuser
set -euo pipefail
cd /opt/sistech
set -a; source server.env; set +a
IMAGE="$(cat current_image)"; SITE_ADDRESS=":80"; export IMAGE SITE_ADDRESS
exec docker compose exec web python manage.py "$@"
SH
chmod 700 manage.sh

PREVIOUS="$(cat current_image 2>/dev/null || true)"
log "deploying $IMAGE (previous: ${PREVIOUS:-none}) on ${SITE_ADDRESS}"

# 3. Migrations (forward-only) and default roles (existing role edits are kept).
docker compose run --rm --no-deps web python manage.py migrate --noinput
docker compose run --rm --no-deps web python manage.py setup_roles

# 4. Start the new version.
docker compose up -d --remove-orphans

# 5. Health gate with automatic rollback.
for _ in $(seq 1 40); do
  status="$(docker inspect -f '{{.State.Health.Status}}' "$(docker compose ps -q web)" 2>/dev/null || echo starting)"
  if [ "$status" = "healthy" ]; then
    echo "$IMAGE" > current_image
    docker image prune -af --filter "until=168h" >/dev/null || true
    log "healthy — deploy complete"
    exit 0
  fi
  sleep 5
done

log "web did not become healthy; recent logs:"
docker compose logs --tail 80 web || true
if [ -n "$PREVIOUS" ] && [ "$PREVIOUS" != "$IMAGE" ]; then
  log "rolling back to $PREVIOUS"
  IMAGE="$PREVIOUS" docker compose up -d --remove-orphans
fi
exit 1
