#!/usr/bin/env bash
# First-time VPS scaffold for HARNESS — run from WSL control plane
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
VPS_SSH="${SCRIPT_DIR}/vps-ssh.sh"
PROJECT="harness"
REMOTE="/opt/${PROJECT}"
LOOP_ENGINEERING_TAG="${LOOP_ENGINEERING_TAG:-v1.5.0}"
LOOP_ENGINEERING_REMOTE="/opt/loop-engineering"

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
mkdir -p orchestrator orchestrator/agents orchestrator/mcp_server memory/procedural memory/semantic memory/episodic eval docs/sources skills patterns runs unverified/research-cache vendor .github/workflows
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

echo "==> loop-engineering clone at ${LOOP_ENGINEERING_REMOTE} (tag ${LOOP_ENGINEERING_TAG})"
"${VPS_SSH}" bash -s <<REMOTE_LOOP
set -euo pipefail
LOOP_TAG="${LOOP_ENGINEERING_TAG}"
LOOP_PATH="${LOOP_ENGINEERING_REMOTE}"
if [[ ! -d "\${LOOP_PATH}/.git" ]]; then
  git clone --depth 1 --branch "\${LOOP_TAG}" https://github.com/cobusgreyling/loop-engineering.git "\${LOOP_PATH}" \
    || git clone https://github.com/cobusgreyling/loop-engineering.git "\${LOOP_PATH}"
  cd "\${LOOP_PATH}"
  git fetch --tags --depth 1 2>/dev/null || true
  git checkout "\${LOOP_TAG}" 2>/dev/null || echo "WARN: tag \${LOOP_TAG} not found; using default branch"
else
  echo "loop-engineering already cloned at \${LOOP_PATH}"
  cd "\${LOOP_PATH}"
  git fetch --tags --depth 1 2>/dev/null || true
  git checkout "\${LOOP_TAG}" 2>/dev/null || true
fi
if ! command -v node >/dev/null 2>&1; then
  echo "==> Installing nodejs on VPS for loop-mcp-server"
  apt-get update -qq && apt-get install -y -qq nodejs npm >/dev/null 2>&1 || {
    echo "WARN: could not apt-install nodejs — build loop-mcp on WSL via scripts/vendor-loop-engineering.sh"
  }
fi
if command -v node >/dev/null 2>&1 && [[ -f tools/mcp-server/package.json ]]; then
  cd tools/mcp-server
  npm ci 2>/dev/null || npm install
  npm run build
  echo "loop-mcp-server built at \${LOOP_PATH}/tools/mcp-server/dist"
else
  echo "WARN: node not available — loop-mcp-server not built on VPS"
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
echo "    ${VPS_SSH} 'test -f ${LOOP_ENGINEERING_REMOTE}/tools/mcp-server/dist/index.js && echo loop-mcp ok'"
