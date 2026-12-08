"""Run studio/render/capture.cjs against an ephemeral local server (shared by preview + cinematic stages)."""
import json
import shutil
import subprocess
from urllib.parse import quote

from .project import STUDIO

CAPTURE = STUDIO / "render" / "capture.cjs"


def tools_missing():
    if not shutil.which("node"):
        return "node not found"
    r = subprocess.run(["node", "-e", "require('playwright')"], capture_output=True, text=True)
    if r.returncode:
        return "playwright not available to node"
    return None


def capture(p, kind, out, extra=None, progress=None, timeout=3600):
    from ..server import background_server
    srv, base = background_server()
    try:
        url = f"{base}/viewer/?project={quote(p.slug)}&capture=1"
        cmd = ["node", str(CAPTURE), kind, url, str(out)] + ([extra] if extra else [])
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        err = []
        for line in proc.stderr:                         # "PROGRESS 0.25" lines from the capture script
            if line.startswith("PROGRESS") and progress:
                progress(float(line.split()[1]), "rendering frames")
            else:
                err.append(line)
        outtxt = proc.stdout.read()
        proc.wait(timeout=timeout)
        if proc.returncode:
            raise RuntimeError(f"capture failed: {''.join(err)[-1500:]}")
        return json.loads(outtxt.strip().splitlines()[-1])
    finally:
        srv.shutdown()
        srv.server_close()
