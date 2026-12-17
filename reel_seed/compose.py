"""Seed Residences – cinematic Instagram Reel compositor (1080x1920, 30 fps).
Every frame is a pure function of time t: Higgsfield clips + official Modon stills (2.5D moves),
colour grade, kinetic typography, animated map and Yazan Aljalamneh branding.
Usage: python compose.py [--from F --to F] [--still T --out file.png]"""
import json, math, os, subprocess, sys, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(ROOT, '..', 'modon_seed_residences')
W, H, FPS, DUR = 1080, 1920, 30, 35.0
GOLD = (201, 169, 110); IVORY = (243, 237, 226); DARK = (14, 13, 11); TAUPE = (170, 152, 124)

# ---------------------------------------------------------------- fonts
FD = os.path.join(ROOT, 'fonts'); IF = '/usr/share/fonts/opentype/inter/'
@functools.lru_cache(None)
def font(kind, size):
    p = {'serif': f'{FD}/cormorant-garamond-latin-500-normal.woff', 'serif_light': f'{FD}/cormorant-garamond-latin-300-normal.woff',
         'serif_semi': f'{FD}/cormorant-garamond-latin-600-normal.woff', 'serif_it': f'{FD}/cormorant-garamond-latin-400-italic.woff',
         'sans': IF + 'Inter-Regular.otf', 'sans_med': IF + 'Inter-Medium.otf', 'sans_semi': IF + 'Inter-SemiBold.otf',
         'sans_light': IF + 'Inter-Light.otf'}[kind]
    return ImageFont.truetype(p, size)

# ---------------------------------------------------------------- easing
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def eout(x): x = clamp(x); return 1 - (1 - x) ** 3
def einout(x): x = clamp(x); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
def prog(t, a, b): return clamp((t - a) / (b - a))

# ---------------------------------------------------------------- sources
CLIPS = {k: os.path.join(ROOT, 'build', f'hf{k}.mp4') for k in range(1, 9)}
CLIPDIR = os.path.join(ROOT, 'build', 'clipframes')
def extract_clips():
    for k, p in CLIPS.items():
        d = f'{CLIPDIR}/{k}'
        if os.path.isdir(d) and len(os.listdir(d)) > 100: continue
        os.makedirs(d, exist_ok=True)
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', p, '-vf', 'scale=1080:1920:flags=lanczos', '-q:v', '2', f'{d}/%04d.jpg'], check=True)
@functools.lru_cache(maxsize=64)
def clipframe(k, i):
    d = f'{CLIPDIR}/{k}'; n = len(os.listdir(d)); i = int(clamp(i, 0, n - 1))
    return np.asarray(Image.open(f'{d}/{i+1:04d}.jpg').convert('RGB'), np.float32)
def clip_at(k, ts, speed=1.0):
    """Frame of Higgsfield clip k at clip-time ts (24 fps source, blended to 30 fps)."""
    x = ts * speed * 24; i = math.floor(x); f = x - i
    a = clipframe(k, i); return a if f < 0.02 else a * (1 - f) + clipframe(k, i + 1) * f

@functools.lru_cache(None)
def still(path, cx=0.5, zoom_room=1.18):
    """Load an official still and crop to 9:16 with room for camera moves (returned larger than frame)."""
    im = Image.open(os.path.join(IMG, path)).convert('RGB'); w, h = im.size
    cw = int(h * 9 / 16); x0 = int(clamp(cx * w - cw / 2, 0, w - cw))
    im = im.crop((x0, 0, x0 + cw, h)); return im.resize((int(W * zoom_room), int(H * zoom_room)), Image.LANCZOS)
