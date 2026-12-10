import sys, subprocess, math, functools
import numpy as np, cv2
sys.path.insert(0, '/tmp/claude-0/s/488528419612')
import tower
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 25
DUR = 30.0
NF = int(DUR * FPS)
UP = '/root/.claude/uploads/eb19b473-476c-520d-885f-0094eaa15758/'
SP = '/tmp/claude-0/s/488528419612/scratchpad/'
FD = SP + 'fonts/'
GOLD = (226, 194, 144)
CREAM = (250, 246, 238)

CL = {
    'pool': '6ee8f0a1-hf_20261210_070907_59456902-bde6-4e09-8998-45c23de5e673.mp4',
    'yacht': '52a6d4b0-Shot2_Yacht_Cruising.mp4',
    'aerial': '83fdcfc0-hf_20261210_061651_15728b1d-4635-4ce1-9255-f72037b6225f.mp4',
    'skyline': '3ccb8ca8-hf_20261210_061602_32e90981-688f-4139-8eb5-1a5816babe6d.mp4',
    'living': 'ff9bd43b-hf_20261210_064021_decacc2d-caed-4785-83f5-c547a27ff3f8.mp4',
    'bedroom': '941b34d6-hf_20261210_065948_380df9fc-a943-4ae4-a6d1-b5eebe9390da.mp4',
    'balcony': 'd6393e00-hf_20261210_061821_c5e90c9f-f285-47d4-ac80-3bf67bb19b0e.mp4',
    'promenade': '7769a8be-hf_20261210_061738_e30b8de7-cad7-4d1c-833a-67f12d164e03.mp4',
}
# (clip, out_start, out_end, src_in, src_out, transition_in)
SEGS = [
    ('pool', 0.0, 3.5, 0.0, 3.6, None),
    ('yacht', 3.5, 6.5, 0.3, 3.8, 'zoom'),
    ('aerial', 6.5, 10.0, 0.4, 4.2, 'zoom'),
    ('tower', 10.0, 13.0, 0.0, 0.0, 'whip'),
    ('living', 13.0, 17.0, 0.4, 5.1, 'zoom'),
    ('bedroom', 17.0, 21.0, 0.3, 5.1, 'whip'),
    ('balcony', 21.0, 24.5, 0.2, 4.2, 'zoom'),
    ('promenade', 24.5, 27.5, 0.6, 4.2, 'whip'),
    ('pool', 27.5, 30.0, 2.6, 5.15, 'zoom'),
]
CUTS = [s[1] for s in SEGS[1:]]

# ------------------------------------------------------------ easing
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def prog(t, t0, d): return clamp((t - t0) / d)
def eo3(x): return 1 - (1 - x) ** 3
def eo5(x): return 1 - (1 - x) ** 5
def eexpo(x): return 1 if x >= 1 else 1 - 2 ** (-10 * x)
def eback(x, s=1.6): x -= 1; return 1 + x * x * ((s + 1) * x + s)
def eio(x): return x * x * (3 - 2 * x)
def window(t, a, b, fi=0.35, fo=0.3):
    """alpha that fades in at a and out at b"""
    return clamp((t - a) / fi) * clamp((b - t) / fo)

# ------------------------------------------------------------ fonts / sprites
@functools.lru_cache(None)
def font(name, size, wght=400, opsz=None):
    f = ImageFont.truetype(FD + name, size)
    ax = [wght] + ([opsz] if opsz is not None else [])
    try: f.set_variation_by_axes(ax)
    except Exception: pass
    return f

