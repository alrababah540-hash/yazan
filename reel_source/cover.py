import sys
sys.argv = ['x', 'none']
from reel import *

src = cv2.cvtColor(cv2.imread(SP + 'cs.png'), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
f = grade(src)
f = sharpen(f, 0.45)
# readability: soft dark gradient over the water, light one at top
scrim(f, 960, H, 0.78, top=False)
scrim(f, 0, 520, 0.35)
radial_scrim(f, W // 2, 1330, 640, 420, 0.30)

t = 99  # all animations finished
# top: badge + location
glass(f, (W - 300) // 2, 250, 300, 62, 1.0, r=31, dark=0.0, tint=(0.80, 0.66, 0.43), border=CREAM)
blit(f, sprite('NEW LAUNCH', 'Montserrat.ttf', 24, 700, (30, 24, 16), 0.3, None, 0.0), W / 2, 281)
blit(f, sprite('AL REEM ISLAND  ·  ABU DHABI', 'Montserrat.ttf', 26, 600, CREAM, 0.32), W / 2, 365)

# title on the water
blit(f, sprite('INTRODUCING', 'Montserrat.ttf', 28, 700, GOLD, 0.6), W / 2, 1080)
text_anim(f, t, 0, 'MARSA', 'BodoniModa.ttf', 200, W / 2, 1195, 600, CREAM, 0.07, 'letters', 0.1, 0.0, opsz=96, glow=0.25)
text_anim(f, t, 0, 'VIEW', 'BodoniModa.ttf', 200, W / 2, 1375, 600, CREAM, 0.07, 'letters', 0.1, 0.0, opsz=96, glow=0.25)
hline(f, t, 0, W / 2, 1478, 420, 0.1)
blit(f, sprite('Waterfront living with private beach access', 'PlayfairDisplay-Italic.ttf', 42, 400, CREAM), W / 2, 1524)

# price pill
pw, ph = 760, 92
glass(f, (W - pw) // 2, 1592, pw, ph, 1.0, r=46, dark=0.35)
blit(f, sprite('1–4 BEDROOMS', 'Montserrat.ttf', 26, 600, GOLD, 0.2), W / 2 - 175, 1592 + ph / 2)
f[1592 + 24:1592 + ph - 24, W // 2 - 2:W // 2] = np.array(GOLD, np.float32) / 255
blit(f, sprite('FROM AED 1.75M', 'Montserrat.ttf', 26, 700, CREAM, 0.16), W / 2 + 170, 1592 + ph / 2)

f *= VIG
out = (np.clip(f, 0, 1) * 255 + 0.5).astype(np.uint8)
cv2.imwrite('/home/user/yazan/MARSA_VIEW_Cover.jpg', cv2.cvtColor(out, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 95])
# preview of the 3:4 profile-grid crop
cv2.imwrite(SP + 'cover_grid.jpg', cv2.cvtColor(out[240:1680], cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 85])
print('ok')
