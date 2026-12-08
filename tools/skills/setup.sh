#!/usr/bin/env bash
# Restore everything the vendored Claude Code skills/plugins need on a fresh machine or container.
# Idempotent; safe to run at every session start. Run from anywhere:
#     bash tools/skills/setup.sh
#
# What lives in git (persistent):           What this script rebuilds (machine-local):
#   .claude/skills/<58 skills>                 python deps (tools/skills/requirements-skills.txt)
#   .claude/plugins/<23 plugins> + marketplace  npm deps of game-asset-modeling/tools
#   .claude/settings.json (enabledPlugins,      ~/.claude/skills/<colinurbs skill>/{scripts,...} path shims
#     extraKnownMarketplaces yazan-local)       plugin cache: marketplace registration + `claude plugin install`
#
# Why the plugin step: Claude Code caches plugin files in ~/.claude/plugins, which a new container
# does not have, and (tested) project settings alone do not re-install them in a headless/cloud
# session. Registering the vendored marketplace at USER scope keeps the committed
# .claude/settings.json unchanged (project scope would rewrite its relative path to an absolute one).
set -euo pipefail
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
log() { echo "[skills-setup] $*"; }

# 1. Python deps used by `python3 ~/.claude/skills/...` CLIs and offline helpers
if ! python3 -c 'import numpy, scipy, PIL, cv2, skimage, fontTools' 2>/dev/null; then
  log "pip install skill deps"
  python3 -m pip install -q --disable-pip-version-check -r "$REPO/tools/skills/requirements-skills.txt" \
    || python3 -m pip install -q --disable-pip-version-check --break-system-packages -r "$REPO/tools/skills/requirements-skills.txt"
fi

# 2. npm tooling bundled inside skills (Babylon review harness + Khronos validator). The browser is the
#    machine's pre-installed Playwright Chromium: no `playwright install` (upstream setup.sh would download one).
for t in "$REPO/.claude/skills"/*/tools; do
  if [ -f "$t/package-lock.json" ] && [ ! -d "$t/node_modules" ]; then log "npm ci $(basename "$(dirname "$t")")/tools"; (cd "$t" && npm ci --no-audit --no-fund >/dev/null); fi
done

# 3. Path shims: colinurbs skills hard-code ~/.claude/skills/<skill>/scripts. Link the helper folders
#    WITHOUT SKILL.md, so the paths resolve but Claude Code does not register the skill a second time.
for s in reference-modeling game-asset-modeling game-animation game-vfx game-ui; do
  src="$REPO/.claude/skills/$s"; dst="$HOME/.claude/skills/$s"
  [ -d "$src" ] || continue
  if [ -e "$dst/SKILL.md" ] || [ -L "$dst" ]; then log "skip shim $dst (an existing install is there)"; continue; fi
  mkdir -p "$dst"
  for sub in scripts tools templates references evals; do [ -e "$src/$sub" ] && ln -sfn "$src/$sub" "$dst/$sub"; done
done

# 4. Plugins: register the vendored marketplace and install every plugin enabled in .claude/settings.json
if command -v claude >/dev/null 2>&1; then
  cd "$REPO"
  if ! claude plugin marketplace list 2>/dev/null | grep -q 'yazan-local'; then
    claude plugin marketplace add "$REPO/.claude/plugins" --scope user >/dev/null
  fi
  installed="$(claude plugin list 2>/dev/null || true)"
  n=0; fail=0
  for p in $(python3 -c "import json;print(' '.join(json.load(open('.claude/settings.json')).get('enabledPlugins', {})))"); do
    if ! grep -q "$p" <<<"$installed"; then
      if claude plugin install "$p" --scope project >/dev/null 2>&1; then n=$((n+1)); else fail=$((fail+1)); log "FAILED plugin $p"; fi
    fi
  done
  log "plugins: $n installed now, $fail failed, $(claude plugin list 2>/dev/null | grep -c '@yazan-local') present"
else
  log "WARNING: claude CLI not found; plugins in .claude/plugins not installed"
fi
log "skills in .claude/skills: $(ls -d "$REPO"/.claude/skills/*/ | wc -l)"