@functools.lru_cache(512)
def sprite(text, fname, size, wght=400, color=CREAM, track=0.0, opsz=None, shadow=0.55, glow=0):
    """premultiplied float32 RGBA sprite, returns (img, w_text) with padding P"""
    f = font(fname, size, wght, opsz)
    P = int(size * 0.6) + 20
    trk = track * size
    if trk == 0:
        bb = f.getbbox(text); tw = bb[2]
        xs = None
    else:
        xs = []; x = 0
        for ch in text:
            xs.append(x); x += f.getlength(ch) + trk
        tw = x - trk
    asc, desc = f.getmetrics()
    th = asc + desc
    img = Image.new('L', (int(tw) + 2 * P, th + 2 * P), 0)
    d = ImageDraw.Draw(img)
    if xs is None: d.text((P, P), text, font=f, fill=255)
    else:
        for ch, x in zip(text, xs): d.text((P + x, P), ch, font=f, fill=255)
    a = np.asarray(img, np.float32) / 255.0
    rgb = np.array(color, np.float32) / 255.0
    out = np.zeros(a.shape + (4,), np.float32)
    if shadow:
        sh = cv2.GaussianBlur(a, (0, 0), size * 0.09 + 2)
        sh = np.roll(sh, int(size * 0.04) + 1, axis=0) * shadow
        out[..., 3] = sh
    if glow:
        g = cv2.GaussianBlur(a, (0, 0), size * 0.25) * glow
        out[..., :3] += g[..., None] * rgb; out[..., 3] = np.maximum(out[..., 3], g)
    # text over shadow (premultiplied over)
    out[..., :3] = a[..., None] * rgb + out[..., :3] * (1 - a[..., None])
    out[..., 3] = a + out[..., 3] * (1 - a)
    return out, tw, th, P

def blit(fr, spr, x, y, alpha=1.0, scale=1.0, blur=0.0, anchor='c'):
    """x,y = anchor position of the text box (not padding)"""
    if alpha <= 0.003: return
    img, tw, th, P = spr
    if scale != 1.0:
        img = cv2.resize(img, None, fx=scale, fy=scale, interpolation=cv2.INTER_LINEAR)
        tw, th, P = tw * scale, th * scale, P * scale
    if blur > 0.3:
        img = cv2.GaussianBlur(img, (0, 0), blur)
    if anchor == 'c': ox, oy = x - tw / 2 - P, y - th / 2 - P
    elif anchor == 'l': ox, oy = x - P, y - th / 2 - P
    else: ox, oy = x - tw - P, y - th / 2 - P
    ox, oy = int(round(ox)), int(round(oy))
    h, w = img.shape[:2]
    x0, y0, x1, y1 = max(0, ox), max(0, oy), min(W, ox + w), min(H, oy + h)
    if x1 <= x0 or y1 <= y0: return
    s = img[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
    r = fr[y0:y1, x0:x1]
    a = s[..., 3:4] * alpha
    r *= (1 - a); r += s[..., :3] * alpha

def text_anim(fr, t, t0, text, fname, size, x, y, wght=400, color=CREAM, track=0.0,
              mode='rise', dur=0.7, stagger=0.0, out=None, opsz=None, anchor='c', glow=0, rise=40):
    """Animated text. mode: rise | letters | blur | scale"""
    if t < t0: return
    a_out = 1.0
    if out is not None: a_out = clamp((out - t) / 0.3)
    if a_out <= 0: return
    if mode == 'letters':
        spr_full = sprite(text, fname, size, wght, color, track, opsz, 0.55, glow)
        tw = spr_full[1]
        f = font(fname, size, wght, opsz); trk = track * size
        left = x - tw / 2 if anchor == 'c' else (x if anchor == 'l' else x - tw)
        cx = left
        for i, ch in enumerate(text):
            adv = f.getlength(ch) + trk
            if ch != ' ':
                p = prog(t, t0 + i * stagger, dur)
                if p > 0:
                    e = eo5(p)
                    sp = sprite(ch, fname, size, wght, color, 0.0, opsz, 0.55, glow)
                    blit(fr, sp, cx, y + (1 - e) * rise, alpha=clamp(p * 1.8) * a_out,
                         blur=(1 - e) * 10, anchor='l')
            cx += adv
        return
    spr = sprite(text, fname, size, wght, color, track, opsz, 0.55, glow)
    p = prog(t, t0, dur); e = eo5(p)
    if mode == 'rise':
        blit(fr, spr, x, y + (1 - e) * rise, alpha=clamp(p * 1.6) * a_out, blur=(1 - e) * 8, anchor=anchor)
    elif mode == 'blur':
        blit(fr, spr, x, y, alpha=clamp(p * 1.3) * a_out, blur=(1 - e) * 22, scale=1 + 0.08 * (1 - e), anchor=anchor)
    elif mode == 'scale':
        blit(fr, spr, x, y, alpha=clamp(p * 2) * a_out, scale=0.6 + 0.4 * eback(p), anchor=anchor)

def hline(fr, t, t0, cx, y, length, dur=0.6, color=GOLD, th=2, alpha=1.0, out=None, anchor='c'):
    if t < t0: return
    p = eexpo(prog(t, t0, dur))
    a = alpha * (clamp((out - t) / 0.3) if out is not None else 1)
    L = length * p
    x0 = cx - L / 2 if anchor == 'c' else cx
    x0i, x1i = int(x0), int(x0 + L)
    if x1i <= x0i or a <= 0: return
    c = np.array(color, np.float32) / 255
    seg = fr[int(y):int(y) + th, max(0, x0i):min(W, x1i)]
    seg *= (1 - a); seg += c * a

def scrim(fr, y0, y1, strength, top=True):
    """dark gradient band for readability; top=True darkest at y0"""
    if strength <= 0: return
    n = y1 - y0
    g = np.linspace(1, 0, n, dtype=np.float32) if top else np.linspace(0, 1, n, dtype=np.float32)
    g = (g ** 1.6 * strength)[:, None, None]
    fr[y0:y1] *= (1 - g)

def radial_scrim(fr, cx, cy, rx, ry, strength):
    if strength <= 0: return
    m = radial_cache(cx, cy, rx, ry)
    fr *= (1 - m * strength)[..., None]

@functools.lru_cache(16)
def radial_cache(cx, cy, rx, ry):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
    return np.clip(1 - d, 0, 1) ** 1.5

@functools.lru_cache(32)
def rrect_mask(w, h, r):
    s = 4
    m = Image.new('L', (w * s, h * s), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w * s - 1, h * s - 1], r * s, fill=255)
    inner = Image.new('L', (w * s, h * s), 0)
    ImageDraw.Draw(inner).rounded_rectangle([3 * s, 3 * s, w * s - 1 - 3 * s, h * s - 1 - 3 * s], max(1, (r - 3)) * s, fill=255)
    m = np.asarray(m.resize((w, h), Image.LANCZOS), np.float32) / 255
    inner = np.asarray(inner.resize((w, h), Image.LANCZOS), np.float32) / 255
    return m, np.clip(m - inner, 0, 1)

