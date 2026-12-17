"""Seed Residences – brochure film (second reel). Instagram Reel compositor, 1080x1920, 30 fps.
Built only from the official Modon Seed Residences brochure: renders (Higgsfield motion + 2.5D stills) and facts.
Every frame is a pure function of time t. Yazan Aljalamneh branding.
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
CLIPS = {k: os.path.join(ROOT, 'build', f'hf{k}.mp4') for k in range(1, 13)}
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


B = 'brochure/raw/'
# ---------------------------------------------------------------- edit decision list
# (start, end, kind, source, params)
EDL = [
    (0.0, 4.0, 'clip', 1, dict(off=0.2, speed=0.9)),                                   # night twin towers (p38)
    (4.0, 9.0, 'clip', 2, dict(off=0.0, speed=0.65)),                                  # Seed Residences towers (p15)
    (9.0, 12.3, 'clip', 3, dict(off=0.4, speed=0.9)),                                  # island aerial (p9)
    (12.3, 16.0, 'clip', 9, dict(off=0.8, speed=0.9, dark=0.42)),                     # island masterplan (p6)
    (16.0, 18.2, 'clip', 4, dict(off=0.3, speed=1.0)),                                 # sky deck (p17)
    (18.2, 20.0, 'clip', 5, dict(off=0.3, speed=1.0)),                                 # swimming pool (p20)
    (20.0, 21.6, 'clip', 10, dict(off=0.3, speed=1.0)),                                # cinema (p24)
    (21.6, 23.4, 'clip', 6, dict(off=0.3, speed=1.0)),                                 # sky lounge (p18)
    (23.4, 25.6, 'clip', 7, dict(off=0.2, speed=1.0)),                                 # front views (p29)
    (25.6, 28.6, 'clip', 11, dict(off=0.2, speed=0.9, dark=0.25)),                    # living room (p30)
    (28.6, 31.6, 'clip', 12, dict(off=0.2, speed=0.9, dark=0.45)),                    # district / L'IMAD (p3)
    (31.6, 33.5, 'clip', 8, dict(off=0.2, speed=0.85)),                                # Seed crown (p1)
    (33.5, 35.0, 'endcard', 8, {}),
]
XF = 0.30
CUTS = [e for _, e, *_ in EDL[:-1]]

def shot(i, t):
    s, e, kind, src, pr = EDL[i]; p = prog(t, s, e); lt = t - s
    if kind == 'clip':
        return clip_at(src, pr['off'] + lt, pr['speed'])
    if kind == 'still':
        im = still(src, pr['cx']); z0, z1 = pr['z']; dx = pr.get('dx', (0, 0)); dy = pr.get('dy', (0, 0))
        return kenburns(im, p, z0, z1, dx[0], dx[1], dy[0], dy[1])
    if kind == 'endcard':
        f = clip_at(8, EDL[i - 1][4]['off'] + (s - EDL[i - 1][0]) * 0.85 + lt * 0.4, 1.0)
        im = Image.fromarray(f.astype(np.uint8)).filter(ImageFilter.GaussianBlur(4 + 18 * ease(p * 2)))
        return np.asarray(im, np.float32)

def picture(t):
    for i, (s, e, *_ ) in enumerate(EDL):
        if s <= t < e: break
    a = shot(i, t)
    if i + 1 < len(EDL) and t > e - XF:
        w = ease((t - (e - XF)) / XF); b = shot(i + 1, e + 0.001)
        a = a * (1 - w) + b * w
    return a, i

def flare(base, t, at, dur=0.8, y=0.42):
    p = prog(t, at - dur / 2, at + dur / 2)
    if p <= 0 or p >= 1: return base
    x0 = -300 + (W + 600) * einout(p); inten = math.sin(math.pi * p) * 0.55
    g = np.exp(-(((xx - x0) / 260) ** 2) - ((yy - H * y) / 900) ** 2) * inten
    return base + g[..., None] * np.array([255, 205, 140], np.float32)

# ---------------------------------------------------------------- typography timeline
LG = (230, 200, 142)
def label(d, x, y, text, size=27, col=LG, track=7, anchor='l'):
    return tracked(d, (x, y), text, font('sans_semi', size), col, track, anchor)
def footnote(base, t, t0, t1, text):
    if t0 < t < t1:
        a = ease(prog(t, t0, t0 + 0.5)) * (1 - ease(prog(t, t1 - 0.45, t1)))
        L = Layer(); tracked(L.d, (W / 2, 1815), text, font('sans', 19), TAUPE, 1, 'c'); base = comp(base, L, a)
    return base

AMEN = 'PADEL COURT   ·   FITNESS STUDIO   ·   CREATIVE STUDIO   ·   ENTERTAINMENT LOUNGE   ·   RETAIL & DINING   ·   MULTIPURPOSE SPACES   ·   OUTDOOR LOUNGE   ·   '
STATS = [  # (value, fmt, unit-line, sub-line) – AlMarkaz ADGM at a Glance (brochure p9)
    (1.3, lambda v: f'{v:.1f}M', 'SQM', 'TOTAL SITE AREA'),
    (14000, lambda v: f'{int(round(v / 100) * 100):,}+', 'HOMES', ''),
    (6, lambda v: f'{int(round(v))}', 'KM', 'WATERFRONT'),
    (70, lambda v: f'{int(round(v))}', 'BERTH', 'MARINA'),
]
UNITS = [('1 BEDROOM', '77 – 84'), ('2 BEDROOM', '117 – 141'), ('3 BEDROOM', '161 – 220')]
TRAVEL = [('3', 'The Galleria'), ('5', 'Louvre Abu Dhabi'), ('20', 'Disneyland Abu Dhabi'), ('25', 'Zayed International Airport'), ('30', 'DIFC, Dubai')]

def typography(base, t):
    M = 96
    if 4.6 < t < 31.3:  # watermark
        a = ease(prog(t, 4.6, 5.4)) * (1 - ease(prog(t, 30.8, 31.3)))
        L = Layer(); tracked(L.d, (M, 118), 'YAZAN ALJALAMNEH', font('sans_med', 22), IVORY, 7); base = comp(base, L, 0.62 * a)
    # S1 hook
    base = text_block(base, t, 0.35, 3.55, [
        (0.0, lambda d, r: label(d, W / 2, 1240 + r, 'ALMARKAZ ADGM  ·  ABU DHABI', 26, LG, 10, 'c')),
        (0.25, lambda d, r: tracked(d, (W / 2, 1290 + r), 'What next', font('serif_light', 118), IVORY, 0, 'c')),
        (0.55, lambda d, r: tracked(d, (W / 2, 1415 + r), 'looks like.', font('serif_it', 124), IVORY, 0, 'c')),
    ])
    # S2 reveal
    if 4.1 < t < 9.3:
        p = eout(prog(t, 4.35, 5.6)); q = 1 - ease(prog(t, 8.55, 9.0))
        L = Layer(); d = L.d
        tracked(d, (W / 2, 1240), 'SEED', font('serif', 190), IVORY, 40 * (1 - p) + 26, 'c')
        tracked(d, (W / 2, 1430), 'RESIDENCES', font('serif_light', 84), IVORY, 30 * (1 - p) + 22, 'c')
        base = comp(base, L, p * q, 14 * (1 - p))
        L2 = Layer(); rw = 380 * eout(prog(t, 5.0, 6.0)); rule(L2.d, W / 2 - rw / 2, 1570, rw)
        label(L2.d, W / 2, 1608, 'BY MODON  ·  ALMARKAZ ADGM', 24, GOLD, 8, 'c')
        base = comp(base, L2, eout(prog(t, 5.3, 6.2)) * q)
        L3 = Layer(); tracked(L3.d, (W / 2, 1670), 'Rising 40 storeys alongside L’IMAD Towers', font('serif_it', 50), IVORY, 0, 'c')
        base = comp(base, L3, eout(prog(t, 6.3, 7.1)) * q, 8 * (1 - eout(prog(t, 6.3, 7.1))))
    # S3 island
    base = text_block(base, t, 9.35, 12.0, [
        (0.0, lambda d, r: label(d, M, 1330 + r, 'ONE ISLAND', 27, LG, 9)),
        (0.15, lambda d, r: tracked(d, (M, 1380 + r), 'One island.', font('serif_light', 112), IVORY)),
        (0.4, lambda d, r: tracked(d, (M, 1505 + r), 'Three districts.', font('serif_it', 112), IVORY)),
    ])
    # S3b at a glance – counters
    if 12.3 < t < 16.3:
        q = 1 - ease(prog(t, 15.7, 16.15))
        base = text_block(base, t, 12.45, 15.7, [
            (0.0, lambda d, r: label(d, W / 2, 330 + r, 'ALMARKAZ ADGM AT A GLANCE', 25, LG, 10, 'c')),
            (0.15, lambda d, r: tracked(d, (W / 2, 380 + r), 'Connected by nature.', font('serif_light', 78), IVORY, 0, 'c')),
            (0.3, lambda d, r: tracked(d, (W / 2, 468 + r), 'Surrounded by water.', font('serif_it', 78), IVORY, 0, 'c')),
        ])
        for k, (v, fmt, unit, sub) in enumerate(STATS):
            t0 = 12.75 + k * 0.22; p = eout(prog(t, t0, t0 + 0.7)); c = eout(prog(t, t0, t0 + 1.3))
            if p <= 0: continue
            x = M if k % 2 == 0 else W / 2 + 30; y = 1110 + (k // 2) * 330 + (1 - p) * 30
            L = Layer(); d = L.d
            num = fmt(v * c); tracked(d, (x, y), num, font('serif_light', 150), IVORY)
            rule(d, x + 4, y + 182, 70 * p)
            label(d, x + 4, y + 205, unit, 26, LG, 7); sub and label(d, x + 4, y + 245, sub, 21, TAUPE, 6)
            base = comp(base, L, p * q, 6 * (1 - p))
        if q > 0:  # thin divider cross
            L = Layer(); a = eout(prog(t, 12.7, 13.4))
            L.d.rectangle((W / 2 - 1, 1110, W / 2 + 1, 1110 + 600 * a), fill=GOLD + (90,)); L.d.rectangle((M, 1425, M + (W - 2 * M) * a, 1426), fill=GOLD + (90,))
            base = comp(base, L, q, 0, 0)
    base = footnote(base, t, 12.6, 16.0, 'AlMarkaz ADGM figures as published by Modon.')
    # S4 amenities captions + ticker
    def cap(t0, t1, small, big):
        nonlocal base
        base = text_block(base, t, t0, t1, [
            (0.0, lambda d, r: rule(d, M, 1590 + r, 60)),
            (0.05, lambda d, r: label(d, M + 80, 1578 + r, small, 24, GOLD, 8)),
            (0.15, lambda d, r: tracked(d, (M, 1620 + r), big, font('serif_light', 96), IVORY)),
        ], rise=26, blur_in=7)
    cap(16.25, 17.95, 'AMENITIES', 'Sky Deck')
    cap(18.4, 19.75, 'AMENITIES', 'Swimming Pool')
    cap(20.2, 21.35, 'AMENITIES', 'Private Cinema')
    cap(21.8, 23.15, 'AMENITIES', 'Sky Lounge')
    if 16.1 < t < 23.5:
        a = ease(prog(t, 16.2, 16.8)) * (1 - ease(prog(t, 23.0, 23.4)))
        L = Layer(); f = font('sans_med', 22); tw = L.d.textlength(AMEN, font=f) + 4 * len(AMEN)
        x = -((t - 16.0) * 110) % tw
        for k in range(3): tracked(L.d, (x - tw + k * tw, 1785), AMEN, f, LG, 4)
        L.d.rectangle((M, 1765, W - M, 1766), fill=GOLD + (110,))
        base = comp(base, L, a * 0.9)
    # S5 residences
    base = text_block(base, t, 23.65, 25.35, [
        (0.0, lambda d, r: label(d, M, 1400 + r, 'RESIDENCES', 27, LG, 9)),
        (0.15, lambda d, r: tracked(d, (M, 1450 + r), 'Front views', font('serif_light', 104), IVORY)),
        (0.35, lambda d, r: tracked(d, (M, 1565 + r), 'for all residences', font('serif_it', 92), IVORY)),
    ])
    if 25.6 < t < 28.9:
        q = 1 - ease(prog(t, 28.25, 28.7))
        base = text_block(base, t, 25.75, 28.25, [
            (0.0, lambda d, r: label(d, M, 1050 + r, 'REFINED INTERIORS  ·  TOTAL GSA', 25, LG, 8)),
            (0.12, lambda d, r: tracked(d, (M, 1095 + r), 'Effortless living.', font('serif_it', 92), IVORY)),
        ])
        for k, (name, size) in enumerate(UNITS):
            t0 = 26.05 + k * 0.3; p = eout(prog(t, t0, t0 + 0.65))
            if p <= 0: continue
            y = 1300 + k * 150; L = Layer(); d = L.d; dx = (1 - p) * 60
            d.rectangle((M, y - 22, M + (W - 2 * M) * p, y - 21), fill=GOLD + (120,))
            label(d, M + dx, y + 30, name, 27, IVORY, 7)
            sw = tracked(d, (W - M - 120 + dx, y - 6), size, font('serif_light', 84), IVORY, 0, 'r')
            label(d, W - M + dx, y + 36, 'SQM', 22, LG, 5, 'r')
            base = comp(base, L, p * q, 5 * (1 - p))
        if q > 0:
            L = Layer(); p = eout(prog(t, 26.95, 27.6)); L.d.rectangle((M, 1728, M + (W - 2 * M) * p, 1729), fill=GOLD + (120,)); base = comp(base, L, q, 0, 0)
    base = footnote(base, t, 25.9, 28.6, 'Unit sizes (total GSA) as published by Modon. Subject to change.')
    # S6 location – travel-time timeline
    if 28.6 < t < 31.9:
        q = 1 - ease(prog(t, 31.2, 31.65))
        base = text_block(base, t, 28.75, 31.2, [
            (0.0, lambda d, r: label(d, M, 300 + r, 'FROM ALMARKAZ ADGM', 25, LG, 9)),
            (0.12, lambda d, r: tracked(d, (M, 345 + r), 'At the heart', font('serif_light', 96), IVORY)),
            (0.25, lambda d, r: tracked(d, (M, 450 + r), 'of Abu Dhabi.', font('serif_it', 96), IVORY)),
        ])
        X = M + 14; y0 = 720; step = 205
        L = Layer(); a = eout(prog(t, 28.9, 30.3)); L.d.rectangle((X - 1, y0, X + 1, y0 + (len(TRAVEL) - 1) * step * a), fill=GOLD + (150,))
        base = comp(base, L, q, 0, 0)
        for k, (mins, place) in enumerate(TRAVEL):
            t0 = 28.95 + k * 0.26; p = eout(prog(t, t0, t0 + 0.6))
            if p <= 0: continue
            y = y0 + k * step; L = Layer(); d = L.d
            d.ellipse((X - 11, y - 11, X + 11, y + 11), fill=GOLD + (255,)); d.ellipse((X - 4, y - 4, X + 4, y + 4), fill=DARK + (255,))
            dx = (1 - p) * 40
            nw = tracked(d, (X + 58 + dx, y - 86), mins, font('serif_light', 128), IVORY)
            label(d, X + 58 + nw + 16 + dx, y - 4, 'MIN', 22, LG, 5)
            tracked(d, (X + 58 + nw + 110 + dx, y - 26), place, font('serif_it', 54), IVORY)
            base = comp(base, L, p * q, 6 * (1 - p))
    base = footnote(base, t, 28.9, 31.6, 'Indicative travel times from AlMarkaz ADGM, as published by Modon.')
    # S7 final
    base = text_block(base, t, 31.85, 33.35, [
        (0.0, lambda d, r: tracked(d, (W / 2, 1210 + r), 'SEED', font('serif', 170), IVORY, 26, 'c')),
        (0.12, lambda d, r: tracked(d, (W / 2, 1380 + r), 'RESIDENCES', font('serif_light', 76), IVORY, 22, 'c')),
        (0.45, lambda d, r: rule(d, W / 2 - 60, 1505 + r, 120)),
        (0.6, lambda d, r: tracked(d, (W / 2, 1540 + r), 'Where Ambition', font('serif_it', 74), IVORY, 0, 'c')),
        (0.75, lambda d, r: tracked(d, (W / 2, 1620 + r), 'Inspires Living.', font('serif_it', 74), IVORY, 0, 'c')),
    ], rise=30, blur_in=12)
    # end card branding
    if t > 33.4:
        p = eout(prog(t, 33.5, 34.15))
        L = Layer(); d = L.d
        tracked(d, (W / 2, 700), 'Yazan', font('serif', 150), IVORY, 14, 'c')
        tracked(d, (W / 2, 875), 'ALJALAMNEH', font('sans_light', 46), GOLD, 24, 'c')
        rule(d, W / 2 - 70, 975, 140)
        for k, line in enumerate(['ABU DHABI REAL ESTATE', 'INVESTMENT OPPORTUNITIES', 'OFF-PLAN PROPERTIES']):
            label(d, W / 2, 1025 + k * 50, line, 24, IVORY, 8, 'c')
        label(d, W / 2, 1235, 'CALL  ·  WHATSAPP', 22, LG, 8, 'c')
        tracked(d, (W / 2, 1270), '050 500 4472', font('serif', 88), IVORY, 6, 'c')
        tracked(d, (W / 2, 1760), 'Seed Residences by Modon · Visuals: official Modon brochure renders, motion-enhanced. Artist’s impressions.', font('sans', 18), TAUPE, 0, 'c')
        base = comp(base, L, p, 10 * (1 - p))
    return base

def frame(t):
    pic, i = picture(t)
    dark = EDL[i][4].get('dark', 0.0)
    if i + 1 < len(EDL) and t > EDL[i][1] - XF:
        dark += (EDL[i + 1][4].get('dark', 0.0) - dark) * ease((t - (EDL[i][1] - XF)) / XF)
    img = grade(pic, t, dark=dark)
    if t < 4.0: img = grad(img, bottom=0.95 * ease(prog(t, 0.1, 0.8)), top=0.5, hb=1000)
    elif t < 9.0: img = grad(img, bottom=0.95 * ease(prog(t, 4.2, 5.0)), top=0.5, hb=1050)
    elif t < 12.3: img = grad(img, bottom=0.9, top=0.5, hb=1000)
    elif t < 16.0: img = grad(img, bottom=0.6, top=0.9, ht=800)
    elif t < 25.6: img = grad(img, bottom=0.85, top=0.5, hb=900)
    elif t < 28.6: img = grad(img, bottom=0.97, top=0.5, hb=1250)
    elif t < 31.6: img = grad(img, bottom=0.7, top=0.9, ht=900)
    else:
        img = grad(img, bottom=0.95, top=0.45, hb=1050)
        if t > 33.2: img = img * (1 - 0.55 * ease(prog(t, 33.2, 34.0))) + np.array(DARK) * 0.55 * ease(prog(t, 33.2, 34.0))
    if t < 0.6: img = img * ease(t / 0.6)
    for c in (4.0, 9.0, 16.0, 31.6): img = flare(img, t, c)
    img = typography(img, t)
    img = img * (1 - ease(prog(t, 34.55, 35.0)))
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