def kenburns(im, p, z0, z1, dx0=0, dx1=0, dy0=0, dy1=0, rot0=0, rot1=0):
    """2.5D camera on a still: scale/translate/rotate over progress p (0..1)."""
    e = einout(p); z = z0 + (z1 - z0) * e; dx = dx0 + (dx1 - dx0) * e; dy = dy0 + (dy1 - dy0) * e; r = rot0 + (rot1 - rot0) * e
    iw, ih = im.size; s = z * W / iw
    # affine: output pixel -> source pixel
    c, si = math.cos(math.radians(r)), math.sin(math.radians(r))
    a = c / s; b = si / s; d = -si / s; ee = c / s
    cx, cy = W / 2 + dx, H / 2 + dy
    tx = iw / 2 - (a * cx + b * cy); ty = ih / 2 - (d * cx + ee * cy)
    return np.asarray(im.transform((W, H), Image.AFFINE, (a, b, tx, d, ee, ty), Image.BICUBIC), np.float32)

# ---------------------------------------------------------------- grade
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = 1 - 0.42 * np.clip(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2, 0, 1)
GRAIN = np.random.default_rng(3).normal(0, 1, (8, H // 2, W // 2)).astype(np.float32)
def grade(a, t, warmth=1.0, dark=0.0):
    a = a / 255.0
    lum = a @ np.array([.2126, .7152, .0722], np.float32)
    a = lum[..., None] + (a - lum[..., None]) * 0.86                       # slightly desaturate
    a = a ** 1.06; a = a * 1.04 - 0.02                                         # gentle contrast
    a = a / (a + 0.18 * (1 - a) + 1e-6) * 0.82 + a * 0.18                     # soft highlight roll-off
    sh = np.clip(1 - lum * 2.2, 0, 1)[..., None]; hi = np.clip(lum * 1.6 - 0.6, 0, 1)[..., None]
    a = a + sh * np.array([-.012, -.004, .008]) + hi * np.array([.030, .014, -.020]) * warmth   # cool shadows, gold highlights
    a = a * VIG[..., None] * (1 - dark)
    g = np.repeat(np.repeat(GRAIN[int(t * FPS) % 8], 2, 0), 2, 1)[..., None]
    a = a + g * 0.012
    return np.clip(a * 255, 0, 255)

# ---------------------------------------------------------------- text
def tracked(draw, xy, text, fnt, fill, track=0, anchor='l'):
    """Draw text with letter-spacing; anchor l/c/r on x."""
    widths = [draw.textlength(ch, font=fnt) for ch in text]; tw = sum(widths) + track * (len(text) - 1)
    x, y = xy; x = x - tw / 2 if anchor == 'c' else (x - tw if anchor == 'r' else x)
    for ch, w_ in zip(text, widths): draw.text((x, y), ch, font=fnt, fill=fill); x += w_ + track
    return tw
class Layer:
    def __init__(self): self.im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.im)
def comp(base, layer, alpha=1.0, blur=0.0, shadow=0.6):
    im = layer.im
    if blur > 0.3: im = im.filter(ImageFilter.GaussianBlur(blur))
    if shadow > 0:  # soft dark halo behind type for legibility on bright renders
        sh = np.asarray(im.getchannel('A').filter(ImageFilter.GaussianBlur(16)), np.float32)[..., None] / 255
        base = base * (1 - np.clip(sh * 1.8, 0, 1) * shadow * alpha)
    L = np.asarray(im, np.float32); a = L[..., 3:4] / 255 * alpha
    return base * (1 - a) + L[..., :3] * a
def text_block(base, t, t0, t1, items, rise=36, blur_in=10):
    """items: list of (dy_delay, drawfn). Each line fades/rises/unblurs in, fades out at t1."""
    if t < t0 or t > t1 + 0.5: return base
    for delay, fn in items:
        p = eout(prog(t, t0 + delay, t0 + delay + 0.9)); q = 1 - ease(prog(t, t1, t1 + 0.45))
        a = p * q
        if a <= 0.01: continue
        L = Layer(); fn(L.d, (1 - p) * rise); base = comp(base, L, a, blur_in * (1 - p))
    return base
def grad(base, top=0.0, bottom=0.0, hb=760, ht=520):
    """Dark gradients for text legibility."""
    if bottom > 0:
        g = np.clip((yy[:, :1] - (H - hb)) / hb, 0, 1) ** 1.1 * bottom; base = base * (1 - g[..., None] * 0.92) + np.array(DARK) * g[..., None] * 0.92
    if top > 0:
        g = np.clip(1 - yy[:, :1] / ht, 0, 1) ** 1.6 * top; base = base * (1 - g[..., None] * 0.85) + np.array(DARK) * g[..., None] * 0.85
    return base
def rule(d, x, y, w, alpha_col=GOLD, th=2): d.rectangle((x, y, x + w, y + th), fill=alpha_col)

# ---------------------------------------------------------------- map
MAP = json.load(open(os.path.join(ROOT, 'data', 'uae_region.json')))
AD = (54.400, 24.495)   # AlMarkaz ADGM area, Abu Dhabi (indicative, city-scale)
DIFC = (55.280, 25.212)  # DIFC, Dubai
def map_frame(t, p):
    """p: 0..1 progress of the map shot. Camera eases from Abu Dhabi out to the Abu Dhabi–Dubai corridor."""
    z = 1.0 + 1.6 * (1 - einout(clamp(p / 0.55)))      # zoom out
    clon = AD[0] + (54.86 - AD[0]) * einout(clamp(p / 0.55)); clat = AD[1] + (24.86 - AD[1]) * einout(clamp(p / 0.55))
    k = 1080 / 1.30 * z; cl = math.cos(math.radians(24.8))
    P = lambda lo, la: (W / 2 + (lo - clon) * cl * k, H / 2 - (la - clat) * k)
    im = Image.new('RGB', (W, H), (16, 18, 20)); d = ImageDraw.Draw(im, 'RGBA')
    # sea texture: faint contour lines
    for i in range(0, H, 46): d.line([(0, i), (W, i + 30)], fill=(255, 255, 255, 5), width=1)
    for name, polys in MAP.items():
        col = (58, 54, 47) if name == 'United Arab Emirates' else (36, 35, 33)
        for ring in polys:
            pts = [P(lo, la) for lo, la in ring]; d.polygon(pts, fill=col, outline=(201, 169, 110, 150) if name == 'United Arab Emirates' else (60, 60, 60, 120))
    # grid
    for lo in np.arange(53.0, 57.0, 0.5):
        x0, _ = P(lo, 24); d.line([(x0, 0), (x0, H)], fill=(201, 169, 110, 14))
    for la in np.arange(23.0, 26.5, 0.5):
        _, y0 = P(54, la); d.line([(0, y0), (W, y0)], fill=(201, 169, 110, 14))
    a, b = P(*AD), P(*DIFC)
    # rail arc (drawn progressively)
    q = ease(prog(p, 0.28, 0.66)); mx, my = (a[0] + b[0]) / 2 + 70, (a[1] + b[1]) / 2 + 60
    pts = [((1 - s) ** 2 * a[0] + 2 * (1 - s) * s * mx + s * s * b[0], (1 - s) ** 2 * a[1] + 2 * (1 - s) * s * my + s * s * b[1]) for s in np.linspace(0, q, 120)]
    for i in range(0, len(pts) - 1, 2):
        d.line([pts[i], pts[i + 1]], fill=GOLD + (230,), width=5)
    if q > 0.02:
        hx, hy = pts[-1]; d.ellipse((hx - 9, hy - 9, hx + 9, hy + 9), fill=IVORY + (255,))
    # pins
    def pin(xy, r_on, label, sub, side, t_on):
        pr = eout(prog(p, t_on, t_on + 0.18))
        if pr <= 0: return
        x, y = xy; pulse = (t * 1.2) % 1
        d.ellipse((x - 40 * pulse, y - 40 * pulse, x + 40 * pulse, y + 40 * pulse), outline=GOLD + (int(160 * (1 - pulse) * pr),), width=2)
        d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=GOLD + (int(255 * pr),)); d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=DARK + (255,))
        fx = x + 34 if side == 'r' else x - 34
        tracked(d, (fx, y - 58), label, font('sans_semi', 30), IVORY + (int(255 * pr),), 4, 'l' if side == 'r' else 'r')
        tracked(d, (fx, y - 18), sub, font('sans', 24), TAUPE + (int(255 * pr),), 2, 'l' if side == 'r' else 'r')
    pin(a, 0, 'ALMARKAZ ADGM', 'Abu Dhabi', 'r', 0.05)
    pin(b, 0, 'DIFC', 'Dubai', 'l', 0.60)
    arr = np.asarray(im, np.float32)
    return arr