def glass(fr, x, y, w, h, alpha, r=30, dark=0.42, border=GOLD, tint=(0.02, 0.025, 0.035)):
    if alpha <= 0.003: return
    x, y = int(x), int(y)
    pad = 60
    X0, Y0, X1, Y1 = max(0, x - pad), max(0, y - pad), min(W, x + w + pad), min(H, y + h + pad)
    reg = cv2.GaussianBlur(fr[Y0:Y1, X0:X1], (0, 0), 22)
    ox, oy = x - X0, y - Y0
    m, edge = rrect_mask(w, h, r)
    xa, ya, xb, yb = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if xb <= xa or yb <= ya: return
    mm = m[ya - y:yb - y, xa - x:xb - x][..., None] * alpha
    ee = edge[ya - y:yb - y, xa - x:xb - x][..., None] * alpha
    b = reg[ya - Y0:yb - Y0, xa - X0:xb - X0] * dark + np.array(tint, np.float32)
    # subtle top sheen
    sheen = np.linspace(0.07, 0.0, yb - ya, dtype=np.float32)[:, None, None]
    b = b + sheen
    tgt = fr[ya:yb, xa:xb]
    tgt *= (1 - mm); tgt += b * mm
    c = np.array(border, np.float32) / 255
    tgt *= (1 - ee * 0.7); tgt += c * ee * 0.7

# ------------------------------------------------------------ look
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.30 * np.clip(((xx - W / 2) / (W * 0.78)) ** 2 + ((yy - H / 2) / (H * 0.70)) ** 2, 0, 1.4) ** 1.3)[..., None].astype(np.float32)
_rng = np.random.default_rng(3)
GRAIN = [_rng.standard_normal((H, W)).astype(np.float16) for _ in range(4)]

