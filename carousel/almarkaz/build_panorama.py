# Design 3, "panorama": blends the six photos into one 7560x1350 night scene.
# python build_panorama.py  ->  assets/panorama_bg.jpg   (then: node build_panorama.js)
import os, sys, cv2, numpy as np
SQ = 'square' in sys.argv
# square: y offset, dark until, fully visible from (shorter ceiling, scene moved up so the model stays in view)
Q = {'5467': (-88, 288, 362), '5469': (-58, 328, 392), '5473': (-800, 345, 520), '5471': (22, 326, 356), '5472': (-560, 318, 480), '5470': (-50, 140, 278)}
D = os.path.dirname(os.path.abspath(__file__)); W, H = 7560, (1080 if SQ else 1350)
SH = np.float32([15, 19, 13])                      # brand Shadow, BGR
sm = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
# photo, source width, x, width, y offset, dark until y, photo fully visible from y
P = [('5467', 960, 0, 1180, 155, 325, 385), ('5469', 960, 990, 1260, 164, 440, 500), ('5473', 720, 2025, 1305, -617, 472, 660),
     ('5471', 960, 3150, 1260, 174, 390, 440), ('5472', 720, 4230, 1260, -417, 425, 600), ('5470', 960, 5310, 1260, 60, 250, 388)]
# where each photo hands over to the next: centre, half width (kept clear of logos and towers)
J = [(1080, 80), (2085, 52), (3240, 85), (4320, 85), (5452, 36)]
yy = np.arange(H, dtype=np.float32)[:, None, None]; xx = np.arange(W, dtype=np.float32)[None, :, None]
can = np.broadcast_to(SH, (H, W, 3)).copy()
for i, (n, sw, x, w, oy, d0, d1) in enumerate(P):
    if SQ: oy, d0, d1 = Q[n]
    im = cv2.imread(f'{D}/photos/{n}.jpg').astype(np.float32); h = round(im.shape[0] * w / im.shape[1])
    if n == '5472':                                # stray letter at the frame edge of the LED wall
        q = np.zeros(im.shape[:2], np.uint8); q[380:540, 1350:1440] = 255
        im = cv2.inpaint(im.astype(np.uint8), q, 9, cv2.INPAINT_TELEA).astype(np.float32)
    im = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)
    lay = np.broadcast_to(SH, (H, W, 3)).copy(); y0, y1 = max(oy, 0), min(H, oy + h)
    x1 = min(W, x + w); lay[y0:y1, x:x1] = im[y0 - oy:y1 - oy, :x1 - x]
    if i == 0 and not SQ:                                     # hide the lighting rig, follow the screen edge
        e = 118 * sm(xx, 120, 420); g = sm(yy, d0 + e, d1 + e)
    else: g = sm(yy, d0, d1)
    lay = SH * (1 - g) + lay * g
    a = np.ones((1, W, 1), np.float32) if i == 0 else sm(xx, J[i - 1][0] - J[i - 1][1], J[i - 1][0] + J[i - 1][1])
    can = can * (1 - a) + lay * a
can *= 1 - .22 * sm(yy, H - 200, H)                # slight weight at the foot
cv2.imwrite(f'{D}/assets/panorama_bg{"_square" if SQ else ""}.jpg', can.clip(0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
