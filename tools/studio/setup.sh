#!/usr/bin/env bash
# Real Estate 3D Studio python deps (idempotent). Safe to re-run.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if ! python3 -c "import pycolmap, cv2, numpy" 2>/dev/null; then
  python3 -m pip install --quiet --disable-pip-version-check -r "$HERE/requirements.txt" 2>&1 | grep -v "WARNING: Running pip as the 'root'" || true
fi
python3 -c "import pycolmap, cv2; print('studio deps ok: pycolmap', pycolmap.__version__, 'opencv', cv2.__version__)"