def grade(f, interior=False):
    l = (0.2126 * f[..., 0] + 0.7152 * f[..., 1] + 0.0722 * f[..., 2])[..., None]
    # vibrance: boost muted colours more than saturated ones (blue sky/sea pop, skin safe)
    sat = f.max(-1, keepdims=True) - f.min(-1, keepdims=True)
    f = l + (f - l) * (1.0 + 0.22 * (1 - np.clip(sat * 2.5, 0, 1)))
    f = np.clip(f, 0, 1)
    # gentle contrast, true blacks, protected whites
    k = 0.10 if interior else 0.16
    f = f * (1 - k) + (f * f * (3 - 2 * f)) * k
    if not interior:
        sh = (1 - l) ** 3; hi = l ** 3 * (1 - l) * 4
        f = f + sh * np.array([-0.010, 0.002, 0.014], np.float32) + hi * np.array([0.022, 0.010, -0.014], np.float32)
    return f

def sharpen(f, amt=0.45, sigma=1.1):
    b = cv2.GaussianBlur(f, (0, 0), sigma)
    return f + (f - b) * amt

def leak(fr, t, t0, dur=0.9, side=1):
    p = (t - t0) / dur
    if p < 0 or p > 1: return
    a = math.sin(math.pi * p) ** 1.5
    cx = W * (0.5 + side * (0.9 - 1.8 * p)); cy = H * 0.35
    m = np.exp(-(((xx - cx) / (W * 0.55)) ** 2 + ((yy - cy) / (H * 0.45)) ** 2))[..., None]
    col = np.array([1.0, 0.55, 0.22], np.float32)
    fr += m * col * 0.55 * a

def zoom_blur(img, amt, n=6):
    if amt < 0.004: return img
    acc = np.zeros_like(img)
    for i in range(n):
        s = 1 + amt * i / (n - 1)
        M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, s)
        acc += cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return acc / n

# ------------------------------------------------------------ video source
_cache = {}
def frames(name):
    if name not in _cache:
        _cache.clear()
        cmd = ['ffmpeg', '-v', 'error', '-i', UP + CL[name], '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
        raw = subprocess.run(cmd, capture_output=True, check=True).stdout
        fps = 24 if name == 'yacht' else 25
        _cache[name] = (np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3), fps)
    return _cache[name]

def src_time(seg, tl):
    clip, a, b, si, so, _ = seg
    D = b - a
    amp, tau = 1.5, 0.14
    has_in = seg is not SEGS[0]
    has_out = seg is not SEGS[-1]
    def integ(x):
        v = x
        if has_in: v += amp * tau * (1 - math.exp(-x / tau))
        if has_out: v += amp * tau * (math.exp(-(D - x) / tau) - math.exp(-D / tau))
        return v
    total = integ(D)
    k = min(1.0, (so - si) / total)
    return si + integ(tl) * k

# ------------------------------------------------------------ per-segment overlays
def fmt_price(v): return f'{v:.2f}M'

