#!/usr/bin/env bash
# Reproducible setup for Blender-skill work in this repo (cloud container or any Linux x86_64).
# Idempotent: safe to run on every session start.
#
#   bash tools/blender/setup.sh            # system libs + bpy venv + `blender` on PATH + self-check
#   bash tools/blender/setup.sh --with-npm # also `npm ci` (three.js, fonts) if node_modules is missing
#
# What it installs and why:
#   1. apt: libegl1 libgl1 libegl-mesa0  — Mesa software OpenGL/EGL. bpy needs libEGL for EEVEE,
#      Workbench, the gpu module and viewport-style renders. Without it those crash at import of
#      the GPU backend (Cycles CPU still works).
#   2. .venv-blender/ (gitignored): Python 3.13 venv with bpy==5.3.0 from PyPI (tools/blender/requirements.txt).
#      The Blender download site is not on this environment's network allowlist; PyPI is.
#   3. /usr/local/bin/blender -> tools/blender/blender (CLI shim over bpy, see blender_shim.py).
#      The skills' runner (.claude/skills/blender-core/scripts/run_in_blender.py) finds it on PATH.
#   4. Self-check: prints the Blender version through the skills' own runner.
set -euo pipefail
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
VENV="${BLENDER_VENV:-$REPO/.venv-blender}"
PYBIN="${PYTHON:-python3.13}"
command -v "$PYBIN" >/dev/null 2>&1 || PYBIN=python3
log() { echo "[blender-setup] $*"; }

# 1. system libraries (root only; skipped silently otherwise)
if ! ldconfig -p 2>/dev/null | grep -q 'libEGL.so.1'; then
  if [ "$(id -u)" = 0 ] && command -v apt-get >/dev/null; then
    log "installing Mesa EGL/GL"
    apt-get install -y -q libegl1 libgl1 libegl-mesa0 >/dev/null 2>&1 || { apt-get update -q >/dev/null && apt-get install -y -q libegl1 libgl1 libegl-mesa0 >/dev/null; }
  else
    log "WARNING: libEGL.so.1 missing and cannot apt-get (not root): EEVEE/Workbench renders will fail"
  fi
fi

# 2. bpy venv
"$PYBIN" -c 'import sys; assert sys.version_info[:2]==(3,13), sys.version' 2>/dev/null \
  || { log "ERROR: bpy 5.3 wheels need CPython 3.13 ($PYBIN is $("$PYBIN" -V 2>&1))"; exit 1; }
if [ ! -x "$VENV/bin/python" ]; then log "creating venv $VENV"; "$PYBIN" -m venv "$VENV"; fi
if ! "$VENV/bin/python" -c 'import bpy, sys; sys.exit(bpy.app.version_string!="5.3.0")' 2>/dev/null; then
  log "installing $(grep -v '^#' "$REPO/tools/blender/requirements.txt" | xargs)"
  "$VENV/bin/pip" install -q --disable-pip-version-check -r "$REPO/tools/blender/requirements.txt"
fi

# 3. put `blender` on PATH
chmod +x "$REPO/tools/blender/blender"
if [ -w /usr/local/bin ]; then ln -sf "$REPO/tools/blender/blender" /usr/local/bin/blender
else log "no write access to /usr/local/bin: export BLENDER_EXE=$REPO/tools/blender/blender"; fi

# 4. optional npm deps for the three.js film / walkthrough
if [ "${1:-}" = "--with-npm" ] && [ ! -d "$REPO/node_modules/three" ]; then (cd "$REPO" && npm ci --no-audit --no-fund >/dev/null); log "npm ci done"; fi

# self-check through the skills' runner
BLENDER_EXE="$REPO/tools/blender/blender" python3 "$REPO/.claude/skills/blender-core/scripts/run_in_blender.py" \
  --expr "import bpy; print('[blender-setup] OK Blender', bpy.app.version_string)"
