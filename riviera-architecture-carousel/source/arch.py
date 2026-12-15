"""
Riviera Residences — Architecture & Design carousel (7 slides, 1080x1350).

Editable source. Change the text in CONFIG / the slide functions and re-run:
    python3 arch.py
Images are read from ../originals, fonts from ./fonts, output goes to ../slides.
Render one slide only:  python3 arch.py 3
Everything is drawn at 2x and downsampled for crisp type.
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = os.environ.get('RIV_ORIG', os.path.join(HERE, '..', 'originals'))
FONTS = os.environ.get('RIV_FONTS', os.path.join(HERE, 'fonts'))
OUT = os.environ.get('RIV_OUT', os.path.join(HERE, '..', 'slides'))

# ---------------------------------------------------------------- CONFIG
# Personal branding for slide 07. Leave empty to keep the space clean.
AGENT_NAME = ''        # e.g. 'JANE DOE'
AGENT_LINE = ''        # e.g. 'Property Consultant  ·  +971 …  ·  @handle'
AGENT_LOGO = ''        # optional path to a PNG logo (transparent background)

W, H = 1080, 1350
K = 2                       # supersampling factor
M = 84                      # outer margin
TOTAL = 7

INK = (11, 12, 14)
CHAR = (20, 21, 24)
GOLD = (200, 178, 138)      # champagne
GOLD_D = (150, 132, 100)
PEARL = (238, 232, 222)
MUTE = (150, 145, 137)


def k(v):
    return int(round(v * K))


# ---------------------------------------------------------------- fonts
_fc = {}


def font(kind, size, weight=400):
    key = (kind, size, weight)
    if key not in _fc:
        f = {'serif': 'CormorantGaramond%5Bwght%5D.ttf',
             'it': 'CormorantGaramond-Italic%5Bwght%5D.ttf',
             'sans': 'Montserrat%5Bwght%5D.ttf'}[kind]
        ft = ImageFont.truetype(os.path.join(FONTS, f), k(size))
        ft.set_variation_by_axes([weight])
        _fc[key] = ft
    return _fc[key]


# ---------------------------------------------------------------- image ops
def load(name):
    return Image.open(os.path.join(ORIG, name + '.jpg')).convert('RGB')


def fit(im, w, h, fx=0.5, fy=0.5, zoom=1.0):
    """Crop-to-fill (no distortion: uniform scale only)."""
    w, h = k(w), k(h)
    r = max(w / im.width, h / im.height) * zoom
    im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    x = int((im.width - w) * fx)
    y = int((im.height - h) * fy)
    return im.crop((x, y, x + w, y + h))


def grade(im, exposure=0.85, contrast=1.15, sat=0.82, shadow=(8, 14, 24),
          highlight=(255, 236, 206), split=0.22, vignette=0.45, grain=3.0, seed=1):
    """Cinematic grade: exposure, S-curve, desaturation, split toning,
    vignette, fine grain. Tonal only — geometry is untouched."""
    a = np.asarray(im).astype(np.float32) / 255.0
    a = a * exposure
    # S-curve contrast around mid-grey
    a = np.clip(0.5 + (a - 0.5) * contrast, 0, 1)
    a = a * a * (3 - 2 * a) * 0.35 + a * 0.65
    lum = (a[..., 0] * 0.2126 + a[..., 1] * 0.7152 + a[..., 2] * 0.0722)[..., None]
    a = lum + (a - lum) * sat
    sh = np.array(shadow, np.float32) / 255.0
    hi = np.array(highlight, np.float32) / 255.0
    wsh = (1 - lum) ** 2
    whi = lum ** 2
    a = a * (1 - split * wsh) + sh * split * wsh
    a = a * (1 - split * 0.5 * whi) + a * hi * split * 0.5 * whi
    hgt, wid = a.shape[:2]
    yy, xx = np.mgrid[0:hgt, 0:wid].astype(np.float32)
    d = np.sqrt(((xx - wid / 2) / (wid / 2)) ** 2 + ((yy - hgt / 2) / (hgt / 2)) ** 2)
    v = 1 - vignette * np.clip((d - 0.55) / 0.9, 0, 1) ** 1.6
    a = a * v[..., None]
    if grain:
        rng = np.random.default_rng(seed)
        a = a + rng.normal(0, grain / 255.0, (hgt, wid, 1)).astype(np.float32)
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def shade(im, y0, y1, a0, a1, color=INK, power=1.3):
    """Vertical gradient overlay between canvas y0..y1 (1x units)."""
    w, h = im.size
    m = np.zeros((h, 1), np.float32)
    Y0, Y1 = k(y0), k(y1)
    for y in range(h):
        if y < Y0:
            m[y] = 0  # nothing above the band
            continue
        t = min(1.0, (y - Y0) / max(1, Y1 - Y0))
        m[y] = a0 + (a1 - a0) * (t ** power)
    m = np.repeat(m, w, 1)
    mask = Image.fromarray(np.clip(m, 0, 255).astype(np.uint8))
    return Image.composite(Image.new('RGB', (w, h), color), im, mask)


def hshade(im, x0, x1, a0, a1, color=INK, power=1.2):
    return shade(im.rotate(90, expand=True), 0, 0, 0, 0).rotate(-90, expand=True) if False else \
        _hshade(im, x0, x1, a0, a1, color, power)


def _hshade(im, x0, x1, a0, a1, color, power):
    w, h = im.size
    X0, X1 = k(x0), k(x1)
    xs = np.arange(w, dtype=np.float32)
    t = np.clip((xs - X0) / max(1, X1 - X0), 0, 1) ** power
    row = a0 + (a1 - a0) * t
    m = np.repeat(row[None, :], h, 0)
    mask = Image.fromarray(np.clip(m, 0, 255).astype(np.uint8))
    return Image.composite(Image.new('RGB', (w, h), color), im, mask)


def canvas(color=INK, texture=True, seed=7):
    """Deep charcoal ground with a very soft light falloff and fine grain."""
    a = np.zeros((k(H), k(W), 3), np.float32) + np.array(color, np.float32)
    yy, xx = np.mgrid[0:k(H), 0:k(W)].astype(np.float32)
    d = np.sqrt(((xx - k(W) * 0.35) / k(W)) ** 2 + ((yy - k(H) * 0.3) / k(H)) ** 2)
    a = a + (1 - np.clip(d / 0.9, 0, 1))[..., None] * 9
    if texture:
        a = a + np.random.default_rng(seed).normal(0, 2.2, (k(H), k(W), 1))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


# ---------------------------------------------------------------- type
def tracked(d, x, y, text, f, fill, track=0.0, anchor='l', base='ls'):
    """Letter-spaced single line. y is the baseline (1x units)."""
    track = k(track)
    ws = [d.textlength(c, font=f) for c in text]
    total = sum(ws) + track * (len(text) - 1)
    X = k(x)
    if anchor == 'c':
        X -= total / 2
    elif anchor == 'r':
        X -= total
    for c, w in zip(text, ws):
        d.text((X, k(y)), c, font=f, fill=fill, anchor=base)
        X += w + track
    return total / K


def seg_width(d, segs, size, track):
    tw = 0
    for t, st in segs:
        f = font('serif', size) if st == 'c' else font('it', int(size * 1.06))
        tr = track if st == 'c' else 0
        tw += sum(d.textlength(c, font=f) for c in t) / K + tr * (len(t))
    return tw


def headline(d, lines, x, y, size, fill=PEARL, accent=GOLD, align='l', lh=1.04, track=1.5, weight=400):
    """lines = [[(text, 'c'|'i'), ...], ...]; y = baseline of first line.
    Returns baseline of last line."""
    for i, segs in enumerate(lines):
        tw = seg_width(d, segs, size, track)
        cx = x - tw / 2 if align == 'c' else (x - tw if align == 'r' else x)
        by = y + i * size * lh
        for t, st in segs:
            if st == 'c':
                f, tr, col = font('serif', size, weight), track, fill
            else:
                f, tr, col = font('it', int(size * 1.06), weight), 0, accent
            w = tracked(d, cx, by, t, f, col, tr)
            cx += w + tr
    return y + (len(lines) - 1) * size * lh


def wrap(d, text, f, maxw):
    out, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) / K <= maxw:
            cur = t
        else:
            out.append(cur)
            cur = w
    if cur:
        out.append(cur)
    return out


def para(d, text, x, y, maxw, size=17, fill=MUTE, lh=1.75, align='l', weight=300):
    f = font('sans', size, weight)
    for ln in wrap(d, text, f, maxw):
        X = k(x) if align == 'l' else k(x)
        d.text((X, k(y)), ln, font=f, fill=fill, anchor='ls' if align == 'l' else 'ms')
        y += size * lh
    return y - size * lh


def label(d, x, y, text, fill=GOLD, size=13, track=4.2, anchor='l', weight=500):
    return tracked(d, x, y, text.upper(), font('sans', size, weight), fill, track, anchor)


def hair(d, x0, y0, x1, y1, fill=GOLD, w=1):
    d.line((k(x0), k(y0), k(x1), k(y1)), fill=fill, width=max(1, int(w * K)))


def chrome(d, idx, chapter, dark_bg=True, arrow=True):
    """Shared editorial frame: wordmark, folio, chapter, swipe cue."""
    c = PEARL
    label(d, M, 92, 'Riviera Residences', c, 12.5, 5.2)
    label(d, W - M, 92, f'{idx:02d} / {TOTAL:02d}', GOLD, 12.5, 4, 'r')
    hair(d, M, H - 112, M + 34, H - 112, GOLD)
    label(d, M, H - 80, chapter, PEARL, 12, 4.2)
    if arrow:
        label(d, W - M, H - 80, 'Architecture & Design  →', MUTE, 12, 3.6, 'r')
    else:
        label(d, W - M, H - 80, 'Architecture & Design', MUTE, 12, 3.6, 'r')


def paste(base, im, x, y):
    base.paste(im, (k(x), k(y)))


def border(d, x0, y0, x1, y1, fill=GOLD, w=1):
    d.rectangle((k(x0), k(y0), k(x1), k(y1)), outline=fill, width=max(1, int(w * K)))


def finish(im, name):
    os.makedirs(OUT, exist_ok=True)
    out = im.resize((W, H), Image.LANCZOS)
    out.save(os.path.join(OUT, name + '.png'), optimize=True)
    return out


# ================================================================ SLIDES
def s01():
    """Hero — the towers at dusk, architecture as the star."""
    im = load('i-009-019')
    im = fit(im, W, H, fx=0.34, fy=0.38, zoom=1.12)
    im = grade(im, exposure=0.9, contrast=1.18, sat=0.78, split=0.25, vignette=0.5)
    im = shade(im, 0, 230, 140, 0)
    im = shade(im, 640, 1150, 0, 242, power=1.1)
    d = ImageDraw.Draw(im)
    chrome(d, 1, 'I.  The First Impression')
    y = headline(d, [[('ARCHITECTURE', 'c')], [('THAT MAKES', 'c')], [('A ', 'c'), ('statement.', 'i')]],
                 M - 4, 905, 100, lh=0.98, track=2)
    hair(d, M, y + 46, M + 60, y + 46, GOLD)
    label(d, M + 80, y + 51, 'Riviera Residences   |   Al Reem Island, Abu Dhabi', PEARL, 13, 3.6)
    return finish(im, '01-first-impression')


def s02():
    """Façade — split editorial layout with a detail inset."""
    im = canvas(CHAR)
    X0 = 470
    fac = fit(load('i-028-047'), W - X0, H, fx=0.62, fy=0.5)
    fac = grade(fac, exposure=0.8, contrast=1.22, sat=0.55, shadow=(10, 16, 28), split=0.3, vignette=0.35, seed=2)
    fac = shade(fac, 0, 260, 120, 0)
    fac = shade(fac, 940, 1350, 0, 250, power=0.9)
    paste(im, fac, X0, 0)
    # detail inset: balconies close-up from the waterfront render
    det = load('i-005-013')
    det = det.crop((int(det.width * 0.02), int(det.height * 0.04), int(det.width * 0.30), int(det.height * 0.52)))
    det = fit(det, 250, 330, 0.5, 0.5)
    det = grade(det, exposure=0.86, contrast=1.15, sat=0.6, split=0.25, vignette=0.25, seed=3)
    paste(im, det, M, 820)
    d = ImageDraw.Draw(im)
    border(d, M, 820, M + 250, 1150, GOLD, 1)
    label(d, M, 1180, 'Façade detail', MUTE, 11, 3.6)
    chrome(d, 2, 'II.  The Architectural Identity')
    label(d, M, 300, 'Form  ·  Proportion  ·  Water', GOLD, 12, 4)
    y = headline(d, [[('DESIGNED', 'c')], [('TO STAND', 'c')], [('apart.', 'i')]], M - 3, 390, 70, lh=1.0, track=1.5)
    hair(d, M, y + 44, M + 46, y + 44, GOLD)
    para(d, 'A dynamic façade of cascading terraces and shifting balconies. '
            'Through its thoughtful massing, every home gains its own perspective '
            'on the sea, the skyline and the sky.', M, y + 92, 320, 16, MUTE, 1.8)
    return finish(im, '02-architectural-identity')


def arch_mask(w, h):
    m = Image.new('L', (k(w), k(h)), 0)
    dm = ImageDraw.Draw(m)
    r = k(w) / 2
    dm.ellipse((0, 0, k(w), k(w)), fill=255)
    dm.rectangle((0, r, k(w), k(h)), fill=255)
    return m


def s03():
    """Heritage — the pearl inside an arch."""
    im = canvas((14, 13, 12), seed=11)
    AW, AH, AX, AY = 560, 720, (W - 560) / 2, 150
    pearl = fit(load('i-004-011'), AW, AH, fx=0.5, fy=0.62, zoom=1.05)
    pearl = grade(pearl, exposure=0.84, contrast=1.12, sat=0.9, shadow=(14, 12, 10),
                  highlight=(255, 240, 215), split=0.18, vignette=0.6, grain=2.5, seed=4)
    im.paste(pearl, (k(AX), k(AY)), arch_mask(AW, AH))
    d = ImageDraw.Draw(im)
    # hairline arch outline offset outward
    o = 14
    r = (AW + 2 * o) / 2
    d.arc((k(AX - o), k(AY - o), k(AX + AW + o), k(AY - o + 2 * r)), 180, 360, fill=GOLD_D, width=K)
    hair(d, AX - o, AY - o + r, AX - o, AY + AH + o, GOLD_D)
    hair(d, AX + AW + o, AY - o + r, AX + AW + o, AY + AH + o, GOLD_D)
    hair(d, AX - o, AY + AH + o, AX + AW + o, AY + AH + o, GOLD_D)
    # the oyster — small archival inset
    oy = fit(load('i-004-012'), 210, 270, fx=0.5, fy=0.55)
    oy = grade(oy, exposure=0.82, contrast=1.15, sat=0.7, split=0.22, vignette=0.4, seed=5)
    paste(im, oy, 760, 620)
    border(d, 760, 620, 970, 890, PEARL, 1)
    label(d, 760, 914, 'Pearl-diving heritage', MUTE, 10.5, 3.2)
    chrome(d, 3, 'III.  Heritage')
    y = headline(d, [[('INSPIRED BY THE ', 'c'), ('pearl.', 'i')]], W / 2, 1010, 66, align='c', track=1.8)
    para(d, "Abu Dhabi's pearl-diving heritage reinterpreted through shimmering "
            "mother-of-pearl-inspired façades.", W / 2, y + 62, 640, 17, MUTE, 1.8, align='c')
    return finish(im, '03-inspired-by-the-pearl')


def s04():
    """Design team — typographic editorial index over a ghosted façade."""
    im = canvas(INK, seed=13)
    ghost = fit(load('i-028-047'), 560, H, fx=0.5, fy=0.5)
    ghost = grade(ghost, exposure=0.55, contrast=1.3, sat=0.0, split=0.0, vignette=0.2, grain=0)
    ghost = _hshade(ghost, 0, 520, 255, 150, INK, 0.9)
    ghost = shade(ghost, 820, 1350, 0, 250)
    paste(im, ghost, W - 560, 0)
    im = shade(im, 0, 260, 200, 0)
    d = ImageDraw.Draw(im)
    chrome(d, 4, 'IV.  The Design Team')
    label(d, M, 238, 'The Visionaries', GOLD, 12, 4)
    y = headline(d, [[('VISION BEHIND', 'c')], [('THE ', 'c'), ('form.', 'i')]], M - 3, 350, 84, lh=1.02, track=1.6)
    team = [('HERZOG & DE MEURON', 'Architects'),
            ('DAR', 'Consulting'),
            ('MICHEL DESVIGNE PAYSAGISTE', 'Landscape design'),
            ('MERED', 'Developer')]
    top = y + 150
    row = 165
    for i, (name, role) in enumerate(team):
        ry = top + i * row
        hair(d, M, ry, W - M, ry, (60, 58, 54))
        label(d, M, ry + 68, f'0{i + 1}', GOLD, 12, 3)
        tracked(d, M + 70, ry + 74, name, font('serif', 40, 450), PEARL, 2.2)
        label(d, M + 72, ry + 112, role, GOLD_D, 12, 3.8)
    hair(d, M, top + 4 * row, W - M, top + 4 * row, (60, 58, 54))
    return finish(im, '04-vision-behind-the-form')


def s05():
    """Waterfront — Sky Villa terrace at dusk."""
    im = load('i-043-066')
    im = fit(im, W, H, fx=0.42, fy=0.5)
    im = grade(im, exposure=0.86, contrast=1.16, sat=0.8, split=0.22, vignette=0.5, seed=6)
    im = shade(im, 0, 760, 250, 0, power=0.55)
    im = shade(im, 1080, 1350, 0, 190)
    d = ImageDraw.Draw(im)
    chrome(d, 5, 'V.  Waterfront Living')
    y = headline(d, [[('AN ELEVATED', 'c')], [('expression', 'i'), (' OF', 'c')], [('WATERFRONT LIVING.', 'c')]],
                 W - M, 236, 64, align='r', lh=1.02, track=1.6)
    hair(d, W - M - 46, y + 42, W - M, y + 42, GOLD)
    f = font('sans', 16, 300)
    lines = ['Expansive terraces, refined materials and panoramic', 'views define a new horizon of design and ease.']
    for i, ln in enumerate(lines):
        d.text((k(W - M), k(y + 86 + i * 28)), ln, font=f, fill=PEARL, anchor='rs')
    return finish(im, '05-waterfront-living')


def s06():
    """Residences — façade band + composed figures."""
    im = canvas(CHAR, seed=17)
    BH = 640
    src = load('i-005-013')
    src = src.crop((0, int(src.height * 0.0), int(src.width * 0.62), int(src.height * 0.62)))
    band = fit(src, W, BH, fx=0.15, fy=0.3)
    band = grade(band, exposure=0.82, contrast=1.2, sat=0.6, shadow=(10, 16, 28), split=0.3, vignette=0.3, seed=8)
    band = shade(band, 0, 230, 150, 0)
    band = shade(band, 380, BH, 0, 255, CHAR, power=1.4)
    paste(im, band, 0, 0)
    d = ImageDraw.Draw(im)
    chrome(d, 6, 'VI.  Spaces Shaped Around Living')
    y = headline(d, [[('EVERY DETAIL.', 'c')], [('THOUGHTFULLY ', 'c'), ('composed.', 'i')]], M - 3, 700, 62, lh=1.06, track=1.6)
    para(d, 'A wide spectrum of living solutions, each one unique in perspective and layout.',
         M, y + 58, 560, 16, MUTE, 1.8)
    units = [('One Bedroom', '64'), ('Two Bedrooms', '107'), ('Three Bedrooms', '173')]
    top = y + 140
    cw = (W - 2 * M) / 3
    hair(d, M, top, W - M, top, (66, 64, 60))
    for i, (lab, num) in enumerate(units):
        x = M + i * cw
        if i:
            hair(d, x, top + 34, x, top + 250, (66, 64, 60))
        px = x + (0 if i == 0 else 34)
        label(d, px, top + 58, lab, GOLD, 11.5, 3.6)
        d.text((k(px), k(top + 104)), 'from', font=font('it', 24), fill=MUTE, anchor='ls')
        fn = font('serif', 92, 380)
        d.text((k(px - 3), k(top + 210)), num, font=fn, fill=PEARL, anchor='ls')
        nw = d.textlength(num, font=fn) / K
        d.text((k(px + nw + 4), k(top + 210)), 'm²', font=font('serif', 30, 400), fill=PEARL, anchor='ls')
    return finish(im, '06-thoughtfully-composed')


def s07(template=False):
    """Closing statement — stepped Sky Villa terraces at dusk, space for branding."""
    im = load('i-039-062')
    im = fit(im, W, H, fx=0.5, fy=0.75)
    im = grade(im, exposure=1.08, contrast=1.12, sat=0.85, split=0.2, vignette=0.32, seed=9)
    im = shade(im, 0, 620, 250, 0, power=1.8)
    im = shade(im, 860, 1130, 0, 246, power=1.2)
    im = shade(im, 1130, 1350, 246, 252)
    d = ImageDraw.Draw(im)
    chrome(d, 7, 'VII.  The Statement', arrow=False)
    y = headline(d, [[('MORE THAN A RESIDENCE.', 'c')], [('An architectural ', 'i'), ('STATEMENT.', 'c')]],
                 W / 2, 225, 60, align='c', lh=1.12, track=1.6)
    label(d, W / 2, y + 58, 'Riviera Residences   |   Al Reem Island, Abu Dhabi', PEARL, 12.5, 3.6, 'c')
    # branding zone (kept clean unless AGENT_* is filled in)
    zt, zb = 1062, 1222
    hair(d, W / 2 - 23, zt, W / 2 + 23, zt, GOLD)
    if AGENT_LOGO and os.path.exists(AGENT_LOGO):
        lg = Image.open(AGENT_LOGO).convert('RGBA')
        lg.thumbnail((k(260), k(64)))
        im.paste(lg, (k(W / 2) - lg.width // 2, k(zt + 22)), lg)
    if AGENT_NAME:
        tracked(d, W / 2, zt + 112, AGENT_NAME.upper(), font('serif', 30, 450), PEARL, 3, 'c')
    if AGENT_LINE:
        label(d, W / 2, zt + 146, AGENT_LINE, MUTE, 11.5, 3, 'c', 400)
    if template and not (AGENT_NAME or AGENT_LINE):
        for x0 in range(int(M + 150), int(W - M - 150), 14):
            hair(d, x0, zt + 26, x0 + 6, zt + 26, (110, 106, 100))
            hair(d, x0, zb - 6, x0 + 6, zb - 6, (110, 106, 100))
        label(d, W / 2, zt + 84, 'Your logo  ·  name', MUTE, 12, 4, 'c')
        label(d, W / 2, zt + 118, 'Phone  ·  email  ·  @handle', MUTE, 11, 4, 'c', 400)
    return finish(im, '07-architectural-statement' + ('-TEMPLATE' if template else ''))


def preview(slides):
    """Contact sheet: all seven in sequence on a dark board."""
    tw, th, g, pad = 360, 450, 18, 60
    sheet_w = pad * 2 + 4 * tw + 3 * g
    sheet_h = pad * 2 + 2 * th + g + 70
    sh = Image.new('RGB', (sheet_w, sheet_h), (8, 8, 9))
    d = ImageDraw.Draw(sh)
    ft = ImageFont.truetype(os.path.join(FONTS, 'Montserrat%5Bwght%5D.ttf'), 14)
    ft.set_variation_by_axes([500])
    d.text((pad, 40), 'RIVIERA RESIDENCES  —  ARCHITECTURE & DESIGN  —  INSTAGRAM CAROUSEL 1080×1350',
           font=ft, fill=GOLD)
    for i, s in enumerate(slides):
        t = s.resize((tw, th), Image.LANCZOS)
        x = pad + (i % 4) * (tw + g)
        y = pad + 40 + (i // 4) * (th + g)
        sh.paste(t, (x, y))
    sh.save(os.path.join(OUT, '00-carousel-preview.png'), optimize=True)
    # sequence strip
    sw = 7 * 300 + 6 * 6
    strip = Image.new('RGB', (sw, 375), (8, 8, 9))
    for i, s in enumerate(slides):
        strip.paste(s.resize((300, 375), Image.LANCZOS), (i * 306, 0))
    strip.save(os.path.join(OUT, '00-carousel-strip.png'), optimize=True)


if __name__ == '__main__':
    only = sys.argv[1:]
    fns = [s01, s02, s03, s04, s05, s06, s07]
    res = []
    for i, f in enumerate(fns, 1):
        if not only or str(i) in only:
            res.append(f())
            print('slide', i)
    if not only:
        s07(template=True)
        preview(res)