def overlay(fr, t, si):
    S = SEGS[si]; tl = t - S[1]
    if si == 0:  # HOOK
        scrim(fr, 0, 1150, 0.55 * clamp(t / 0.4))
        text_anim(fr, t, 0.10, 'ABU DHABI  ·  AL REEM ISLAND', 'Montserrat.ttf', 30, W / 2, 330, 500, GOLD, 0.32, 'blur', 0.8)
        text_anim(fr, t, 0.35, 'WHAT IF YOUR', 'Montserrat.ttf', 44, W / 2, 470, 300, CREAM, 0.38, 'letters', 0.6, 0.03)
        text_anim(fr, t, 0.75, 'home', 'BodoniModa-Italic.ttf', 190, W / 2, 610, 400, CREAM, 0.0, 'blur', 0.9, opsz=96)
        text_anim(fr, t, 1.35, 'HAD ITS OWN', 'Montserrat.ttf', 44, W / 2, 770, 300, CREAM, 0.38, 'letters', 0.6, 0.03)
        text_anim(fr, t, 1.75, 'beach?', 'BodoniModa-Italic.ttf', 210, W / 2, 925, 500, GOLD, 0.0, 'blur', 0.9, opsz=96, glow=0.35)
        hline(fr, t, 2.3, W / 2, 1065, 160, 0.7)
    elif si == 1:  # TITLE
        scrim(fr, 0, 1000, 0.5)
        radial_scrim(fr, W // 2, 560, 620, 330, 0.35)
        text_anim(fr, t, 3.55, 'INTRODUCING', 'Montserrat.ttf', 30, W / 2, 380, 500, GOLD, 0.6, 'blur', 0.7)
        # title letters with tracking that settles
        tr = 0.20 - 0.09 * eo3(prog(t, 3.5, 2.6))
        text_anim(fr, t, 3.6, 'MARSA', 'BodoniModa.ttf', 168, W / 2, 520, 500, CREAM, tr, 'letters', 0.8, 0.07, opsz=96, rise=70)
        text_anim(fr, t, 3.95, 'VIEW', 'BodoniModa.ttf', 168, W / 2, 690, 500, CREAM, tr, 'letters', 0.8, 0.07, opsz=96, rise=70)
        hline(fr, t, 4.5, W / 2, 800, 420, 0.8)
        text_anim(fr, t, 4.75, 'MAKERS DISTRICT  ·  AL REEM ISLAND', 'Montserrat.ttf', 28, W / 2, 850, 500, CREAM, 0.3, 'rise', 0.7)
    elif si == 2:  # PRIVATE BEACH
        scrim(fr, 0, 1000, 0.70 * clamp(tl / 0.3))
        radial_scrim(fr, W // 2, 500, 640, 300, 0.45 * clamp(tl / 0.3))
        text_anim(fr, t, 6.65, 'PRIVATE', 'Montserrat.ttf', 34, W / 2, 300, 600, GOLD, 0.7, 'letters', 0.6, 0.035)
        text_anim(fr, t, 6.85, 'Beach Access', 'PlayfairDisplay-Italic.ttf', 128, W / 2, 420, 500, CREAM, 0.0, 'blur', 0.9)
        hline(fr, t, 7.4, W / 2, 530, 120, 0.6)
        text_anim(fr, t, 7.6, 'in one of Abu Dhabi’s', 'PlayfairDisplay.ttf', 44, W / 2, 600, 400, CREAM, 0.0, 'rise', 0.7)
        text_anim(fr, t, 7.8, 'most vibrant destinations', 'PlayfairDisplay.ttf', 44, W / 2, 662, 400, CREAM, 0.0, 'rise', 0.7)
    elif si == 3:  # 242 RESIDENCES
        scrim(fr, 1330, H, 0.45, top=False)
        radial_scrim(fr, W // 2, 1530, 620, 260, 0.45)
        n = int(round(242 * eo3(prog(t, 10.1, 1.5))))
        text_anim(fr, t, 10.1, f'{n}', 'PlayfairDisplay.ttf', 170, W / 2, 1425, 500, CREAM, 0.0, 'blur', 0.5, glow=0.25)
        text_anim(fr, t, 10.4, 'EXCLUSIVE RESIDENCES', 'Montserrat.ttf', 32, W / 2, 1540, 600, GOLD, 0.45, 'letters', 0.5, 0.02)
        hline(fr, t, 10.9, W / 2, 1582, 360, 0.7, color=CREAM, th=1, alpha=0.6)
        text_anim(fr, t, 11.1, '1  ·  2  ·  3  ·  4   BEDROOMS', 'Montserrat.ttf', 28, W / 2, 1622, 500, CREAM, 0.25, 'rise', 0.6)
        text_anim(fr, t, 11.4, 'Kitchen appliances included', 'PlayfairDisplay-Italic.ttf', 38, W / 2, 1678, 400, CREAM, 0.0, 'rise', 0.6)
    elif si in (4, 5):  # PRICE CARDS — compact, low in frame, room & view stay clean
        cards = [('1 BEDROOM', 1.75, '71', None), ('2 BEDROOM + MAID', 2.73, '133', None)] if si == 4 else \
                [('3 BEDROOM + MAID', 4.49, '188', None), ('4 BEDROOM + MAID', 5.66, '244', 'ONLY 3 UNITS')]
        room = 'Panoramic city & water views' if si == 4 else 'Wake up to the sea'
        # 1) a clean beat to admire the room: only a tiny label at the top
        if si == 4:   # bright ceiling -> elegant charcoal type
            text_anim(fr, t, S[1] + 0.25, 'LIVING', 'Montserrat.ttf', 26, W / 2, 250, 600, (150, 112, 62), 0.6, 'blur', 0.8, out=S[1] + 1.6)
            text_anim(fr, t, S[1] + 0.35, room, 'PlayfairDisplay-Italic.ttf', 58, W / 2, 320, 400, (44, 36, 28), 0.0, 'blur', 0.8, out=S[1] + 1.6)
        else:
            text_anim(fr, t, S[1] + 0.25, 'MASTER SUITE', 'Montserrat.ttf', 26, W / 2, 250, 700, (120, 88, 46), 0.6, 'blur', 0.8, out=S[1] + 1.6)
            text_anim(fr, t, S[1] + 0.35, room, 'PlayfairDisplay-Italic.ttf', 62, W / 2, 322, 500, (34, 28, 22), 0.0, 'blur', 0.8, out=S[1] + 1.6)
        # 2) compact cards along the lower third
        scrim(fr, 1000, H, 0.45 * clamp((tl - 1.2) / 0.5), top=False)
        text_anim(fr, t, S[1] + 1.25, 'STARTING FROM', 'Montserrat.ttf', 28, W / 2, 1140, 600, CREAM, 0.5, 'blur', 0.6, out=S[2] - 0.05)
        cw, ch = 900, 170
        for i, (name, price, size, badge) in enumerate(cards):
            t0 = S[1] + 1.35 + i * 0.35
            p = prog(t, t0, 0.8); e = eexpo(p)
            if p <= 0: continue
            out = S[2] - 0.05
            a = clamp(p * 2.5) * clamp((out - t) / 0.25)
            x = (W - cw) / 2
            y = 1200 + i * (ch + 26) + (1 - e) * 90
            glass(fr, x, y, cw, ch, a, r=26, dark=0.50)
            tp = t - t0
            blit(fr, sprite(name, 'Montserrat.ttf', 28, 600, GOLD, 0.2), x + 50, y + 58, a, anchor='l')
            blit(fr, sprite(f'from {size} sqm', 'PlayfairDisplay-Italic.ttf', 36, 400, CREAM), x + 50, y + 116, a, anchor='l')
            v = price * eo3(clamp(tp / 1.0))
            blit(fr, sprite(fmt_price(v), 'PlayfairDisplay.ttf', 92, 500, CREAM, 0.0), x + cw - 48, y + ch / 2 + 4, a, anchor='r')
            pw = sprite(fmt_price(price), 'PlayfairDisplay.ttf', 92, 500, CREAM, 0.0)[1]
            blit(fr, sprite('AED', 'Montserrat.ttf', 26, 500, CREAM, 0.15), x + cw - 48 - pw - 18, y + ch / 2 + 12, a, anchor='r')
            if badge:
                bp_ = prog(t, t0 + 0.9, 0.5)
                if bp_ > 0:
                    pulse = 1 + 0.04 * math.sin((t - t0) * 9)
                    bx, by = int(x + 50), int(y - 30)
                    s_ = 0.6 + 0.4 * eback(bp_)
                    glass(fr, bx, by, 220, 54, a * clamp(bp_ * 2), r=27, dark=0.0, tint=(0.70, 0.56, 0.36), border=CREAM)
                    blit(fr, sprite(badge, 'Montserrat.ttf', 22, 700, (30, 24, 16), 0.18, None, 0.0), bx + 110, by + 27, a * clamp(bp_ * 2), scale=s_ * pulse)
    elif si == 6:  # AMENITIES
        scrim(fr, 0, 1050, 0.68)
        text_anim(fr, t, 21.1, 'AMENITIES', 'Montserrat.ttf', 32, 110, 300, 600, GOLD, 0.6, 'blur', 0.6, anchor='l')
        text_anim(fr, t, 21.2, 'Resort living, every day', 'PlayfairDisplay-Italic.ttf', 62, 110, 380, 400, CREAM, 0.0, 'rise', 0.7, anchor='l')
        hline(fr, t, 21.45, 110, 445, 140, 0.6, anchor='l')
        items = ['Private Beach Access', 'Adults & Kids Pools', 'Indoor & Outdoor Gym', 'Multipurpose Room']
        for i, it in enumerate(items):
            t0 = 21.6 + i * 0.32
            p = prog(t, t0, 0.6); e = eo5(p)
            if p <= 0: continue
            y = 530 + i * 92
            x = 110 + (1 - e) * -60
            # gold diamond bullet
            d = 9 * eback(clamp(p * 1.5))
            if d > 0.5:
                pts = np.array([[x + 14, y - d], [x + 14 + d, y], [x + 14, y + d], [x + 14 - d, y]], np.int32)
                m = np.zeros((H, W), np.uint8)
                cv2.fillConvexPoly(m, pts, 255, cv2.LINE_AA)
                mm = (m.astype(np.float32) / 255)[..., None] * clamp(p * 2)
                fr *= (1 - mm); fr += mm * (np.array(GOLD, np.float32) / 255)
            blit(fr, sprite(it, 'Montserrat.ttf', 42, 400, CREAM, 0.04), x + 50, y, clamp(p * 1.8), blur=(1 - e) * 6, anchor='l')
    elif si == 7:  # PAYMENT
        scrim(fr, 0, 1100, 0.6)
        text_anim(fr, t, 24.6, 'ONLY', 'Montserrat.ttf', 32, W / 2, 290, 600, GOLD, 0.6, 'blur', 0.5)
        n = int(round(10 * eo3(prog(t, 24.65, 0.9))))
        text_anim(fr, t, 24.65, f'{n}%', 'PlayfairDisplay.ttf', 220, W / 2, 430, 500, CREAM, 0.0, 'scale', 0.6, glow=0.25)
        text_anim(fr, t, 24.9, 'DOWN PAYMENT', 'Montserrat.ttf', 36, W / 2, 590, 600, CREAM, 0.45, 'letters', 0.5, 0.02)
        hline(fr, t, 25.2, W / 2, 650, 520, 0.7, color=GOLD, th=2)
        # two stat columns
        for j, (big, small) in enumerate([('40/60', 'PAYMENT PLAN'), ('Q1 2030', 'HANDOVER')]):
            cx = W / 2 + (-1 if j == 0 else 1) * 220
            t0 = 25.4 + j * 0.25
            text_anim(fr, t, t0, big, 'PlayfairDisplay.ttf', 84, cx, 750, 500, CREAM, 0.0, 'rise', 0.6)
            text_anim(fr, t, t0 + 0.12, small, 'Montserrat.ttf', 26, cx, 830, 500, GOLD, 0.4, 'rise', 0.6)
        # divider
        if t > 25.5:
            p = eexpo(prog(t, 25.5, 0.6)); h = int(120 * p)
            fr[730 - h // 2 + 40 - 30:730 + h // 2 + 40 - 30, W // 2:W // 2 + 2] = fr[730 - h // 2 + 10:730 + h // 2 + 10, W // 2:W // 2 + 2] * 0.2 + np.array(GOLD, np.float32) / 255 * 0.8
    elif si == 8:  # END CARD
        pass

def endcard(fr, t):
    tl = t - 27.5
    # blur + darken background progressively
    k = eo3(clamp(tl / 0.6))
    if k > 0:
        b = cv2.GaussianBlur(fr, (0, 0), 3 + 20 * k)
        fr[:] = fr * (1 - k) + b * k * 1.0
        fr *= (1 - 0.5 * k)
    text_anim(fr, t, 27.6, 'MARSA', 'BodoniModa.ttf', 150, W / 2, 560, 500, CREAM, 0.18, 'letters', 0.7, 0.05, opsz=96, rise=50)
    text_anim(fr, t, 27.8, 'VIEW', 'BodoniModa.ttf', 150, W / 2, 715, 500, CREAM, 0.18, 'letters', 0.7, 0.05, opsz=96, rise=50)
    hline(fr, t, 28.1, W / 2, 815, 360, 0.7)
    text_anim(fr, t, 28.2, 'BULK DEALS AVAILABLE', 'Montserrat.ttf', 34, W / 2, 880, 600, GOLD, 0.4, 'rise', 0.6)
    text_anim(fr, t, 28.35, 'Full floor  ·  approx. 9 units', 'PlayfairDisplay-Italic.ttf', 46, W / 2, 945, 400, CREAM, 0.0, 'rise', 0.6)
    # CTA button
    p = prog(t, 28.6, 0.6)
    if p > 0:
        e = eback(p, 1.3); bw, bh = int(640 * (0.85 + 0.15 * e)), 104
        bx, by = (W - bw) // 2, 1080
        pulse = 0.5 + 0.5 * math.sin((t - 28.6) * 6)
        glass(fr, bx, by, bw, bh, clamp(p * 2), r=52, dark=0.0, tint=(0.80 + 0.04 * pulse, 0.65 + 0.03 * pulse, 0.42), border=CREAM)
        blit(fr, sprite('CONTACT ME FOR DETAILS', 'Montserrat.ttf', 32, 700, (28, 22, 14), 0.16, None, 0.0), W / 2, by + bh / 2, clamp(p * 2))
    text_anim(fr, t, 28.9, 'MAKERS DISTRICT  ·  AL REEM ISLAND  ·  ABU DHABI', 'Montserrat.ttf', 22, W / 2, 1250, 500, CREAM, 0.25, 'rise', 0.6)
    text_anim(fr, t, 29.05, 'Handover Q1 2030  ·  10% Down Payment', 'PlayfairDisplay-Italic.ttf', 36, W / 2, 1305, 400, CREAM, 0.0, 'rise', 0.6)

# ------------------------------------------------------------ render
def render_frame(i):
    t = i / FPS
    si = max(k for k, s in enumerate(SEGS) if s[1] <= t + 1e-6)
    S = SEGS[si]; tl = t - S[1]; D = S[2] - S[1]
    if S[0] == 'tower':
        f = tower.plate(t * 1.3)
        # light sweep gliding across the glass facade
        pos = -600 + 2600 * eio(clamp((tl - 0.3) / 2.2))
        band = np.exp(-(((xx * 0.55 + yy * 0.45) - pos) / 70) ** 2)
        band[tower.TOP_H:] = 0
        lum = f.mean(-1)
        f = f + (band * lum * 0.35)[..., None]
    else:
        arr, sfps = frames(S[0])
        st = src_time(S, tl)
        fi = min(len(arr) - 1, int(round(st * sfps)))
        f = arr[fi].astype(np.float32) / 255.0
    interior = S[0] in ('living', 'bedroom')
    f = grade(f, interior)
    # camera: slow push + transitions
    scale = 1.0 + (0.035 if interior else 0.05) * eio(tl / D)
    shift_x = 0.0
    zb = 0.0; hb = 0
    TIN, TOUT = 0.28, 0.20
    if S[5] and tl < TIN:  # incoming
        p = tl / TIN
        if S[5] == 'zoom':
            scale *= 1 + 0.22 * (1 - eo3(p)); zb = 0.10 * (1 - p)
        else:
            shift_x = W * 0.35 * (1 - eo3(p)); hb = int(140 * (1 - p))
    nxt = SEGS[si + 1] if si + 1 < len(SEGS) else None
    if nxt and D - tl < TOUT:  # outgoing
        p = 1 - (D - tl) / TOUT
        if nxt[5] == 'zoom':
            scale *= 1 + 0.25 * p ** 2; zb = max(zb, 0.12 * p ** 2)
        else:
            shift_x = -W * 0.35 * p ** 2; hb = max(hb, int(140 * p ** 2))
    M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, scale)
    M[0, 2] += shift_x
    f = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    f = sharpen(f, 0.55 if interior else 0.45)
    if zb > 0: f = zoom_blur(f, zb)
    if hb > 2: f = cv2.blur(f, (hb | 1, 1))
    # overlays
    if si == 8: endcard(f, t)
    else: overlay(f, t, si)
    # flash at cuts
    for c in CUTS:
        d = abs(t - c)
        if d < 0.12: f += (1 - d / 0.12) ** 2 * 0.35
    leak(f, t, 3.25, 1.1, 1)
    leak(f, t, 16.7, 0.8, -1)
    leak(f, t, 27.2, 1.2, -1)
    f *= VIG
    f += GRAIN[i % 4][..., None].astype(np.float32) * 0.006
    # fade in / out
    f *= clamp(t / 0.25) * clamp((DUR - t) / 0.5)
    return (np.clip(f, 0, 1) * 255 + 0.5).astype(np.uint8)

if __name__ == '__main__':
    if sys.argv[1] == 'still':
        for ts in sys.argv[2:]:
            i = int(float(ts) * FPS)
            cv2.imwrite(SP + f'still_{ts}.jpg', cv2.cvtColor(render_frame(i), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 85])
        sys.exit()
    a, b, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '12', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(a, b):
        p.stdin.write(render_frame(i).tobytes())
    p.stdin.close(); p.wait()
