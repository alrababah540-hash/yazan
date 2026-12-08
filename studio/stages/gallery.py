"""Reference gallery: one browsable page of every visual reference of the project.

Collects model photos, extracted video frames (work/frames) and brochure/drawing PDF pages, writes
downsized copies to gallery/ (never the originals), contact sheets per group, and gallery/index.html
plus gallery/gallery.json (image -> source file, sha256, page/time). Served by the studio server at
/projects/<slug>/gallery/. PDF pages are rendered with pdftoppm (poppler) when it is installed.
"""
import html
import json
import shutil
import subprocess
from pathlib import Path

from ..core.sources import Sources

TITLE = "Reference gallery (photos, video frames, document pages)"
REQUIRES = []
THUMB = 480          # px, long edge of gallery images
PDF_DPI = 40         # brochure pages as thumbnails (a 2000 px-wide page -> ~550 px)


def _sid(path):
    """Source id as facts cite it: the path under sources/ (e.g. model_photos/x.jpg)."""
    return path[len("sources/"):] if path.startswith("sources/") else path


def _items(p):
    S = Sources(p)
    photos = [f for f in S.files(kind="image")]
    pdfs = [f for f in S.files() if f["path"].lower().endswith(".pdf")]
    frames = sorted(p.path("work", "frames").glob("*/frames.json")) if p.path("work", "frames").is_dir() else []
    return photos, pdfs, frames


def available(p):
    photos, pdfs, frames = _items(p)
    if not (photos or pdfs or frames):
        return False, "no images, PDFs or extracted frames yet"
    return True, ""


def _thumb(src, dst):
    from PIL import Image
    with Image.open(src) as im:
        im = im.convert("RGB")
        im.thumbnail((THUMB, THUMB))
        im.save(dst, "JPEG", quality=82)
        return im.size


def _sheet(images, dst, cols=6, cell=240):
    from PIL import Image, ImageDraw
    if not images:
        return
    rows = (len(images) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cell, rows * (cell + 18)), (245, 246, 248))
    d = ImageDraw.Draw(sheet)
    for i, (path, label) in enumerate(images):
        with Image.open(path) as im:
            im.thumbnail((cell - 8, cell - 8))
            x, y = (i % cols) * cell, (i // cols) * (cell + 18)
            sheet.paste(im, (x + (cell - im.width) // 2, y + 4))
            d.text((x + 6, y + cell), label[:38], fill=(40, 45, 52))
    sheet.save(dst, "JPEG", quality=85)


def run(p, progress):
    photos, pdfs, frames = _items(p)
    out = p.path("gallery")
    if out.exists():
        shutil.rmtree(out)
    (out / "img").mkdir(parents=True)
    groups = []

    progress(0.1, "model photos and images")
    items = []
    for f in photos:
        name = f"photo_{Path(f['path']).stem}.jpg"
        w, h = _thumb(p.path(f["path"]), out / "img" / name)
        items.append({"img": f"img/{name}", "source": _sid(f["path"]), "sha256": f["sha256"], "category": f["category"], "size": [w, h],
                      "label": f.get("original_name") or Path(f["path"]).name})
    if items:
        groups.append({"title": "Photos", "items": items})

    for k, fj in enumerate(frames):
        progress(0.3 + 0.3 * k / max(1, len(frames)), f"frames {fj.parent.name}")
        meta = json.loads(fj.read_text())
        items = []
        for n in meta["kept"]:
            name = f"frame_{fj.parent.name}_{n}"
            w, h = _thumb(fj.parent / n, out / "img" / name)
            t = meta.get("time_s", {}).get(n)
            items.append({"img": f"img/{name}", "source": _sid(meta["video"]), "sha256": meta["sha256"], "time_s": t, "size": [w, h],
                          "label": f"{n}  t={t}s" if t is not None else n})
        groups.append({"title": f"Video frames: {Path(meta['video']).name} ({len(items)} kept, "
                                f"{len(meta['dropped_blurred'])} blurred, {len(meta.get('dropped_duplicate', []))} duplicate dropped)",
                       "items": items})

    if pdfs and shutil.which("pdftoppm"):
        for k, f in enumerate(pdfs):
            progress(0.6 + 0.3 * k / len(pdfs), f"pages {Path(f['path']).name}")
            stem = Path(f["path"]).stem
            tmp = out / "_pdf"
            tmp.mkdir(exist_ok=True)
            subprocess.run(["pdftoppm", "-r", str(PDF_DPI), "-jpeg", str(p.path(f["path"])), str(tmp / "pg")], check=True,
                           capture_output=True)
            items = []
            for pg in sorted(tmp.glob("pg-*.jpg")):
                num = int(pg.stem.split("-")[1])
                name = f"pdf_{stem}_p{num:03d}.jpg"
                w, h = _thumb(pg, out / "img" / name)
                items.append({"img": f"img/{name}", "source": f"{_sid(f['path'])}#p{num}", "sha256": f["sha256"], "page": num,
                              "size": [w, h], "label": f"p{num}"})
            shutil.rmtree(tmp)
            groups.append({"title": f"Document: {Path(f['path']).name} ({len(items)} pages)", "items": items})

    progress(0.92, "contact sheets + index")
    for i, g in enumerate(groups):
        g["sheet"] = f"sheet_{i:02d}.jpg"
        _sheet([(out / it["img"], it["label"]) for it in g["items"]], out / g["sheet"])
    name = html.escape(p.config["name"])
    parts = [f"<!DOCTYPE html><meta charset=utf-8><title>{name} · reference gallery</title>",
             "<style>body{font:14px system-ui;margin:20px;background:#f4f6f8;color:#1d232b}h2{font-size:15px;margin:22px 0 8px}"
             ".g{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:8px}figure{margin:0;background:#fff;"
             "border:1px solid #e1e5ea;border-radius:6px;padding:4px}img{width:100%;display:block;border-radius:4px}"
             "figcaption{font-size:11px;color:#66707c;word-break:break-all;padding:3px 2px}</style>",
             f"<h1>{name}: reference gallery</h1><p>Downsized copies for browsing. Originals stay untouched in <code>sources/</code>; "
             "each caption is the source id (and page or time) a fact can cite.</p>"]
    for g in groups:
        parts.append(f"<h2>{html.escape(g['title'])}</h2><div class=g>")
        for it in g["items"]:
            src = it["source"] + (f" @ {it['time_s']}s" if it.get("time_s") is not None else "")
            parts.append(f"<figure><a href=\"{it['img']}\"><img loading=lazy src=\"{it['img']}\" alt=\"{html.escape(it['label'])}\"></a>"
                         f"<figcaption>{html.escape(src)}</figcaption></figure>")
        parts.append("</div>")
    (out / "index.html").write_text("\n".join(parts))
    (out / "gallery.json").write_text(json.dumps({"groups": groups}, indent=1, ensure_ascii=False))
    return {"outputs": ["gallery/index.html", "gallery/gallery.json"] + [f"gallery/{g['sheet']}" for g in groups],
            "groups": {g["title"]: len(g["items"]) for g in groups}}
