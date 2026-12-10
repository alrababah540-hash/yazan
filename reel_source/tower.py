import numpy as np, cv2, functools
W, H = 1080, 1920
SRC = '/root/.claude/uploads/eb19b473-476c-520d-885f-0094eaa15758/3f1160b0-image.jpg'
TOP_H = 1340  # height of the photo part

@functools.lru_cache(1)
def _base():
    im = cv2.cvtColor(cv2.imread(SRC), cv2.COLOR_BGR2RGB)[15:1180]  # drop white borders
    im = cv2.resize(im, (int(960 * 1.15), TOP_H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32) / 255
    im = im[:, 10:10 + W]
    # gentle detail recovery after upscale
    b = cv2.GaussianBlur(im, (0, 0), 1.3)
    im = np.clip(im + (im - b) * 0.6, 0, 1)
    return im

def plate(phase=0.0):
    top = _base()
    out = np.zeros((H, W, 3), np.float32)
    out[:TOP_H] = top
    rh = H - TOP_H
    refl = top[::-1][:rh].copy()
    # water ripples: horizontal sine displacement growing with distance from the waterline
    yy, xx = np.mgrid[0:rh, 0:W].astype(np.float32)
    depth = yy / rh
    dx = (np.sin(yy * 0.11 + phase * 2.2) * 4 + np.sin(yy * 0.037 - phase * 1.3) * 7) * (0.3 + depth * 1.6)
    dy = np.sin(xx * 0.02 + phase) * 1.5 * depth
    refl = cv2.remap(refl, xx + dx, np.clip(yy + dy, 0, rh - 1), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    refl = cv2.GaussianBlur(refl, (0, 0), 2.2)
    # deep teal water tint, fading to near black
    water = np.array([0.04, 0.07, 0.10], np.float32)
    k = (0.55 * (1 - depth) ** 1.2)[..., None]
    refl = refl * k + water * (1 - k)
    out[TOP_H:] = refl
    # soften the waterline
    ws = TOP_H - 6
    blend = np.linspace(0, 1, 14, dtype=np.float32)[:, None, None]
    seam = out[ws:ws + 14]
    out[ws:ws + 14] = seam * (1 - 0.35 * np.sin(blend * np.pi))
    return out
