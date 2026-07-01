#!/usr/bin/env bash
# Proven VPS SSH wrapper — matches ~/infra/vps-sync-agent/config/projects.json defaults.
# Default bare `ssh root@100.99.251.124` hangs on PQ kex over Tailscale (~330ms RTT).
set -euo pipefail

VPS_HOST="${VPS_HOST:-100.99.251.124}"
VPS_USER="${VPS_USER:-root}"
VPS_IDENTITY="${VPS_IDENTITY:-${HOME}/.ssh/id_ed25519}"
VPS_SSH_TIMEOUT="${VPS_SSH_TIMEOUT:-90}"

SSH_OPTS=(
  -o BatchMode=yes
  -o StrictHostKeyChecking=accept-new
  -o ConnectTimeout=60
  -o ServerAliveInterval=15
  -o ServerAliveCountMax=30
  -o TCPKeepAlive=yes
  -o IdentitiesOnly=yes
  -o PreferredAuthentications=publickey
  -o KexAlgorithms=curve25519-sha256@libssh.org,diffie-hellman-group14-sha256
  -o HostKeyAlgorithms=ssh-ed25519,ecdsa-sha2-nistp256
  -o Ciphers=chacha20-poly1305@openssh.com,aes128-gcm@openssh.com
)

if [[ -f "$VPS_IDENTITY" ]]; then
  SSH_OPTS+=(-i "$VPS_IDENTITY")
fi

exec timeout "$VPS_SSH_TIMEOUT" ssh "${SSH_OPTS[@]}" "${VPS_USER}@${VPS_HOST}" "$@"
