"""Clean the two Google Maps screenshots: crop away app UI, inpaint pins/POI labels, brand-teal grade.
usage: python3 clean_maps.py <wide.jpg (L'IMAD view)> <close.jpg (plot pin)> <outdir>"""
import sys, cv2, numpy as np
wide, close, out = sys.argv[1:4]
S = 1.28  # screenshot display coords -> actual pixels

def clean(path, crop, boxes, name, fill=()):
    im = cv2.imread(path)
    mask = np.zeros(im.shape[:2], np.uint8)
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    white = cv2.inRange(gray, 238, 255)                            # label glyph fill
    halo = cv2.dilate(white, np.ones((7, 7), np.uint8)) & cv2.inRange(gray, 0, 120)  # glyph outline
    vivid = cv2.inRange(hsv, (0, 110, 110), (180, 255, 255))       # red/orange/blue pins
    pinwhite = cv2.dilate(vivid, np.ones((25, 25), np.uint8)) & cv2.inRange(gray, 200, 255)
    for x0, y0, x1, y1 in boxes:
        x0, y0, x1, y1 = [int(v * S) for v in (x0, y0, x1, y1)]
        sub = (white | halo | vivid | pinwhite)[y0:y1, x0:x1]
        mask[y0:y1, x0:x1] |= sub
    for x0, y0, x1, y1 in fill:                                    # small pins: inpaint whole box
        mask[int(y0 * S):int(y1 * S), int(x0 * S):int(x1 * S)] = 255
    mask = cv2.dilate(mask, np.ones((5, 5), np.uint8))
    im = cv2.inpaint(im, mask, 11, cv2.INPAINT_TELEA)
    x0, y0, x1, y1 = [int(v * S) for v in crop]
    im = im[y0:y1, x0:x1]
    # brand grade: soften, desaturate a touch, pull shadows toward deep teal
    im = cv2.GaussianBlur(im, (0, 0), 0.8)
    f = im.astype(np.float32) / 255
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)[..., None] / 255
    dark = np.array([60, 52, 10], np.float32) / 255    # deep teal (BGR)
    light = np.array([232, 240, 222], np.float32) / 255  # pale mint (BGR)
    duo = dark + (light - dark) * np.clip((g - .12) / .75, 0, 1)
    f = duo * .7 + f * .3
    cv2.imwrite(f'{out}/{name}', np.clip(f * 255, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94])
    print(name, im.shape)

# display-coordinate boxes (as seen at 2000x1250) of pins and POI labels to remove
clean(wide, (860, 215, 1560, 960), [
    (720, 545, 890, 665), (910, 525, 1215, 600), (910, 610, 1150, 665), (1095, 670, 1355, 770),
    (1285, 525, 1425, 610), (1125, 395, 1250, 460), (1175, 850, 1290, 945), (1445, 760, 1520, 820),
    (1410, 1040, 1530, 1100), (770, 935, 900, 1000), (1000, 260, 1230, 330), (640, 715, 775, 805), (1880, 470, 2000, 570)], 'map_wide.jpg',
    fill=[(975, 528, 1025, 598), (910, 612, 960, 668), (680, 580, 725, 630)])
clean(close, (700, 160, 1560, 1010), [
    (640, 245, 965, 300), (960, 330, 1020, 385), (1060, 365, 1110, 420), (1205, 500, 1490, 570),
    (1130, 565, 1190, 640), (1520, 625, 1575, 685), (640, 780, 935, 840), (940, 920, 1000, 975),
    (1095, 885, 1440, 1000), (960, 185, 1195, 240), (775, 380, 925, 440), (1000, 400, 1045, 520)], 'map_close.jpg',
    fill=[(660, 255, 915, 295), (1138, 183, 1192, 240), (1058, 365, 1112, 418), (1438, 505, 1492, 562), (883, 780, 937, 836), (912, 255, 965, 300), (962, 335, 1015, 385), (1130, 570, 1190, 640)])
