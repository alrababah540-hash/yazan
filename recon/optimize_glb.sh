#!/usr/bin/env bash
# Optimise a raw Blender GLB for the three.js walkthrough, then validate it.
#   bash recon/optimize_glb.sh IN.raw.glb OUT.glb [meshopt|draco|none]   (default: meshopt)
# Why not Blender's own Draco/meshopt/KTX2 options: the bpy wheel lacks the bf_intern_*_bridge
# libraries, so those options are silently ignored (see docs/blender/capability_audit.md).
# Steps: dedup + weld (merge identical accessors / vertices), prune unused data, then geometry
# compression. Textures: WebP is done in Blender (export_image_format=WEBP); KTX2 needs `toktx`,
# which is not installed (see audit). Node names and extras (provenance) are preserved: no
# flatten/join/simplify, so every building part stays a separate, identifiable node.
set -euo pipefail
IN="$1"; OUT="$2"; MODE="${3:-meshopt}"
REPO="$(cd "$(dirname "$0")/.." && pwd)"
GT="$REPO/tools/gltf/node_modules/.bin/gltf-transform"
VAL="node $REPO/tools/gltf/validate.mjs"
[ -x "$GT" ] || (cd "$REPO/tools/gltf" && npm ci --no-audit --no-fund >/dev/null)
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
"$GT" dedup "$IN" "$TMP/a.glb" >/dev/null
"$GT" weld "$TMP/a.glb" "$TMP/b.glb" >/dev/null
"$GT" prune "$TMP/b.glb" "$TMP/c.glb" --keep-extras >/dev/null
case "$MODE" in
  meshopt) "$GT" meshopt "$TMP/c.glb" "$OUT" --level medium >/dev/null ;;
  draco)   "$GT" draco "$TMP/c.glb" "$OUT" >/dev/null ;;
  none)    cp "$TMP/c.glb" "$OUT" ;;
  *) echo "mode must be meshopt|draco|none" >&2; exit 1 ;;
esac
echo "in  $(stat -c%s "$IN") bytes  $IN"
echo "out $(stat -c%s "$OUT") bytes  $OUT ($MODE)"
$VAL "$OUT"
