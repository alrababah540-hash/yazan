import sys
sys.argv = ['x', 'none']
sys.path.insert(0, '/tmp/claude-0/s/488528419612')
from reel import *
import tower

f = tower.plate(0.3)
f = grade(f)
# deepen the water under the text
scrim(f, 1330, H, 0.45, top=False)
radial_scrim(f, W // 2, 1520, 640, 240, 0.45)

t = 99
# NEW LAUNCH badge
glass(f, (W - 280) // 2, 1352, 280, 56, 1.0, r=28, dark=0.0, tint=(0.80, 0.66, 0.43), border=CREAM)
blit(f, sprite('NEW LAUNCH', 'Montserrat.ttf', 22, 700, (30, 24, 16), 0.3, None, 0.0), W / 2, 1380)
# title — one line
text_anim(f, t, 0, 'MARSA VIEW', 'BodoniModa.ttf', 128, W / 2, 1492, 600, CREAM, 0.06, 'letters', 0.1, 0.0, opsz=96, glow=0.3)
hline(f, t, 0, W / 2, 1556, 380, 0.1)
blit(f, sprite('Makers District  ·  Al Reem Island  ·  Abu Dhabi', 'PlayfairDisplay-Italic.ttf', 36, 400, CREAM), W / 2, 1598)
# price pill
pw, ph = 700, 66
py = 1628
glass(f, (W - pw) // 2, py, pw, ph, 1.0, r=33, dark=0.35)
blit(f, sprite('1–4 BEDROOMS', 'Montserrat.ttf', 23, 600, GOLD, 0.2), W / 2 - 160, py + ph / 2)
f[py + 18:py + ph - 18, W // 2 - 1:W // 2 + 1] = np.array(GOLD, np.float32) / 255
blit(f, sprite('FROM AED 1.75M', 'Montserrat.ttf', 23, 700, CREAM, 0.16), W / 2 + 160, py + ph / 2)
# extra line visible on the full-screen cover (below the grid crop)
blit(f, sprite('PRIVATE BEACH ACCESS  ·  HANDOVER Q1 2030', 'Montserrat.ttf', 22, 600, GOLD, 0.25), W / 2, 1765)

f *= VIG
out = (np.clip(f, 0, 1) * 255 + 0.5).astype(np.uint8)
cv2.imwrite('/home/user/yazan/MARSA_VIEW_Cover.jpg', cv2.cvtColor(out, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 95])
cv2.imwrite(SP + 'cover_grid.jpg', cv2.cvtColor(out[240:1680], cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 85])
print('ok')
