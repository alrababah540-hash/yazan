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

    def test_calibration_and_geometry_api(self):
        p = Project.create("Geo API")
        site = json.loads(p.path("site.json").read_text())
        site["units"] = "model_units"
        p.path("site.json").write_text(json.dumps(site))
        st, b = self.req("GET", "/api/projects/geo-api/calibration")
        self.assertEqual(st, 200)
        self.assertEqual(json.loads(b)["calibration"]["status"], "uncalibrated")
        st, b = self.req("POST", "/api/projects/geo-api/calibration", json.dumps({"model_scale": "1:500", "physical_length_cm": 200}))
        self.assertEqual(st, 200, b)
        self.assertAlmostEqual(json.loads(b)["calibration"]["metres_per_unit"], 1.0)
        st, b = self.req("POST", "/api/projects/geo-api/calibration", json.dumps({"model_scale": "x", "physical_length_cm": 200}))
        self.assertEqual(st, 400)
        entry = {"id": "B01", "position": {"value": [0, 0], "status": "estimated"}}
        spec = {"id": "B01", "units": "model_units", "masses": [{"footprint": {"value": [[0, 0], [10, 0], [10, 10]], "status": "estimated"},
                                                                 "height": {"value": 30, "status": "estimated"}}]}
        st, b = self.req("PUT", "/api/projects/geo-api/geometry/B01", json.dumps({"site_entry": entry, "spec": spec, "note": "t"}))
        self.assertEqual(st, 200, b)
        st, b = self.req("GET", "/api/projects/geo-api/geometry")
        d = json.loads(b)
        self.assertEqual(d["corrected"][0]["entry"]["id"], "B01")
        self.assertEqual(d["history"][-1]["note"], "t")
        self.assertEqual(self.req("GET", "/web/editor.html")[0], 200)
        spec["masses"][0]["height"]["status"] = "confirmed"          # confirmed needs a real source
        st, _ = self.req("PUT", "/api/projects/geo-api/geometry/B01", json.dumps({"site_entry": entry, "spec": spec}))
        self.assertEqual(st, 400)
        st, b = self.req("DELETE", "/api/projects/geo-api/geometry/B01?note=not%20a%20building")
        self.assertEqual(st, 200, b)
        self.assertEqual(json.loads(self.req("GET", "/api/projects/geo-api/geometry")[1])["corrected"], [])
        self.assertTrue(p.path("buildings", "removed", "B01.r1.json").is_file())      # kept, not deleted
        self.assertEqual(self.req("DELETE", "/api/projects/geo-api/geometry/B01")[0], 404)


    def test_viewer_data_and_version(self):
        """The viewer's API: facts with statuses per building, and a version that changes with every saved edit."""
        p = Project.create("Viewer API")
        site = json.loads(p.path("site.json").read_text())
        site["units"] = "model_units"
        p.path("site.json").write_text(json.dumps(site))
        e = {"status": "estimated"}
        entry = {"id": "V1", "position": {"value": [5, 5], **e}, "name": "west block", "name_status": "estimated", "group": "g1"}
        spec = {"id": "V1", "units": "model_units", "masses": [{"footprint": {"value": [[0, 0], [10, 0], [10, 10], [0, 10]], **e},
                                                                "height": {"value": 30, **e}}]}
        st, b = self.req("PUT", "/api/projects/viewer-api/geometry/V1", json.dumps({"site_entry": entry, "spec": spec, "note": "t"}))
        self.assertEqual(st, 200, b)
        st, b = self.req("GET", "/api/projects/viewer-api/geometry/version")
        self.assertEqual(st, 200)
        v1 = json.loads(b)["version"]
        st, b = self.req("GET", "/api/projects/viewer-api/viewer-data")
        self.assertEqual(st, 200)
        d = json.loads(b)
        self.assertEqual(d["version"], v1)
        bv = d["buildings"][0]
        self.assertEqual((bv["id"], bv["name"], bv["name_status"], bv["group"], bv["status"]), ("V1", "west block", "estimated", "g1", "estimated"))
        self.assertEqual(bv["masses"][0]["height"], 30)
        spec["masses"][0]["height"]["value"] = 40
        self.req("PUT", "/api/projects/viewer-api/geometry/V1", json.dumps({"site_entry": entry, "spec": spec}))
        self.assertNotEqual(json.loads(self.req("GET", "/api/projects/viewer-api/geometry/version")[1])["version"], v1)
        for f in ["/viewer/", "/viewer/viewer.js", "/viewer/nav.js", "/viewer/footage.js", "/web/massing.js"]:
            self.assertEqual(self.req("GET", f)[0], 200, f)
        self.assertEqual(self.req("GET", "/api/projects/nope/viewer-data")[0], 404)


