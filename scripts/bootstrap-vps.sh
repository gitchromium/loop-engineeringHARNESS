#!/usr/bin/env bash
# First-time VPS scaffold for HARNESS — run from WSL control plane
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
VPS_SSH="${SCRIPT_DIR}/vps-ssh.sh"
PROJECT="harness"
REMOTE="/opt/${PROJECT}"
# Optional: pin upstream loop-engineering release when syncing fork updates (see README)
LOOP_ENGINEERING_TAG="${LOOP_ENGINEERING_TAG:-v1.5.0}"

echo "==> Pre-flight SSH"
"${SCRIPT_DIR}/verify-vps-ssh.sh"

echo "==> Bootstrapping ${REMOTE} (dirs + venv)"
"${VPS_SSH}" bash -s <<REMOTE_SCRIPT
set -euo pipefail
mkdir -p ${REMOTE}
cd ${REMOTE}
if [[ ! -d venv ]]; then
  python3 -m venv venv
  source venv/bin/activate
  pip install --upgrade pip
  echo "Created venv at ${REMOTE}/venv"
else
  echo "venv already exists at ${REMOTE}/venv"
fi
mkdir -p orchestrator orchestrator/agents orchestrator/mcp_server memory/procedural memory/semantic memory/episodic eval docs/sources skills patterns runs unverified/research-cache .github/workflows tools/mcp-server
REMOTE_SCRIPT

echo "==> Pushing WSL mirror to VPS (before pip / node setup)"
if [[ "${HARNESS_SYNC_METHOD:-scp}" == "rsync" ]]; then
  "${SCRIPT_DIR}/vps-rsync.sh"
else
  "${SCRIPT_DIR}/vps-scp-sync.sh"
fi

echo "==> Installing Python deps on VPS"
"${VPS_SSH}" bash -s <<REMOTE_PIP
set -euo pipefail
cd ${REMOTE}
source venv/bin/activate
pip install -r requirements.txt
REMOTE_PIP

echo "==> loop-mcp-server from ${REMOTE}/tools/mcp-server (single repo; tag ref ${LOOP_ENGINEERING_TAG} for upstream merges)"
"${VPS_SSH}" bash -s <<REMOTE_LOOP
set -euo pipefail
HARNESS_PATH="${REMOTE}"
if ! command -v node >/dev/null 2>&1; then
  echo "==> Installing nodejs on VPS for loop-mcp-server"
  apt-get update -qq && apt-get install -y -qq nodejs npm >/dev/null 2>&1 || {
    echo "WARN: could not apt-install nodejs — build loop-mcp on WSL via scripts/build-loop-mcp.sh"
  }
fi
if command -v node >/dev/null 2>&1 && [[ -f "\${HARNESS_PATH}/tools/mcp-server/package.json" ]]; then
  cd "\${HARNESS_PATH}/tools/mcp-server"
  npm ci 2>/dev/null || npm install
  npm run build
  echo "loop-mcp-server built at \${HARNESS_PATH}/tools/mcp-server/dist"
else
  echo "WARN: node not available or tools/mcp-server missing — loop-mcp-server not built on VPS"
fi
REMOTE_LOOP

echo "==> Final sync"
if [[ "${HARNESS_SYNC_METHOD:-scp}" == "rsync" ]]; then
  "${SCRIPT_DIR}/vps-rsync.sh"
else
  "${SCRIPT_DIR}/vps-scp-sync.sh"
fi

echo "==> Done. Verify:"
echo "    ${VPS_SSH} 'hostname; ls -la ${REMOTE}; ${REMOTE}/venv/bin/python3 --version'"
echo "    ${VPS_SSH} 'test -f ${REMOTE}/tools/mcp-server/dist/index.js && echo loop-mcp ok'"
