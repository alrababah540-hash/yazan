import sys
sys.argv = ['x', 'none']
sys.path.insert(0, '/tmp/claude-0/s/488528419612')
from reel import *
import tower

INK = (34, 30, 26)
BRONZE = (160, 120, 66)
OUT = '/home/user/yazan/'

def save(f, name):
    out = (np.clip(f, 0, 1) * 255 + 0.5).astype(np.uint8)
    cv2.imwrite(OUT + name, cv2.cvtColor(out, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 95])

# ================= A: editorial arch =================
f = np.ones((H, W, 3), np.float32) * (np.array([244, 238, 228], np.float32) / 255)
# faint paper texture
f += np.random.default_rng(1).standard_normal((H, W, 1)).astype(np.float32) * 0.006

src = cv2.cvtColor(cv2.imread(tower.SRC), cv2.COLOR_BGR2RGB)[15:1180].astype(np.float32) / 255
aw, ah = 820, 1090
s_ = ah / src.shape[0]
img = cv2.resize(src, (int(src.shape[1] * s_), ah), interpolation=cv2.INTER_AREA)
x0 = int(455 * s_ - aw / 2)
img = img[:, x0:x0 + aw]
img = grade(img)
ax, ay = (W - aw) // 2, 395

def arch_mask(w, h, inset=0):
    S = 4
    m = Image.new('L', (w * S, h * S), 0); d = ImageDraw.Draw(m)
    r = w * S // 2
    d.rectangle([inset * S, r, w * S - 1 - inset * S, h * S - 1 - inset * S], fill=255)
    d.ellipse([inset * S, inset * S, w * S - 1 - inset * S, 2 * r - inset * S], fill=255)
    return np.asarray(m.resize((w, h), Image.LANCZOS), np.float32) / 255

m = arch_mask(aw, ah)
# soft shadow
sh = np.zeros((H, W), np.float32); sh[ay + 30:ay + 30 + ah, ax:ax + aw] = m
sh = cv2.GaussianBlur(sh, (0, 0), 30) * 0.28
f *= (1 - sh[..., None])
reg = f[ay:ay + ah, ax:ax + aw]
reg[:] = reg * (1 - m[..., None]) + img * m[..., None]
# gold outline arch, offset outward
g = 22
ow, oh = aw + 2 * g, ah + 2 * g
outer = arch_mask(ow, oh); inner = arch_mask(ow, oh, 2)
ring = np.clip(outer - inner, 0, 1)[..., None]
reg = f[ay - g:ay - g + oh, ax - g:ax - g + ow]
reg[:] = reg * (1 - ring) + (np.array(BRONZE, np.float32) / 255) * ring

blit(f, sprite('NEW LAUNCH   ·   AL REEM ISLAND', 'Montserrat.ttf', 24, 600, BRONZE, 0.35, None, 0.0), W / 2, 205)
blit(f, sprite('MARSA VIEW', 'BodoniModa.ttf', 116, 500, INK, 0.05, 96, 0.0), W / 2, 300)
blit(f, sprite('Elevated waterfront living', 'PlayfairDisplay-Italic.ttf', 46, 400, INK, 0.0, None, 0.0), W / 2, 1555)
f[1600:1602, W // 2 - 60:W // 2 + 60] = np.array(BRONZE, np.float32) / 255
row = [('FROM', 'AED 1.75M'), ('PLAN', '10% DOWN'), ('HANDOVER', 'Q1 2030')]
for i, (k, v) in enumerate(row):
    cx = W / 2 + (i - 1) * 300
    blit(f, sprite(k, 'Montserrat.ttf', 20, 600, BRONZE, 0.3, None, 0.0), cx, 1645)
    blit(f, sprite(v, 'PlayfairDisplay.ttf', 40, 500, INK, 0.0, None, 0.0), cx, 1692)
    if i: f[1630:1710, int(cx - 150):int(cx - 149)] = np.array(BRONZE, np.float32) / 255
blit(f, sprite('PRIVATE BEACH ACCESS  ·  MAKERS DISTRICT, ABU DHABI', 'Montserrat.ttf', 19, 500, INK, 0.25, None, 0.0), W / 2, 1790)
save(f, 'MARSA_VIEW_Cover_A_Editorial.jpg')

# ================= B: bold sales =================
f = grade(tower.plate(0.8))
scrim(f, 1300, H, 0.55, top=False)
radial_scrim(f, W // 2, 1530, 680, 300, 0.5)
scrim(f, 0, 380, 0.35)
# round gold badge in the sky, top right
cx, cy, R = 925, 420, 118
yy_, xx_ = np.mgrid[0:H, 0:W].astype(np.float32)
d = np.sqrt((xx_ - cx) ** 2 + (yy_ - cy) ** 2)
disc = np.clip(R - d + 0.5, 0, 1)[..., None]
ringm = (np.clip(R - 10 - d + 0.5, 0, 1) - np.clip(R - 12 - d + 0.5, 0, 1))[..., None]
gold_grad = np.stack([0.86 - (yy_ - cy) / R * 0.06, 0.70 - (yy_ - cy) / R * 0.06, 0.45 - (yy_ - cy) / R * 0.05], -1)
shd = cv2.GaussianBlur(disc[..., 0], (0, 0), 14)[..., None] * 0.35
shd = np.roll(shd, 8, 0)
f = f * (1 - shd)
f = f * (1 - disc) + gold_grad * disc
f = f * (1 - ringm * 0.6) + np.array([0.15, 0.12, 0.08]) * ringm * 0.6
f = f.astype(np.float32)
DK = (30, 24, 16)
blit(f, sprite('ONLY', 'Montserrat.ttf', 20, 700, DK, 0.3, None, 0.0), cx, cy - 58)
blit(f, sprite('10%', 'PlayfairDisplay.ttf', 82, 700, DK, 0.0, None, 0.0), cx, cy + 2)
blit(f, sprite('DOWN', 'Montserrat.ttf', 20, 700, DK, 0.3, None, 0.0), cx, cy + 58)

blit(f, sprite('MARSA VIEW  ·  AL REEM ISLAND', 'Montserrat.ttf', 26, 700, GOLD, 0.3), W / 2, 1385)
blit(f, sprite('Private Beach Living', 'PlayfairDisplay-Italic.ttf', 76, 500, CREAM, glow=0.2), W / 2, 1460)
blit(f, sprite('STARTING FROM', 'Montserrat.ttf', 24, 600, CREAM, 0.4), W / 2, 1540)
blit(f, sprite('AED 1.75M', 'PlayfairDisplay.ttf', 120, 600, CREAM, 0.0, glow=0.3), W / 2, 1615)
pw, ph = 720, 64; py = 1700
glass(f, (W - pw) // 2, py, pw, ph, 1.0, r=32, dark=0.0, tint=(0.80, 0.66, 0.43), border=CREAM)
blit(f, sprite('1–4 BEDROOMS  ·  HANDOVER Q1 2030', 'Montserrat.ttf', 22, 700, DK, 0.2, None, 0.0), W / 2, py + ph / 2)
f *= VIG
save(f, 'MARSA_VIEW_Cover_B_Bold.jpg')
print('ok')
