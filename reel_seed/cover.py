"""Instagram cover (1080x1920; key content inside the 1080x1350 grid-safe centre)."""
import numpy as np
from PIL import Image
import compose as C

def make(out):
    im = C.still('gallery/02_Exterior.png', 0.30, 1.0)               # official Seed Residences exterior
    base = C.kenburns(im, 0, 1.08, 1.08, 0, 0, 50, 50)
    img = C.grade(base, 0.0)
    img = C.grad(img, bottom=0.97, top=0.55, hb=1150, ht=560)
    L = C.Layer(); d = L.d; W = C.W
    C.label(d, W / 2, 330, 'YAZAN ALJALAMNEH  ·  NEW LAUNCH', 24, (230, 200, 142), 8, 'c')
    C.tracked(d, (W / 2, 1105), 'SEED', C.font('serif', 200), C.IVORY, 30, 'c')
    C.tracked(d, (W / 2, 1310), 'RESIDENCES', C.font('serif_light', 86), C.IVORY, 24, 'c')
    C.rule(d, W / 2 - 70, 1440, 140)
    C.label(d, W / 2, 1478, 'BY MODON  ·  ALMARKAZ ADGM, ABU DHABI', 25, (230, 200, 142), 7, 'c')
    C.tracked(d, (W / 2, 1530), 'The capital’s new centre', C.font('serif_it', 64), C.IVORY, 0, 'c')
    C.label(d, W / 2, 1640, '050 500 4472', 26, C.IVORY, 6, 'c')
    C.tracked(d, (W / 2, 1840), 'Official Modon render. Artist’s impression.', C.font('sans', 18), C.TAUPE, 0, 'c')
    img = C.comp(img, L, 1.0)
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(out, quality=95)
    # 4:5 grid crop for preview
    Image.open(out).crop((0, 285, 1080, 1635)).save(out.replace('.jpg', '_4x5_grid.jpg'), quality=95)

if __name__ == '__main__':
    import os; os.makedirs(os.path.join(C.ROOT, 'output'), exist_ok=True)
    make(os.path.join(C.ROOT, 'output', 'seed_residences_cover_1080x1920.jpg'))
