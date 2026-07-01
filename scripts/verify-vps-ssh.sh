#!/usr/bin/env bash
# Pre-flight: VPS SSH must succeed in <15s before bootstrap/sync.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
exec timeout 15 "${ROOT}/scripts/vps-ssh.sh" 'echo HARNESS_VPS_SSH_OK'
