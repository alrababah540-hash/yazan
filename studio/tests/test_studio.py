"""Real Estate 3D Studio tests.

  python3 -m unittest studio.tests.test_studio            # fast: core, rules, server (~5 s)
  STUDIO_E2E=1 python3 -m unittest studio.tests.test_studio  # + sample project through every runnable stage (~2 min)

Everything runs in a temporary STUDIO_PROJECTS_DIR; the repository's projects/ and the film are not touched.
"""
import http.client
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

TMP = tempfile.mkdtemp(prefix="studio-test-")
os.environ["STUDIO_PROJECTS_DIR"] = TMP

from studio.core import facts, schemas  # noqa: E402
from studio.core.pipeline import Pipeline  # noqa: E402
from studio.core.project import REPO, Project  # noqa: E402
from studio.core.sources import Sources  # noqa: E402
from studio.stages.build import check_specs  # noqa: E402

FILM = ["scene", "render", "audio"]


def film_fingerprint():
    out = subprocess.run(["git", "-C", str(REPO), "status", "--porcelain", "--"] + FILM, capture_output=True, text=True).stdout
    return out


class Core(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.film_before = film_fingerprint()
        cls.p = Project.create("Core Test", developer="Dev", city="City", outputs=["interactive"])
        cls.f = Path(TMP, "plan.pdf")
        cls.f.write_bytes(b"%PDF-1.4 test plan")

    @classmethod
    def tearDownClass(cls):
        assert film_fingerprint() == cls.film_before, "existing film files changed during tests"

    def test_layout(self):
        p = Project.create("Layout Test")
        for d in ["sources/masterplans", "sources/model_videos", "buildings", "scenes", "docs", "interiors"]:
            self.assertTrue(p.path(d).is_dir(), d)
        cfg = p.config
        self.assertEqual(cfg["status"], "awaiting_sources")
        self.assertEqual(schemas.validate(cfg, "project"), [])
        self.assertNotIn("{{", p.path("README.md").read_text())

    def test_isolation(self):
        with self.assertRaises(PermissionError):
            self.p.path("..", "other")
        with self.assertRaises(PermissionError):
            self.p.path("/etc/passwd")
        with self.assertRaises(FileExistsError):
            Project.create("Core Test")

    def test_ingest_rules(self):
        s = Sources(self.p)
        r = s.ingest(self.f, "masterplans", name="plan_v1.pdf")
        self.assertEqual(r["status"], "added")
        dst = self.p.path("sources", "masterplans", "plan_v1.pdf")
        self.assertEqual(oct(dst.stat().st_mode & 0o777), "0o444")
        with self.assertRaises(FileExistsError):                     # never overwrite an original
            s.ingest(self.f, "masterplans", name="plan_v1.pdf")
        self.assertEqual(s.ingest(self.f, "masterplans", name="copy.pdf")["status"], "duplicate")
        for bad in ["../x.pdf", ".hidden", "a/b.pdf"]:
            with self.assertRaises(ValueError):
                s.ingest(self.f, "masterplans", name=bad)
        with self.assertRaises(ValueError):
            s.ingest(self.f, "not_a_category")
        self.assertEqual(s.verify()["problems"], [])
        self.assertTrue(self.f.exists(), "copy-ingest must leave the user's file in place")

    def test_verify_detects_tamper(self):
        s = Sources(self.p)
        g = Path(TMP, "photo.jpg")
        g.write_bytes(b"jpeg-bytes")
        s.ingest(g, "model_photos")
        dst = self.p.path("sources", "model_photos", "photo.jpg")
        os.chmod(dst, 0o644)                                          # root ignores 0444; verify() is the real guard
        dst.write_bytes(b"changed")
        probs = s.verify()["problems"]
        self.assertTrue(any("photo.jpg" in str(x) for x in probs), probs)

    def test_fact_rules(self):
        ids = {"masterplans/plan.pdf"}
        self.assertEqual(facts.validate({"h": {"value": 3, "status": "confirmed", "source": "masterplans/plan.pdf#p2"}}, ids), [])
        self.assertTrue(facts.validate({"h": {"value": 3, "status": "confirmed", "source": None}}, ids))
        self.assertTrue(facts.validate({"h": {"value": 3, "status": "measured", "source": "drawings/missing.pdf"}}, ids))
        self.assertTrue(facts.validate({"h": {"value": 3, "status": "guess"}}, ids))
        self.assertEqual(facts.validate({"h": {"value": 3, "status": "estimated"}}, ids), [])
        self.assertEqual(facts.validate({"h": {"value": 3, "status": "conceptual"}}, ids), [])  # illustrative: no source needed
        self.assertLess(facts.RANK["conceptual"], facts.RANK["estimated"])
        self.assertGreater(facts.RANK["conceptual"], facts.RANK["placeholder"])

    def test_gallery_and_frame_dedupe(self):
        from PIL import Image
        from studio.stages import frames as fr, gallery
        p = Project.create("Gallery Test")
        img = Path(TMP, "model_a.jpg")
        Image.new("RGB", (320, 240), (90, 120, 160)).save(img)
        Sources(p).ingest(img, "model_photos")
        ok, why = gallery.available(p)
        self.assertTrue(ok, why)
        res = gallery.run(p, lambda *a: None)
        g = json.loads(p.path("gallery", "gallery.json").read_text())
        self.assertEqual(g["groups"][0]["items"][0]["source"], "model_photos/model_a.jpg")
        self.assertTrue(p.path("gallery", "index.html").is_file())
        self.assertEqual(res["groups"], {"Photos": 1})
        a, b = Path(TMP, "d1.jpg"), Path(TMP, "d2.jpg")
        Image.new("RGB", (64, 64), (10, 10, 10)).save(a)
        im = Image.new("RGB", (64, 64), (10, 10, 10))
        im.paste((250, 250, 250), (32, 0, 64, 64))
        im.save(b)
        self.assertEqual(fr.dhash(a), fr.dhash(a))
        self.assertGreater(bin(fr.dhash(a) ^ fr.dhash(b)).count("1"), fr.DUP_BITS)

    def test_no_invented_interiors(self):
        p = Project.create("Interior Guard", sample=True)
        b = json.loads(p.path("buildings", "B02.json").read_text())
        b["interior"] = {"units": []}
        p.path("buildings", "B02.json").write_text(json.dumps(b))
        self.assertTrue(any("interior" in x for x in check_specs(p)["problems"]))

    def test_sample_specs_valid(self):
        p = Project.create("Sample Check", sample=True)
        self.assertEqual(check_specs(p)["problems"], [])
        self.assertEqual(p.config["status"], "sample_fixture")

    def test_stage_availability_reasons(self):
        st = {s["stage"]: s for s in Pipeline(self.p).status()}
        self.assertFalse(st["build"]["available"])
        self.assertTrue(st["build"]["reason"])
        self.assertFalse(st["unreal"]["available"])


class Server(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from studio.server import background_server
        cls.srv, base = background_server()
        cls.port = cls.srv.server_address[1]
        cls.p = Project.create("Server Test")

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()

    def req(self, method, path, body=None, headers=None):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=30)
        c.request(method, path, body=body, headers=headers or {})
        r = c.getresponse()
        data = r.read()
        c.close()
        return r.status, data

    def test_dashboard_and_viewer_served(self):
        self.assertEqual(self.req("GET", "/")[0], 200)
        self.assertEqual(self.req("GET", "/viewer/")[0], 200)
        self.assertEqual(self.req("GET", "/node_modules/three/build/three.module.js")[0], 200)

    def test_traversal_and_private_dirs(self):
        for path in ["/projects/server-test/sources/manifest.json", "/projects/server-test/project.json",
                     "/projects/server-test/export/../../../../etc/passwd", "/viewer/../../.git/config",
                     "/node_modules/playwright/package.json", "/projects/..%2F..%2Fetc/export/x"]:
            self.assertIn(self.req("GET", path)[0], (400, 404), path)

    def test_create_upload_patch(self):
        st, b = self.req("POST", "/api/projects", json.dumps({"name": "Via API", "outputs": ["interactive", "cinematic"]}))
        self.assertEqual(st, 201, b)
        st, b = self.req("PUT", "/api/projects/via-api/sources/model_photos/shot 1.jpg".replace(" ", "%20"), b"img")
        self.assertEqual(st, 201, b)
        self.assertEqual(json.loads(b)["original_name"], "shot 1.jpg")
        st, _ = self.req("PUT", "/api/projects/via-api/sources/model_photos/shot%201.jpg", b"other")
        self.assertEqual(st, 409)
        st, b = self.req("PATCH", "/api/projects/via-api", json.dumps({"outputs": ["hologram"]}))
        self.assertEqual(st, 400)
        st, _ = self.req("POST", "/api/projects/via-api/run/build")
        self.assertEqual(st, 409)
        self.assertEqual(list(Project("via-api").path("work", "uploads").iterdir()), [])


@unittest.skipUnless(os.environ.get("STUDIO_E2E"), "set STUDIO_E2E=1 for the end-to-end run")
class EndToEnd(unittest.TestCase):
    def test_sample_through_all_stages(self):
        p = Project.create("E2E Sample", sample=True)
        rep = {r["stage"]: r for r in Pipeline(p).run_all()}
        for s in ["build", "export", "preview", "cinematic"]:
            self.assertEqual(rep[s]["state"], "done", rep[s])
        self.assertEqual(rep["export"]["result"]["validator_errors"], 0)
        self.assertTrue(rep["build"]["result"]["qa_pass"])
        self.assertEqual(rep["cinematic"]["result"]["frames"], 240)
        self.assertGreater(rep["preview"]["result"]["walk_test"]["moved_m"], 1)
        for f in ["export/site.glb", "renders/preview.png", "videos/flythrough.mp4", "docs/provenance.md"]:
            self.assertTrue(p.path(f).is_file(), f)


def tearDownModule():
    shutil.rmtree(TMP, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
