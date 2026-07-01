#!/usr/bin/env bash
# Sync HARNESS → VPS via scp over proven SSH options.
# Use when rsync stalls (often due to concurrent VPS rsync sessions).
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
REMOTE="${VPS_REMOTE:-/opt/harness}"
LOCK="${HOME}/infra/vps-sync-agent/.vps-sync.lock"

SCP_OPTS=(
  -o BatchMode=yes
  -o ConnectTimeout=30
  -o IdentitiesOnly=yes
  -o PreferredAuthentications=publickey
  -o KexAlgorithms=curve25519-sha256@libssh.org,diffie-hellman-group14-sha256
  -o HostKeyAlgorithms=ssh-ed25519,ecdsa-sha2-nistp256
  -o Ciphers=chacha20-poly1305@openssh.com,aes128-gcm@openssh.com
  -i "${HOME}/.ssh/id_ed25519"
)

echo "==> Pre-flight"
"${SCRIPT_DIR}/verify-vps-ssh.sh"

(
  flock -n 9 || { echo "Another VPS sync holds lock ($LOCK); wait or kill stale rsync." >&2; exit 1; }
  echo "==> Ensure ${REMOTE}"
  "${SCRIPT_DIR}/vps-ssh.sh" "mkdir -p ${REMOTE}/orchestrator ${REMOTE}/scripts"

  echo "==> scp sync"
  scp "${SCP_OPTS[@]}" -r \
    "${ROOT}/orchestrator" \
    "${ROOT}/scripts" \
    "${ROOT}/skills" \
    "${ROOT}/patterns" \
    "${ROOT}/templates" \
    "${ROOT}/docs" \
    "${ROOT}/.github" \
    "root@100.99.251.124:${REMOTE}/"

  scp "${SCP_OPTS[@]}" \
    "${ROOT}/"*.md \
    "${ROOT}/requirements.txt" \
    "${ROOT}/docker-compose.yml" \
    "${ROOT}/.env.example" \
    "${ROOT}/.gitignore" \
    "root@100.99.251.124:${REMOTE}/" 2>/dev/null || true

  echo "==> Post-sync"
  "${SCRIPT_DIR}/vps-ssh.sh" "chmod +x ${REMOTE}/scripts/*.sh ${REMOTE}/scripts/harness 2>/dev/null; cd ${REMOTE} && source venv/bin/activate && pip install -q -r requirements.txt"
) 9>"${LOCK}"

echo "==> Done"