# ---------------------------------------------------------------- edit decision list
# (start, end, kind, source, params)
EDL = [
    (0.0, 4.0, 'clip', 1, dict(off=0.3, speed=1.0)),
    (4.0, 9.0, 'clip', 2, dict(off=0.0, speed=0.6)),
    (9.0, 11.5, 'clip', 3, dict(off=1.2, speed=1.0)),
    (11.5, 13.8, 'clip', 4, dict(off=1.0, speed=1.0)),
    (13.8, 16.0, 'still', 'gallery/03_Roof.jpg', dict(cx=0.52, z=(1.0, 1.10), dy=(60, -40), rot=(0.0, 0.0))),
    (16.0, 18.3, 'clip', 5, dict(off=0.6, speed=1.0)),
    (18.3, 20.4, 'split', ('gallery/05_Lobby.jpg', 'gallery/20_Lobby_1.jpg'), {}),
    (20.4, 22.3, 'clip', 6, dict(off=0.3, speed=0.9)),
    (22.3, 24.0, 'still', 'gallery/25_Master_Bedroom.jpg', dict(cx=0.45, z=(1.10, 1.0), dx=(-30, 30), rot=(0, 0))),
    (24.0, 26.6, 'map', None, {}),
    (26.6, 29.0, 'clip', 7, dict(off=1.0, speed=1.0)),
    (29.0, 33.3, 'clip', 8, dict(off=0.3, speed=0.95)),
    (33.3, 35.0, 'endcard', 8, {}),
]
XF = 0.30  # crossfade length (s) at every cut

