#!/usr/bin/env bash
# One entry point for a fresh machine/container: Blender (bpy) + Claude Code skills/plugins + npm deps.
set -euo pipefail
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
bash "$REPO/tools/blender/setup.sh" --with-npm
[ -f "$REPO/tools/gltf/package-lock.json" ] && [ ! -d "$REPO/tools/gltf/node_modules" ] && (cd "$REPO/tools/gltf" && npm ci --no-audit --no-fund >/dev/null)
bash "$REPO/tools/skills/setup.sh"
bash "$REPO/tools/studio/setup.sh"
