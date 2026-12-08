"""Stage registry, availability checks and progress tracking per project.

State lives in <project>/logs/status.json (current state of each stage) and logs/events.jsonl
(append-only history). Stages are modules in studio/stages exposing:
    TITLE, OUTPUT_TYPES (which project outputs need it), REQUIRES (stages that must be done first),
    available(project) -> (bool, reason)       # tools present? inputs present?
    run(project, progress) -> dict              # does the work; progress(fraction, message)
"""
import importlib
import json
import threading
import time
import traceback

from .project import now

STAGE_ORDER = ["frames", "gallery", "reconstruct", "detect", "build", "compare", "export", "preview", "webviewer", "review", "cinematic", "unreal"]
_locks = {}
_status_lock = threading.Lock()   # status.json is read-modify-written by concurrent stage threads


def stage_module(name):
    if name not in STAGE_ORDER:
        raise KeyError(f"unknown stage '{name}' (stages: {STAGE_ORDER})")
    return importlib.import_module(f"studio.stages.{name}")


class Pipeline:
    def __init__(self, project):
        self.p = project
        self.status_path = project.path("logs", "status.json")
        self.events_path = project.path("logs", "events.jsonl")

    def log(self, stage, event, data=None):
        self.events_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.events_path, "a") as f:
            f.write(json.dumps({"t": now(), "stage": stage, "event": event, **({"data": data} if data else {})}) + "\n")

    def _read(self):
        try:
            return json.loads(self.status_path.read_text())
        except (FileNotFoundError, json.JSONDecodeError):
            return {}

    def _write(self, st):
        self.status_path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.p.path("logs", "status.json.tmp")
        tmp.write_text(json.dumps(st, indent=2) + "\n")
        tmp.replace(self.status_path)

    def _set(self, stage, **fields):
        with _status_lock:
            st = self._read()
            st.setdefault(stage, {}).update(fields)
            self._write(st)

    def status(self):
        st = self._read()
        out = []
        for name in STAGE_ORDER:
            m = stage_module(name)
            ok, why = m.available(self.p)
            s = st.get(name, {})
            state = s.get("state", "pending")
            if state == "running" and time.time() - s.get("heartbeat", 0) > 600:
                state = "stale"
            out.append({"stage": name, "title": m.TITLE, "state": state, "available": ok, "reason": why,
                        "requires": m.REQUIRES, "progress": s.get("progress", 0), "message": s.get("message", ""),
                        "started": s.get("started"), "finished": s.get("finished"), "result": s.get("result")})
        return out

    def run(self, stage):
        m = stage_module(stage)
        ok, why = m.available(self.p)
        if not ok:
            self._set(stage, state="unavailable", message=why, finished=now())
            raise RuntimeError(f"stage '{stage}' unavailable: {why}")
        lock = _locks.setdefault((self.p.slug, stage), threading.Lock())
        if not lock.acquire(blocking=False):
            raise RuntimeError(f"stage '{stage}' is already running for {self.p.slug}")
        try:
            self._set(stage, state="running", progress=0, message="started", started=now(), finished=None, result=None, heartbeat=time.time())
            self.log(stage, "started")

            def progress(frac, msg=""):
                self._set(stage, progress=round(float(frac), 3), message=msg, heartbeat=time.time())

            try:
                result = m.run(self.p, progress)
            except Exception as e:  # noqa: BLE001
                self._set(stage, state="failed", message=f"{type(e).__name__}: {e}"[:500], finished=now())
                self.log(stage, "failed", {"error": str(e)[:500], "trace": traceback.format_exc()[-2000:]})
                raise
            self._set(stage, state="done", progress=1, message="done", finished=now(), result=result)
            self.log(stage, "done", result)
            return result
        finally:
            lock.release()

    def run_async(self, stage):
        t = threading.Thread(target=lambda: _swallow(self.run, stage), daemon=True)
        t.start()
        return t

    def run_all(self, stages=None):
        """Run every available stage in order; skip ones that are unavailable (reported, not fatal)."""
        report = []
        for s in stages or STAGE_ORDER:
            m = stage_module(s)
            ok, why = m.available(self.p)
            if not ok:
                self._set(s, state="unavailable", message=why)
                report.append({"stage": s, "state": "unavailable", "reason": why})
                continue
            try:
                report.append({"stage": s, "state": "done", "result": self.run(s)})
            except Exception as e:  # noqa: BLE001
                report.append({"stage": s, "state": "failed", "error": str(e)[:300]})
        return report


def _swallow(fn, *a):
    try:
        fn(*a)
    except Exception:  # noqa: BLE001  (state + traceback already recorded)
        pass