def shot(i, t):
    s, e, kind, src, pr = EDL[i]; p = prog(t, s, e); lt = t - s
    if kind == 'clip':
        return clip_at(src, pr['off'] + lt, pr['speed'])
    if kind == 'still':
        im = still(src, pr['cx']); z0, z1 = pr['z']; dx = pr.get('dx', (0, 0)); dy = pr.get('dy', (0, 0))
        return kenburns(im, p, z0, z1, dx[0], dx[1], dy[0], dy[1], *pr.get('rot', (0, 0)))
    if kind == 'split':
        # two official lobby renders stacked, sliding in opposite directions (layered parallax)
        a = still(src[0], 0.5, 1.0).resize((int(W * 1.25), int(H * 1.25)))
        b = still(src[1], 0.5, 1.0).resize((int(W * 1.25), int(H * 1.25)))
        e_ = einout(p); out = np.zeros((H, W, 3), np.float32)
        ha = H // 2 - 6
        A = np.asarray(a, np.float32); B = np.asarray(b, np.float32)
        xa = int(40 + 150 * e_); xb = int(190 - 150 * e_)
        out[:ha] = A[300:300 + ha, xa:xa + W]; out[ha + 12:] = B[500:500 + (H - ha - 12), xb:xb + W]
        out[ha:ha + 12] = np.array(DARK); out[ha + 5:ha + 7, 90:W - 90] = np.array(GOLD) * (0.4 + 0.6 * e_)
        return out
    if kind == 'map':
        return map_frame(t, p)
    if kind == 'endcard':
        f = clip_at(8, 0.3 + (s - 29.0) * 0.95 + lt * 0.5, 1.0)
        im = Image.fromarray(f.astype(np.uint8)).filter(ImageFilter.GaussianBlur(4 + 18 * ease(p * 2)))
        return np.asarray(im, np.float32)

