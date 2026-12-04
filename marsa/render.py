"""MARSA VIEWS — FOUR YEARS LATER. Deterministic compositor: every frame is a pure function of time.
Sources: owner-supplied scale-model videos (src/vidA.mp4) and official IMKAN renders (assets/*.jpg),
text and phone UI pre-rendered by Chromium (build/cards/*.png). Output: build/video.mp4 (no audio)."""
import cv2, numpy as np, json, subprocess, sys, math

W, H, FPS, DUR = 1080, 1920, 30, 35.0
R = '/home/user/yazan/marsa/'
rng = np.random.default_rng(7)

def img(n): return cv2.imread(R + 'assets/' + n).astype(np.float32)
def card(n):
    c = cv2.imread(R + 'build/cards/' + n + '.png', cv2.IMREAD_UNCHANGED).astype(np.float32)
    if c.shape[2] == 3: c = np.dstack([c, np.full(c.shape[:2], 255, np.float32)])
    return c
IM = {k: img(k + '.jpg') for k in ['skyline', 'promenade_day', 'promenade_night', 'waterfront_day', 'aerial_promenade', 'road_night']}
CARDS = {}
def C(n):
    if n not in CARDS: CARDS[n] = card(n)
    return CARDS[n]

# ---------- easing / helpers
def cl(x, a=0., b=1.): return max(a, min(b, x))
def ease(x): x = cl(x); return x * x * (3 - 2 * x)
def eio(x): x = cl(x); return 0.5 - 0.5 * math.cos(math.pi * x)
def win(t, a, b, fi=0.35, fo=0.35):
    """opacity envelope: fade in at a, out at b"""
    if t < a or t > b: return 0.
    return min(ease((t - a) / fi) if fi > 0 else 1., ease((b - t) / fo) if fo > 0 else 1.)
def lerp(a, b, x): return a + (b - a) * x

def kb(im, cx, cy, zoom, out=(W, H)):
    """Ken-Burns: show a 9:16 window of `im` centred at (cx,cy) (fractions); zoom=1 -> full height."""
    ih, iw = im.shape[:2]; ow, oh = out
    ch = ih / zoom; cw = ch * ow / oh
    if cw > iw: cw = iw; ch = cw * oh / ow
    x0 = cl(cx * iw - cw / 2, 0, iw - cw); y0 = cl(cy * ih - ch / 2, 0, ih - ch)
    s = ow / cw
    M = np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]])
    return cv2.warpAffine(im, M, out, flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)

