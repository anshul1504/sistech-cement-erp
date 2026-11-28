#!/bin/bash
# First boot of the ERP server (Amazon Linux 2023): Docker + Compose, swap, and the non-secret server settings.
# The application itself arrives with the first GitHub Actions deploy.
set -euxo pipefail

dnf -y upgrade --refresh
dnf -y install docker python3
systemctl enable --now docker

mkdir -p /usr/local/lib/docker/cli-plugins
curl -fsSL "https://github.com/docker/compose/releases/download/v2.29.7/docker-compose-linux-x86_64" \
  -o /usr/local/lib/docker/cli-plugins/docker-compose
chmod +x /usr/local/lib/docker/cli-plugins/docker-compose

# 2 GB swap so a small instance survives migration / report peaks.
if [ ! -f /swapfile ]; then
  fallocate -l 2G /swapfile && chmod 600 /swapfile && mkswap /swapfile && swapon /swapfile
  echo '/swapfile none swap sw 0 0' >> /etc/fstab
fi

# Automatic security updates once a week (Sunday 03:30 IST), without reboot.
cat > /etc/systemd/system/dnf-security.service <<'EOF'
[Unit]
Description=Apply security updates
[Service]
Type=oneshot
ExecStart=/usr/bin/dnf -y upgrade --security
EOF
cat > /etc/systemd/system/dnf-security.timer <<'EOF'
[Unit]
Description=Weekly security updates
[Timer]
OnCalendar=Sat *-*-* 22:00:00 UTC
Persistent=true
[Install]
WantedBy=timers.target
EOF
systemctl daemon-reload
systemctl enable --now dnf-security.timer

mkdir -p /opt/sistech
cat > /opt/sistech/server.env <<EOF
AWS_REGION=${region}
SECRET_ID=${secret_id}
EXTRA_SECRET_ID=${extra_id}
LOG_GROUP=${log_group}
ECR_REGISTRY=${ecr_registry}
APK_URL=${apk_url}
EOF
chmod 600 /opt/sistech/server.env