def picture(t):
    for i, (s, e, *_ ) in enumerate(EDL):
        if s <= t < e: break
    a = shot(i, t)
    if i + 1 < len(EDL) and t > e - XF:                       # crossfade into next shot
        w = ease((t - (e - XF)) / XF); b = shot(i + 1, e + 0.001)
        a = a * (1 - w) + b * w
    return a, i

def flare(base, t, at, dur=0.8, y=0.42):
    """Gold light sweep across scene changes."""
    p = prog(t, at - dur / 2, at + dur / 2)
    if p <= 0 or p >= 1: return base
    x0 = -300 + (W + 600) * einout(p); inten = math.sin(math.pi * p) * 0.55
    g = np.exp(-(((xx - x0) / 260) ** 2) - ((yy - H * y) / 900) ** 2) * inten
    return base + g[..., None] * np.array([255, 205, 140], np.float32)

# ---------------------------------------------------------------- typography timeline
def label(d, x, y, text, size=27, col=(230, 200, 142), track=7, anchor='l'):
    return tracked(d, (x, y), text, font('sans_semi', size), col, track, anchor)
def typography(base, t):
    M = 96  # side margin
    # watermark (scenes 2-5)
    if 4.6 < t < 28.8:
        a = ease(prog(t, 4.6, 5.4)) * (1 - ease(prog(t, 28.3, 28.8)))
        L = Layer(); tracked(L.d, (M, 118), 'YAZAN ALJALAMNEH', font('sans_med', 22), IVORY, 7); base = comp(base, L, 0.62 * a)
    # S1 hook
    base = text_block(base, t, 0.35, 3.55, [
        (0.0, lambda d, r: label(d, W / 2, 1240 + r, 'ABU DHABI', 27, (230, 200, 142), 12, 'c')),
        (0.25, lambda d, r: tracked(d, (W / 2, 1290 + r), "The capital's", font('serif_light', 104), IVORY, 0, 'c')),
        (0.55, lambda d, r: tracked(d, (W / 2, 1400 + r), 'new centre.', font('serif_it', 112), IVORY, 0, 'c')),
    ])
    # S2 reveal
    if 4.1 < t < 9.3:
        p = eout(prog(t, 4.35, 5.6)); q = 1 - ease(prog(t, 8.55, 9.0))
        L = Layer(); d = L.d
        tracked(d, (W / 2, 1290), 'SEED', font('serif', 190), IVORY, 40 * (1 - p) + 26, 'c')
        tracked(d, (W / 2, 1480), 'RESIDENCES', font('serif_light', 84), IVORY, 30 * (1 - p) + 22, 'c')
        base = comp(base, L, p * q, 14 * (1 - p))
        L2 = Layer(); rw = 380 * eout(prog(t, 5.0, 6.0)); rule(L2.d, W / 2 - rw / 2, 1620, rw)
        label(L2.d, W / 2, 1660, 'BY MODON  ·  ALMARKAZ ADGM', 24, GOLD, 8, 'c')
        base = comp(base, L2, eout(prog(t, 5.3, 6.2)) * q)
    # S3 vision stats
    def stat(t0, t1, big, unit, line1, line2=None):
        nonlocal base
        items = [(0.0, lambda d, r: tracked(d, (M, 1300 + r), big, font('serif_light', 210), IVORY, 0)),
                 (0.0, lambda d, r: tracked(d, (M + 8 + font('serif_light', 210).getlength(big) + 18, 1418 + r), unit, font('serif_it', 80), GOLD, 0)),
                 (0.15, lambda d, r: rule(d, M + 6, 1566 + r, 90)),
                 (0.2, lambda d, r: label(d, M + 6, 1598 + r, line1, 26, IVORY, 6))]
        if line2: items.append((0.3, lambda d, r: label(d, M + 6, 1642 + r, line2, 26, TAUPE, 6)))
        base = text_block(base, t, t0, t1, items, rise=30, blur_in=8)
    stat(9.35, 11.25, '1.3M', 'm²', 'MASTERPLAN', 'THREE DISTRICTS · ALMARKAZ ADGM')
    stat(11.65, 13.55, '1.5', 'km', 'THE GREEN SPINE', 'AN ELEVATED PARK')
    base = text_block(base, t, 13.95, 15.75, [
        (0.0, lambda d, r: label(d, M, 1392 + r, 'CENTRAL DISTRICT', 27, (230, 200, 142), 8)),
        (0.15, lambda d, r: tracked(d, (M, 1470 + r), 'A short walk from', font('serif_light', 86), IVORY)),
        (0.3, lambda d, r: tracked(d, (M, 1565 + r), "L’IMAD Towers", font('serif_it', 92), IVORY)),
    ])
    # S4 lifestyle captions
    def cap(t0, t1, small, big):
        nonlocal base
        base = text_block(base, t, t0, t1, [
            (0.0, lambda d, r: rule(d, M, 1590 + r, 60)),
            (0.05, lambda d, r: label(d, M + 80, 1578 + r, small, 24, GOLD, 8)),
            (0.15, lambda d, r: tracked(d, (M, 1620 + r), big, font('serif_light', 92), IVORY)),
        ], rise=26, blur_in=7)
    cap(16.3, 18.05, 'AMENITIES', 'Terrace pool')
    cap(18.55, 20.15, 'ARRIVAL', 'The lobby')
    cap(20.65, 22.05, 'RESIDENCES', 'Light-filled living')
    base = text_block(base, t, 22.45, 23.75, [
        (0.0, lambda d, r: tracked(d, (W / 2, 1520 + r), 'Luxury &', font('serif_light', 96), IVORY, 0, 'c')),
        (0.15, lambda d, r: tracked(d, (W / 2, 1620 + r), 'ultra-luxury homes', font('serif_it', 96), IVORY, 0, 'c')),
    ])
    # S5 location
    base = text_block(base, t, 24.25, 25.95, [
        (0.0, lambda d, r: label(d, W / 2, 250 + r, 'LOCATION', 26, GOLD, 12, 'c')),
        (0.1, lambda d, r: tracked(d, (W / 2, 290 + r), 'Abu Dhabi — Dubai', font('serif_light', 92), IVORY, 0, 'c')),
    ])
    base = text_block(base, t, 24.95, 25.95, [
        (0.0, lambda d, r: tracked(d, (W / 2, 1500 + r), '30', font('serif_light', 200), IVORY, 0, 'c')),
        (0.1, lambda d, r: label(d, W / 2, 1720 + r, 'MINUTES TO DIFC*', 26, GOLD, 9, 'c')),
    ], rise=24)
    base = text_block(base, t, 26.85, 28.75, [
        (0.0, lambda d, r: label(d, M, 1412 + r, 'ALMARKAZ STATION', 27, (230, 200, 142), 8)),
        (0.15, lambda d, r: tracked(d, (M, 1490 + r), "On Etihad Rail’s planned", font('serif_light', 76), IVORY)),
        (0.25, lambda d, r: tracked(d, (M, 1572 + r), 'high-speed line', font('serif_it', 82), IVORY)),
    ])
    if 24.3 < t < 28.9:  # footnote
        a = ease(prog(t, 24.6, 25.2)) * (1 - ease(prog(t, 28.4, 28.9)))
        L = Layer(); tracked(L.d, (W / 2, 1810), '*Planned journey time to DIFC as published by Modon. Line under development.', font('sans', 19), TAUPE, 1, 'c'); base = comp(base, L, a)
    # S6 final
    base = text_block(base, t, 29.4, 33.0, [
        (0.0, lambda d, r: tracked(d, (W / 2, 1210 + r), 'SEED', font('serif', 170), IVORY, 26, 'c')),
        (0.12, lambda d, r: tracked(d, (W / 2, 1380 + r), 'RESIDENCES', font('serif_light', 76), IVORY, 22, 'c')),
        (0.6, lambda d, r: rule(d, W / 2 - 60, 1505 + r, 120)),
        (0.8, lambda d, r: tracked(d, (W / 2, 1540 + r), 'Where the capital’s', font('serif_it', 70), IVORY, 0, 'c')),
        (0.95, lambda d, r: tracked(d, (W / 2, 1616 + r), 'next chapter begins.', font('serif_it', 70), IVORY, 0, 'c')),
    ], rise=30, blur_in=12)
    # end card branding
    if t > 33.2:
        p = eout(prog(t, 33.35, 34.1))
        L = Layer(); d = L.d
        tracked(d, (W / 2, 700), 'Yazan', font('serif', 150), IVORY, 14, 'c')
        tracked(d, (W / 2, 875), 'ALJALAMNEH', font('sans_light', 46), GOLD, 24, 'c')
        rule(d, W / 2 - 70, 975, 140)
        for k, line in enumerate(['ABU DHABI REAL ESTATE', 'INVESTMENT OPPORTUNITIES', 'OFF-PLAN PROPERTIES']):
            label(d, W / 2, 1025 + k * 50, line, 24, IVORY, 8, 'c')
        label(d, W / 2, 1235, 'CALL  ·  WHATSAPP', 22, (230, 200, 142), 8, 'c')
        tracked(d, (W / 2, 1270), '050 500 4472', font('serif', 88), IVORY, 6, 'c')
        tracked(d, (W / 2, 1760), 'Seed Residences by Modon · Visuals: official Modon renders, motion-enhanced. Artist’s impressions.', font('sans', 18), TAUPE, 0, 'c')
        base = comp(base, L, p, 10 * (1 - p))
    return base

