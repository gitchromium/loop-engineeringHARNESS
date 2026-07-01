#!/usr/bin/env bash
# Direct rsync HARNESS → VPS using proven SSH options (bypasses queue).
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
VPS_SSH="${SCRIPT_DIR}/vps-ssh.sh"
REMOTE="${VPS_REMOTE:-/opt/harness}"

RSYNC_SSH="ssh -p 22 \
  -o BatchMode=yes \
  -o StrictHostKeyChecking=accept-new \
  -o ConnectTimeout=60 \
  -o ServerAliveInterval=15 \
  -o ServerAliveCountMax=30 \
  -o TCPKeepAlive=yes \
  -o IdentitiesOnly=yes \
  -o PreferredAuthentications=publickey \
  -o KexAlgorithms=curve25519-sha256@libssh.org,diffie-hellman-group14-sha256 \
  -o HostKeyAlgorithms=ssh-ed25519,ecdsa-sha2-nistp256 \
  -o Ciphers=chacha20-poly1305@openssh.com,aes128-gcm@openssh.com \
  -i ${HOME}/.ssh/id_ed25519"

echo "==> Pre-flight"
"${SCRIPT_DIR}/verify-vps-ssh.sh"

echo "==> rsync ${ROOT}/ → root@100.99.251.124:${REMOTE}/"
rsync -avz --partial --timeout=120 \
  --exclude .git/ --exclude venv/ --exclude .venv/ --exclude node_modules/ \
  --exclude __pycache__/ --exclude .pytest_cache/ --exclude '*.pyc' \
  --exclude .env --exclude vendor/ \
  -e "${RSYNC_SSH}" \
  "${ROOT}/" "root@100.99.251.124:${REMOTE}/"

echo "==> Post-sync venv check"
"${VPS_SSH}" "test -d ${REMOTE}/venv || python3 -m venv ${REMOTE}/venv"

echo "==> Done"