class ModelUnits(unittest.TestCase):
    """Uncalibrated reconstructions: model units, calibration, corrections log, massing specs, projection."""

    @classmethod
    def setUpClass(cls):
        cls.p = Project.create("Units Test")
        site = json.loads(cls.p.path("site.json").read_text())
        site["units"] = "model_units"
        cls.p.path("site.json").write_text(json.dumps(site))

    def spec(self, bid="B01", h=120.0, twist=30.0):
        entry = {"id": bid, "spec": f"buildings/{bid}.json", "position": {"value": [10, 20], "status": "estimated"},
                 "rotation_deg": {"value": 90, "status": "estimated"}}
        spec = {"id": bid, "units": "model_units", "masses": [
            {"id": "podium", "footprint": {"value": [[-20, -10], [20, -10], [20, 10], [-20, 10]], "status": "estimated"},
             "height": {"value": 15, "status": "estimated"}},
            {"id": "tower", "footprint": {"value": [[-8, -8], [8, -8], [8, 8], [-8, 8]], "status": "estimated"},
             "base": {"value": 15, "status": "estimated"}, "height": {"value": h, "status": "estimated"},
             "twist_deg": {"value": twist, "status": "estimated"}}]}
        return entry, spec

    def test_calibration_math_and_history(self):
        from studio.core import calibration
        self.assertFalse(calibration.is_calibrated(self.p))
        self.assertIn("UNCALIBRATED", calibration.describe(self.p))
        self.assertAlmostEqual(calibration.compute("1:500", 240, 1000), 1.2)
        with self.assertRaises(ValueError):
            calibration.compute("500", 240, 1000)
        c = calibration.set_calibration(self.p, "1:500", 240, "custom", 800, "tape")
        self.assertEqual(c["status"], "calibrated")
        self.assertAlmostEqual(c["metres_per_unit"], 1.5)
        calibration.set_calibration(self.p, clear=True)
        c = calibration.get(self.p)
        self.assertEqual(c["status"], "uncalibrated")
        self.assertEqual([h["action"] for h in c["history"]], ["calibrated", "cleared"])
        entry, spec = self.spec()
        sc = calibration.scale_spec(spec, 2.0)
        self.assertEqual(sc["units"], "m")
        self.assertEqual(sc["masses"][1]["height"]["value"], 240.0)
        self.assertEqual(sc["masses"][1]["twist_deg"]["value"], 30.0)          # angles are not lengths
        self.assertEqual(sc["masses"][0]["footprint"]["value"][0], [-40.0, -20.0])
        self.assertEqual(spec["masses"][1]["height"]["value"], 120.0)          # original untouched

    def test_masses_schema_and_units_check(self):
        entry, spec = self.spec()
        self.assertEqual(schemas.validate(spec, "building"), [])
        bad = json.loads(json.dumps(spec))
        bad["masses"][0].pop("height")
        self.assertTrue(schemas.validate(bad, "building"))

    def test_save_reset_and_log(self):
        from studio.core import geometry
        entry, spec = self.spec("B07")
        geometry.save_building(self.p, "B07", entry, spec, "first trace", who="test")
        geometry.snapshot(self.p)
        entry2, spec2 = self.spec("B07", h=150.0)
        r = geometry.save_building(self.p, "B07", entry2, spec2, "matched roof in frames", who="test")
        self.assertEqual(r["revision"], 2)
        self.assertEqual(json.loads(self.p.path("buildings", "B07.json").read_text())["masses"][1]["height"]["value"], 150.0)
        geometry.reset_building(self.p, "B07", who="test")
        self.assertEqual(json.loads(self.p.path("buildings", "B07.json").read_text())["masses"][1]["height"]["value"], 120.0)
        log = geometry.history(self.p, "B07")
        self.assertEqual([x["action"] for x in log], ["save", "save", "reset"])
        self.assertEqual(log[1]["before"]["spec"]["masses"][1]["height"]["value"], 120.0)
        with self.assertRaises(ValueError):                                   # measured without a source is refused
            e3, s3 = self.spec("B07")
            s3["masses"][1]["height"]["status"] = "measured"
            geometry.save_building(self.p, "B07", e3, s3)
        with self.assertRaises(ValueError):                                   # units must match site.json
            e4, s4 = self.spec("B07")
            s4["units"] = "m"
            geometry.save_building(self.p, "B07", e4, s4)

    def test_apply_trace_is_all_or_nothing(self):
        from studio.core import geometry
        e1, s1 = self.spec("T01")
        geometry.save_building(self.p, "T01", e1, s1, "seed", who="test")
        e2, s2 = self.spec("T02")
        bad_e, bad_s = self.spec("T03")
        bad_s["masses"][0]["height"]["status"] = "confirmed"                 # no source: must be refused
        trace = {"note": "pass", "remove": ["T01"], "buildings": [{"site_entry": e2, "spec": s2}, {"site_entry": bad_e, "spec": bad_s}]}
        with self.assertRaises(ValueError):
            geometry.apply_trace(self.p, trace, who="test")
        self.assertIn("T01", geometry.traced_ids(self.p))                    # nothing changed
        self.assertNotIn("T02", geometry.traced_ids(self.p))
        trace["buildings"] = trace["buildings"][:1]
        trace["groups"] = [{"id": "G"}]
        r = geometry.apply_trace(self.p, trace, who="test")
        self.assertEqual((r["saved"], r["removed"]), (["T02"], ["T01"]))
        ids = geometry.traced_ids(self.p)
        self.assertIn("T02", ids)
        self.assertNotIn("T01", ids)
        self.assertEqual(geometry.history(self.p, "T01")[-1]["action"], "remove")
        self.assertEqual(json.loads(self.p.path("site.json").read_text())["groups"], [{"id": "G"}])

    def test_site_layers_trace(self):
        from studio.core import geometry
        est = lambda v: {"value": v, "status": "estimated", "note": "test"}
        sq = [[0, 0], [10, 0], [10, 10], [0, 10]]
        bad = {"note": "layers", "site_layers": {"landscape": [{"id": "X1", "kind": "volcano", "outline": est(sq)}]}}
        with self.assertRaises(ValueError):                                   # schema enforced before writing
            geometry.apply_trace(self.p, bad, who="test")
        with self.assertRaises(ValueError):                                   # measured needs a source
            geometry.apply_trace(self.p, {"site_layers": {"pools": [{"id": "PL", "outline": {"value": sq, "status": "measured"}}]}})
        tr = {"note": "layers", "site_layers": {"landscape": [{"id": "L1", "kind": "lawn", "outline": est(sq)}, {"id": "L2", "kind": "hardscape", "outline": est(sq)}],
                                                "roads": [{"id": "R1", "centerline": est([[0, 0], [50, 0]]), "width": est(8)}]}}
        r = geometry.apply_trace(self.p, tr, who="test")
        self.assertEqual(r["site_layers"]["landscape"], ["L1", "L2"])
        geometry.save_site_layers(self.p, {"landscape": [{"id": "L2", "remove": True}, {"id": "L1", "kind": "planting", "outline": est(sq)}]}, "fix", "test")
        site = json.loads(self.p.path("site.json").read_text())
        self.assertEqual([(x["id"], x["kind"]) for x in site["landscape"]], [("L1", "planting")])
        self.assertEqual([x["id"] for x in site["roads"]], ["R1"])
        log = geometry.history(self.p, "site:landscape")
        self.assertEqual(len(log), 2)
        self.assertEqual(len(log[-1]["before"]), 2)                           # removed item kept in the log

    def test_checkpoint(self):
        from studio.core import geometry
        e, sp = self.spec("C01")
        geometry.save_building(self.p, "C01", e, sp, "seed", who="test")
        with self.assertRaises(FileNotFoundError):                            # needs the exported model
            geometry.checkpoint(self.p, "cp1")
        self.p.path("export").mkdir(exist_ok=True)
        self.p.path("export", "site.glb").write_bytes(b"glTF-test")
        r = geometry.checkpoint(self.p, "cp1", "baseline")
        self.assertTrue(self.p.path("checkpoints", "cp1", "buildings", "C01.json").is_file())
        self.assertTrue(self.p.path("checkpoints", "cp1", "export", "site.glb").is_file())
        with self.assertRaises(FileExistsError):                              # never overwritten
            geometry.checkpoint(self.p, "cp1")
        with self.assertRaises(ValueError):
            geometry.checkpoint(self.p, "../x")
        cps = geometry.checkpoints(self.p)
        self.assertEqual([(c["name"], c["intact"]) for c in cps], [("cp1", True)])
        self.p.path("checkpoints", "cp1", "site.json").write_text("{}")         # tampering is detected
        self.assertEqual(geometry.checkpoints(self.p)[0]["bad"], ["site.json"])
        self.assertGreater(r["files"], 2)

    def test_set_site_status(self):
        from studio.core import geometry
        est = lambda v: {"value": v, "status": "estimated", "note": "test"}
        geometry.save_site_layers(self.p, {"water": [{"id": "W9", "outline": est([[0, 0], [5, 0], [5, 5]])}]}, "seed", "test")
        with self.assertRaises(ValueError):                                   # a note is required
            geometry.set_site_status(self.p, "water:W9.outline", "conceptual", "")
        with self.assertRaises(ValueError):                                   # measured still needs a source
            geometry.set_site_status(self.p, "water:W9.outline", "measured", "why")
        with self.assertRaises(ValueError):
            geometry.set_site_status(self.p, "water:NOPE.outline", "estimated", "why")
        r = geometry.set_site_status(self.p, "water:W9.outline", "conceptual", "downgrade after review")
        self.assertEqual((r["from"], r["to"]), ("estimated", "conceptual"))
        site = json.loads(self.p.path("site.json").read_text())
        it = next(x for x in site["water"] if x["id"] == "W9")
        self.assertEqual(it["outline"]["status"], "conceptual")
        self.assertEqual(it["outline"]["value"], [[0, 0], [5, 0], [5, 5]])    # value untouched
        self.assertEqual(geometry.history(self.p, "site:water")[-1]["action"], "status")

    def test_architecture_layer(self):
        from studio.core import architecture, geometry
        e, sp = self.spec("A01")
        geometry.save_building(self.p, "A01", e, sp, "seed", who="test")
        self.p.path("sources", "references").mkdir(parents=True, exist_ok=True)
        ref = Path(tempfile.mkdtemp()) / "ref_a01.jpg"; ref.write_bytes(b"\xff\xd8test")
        Sources(self.p).ingest(ref, "references", name="ref_a01.jpg")
        src = "references/ref_a01.jpg"
        F = lambda v, st="estimated", s=src: {"value": v, "status": st, "source": s}
        doc = {"building": "A01", "units": "model_units", "skins": [
            {"id": "b", "element": "bands", "class": "reference", "masses": ["tower"], "sources": [src],
             "params": {"pitch": F(4.0), "depth": F(1.0), "thickness": F(0.5), "color": F("#ffffff", "conceptual")}}]}
        self.p.path("architecture").mkdir(exist_ok=True)
        f = self.p.path("architecture", "A01.json")
        def probs(d):
            f.write_text(json.dumps(d)); return architecture.validate(self.p)
        self.assertEqual(probs(doc), [])
        bad = json.loads(json.dumps(doc)); bad["skins"][0]["params"]["pitch"]["status"] = "confirmed"
        self.assertTrue(any("not allowed" in x for x in probs(bad)))          # never confirmed/measured
        bad = json.loads(json.dumps(doc)); bad["skins"][0]["params"]["pitch"].pop("source")
        self.assertTrue(any("needs a source" in x for x in probs(bad)))
        bad = json.loads(json.dumps(doc)); bad["skins"][0]["class"] = "ai_generated"
        self.assertTrue(probs(bad))                                           # no AI class in the project model
        bad = json.loads(json.dumps(doc)); bad["skins"][0]["masses"] = ["nope"]
        self.assertTrue(any("not in" in x for x in probs(bad)))
        bad = json.loads(json.dumps(doc)); bad["skins"][0]["sources"] = ["references/missing.jpg"]
        self.assertTrue(any("manifest" in x for x in probs(bad)))
        bad = json.loads(json.dumps(doc)); del bad["skins"][0]["params"]["depth"]
        self.assertTrue(any("params.depth" in x for x in probs(bad)))
        probs(doc)
        sm = architecture.summary(self.p)
        self.assertEqual((sm["skins"], sm["by_class"]["reference"]), (1, 1))
        self.assertIn("A01", geometry.viewer_data(self.p)["architecture"])
        f.unlink()

    def test_projection_round_trip(self):
        import numpy as np
        from studio.core import reconstruction as R
        cam = {"R": np.eye(3).tolist(), "t": [0, 0, 100.0], "K": {"fx": 500, "fy": 500, "cx": 320, "cy": 240, "k1": 0.0}, "width": 640, "height": 480}
        uv, d = R.project(cam, [[10, -20, 0]])
        self.assertAlmostEqual(uv[0][0], 370.0)
        self.assertAlmostEqual(uv[0][1], 140.0)
        self.assertAlmostEqual(d[0], 100.0)
        entry, spec = self.spec()
        ms = R.world_masses(entry, spec)
        self.assertEqual([round(v, 6) for v in ms[0]["footprint"][0]], [20.0, 0.0])   # rotated 90 deg, moved to (10, 20)
        rings = R.mass_rings(ms[1])
        self.assertGreater(len(rings), 2)                                       # twist -> several rings
        self.assertAlmostEqual(rings[-1][0], 135.0)

    def test_glb_to_gltf_json(self):
        """The static bundle's .glb -> glTF JSON copy keeps the scene and embeds the binary chunk."""
        import base64
        import struct
        from studio.stages.webviewer import glb_to_gltf_json
        doc = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": 8}], "nodes": [{"name": "B_X", "extras": {"status": "estimated"}}]}
        js = json.dumps(doc).encode()
        js += b" " * (-len(js) % 4)
        binary = bytes(range(8))
        glb = struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(js) + 8 + len(binary))
        glb += struct.pack("<II", len(js), 0x4E4F534A) + js + struct.pack("<II", len(binary), 0x004E4942) + binary
        out = json.loads(glb_to_gltf_json(glb))
        self.assertEqual(out["nodes"][0]["extras"]["status"], "estimated")
        self.assertEqual(base64.b64decode(out["buffers"][0]["uri"].split(",", 1)[1]), binary)
        with self.assertRaises(ValueError):
            glb_to_gltf_json(b"nope" + bytes(20))

    def test_site_frame_from_synthetic_cloud(self):
        import numpy as np
        from studio.core import reconstruction as R
        rng = np.random.default_rng(1)
        table = np.c_[rng.uniform(-3, 3, 4000), rng.uniform(-1, 1, 4000), rng.normal(0, 0.001, 4000)]
        towers = np.c_[rng.uniform(-0.2, 0.2, 500), rng.uniform(-0.2, 0.2, 500), rng.uniform(0, 1.5, 500)]
        a = np.radians(30)
        Rz = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
        P = np.vstack([table, towers]) @ Rz.T * 2.5 + [5, -3, 7]
        cams = np.array([[0, 0, 5.0]]) @ Rz.T * 2.5 + [5, -3, 7]
        fr = R.site_frame(P, cams)
        X = R.to_site(fr, P)
        self.assertAlmostEqual(fr["extent_u"][0], 1000.0)
        self.assertAlmostEqual(fr["extent_u"][1] / fr["extent_u"][0], 1 / 3, delta=0.02)
        self.assertLess(abs(np.median(X[:4000, 2])), 1.0)                     # table at z = 0
        self.assertGreater(np.percentile(X[4000:, 2], 99), 200)                # towers point up (+Z)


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
        for f in ["export/site.glb", "renders/preview.png", "videos/flythrough.mp4", "docs/provenance.md", "renders/model_top.png",
                  "renders/model_label_top.png", "renders/model_persp_c.png"]:
            self.assertTrue(p.path(f).is_file(), f)

    def test_model_units_masses_build(self):
        """Uncalibrated model-unit project with stepped + twisted masses builds, passes QA and exports."""
        from studio.stages import build
        p = Project.create("E2E Masses")
        site = json.loads(p.path("site.json").read_text())
        e = {"status": "estimated"}
        site.update(units="model_units", boundary={"value": [[-100, -60], [100, -60], [100, 60], [-100, 60]], **e})
        site["buildings"] = [{"id": "T1", "spec": "buildings/T1.json", "position": {"value": [10, 0], **e}, "rotation_deg": {"value": 20, **e},
                              "name": "test tower", "group": "test"}]
        p.path("site.json").write_text(json.dumps(site))
        sq = lambda a: [[-a, -a], [a, -a], [a, a], [-a, a]]  # noqa: E731
        spec = {"id": "T1", "units": "model_units", "masses": [
            {"id": "podium", "footprint": {"value": sq(30), **e}, "height": {"value": 12, **e}},
            {"id": "tower", "footprint": {"value": sq(10), **e}, "base": {"value": 12, **e}, "height": {"value": 90, **e},
             "twist_deg": {"value": 60, **e}, "top_scale": {"value": 0.8, **e}}]}
        p.path("buildings", "T1.json").write_text(json.dumps(spec))
        self.assertEqual(build.check_specs(p)["problems"], [])
        r = build.run(p, lambda *a: None)
        self.assertTrue(r["qa_pass"], json.loads(p.path("models", "qa_report.json").read_text())["errors"][:5])
        self.assertAlmostEqual(r["buildings"]["T1"]["top_u"], 102.0)  # uncalibrated: model units, never labelled metres
        self.assertIn("UNCALIBRATED", r["units"])
        # interactive viewer: served by the studio and as the static bundle, desktop + phone navigation
        from studio.stages import export, webviewer
        export.run(p, lambda *a: None)
        wv = webviewer.run(p, lambda *a: None)
        self.assertTrue(p.path("export", "web", "index.html").is_file())
        self.assertTrue(p.path("export", "web", "export", "site.gltf.json").is_file())
        self.assertGreaterEqual(wv["three_files"], 5)
        self.assertNotIn("/node_modules/", p.path("export", "web", "index.html").read_text())
        from studio.server import background_server
        srv, base = background_server()
        import functools
        import http.server
        import threading
        static = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(http.server.SimpleHTTPRequestHandler,
                                                                                       directory=str(p.path("export", "web"))))
        threading.Thread(target=static.serve_forever, daemon=True).start()
        try:
            env = dict(os.environ, NODE_PATH=subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip())
            for url in [f"{base}/viewer/?project={p.slug}", f"http://127.0.0.1:{static.server_address[1]}/"]:
                r = subprocess.run(["node", str(REPO / "studio" / "tests" / "viewer_nav.cjs"), url], capture_output=True, text=True,
                                   timeout=600, env=env)
                res = json.loads(r.stdout.strip().splitlines()[-1])
                self.assertTrue(res["ok"], (url, res["failures"], res["errors"][:3]))
        finally:
            srv.shutdown(); srv.server_close(); static.shutdown(); static.server_close()
        # review package: stills, gallery, accuracy report, zip (never the sources)
        from studio.stages import review
        p.path("sources", "model_videos").mkdir(parents=True, exist_ok=True)
        p.path("sources", "model_videos", "secret.mp4").write_bytes(b"x")
        rv = review.run(p, lambda *a: None)
        self.assertGreaterEqual(rv["stills"], 7 + 3 + 3)               # A + B, one group, one close-up (T1 is twisted)
        self.assertTrue(p.path("export", "review", "index.html").is_file())
        md = p.path("export", "review", "accuracy_report.md").read_text()
        self.assertIn("scale calibration", md)
        self.assertNotIn("| confirmed |", md)
        import zipfile
        with zipfile.ZipFile(p.path("export", f"review_package_{p.slug}.zip")) as z:
            names = z.namelist()
            man = json.loads(z.read("MANIFEST.json"))
        self.assertIn("export/site.glb", names)
        self.assertIn("export/review/index.html", names)
        self.assertFalse([n for n in names if n.startswith("sources/")])
        self.assertEqual(set(man["files"]), set(names) - {"MANIFEST.json", "README.md"})


def tearDownModule():
    shutil.rmtree(TMP, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