def frame(t):
    pic, i = picture(t)
    kind = EDL[i][2]
    if kind == 'map': img = pic
    else: img = grade(pic, t)
    # legibility gradients follow the text layout
    if t < 4.0: img = grad(img, bottom=0.95 * ease(prog(t, 0.1, 0.8)), top=0.5, hb=1000)
    elif t < 9.0: img = grad(img, bottom=0.95 * ease(prog(t, 4.2, 5.0)), top=0.5, hb=1000)
    elif t < 24.0: img = grad(img, bottom=0.8, top=0.5)
    elif t < 26.6: img = img
    elif t < 29.0: img = grad(img, bottom=0.85, top=0.4)
    else:
        img = grad(img, bottom=0.95, top=0.45, hb=1050)
        if t > 33.0: img = img * (1 - 0.55 * ease(prog(t, 33.0, 34.0))) + np.array(DARK) * 0.55 * ease(prog(t, 33.0, 34.0))
    if t < 0.6: img = img * ease(t / 0.6)                       # fade from black
    for c in (4.0, 9.0, 16.0, 29.0): img = flare(img, t, c)
    img = typography(img, t)
    img = img * (1 - ease(prog(t, 34.55, 35.0)))               # fade to black
    return np.clip(img, 0, 255).astype(np.uint8)

if __name__ == '__main__':
    extract_clips()
    args = sys.argv[1:]
    if '--still' in args:
        T = float(args[args.index('--still') + 1]); out = args[args.index('--out') + 1]
        Image.fromarray(frame(T)).save(out); sys.exit()
    f0 = int(args[args.index('--from') + 1]) if '--from' in args else 0
    f1 = int(args[args.index('--to') + 1]) if '--to' in args else int(DUR * FPS)
    out = os.path.join(ROOT, 'build', f'seg_{f0:04d}_{f1:04d}.mp4')
    p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'slow', '-crf', '14', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for n in range(f0, f1):
        p.stdin.write(frame(n / FPS).tobytes())
        if n % 60 == 0: print(f0, f1, n, flush=True)
    p.stdin.close(); p.wait(); print('done', out)
