"""Instagram cover for the brochure film (1080x1920; key content inside the 1080x1350 grid-safe centre)."""
import numpy as np
from PIL import Image
import compose as C

def make(out):
    im = C.still(C.B + 'img-015-044.jpg', 0.42, 1.0)                   # official brochure render, Seed Residences (p15)
    base = C.kenburns(im, 0, 1.06, 1.06, 0, 0, 40, 40)
    img = C.grade(base, 0.0)
    img = C.grad(img, bottom=1.0, top=0.55, hb=1400, ht=560)
    L = C.Layer(); d = L.d; W = C.W
    C.label(d, W / 2, 330, 'YAZAN ALJALAMNEH  ·  OFF-PLAN', 24, (230, 200, 142), 8, 'c')
    C.tracked(d, (W / 2, 1060), 'SEED', C.font('serif', 200), C.IVORY, 30, 'c')
    C.tracked(d, (W / 2, 1265), 'RESIDENCES', C.font('serif_light', 86), C.IVORY, 24, 'c')
    C.rule(d, W / 2 - 70, 1395, 140)
    C.label(d, W / 2, 1433, '40 STOREYS  ·  1, 2 & 3 BEDROOMS', 25, (230, 200, 142), 7, 'c')
    C.tracked(d, (W / 2, 1485), 'Where Ambition Inspires Living', C.font('serif_it', 62), C.IVORY, 0, 'c')
    C.label(d, W / 2, 1600, 'BY MODON  ·  ALMARKAZ ADGM  ·  050 500 4472', 22, C.IVORY, 5, 'c')
    C.tracked(d, (W / 2, 1840), 'Official Modon brochure render. Artist’s impression.', C.font('sans', 18), C.TAUPE, 0, 'c')
    img = C.comp(img, L, 1.0)
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(out, quality=95)
    Image.open(out).crop((0, 285, 1080, 1635)).save(out.replace('.jpg', '_4x5_grid.jpg'), quality=95)

if __name__ == '__main__':
    import os; os.makedirs(os.path.join(C.ROOT, 'output'), exist_ok=True)
    make(os.path.join(C.ROOT, 'output', 'seed_residences_brochure_cover_1080x1920.jpg'))