def blurfill(fr, sigma=24, dark=0.55):
    sm = cv2.resize(fr, (W // 8, H // 8), interpolation=cv2.INTER_AREA)
    sm = cv2.GaussianBlur(sm, (0, 0), sigma / 8)
    return cv2.resize(sm, (W, H), interpolation=cv2.INTER_LINEAR) * dark

def over(dst, c, cx, cy, a=1., s=1., anchor='c'):
    """alpha-composite card c at centre (cx,cy) with opacity a, scale s"""
    if a <= 0.003: return
    if s != 1.: c = cv2.resize(c, None, fx=s, fy=s, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
    h, w = c.shape[:2]
    x0 = int(round(cx - w / 2)) if anchor == 'c' else int(round(cx - w)) if anchor == 'r' else int(round(cx))
    y0 = int(round(cy - h / 2))
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xa >= xb or ya >= yb: return
    sub = c[ya - y0:yb - y0, xa - x0:xb - x0]
    al = sub[:, :, 3:4] / 255. * a
    dst[ya:yb, xa:xb] = dst[ya:yb, xa:xb] * (1 - al) + sub[:, :, :3] * al

def text(dst, n, t, a, b, cy, cx=W / 2, rise=18, fi=0.4, fo=0.35, s=1., anchor='c'):
    o = win(t, a, b, fi, fo)
    if o > 0: over(dst, C(n), cx, cy + (1 - ease((t - a) / max(fi, 1e-3))) * rise, o, s, anchor)

def grade(fr, t):
    f = fr / 255.
    f = f * np.float32([0.985, 1.0, 1.03])          # BGR: gentle warm
    f = 0.5 + (f - 0.5) * 1.06                         # contrast
    f = np.clip(f, 0, 1)
    f = f * VIG[:, :, None]
    g = rng.normal(0, 0.012, (H // 2, W // 2)).astype(np.float32)
    f = f + cv2.resize(g, (W, H))[:, :, None]
    return np.clip(f * 255, 0, 255)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.32 * (((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.7)) ** 2)).clip(0.6, 1).astype(np.float32)

def sharpen(fr, amt=0.5):
    b = cv2.GaussianBlur(fr, (0, 0), 1.6)
    return np.clip(fr + (fr - b) * amt, 0, 255)

# ---------- source video (scale model)
class Vid:
    def __init__(s, path, a, b):
        cap = cv2.VideoCapture(path); s.fps = cap.get(cv2.CAP_PROP_FPS); cap.set(cv2.CAP_PROP_POS_MSEC, a * 1000)
        s.t, s.f = [], []
        while True:
            ok, f = cap.read()
            if not ok: break
            tt = cap.get(cv2.CAP_PROP_POS_MSEC) / 1000
            if tt > b: break
            s.t.append(tt); s.f.append(f)
        s.t = np.array(s.t)
    def at(s, tt):
        i = int(np.clip(np.searchsorted(s.t, tt), 0, len(s.t) - 1)); return s.f[i].astype(np.float32)
VA_over = Vid(R + 'src/vidA.mp4', 20.5, 25.6)    # district overview: towers, road loop, parks
VA_water = Vid(R + 'src/vidA.mp4', 6.25, 8.3)    # waterfront orbit around twisted towers
TRK = np.array(json.load(open(R + 'build/track_water.json')))

BAND_H = 882                                     # model footage band height in the reel
def band_geom(fw=832, fh=464, extra=1.0):
    s = BAND_H / fh * extra; return s, fw * s, fh * s
def band(fr, t_pan=0.5, extra=1.14, cy=H / 2):
    """place model frame as a full-width band (cropped L/R) over its own blurred fill"""
    s, bw, bh = band_geom(extra=extra)
    x0 = -(bw - W) * t_pan; y0 = cy + BAND_H / 2 - bh
    M = np.float32([[s, 0, x0], [0, s, y0]])
    fg = cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LANCZOS4, borderValue=0)
    fg = sharpen(fg, 0.45)
    msk = np.zeros((H, W), np.float32); msk[int(cy - BAND_H / 2):int(cy + BAND_H / 2)] = 1
    msk = cv2.GaussianBlur(msk, (0, 0), 6)[:, :, None]
    fill = blurfill(cv2.warpAffine(fr, np.float32([[H / 464 * 1.0, 0, -(832 * H / 464 - W) / 2], [0, H / 464, 0]]), (W, H)), 30, 0.42)
    return fg * msk + fill * (1 - msk), (s, x0, y0)

# ---------- phone
SCR = {k: C(k) for k in ['scr0', 'scr1', 'scr2']}
SCR_W = 700; SS = SCR_W / SCR['scr0'].shape[1]           # display scale of 2x screen PNG
SCR_H = SCR['scr0'].shape[0] * SS
TH = (220, 754, 1240, 698)                               # thumbnail rect in screen PNG px (2x)
BEZ = 26
PK = 0.9
def phone_layer(screen_rgb, scale, cx, cy, rot=0.):
    """returns (rgb, alpha) full-frame layer of a phone whose screen shows screen_rgb (2x PNG px)"""
    sh, sw = screen_rgb.shape[:2]
    pw, ph = sw + 2 * BEZ / SS, sh + 2 * BEZ / SS
    body = np.zeros((int(ph), int(pw), 3), np.float32) + np.float32([28, 26, 24])
    a = np.zeros((int(ph), int(pw)), np.float32)
    r = int(120)
    cv2.rectangle(a, (r, 0), (int(pw) - r, int(ph)), 1, -1); cv2.rectangle(a, (0, r), (int(pw), int(ph) - r), 1, -1)
    for (x, y) in [(r, r), (int(pw) - r, r), (r, int(ph) - r), (int(pw) - r, int(ph) - r)]: cv2.circle(a, (x, y), r, 1, -1)
    o = int(BEZ / SS); body[o:o + sh, o:o + sw] = screen_rgb
    # screen corner rounding + subtle rim highlight
    cv2.rectangle(body, (6, 6), (int(pw) - 6, int(ph) - 6), (90, 90, 92), 3)
    k = scale * SS
    M = cv2.getRotationMatrix2D((pw / 2, ph / 2), rot, k); M[0, 2] += cx - pw / 2; M[1, 2] += cy - ph / 2
    rgb = cv2.warpAffine(body, M, (W, H), flags=cv2.INTER_AREA if k < 0.7 else cv2.INTER_CUBIC)
    al = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR)[:, :, None]
    al = cv2.GaussianBlur(al, (0, 0), 0.8)[:, :, None] if al.ndim == 3 else al
    return rgb, al, M

def player_screen(t_vid):
    """2x-resolution screen showing the model video in a portrait player"""
    sh, sw = SCR['scr0'].shape[:2]
    s = np.zeros((sh, sw, 3), np.float32)
    fr = VA_over.at(t_vid)
    vw = sw; vh = int(vw * 464 / 832); y0 = (sh - vh) // 2
    s[y0:y0 + vh] = cv2.resize(fr, (vw, vh), interpolation=cv2.INTER_CUBIC)
    return s, y0, vh

# ---------- scenes
def S1(t):
    if t < 2.55:
        u = t / 2.55
        fr = kb(IM['aerial_promenade'], lerp(0.60, 0.66, eio(u)), lerp(0.52, 0.56, eio(u)), lerp(1.0, 1.13, eio(u)))
    else:
        fr = None
    if t > 2.25:
        u = (t - 2.25) / 3.0
        fr2 = kb(IM['waterfront_day'], lerp(0.60, 0.56, eio(u)), 0.5, lerp(1.04, 1.16, u))
        x = ease((t - 2.25) / 0.3)
        fr = fr2 if fr is None else fr * (1 - x) + fr2 * x
    fr = sharpen(fr, 0.3)
    fr *= ease(t / 0.45)                                   # fade from black
    return fr

def S2_bg(t):
    u = (t - 2.25) / 3.0
    return kb(IM['waterfront_day'], lerp(0.60, 0.56, eio(u)), 0.5, lerp(1.04, 1.16, u))

def phone_pose(t):
    """phone rises 4.4-5.0, handheld micro-motion"""
    rise = ease((t - 4.4) / 0.65)
    cy = lerp(H + 900, 1090, rise)
    cx = W / 2 + 6 * math.sin(t * 1.3)
    rot = lerp(-6, -1.2, rise) + 0.5 * math.sin(t * 0.9)
    cy += 4 * math.sin(t * 1.7)
    return cx, cy, rot

def S2(t, fr):
    bgk = ease((t - 4.4) / 0.6)
    bg = S2_bg(t)
    fr = bg * (1 - bgk) + blurfill(bg, 22, 0.5) * bgk
    scr = SCR['scr0'] if t < 5.2 else SCR['scr1'] if t < 6.7 else SCR['scr2']
    cx, cy, rot = phone_pose(t)
    rgb, al, M = phone_layer(scr[:, :, :3], PK, cx, cy, rot)
    return fr * (1 - al) + rgb * al

VSTART = 9.45                                             # video plays from here (vidA 20.7)
def vid_t(T): return 20.7 + max(0, T - VSTART)

def S3(t):
    bg = blurfill(S2_bg(t), 22, 0.5)
    cx, cy, rot = phone_pose(t)
    rot = lerp(rot, 0, ease((t - 9.3) / 0.5))
    if t < VSTART:
        scr = SCR['scr2'][:, :, :3].copy()
        # tap ripple on the thumbnail
        u = (t - 9.18) / 0.3
        if 0 < u < 1:
            tx, ty = TH[0] + TH[2] / 2, TH[1] + TH[3] / 2
            ov = scr.copy(); cv2.circle(ov, (int(tx), int(ty)), int(40 + 140 * u), (255, 255, 255), -1)
            scr = scr * (1 - 0.35 * (1 - u)) + ov * 0.35 * (1 - u)
        rgb, al, M = phone_layer(scr, PK, cx, cy, rot)
        return bg * (1 - al) + rgb * al
    scr, vy0, vh = player_screen(vid_t(t))
    # zoom so the player video becomes the S4 band
    z = eio((t - 9.75) / 1.05)
    k_end = BAND_H / (vh * SS)                           # scale so video height == band
    k = lerp(PK, k_end, z)
    # video centre in screen px -> want at (W/2,H/2) at end
    pw = scr.shape[1] + 2 * BEZ / SS; ph = scr.shape[0] + 2 * BEZ / SS
    vcy_local = (BEZ / SS + vy0 + vh / 2 - ph / 2) * SS * k   # offset from phone centre in canvas px
    cy_end = H / 2 - vcy_local
    ccx = lerp(cx, W / 2, z); ccy = lerp(cy, cy_end, z)
    rgb, al, M = phone_layer(scr, k, ccx, ccy, rot * (1 - z))
    out = bg * (1 - al) + rgb * al
    if z > 0.35:                                          # hand over to the band compositing
        b, _ = band(VA_over.at(vid_t(t)), 0.5)
        x = ease((z - 0.35) / 0.6)
        out = out * (1 - x) + b * x
    return out

def pin(dst, px, py, t0, t, label):
    o = ease((t - t0) / 0.5)
    if o <= 0: return
    p = (int(px), int(py))
    ov = dst.copy()
    cv2.circle(ov, p, int(15 + 6 * math.sin(t * 4)), (184, 213, 230), 2, cv2.LINE_AA)
    cv2.circle(ov, p, 8, (184, 213, 230), -1, cv2.LINE_AA)
    ly = py - 230; lx = px + 40
    cv2.line(ov, p, (int(px + 30), int(ly + 40)), (230, 230, 230), 2, cv2.LINE_AA)
    dst[:] = dst * (1 - o) + ov * o
    over(dst, C(label), lx, ly, o, 1.0, anchor='l')

def S4(t):
    if t < 14.0:
        b, _ = band(VA_over.at(vid_t(t)), 0.5)
        return b
    if t < 16.8:
        tv = 6.3 + (t - 14.0) * 0.68
        fr = VA_water.at(tv)
        b, (s, x0, y0) = band(fr, 0.22)
        if t < 14.3:                                      # dissolve from overview
            prev, _ = band(VA_over.at(vid_t(t)), 0.5); x = ease((t - 14.0) / 0.3); b = prev * (1 - x) + b * x
        i = int(np.clip(np.searchsorted(TRK[:, 0], tv), 0, len(TRK) - 1))
        px, py = TRK[i, 1] * s + x0, TRK[i, 2] * s + y0
        pin(b, px, py, 14.45, t, 'l_water')
        if t > 16.2:                                      # light sweep: model -> visualisation
            sk = skyline(t)
            u = eio((t - 16.2) / 0.75)
            edge = (xx + (H - yy) * 0.35) / (W + H * 0.35)
            m = np.clip((u * 1.25 - edge) / 0.12, 0, 1)[:, :, None]
            glow = np.exp(-((edge - u * 1.25 + 0.06) / 0.05) ** 2)[:, :, None] * 120 * (1 - abs(2 * u - 1) ** 3)
            return b * (1 - m) + sk * m + glow * np.float32([200, 225, 255]) / 255
        return b
    return skyline(t)

def skyline(t):
    u = (t - 16.2) / 5.2
    fr = kb(IM['skyline'], lerp(0.17, 0.42, eio(u)), 0.5, lerp(1.08, 1.0, eio(u)))
    return sharpen(fr, 0.35)

def S5(t):
    if t < 24.3:
        u = (t - 21.0) / 3.6
        fr = kb(IM['promenade_night'], lerp(0.55, 0.62, u), 0.5, lerp(1.02, 1.12, u))
    elif t < 27.2:
        u = (t - 24.0) / 3.5
        fr = kb(IM['promenade_day'], lerp(0.30, 0.34, u), 0.55, lerp(1.0, 1.08, u))
        if t < 24.6:
            f0 = kb(IM['promenade_night'], lerp(0.55, 0.62, (t - 21.0) / 3.6), 0.5, lerp(1.02, 1.12, (t - 21.0) / 3.6))
            x = ease((t - 24.3) / 0.3); fr = f0 * (1 - x) + fr * x
    else:
        u = (t - 27.0) / 2.4
        fr = kb(IM['aerial_promenade'], lerp(0.70, 0.74, u), lerp(0.60, 0.55, u), lerp(1.22, 1.30, u))
        if t < 27.5:
            f0 = kb(IM['promenade_day'], lerp(0.30, 0.34, (t - 24.0) / 3.5), 0.55, lerp(1.0, 1.08, (t - 24.0) / 3.5))
            x = ease((t - 27.2) / 0.3); fr = f0 * (1 - x) + fr * x
    fr = sharpen(fr, 0.3)
    # "back to today": dip through dark
    d = 1 - 0.85 * win(t, 20.95, 21.55, 0.25, 0.35)
    return fr * d

def S6(t):
    u = (t - 28.8) / 6.2
    fr = kb(IM['road_night'], lerp(0.30, 0.47, eio(u)), lerp(0.47, 0.5, u), lerp(1.12, 1.0, eio(u)))
    fr = sharpen(fr, 0.3)
    if t < 29.3:
        f0 = S5(t); x = ease((t - 28.8) / 0.5); fr = f0 * (1 - x) + fr * x
    fr *= np.float32(1 - 0.35 * ease((t - 30.0) / 1.5))      # darken for type
    return fr

SUB_Y = 1500
TBACK = np.exp(-(((xx - W / 2) / 520) ** 2 + ((yy - 760) / 170) ** 2)).astype(np.float32)
def frame(t):
    if t < 4.4: fr = S1(t)
    elif t < 9.0: fr = S2(t, None)
    elif t < 10.8: fr = S3(t)
    elif t < 21.2: fr = S4(t)
    elif t < 28.8: fr = S5(t)
    else: fr = S6(t)
    fr = grade(fr, t)
    o = win(t, 0.3, 2.45, 0.6, 0.5)                       # soft backing for the opening title
    if o > 0: fr *= (1 - 0.45 * o * TBACK)[:, :, None]
    # ---- typography & disclosures (Instagram safe zone: y 250..1580, x < 960 for right-side UI)
    text(fr, 'title', t, 0.35, 2.35, 760, rise=30, fi=0.7, fo=0.5)
    text(fr, 'd_future', t, 0.3, 4.4, 270, fi=0.4, fo=0.2)
    text(fr, 'd_reenact', t, 4.6, 9.4, 270, fi=0.3, fo=0.3)
    text(fr, 'l_master', t, 11.1, 14.0, 330, fi=0.45, fo=0.3)
    text(fr, 'd_illus', t, 16.9, 21.0, 270, fi=0.4, fo=0.3)
    text(fr, 'l_district', t, 17.4, 21.0, 380, fi=0.5, fo=0.3)
    text(fr, 'k_today', t, 21.35, 24.2, 610, fi=0.4, fo=0.3)
    text(fr, 'brand', t, 21.5, 24.2, 720, rise=26, fi=0.6, fo=0.3)
    text(fr, 'brand_ar', t, 21.75, 24.2, 830, fi=0.5, fo=0.3)
    text(fr, 'f_loc', t, 22.2, 24.2, 1030, fi=0.4, fo=0.3)
    text(fr, 'd_dev', t, 21.6, 28.8, 270, fi=0.3, fo=0.3)
    text(fr, 'f_price', t, 24.45, 27.2, 900, rise=24, fi=0.45, fo=0.3)
    text(fr, 'f_pay', t, 27.35, 28.85, 800, fi=0.35, fo=0.3)
    text(fr, 'f_prom', t, 27.6, 28.85, 980, fi=0.35, fo=0.3)
    text(fr, 'brand', t, 29.6, 35.5, 560, rise=26, fi=0.8, fo=0.1)
    text(fr, 'e_opp', t, 30.2, 35.5, 680, fi=0.6, fo=0.1)
    text(fr, 'a_opp', t, 30.6, 35.5, 790, fi=0.6, fo=0.1)
    text(fr, 'cta', t, 31.4, 35.5, 1020, fi=0.6, fo=0.1)
    text(fr, 'd_illus', t, 29.6, 35.5, 270, fi=0.4, fo=0.1)
    # ---- subtitles (spoken narrative)
    for n, a, b in [('s_m1', 0.45, 4.15), ('s_m2', 4.95, 8.45), ('s_m3a', 10.85, 14.15), ('s_m3b', 14.25, 20.65),
                    ('s_m4a', 21.35, 22.55), ('s_m4b', 22.6, 27.25), ('s_m4c', 27.3, 29.15), ('s_m5a', 29.25, 31.6), ('s_m5b', 31.65, 34.8)]:
        text(fr, n, t, a, b, SUB_Y, rise=0, fi=0.15, fo=0.15, s=0.92)
    return fr

if __name__ == '__main__':
    stills = [float(x) for x in sys.argv[1].split(',')] if len(sys.argv) > 1 else None
    if stills:
        for s in stills:
            cv2.imwrite(R + f'ref/still_{s:05.2f}.jpg', frame(s).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90])
        sys.exit()
    N = int(DUR * FPS)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'slow', '-crf', '14', '-pix_fmt', 'yuv420p',
                           '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
                           R + 'build/video.mp4'], stdin=subprocess.PIPE)
    for i in range(N):
        ff.stdin.write(frame(i / FPS).astype(np.uint8).tobytes())
        if i % 60 == 0: print(i, flush=True)
    ff.stdin.close(); ff.wait()
