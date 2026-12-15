import os, shutil
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(S, 'img')
OUT = '/home/user/yazan/riviera-social'
FD = os.path.join(S, 'fonts')

IVORY = (246, 242, 234)
TEAL = (24, 70, 82)
SOFT = (92, 128, 140)
WHITE = (255, 255, 255)


def font(kind, size, weight=None):
    path = {'serif': 'CormorantGaramond%5Bwght%5D.ttf',
            'it': 'CormorantGaramond-Italic%5Bwght%5D.ttf',
            'sans': 'Montserrat%5Bwght%5D.ttf'}[kind]
    f = ImageFont.truetype(os.path.join(FD, path), size)
    w = weight or {'serif': 400, 'it': 400, 'sans': 400}[kind]
    f.set_variation_by_axes([w])
    return f


def load(name):
    return Image.open(os.path.join(IMG, name + '.jpg')).convert('RGB')


def cover(im, W, H, fx=0.5, fy=0.5):
    """Crop-to-fill with focus point (fx, fy) in 0..1."""
    r = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    x = int((im.width - W) * fx)
    y = int((im.height - H) * fy)
    return im.crop((x, y, x + W, y + H))


def gradient(W, H, top_alpha, bottom_alpha, start=0.0, color=(8, 22, 28)):
    g = Image.new('L', (1, H))
    for y in range(H):
        t = y / (H - 1)
        if t < start:
            a = top_alpha
        else:
            u = (t - start) / (1 - start) if start < 1 else 1
            a = top_alpha + (bottom_alpha - top_alpha) * (u ** 1.4)
        g.putpixel((0, y), int(a))
    g = g.resize((W, H))
    layer = Image.new('RGB', (W, H), color)
    return layer, g


def darken(im, top=60, bottom=200, start=0.35):
    layer, mask = gradient(im.width, im.height, top, bottom, start)
    return Image.composite(layer, im, mask)


def scrim(im, y0, y1, alpha=150, feather=120, color=(8, 22, 28)):
    """Feathered dark band behind a text block."""
    W, H = im.size
    m = Image.new('L', (W, H), 0)
    ImageDraw.Draw(m).rectangle((0, max(0, y0), W, min(H, y1)), fill=alpha)
    m = m.filter(ImageFilter.GaussianBlur(feather / 2))
    return Image.composite(Image.new('RGB', (W, H), color), im, m)


def tracked(d, xy, text, f, fill, track=0.0, anchor='l'):
    """Draw letter-spaced text. anchor l/c/r on x."""
    widths = [d.textlength(c, font=f) for c in text]
    total = sum(widths) + track * (len(text) - 1)
    x, y = xy
    if anchor == 'c':
        x -= total / 2
    elif anchor == 'r':
        x -= total
    for c, w in zip(text, widths):
        d.text((x, y), c, font=f, fill=fill)
        x += w + track
    return total


def headline(d, lines, x, y, size, fill, align='c', lh=1.08, accent=None):
    """lines: list of list of (text, style) where style 'c' caps or 'i' italic."""
    fc = font('serif', size, 400)
    fi = font('it', int(size * 1.08), 400)
    for line in lines:
        segs = []
        for txt, st in line:
            f = fc if st == 'c' else fi
            segs.append((txt, f, st))
        widths = [d.textlength(t, font=f) for t, f, _ in segs]
        total = sum(widths)
        cx = x - total / 2 if align == 'c' else x
        base = y + size  # baseline
        for (t, f, st), w in zip(segs, widths):
            col = (accent or fill) if st == 'i' else fill
            d.text((cx, base), t, font=f, fill=col, anchor='ls')
            cx += w
        y += size * lh
    return y


def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def body(d, text, x, y, maxw, size, fill, align='c', lh=1.6, weight=300):
    f = font('sans', size, weight)
    for ln in wrap(d, text, f, maxw):
        if align == 'c':
            d.text((x, y), ln, font=f, fill=fill, anchor='ma')
        else:
            d.text((x, y), ln, font=f, fill=fill)
        y += size * lh
    return y


def brand(d, W, y, fill, size=30):
    f = font('serif', size, 500)
    tracked(d, (W / 2, y), 'RIVIERA', f, fill, track=size * 0.32, anchor='c')
    f2 = font('sans', int(size * 0.36), 500)
    tracked(d, (W / 2, y + size * 1.25), 'RESIDENCES', f2, fill, track=size * 0.2, anchor='c')


def footer(d, W, H, idx, total, fill, swipe=True):
    f = font('sans', 20, 500)
    tracked(d, (70, H - 78), 'AL REEM ISLAND · ABU DHABI', f, fill, track=3)
    if total:
        tracked(d, (W - 70, H - 78), f'{idx:02d} / {total:02d}', f, fill, track=3, anchor='r')


def rule(d, x, y, w, fill, width=2):
    d.line((x - w / 2, y, x + w / 2, y), fill=fill, width=width)


def save(im, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path, quality=94, subsampling=0)


# ------------------------------------------------------------------ slides
W, H = 1080, 1350
N = 10


def photo_slide(name, fx, fy, lines, text, idx, path, top_text=False, extra=None,
                total=N, Wd=W, Hd=H, darkness=(40, 215, 0.38), scrim_a=120):
    im = cover(load(name), Wd, Hd, fx, fy)
    if top_text:
        # darken top for text
        im = im.transpose(Image.FLIP_TOP_BOTTOM)
        im = darken(im, *darkness)
        im = im.transpose(Image.FLIP_TOP_BOTTOM)
    else:
        im = darken(im, *darkness)
    # light top vignette for brand mark
    layer, mask = gradient(Wd, 260, 150, 0, 0.0)
    top = im.crop((0, 0, Wd, 260))
    im.paste(Image.composite(layer, top, mask), (0, 0))
    if top_text:
        y = 250
    else:
        y = Hd - 520 if text else Hd - 360
        if extra == 'tall':
            y = Hd - 620
    # dry run to measure the text block, then darken behind it
    dd = ImageDraw.Draw(Image.new('RGB', (Wd, Hd)))
    ye = headline(dd, lines, Wd / 2, y, 78, WHITE)
    if text:
        ye = body(dd, text, Wd / 2, ye + 62, Wd - 220, 27, WHITE)
    im = scrim(im, y - 40, ye + 40, alpha=scrim_a)
    d = ImageDraw.Draw(im)
    brand(d, Wd, 70, WHITE)
    y = headline(d, lines, Wd / 2, y, 78, WHITE, accent=(214, 232, 236))
    if text:
        rule(d, Wd / 2, y + 28, 60, (214, 232, 236))
        body(d, text, Wd / 2, y + 62, Wd - 220, 27, (235, 240, 241))
    footer(d, Wd, Hd, idx, total, (225, 232, 234))
    save(im, path)
    return im


def carousel():
    C = os.path.join(OUT, '1-carousel')
    # 1 cover
    im = cover(load('i-009-019'), W, H, 0.42, 0.5)
    im = darken(im, 70, 210, 0.3)
    d = ImageDraw.Draw(im)
    brand(d, W, 90, WHITE, 40)
    y = headline(d, [[('A NEW ', 'c'), ('iconic', 'i')],
                     [('destination', 'i'), (' IN', 'c')],
                     [('ABU DHABI', 'c')]], W / 2, H - 640, 104, WHITE, accent=(214, 232, 236))
    rule(d, W / 2, y + 30, 70, (214, 232, 236))
    f = font('sans', 24, 400)
    tracked(d, (W / 2, y + 62), 'WATERFRONT LIVING ON AL REEM ISLAND', f, (235, 240, 241), 4, 'c')
    f = font('sans', 22, 600)
    tracked(d, (W - 70, H - 78), 'SWIPE  →', f, WHITE, 5, 'r')
    tracked(d, (70, H - 78), 'BY HERZOG & DE MEURON', font('sans', 20, 500), (225, 232, 234), 3)
    save(im, f'{C}/01-cover.jpg')

    photo_slide('i-007-015', 0.36, 0.5,
                [[('WHERE ', 'c'), ('the Mediterranean', 'i')], [('MEETS THE EMIRATES', 'c')]],
                'Framed by sea and sky, a new chapter of waterfront living unfolds — timeless, tranquil and distinctly refined.',
                2, f'{C}/02-mediterranean.jpg', top_text=True, darkness=(30, 215, 0.45), scrim_a=175)

    photo_slide('i-005-013', 0.15, 0.5,
                [[('DESIGNED BY', 'c')], [('Herzog & de Meuron', 'i')]],
                'The Pritzker Prize–winning architects behind Tate Modern and the Elbphilharmonie. Shimmering mother‑of‑pearl façades honour Abu Dhabi’s pearl‑diving heritage.',
                3, f'{C}/03-architecture.jpg', extra='tall')

    photo_slide('i-012-022', 0.55, 0.5,
                [[('YOUR OWN ', 'c'), ('private', 'i')], [('RESORT', 'c')]],
                'Four distinct pools, lush gardens, lounges and terraces — everyday life with the ease of a resort.',
                4, f'{C}/04-private-resort.jpg', scrim_a=150)

    # 5 amenities grid on ivory
    im = Image.new('RGB', (W, H), IVORY)
    d = ImageDraw.Draw(im)
    brand(d, W, 70, TEAL)
    y = headline(d, [[('THE ART OF ', 'c'), ('leisure', 'i')]], W / 2, 175, 70, TEAL, accent=SOFT)
    body(d, 'A lifestyle destination with four pools and a thoughtful mix of leisure, sport, wellness and family spaces.',
         W / 2, y + 18, W - 260, 24, SOFT)
    cells = [('i-013-025', 'LOUNGE', 'Seven lounges · pool & juice bar'),
             ('i-013-023', 'WELLNESS', 'Spa · sauna · ice bath'),
             ('i-013-026', 'SPORTS', 'Padel · gym · sports pool'),
             ('i-013-024', 'FAMILY', 'Kids’ pool · cinema · playroom')]
    gx, gy, gap = 70, 370, 22
    cw = (W - 2 * gx - gap) // 2
    ch = 300
    for k, (n, lab, sub) in enumerate(cells):
        x = gx + (k % 2) * (cw + gap)
        yy = gy + (k // 2) * (ch + 125)
        im.paste(cover(load(n), cw, ch, 0.5, 0.45), (x, yy))
        tracked(d, (x, yy + ch + 22), f'0{k + 1}  {lab}', font('sans', 22, 600), TEAL, 4)
        d.text((x, yy + ch + 60), sub, font=font('it', 30), fill=SOFT)
    footer(d, W, H, 5, N, SOFT)
    save(im, f'{C}/05-amenities.jpg')

    photo_slide('i-022-038', 0.5, 0.5,
                [[('WELLBEING ', 'c'), ('at the', 'i')], [('CORE', 'c')]],
                'Spa rituals, sauna & steam, ice bath, open‑air yoga and fitness terraces — designed to restore your natural rhythm.',
                6, f'{C}/06-wellbeing.jpg', top_text=True, darkness=(30, 200, 0.5), scrim_a=185)

    # 7 residences — ivory with photo top
    im = Image.new('RGB', (W, H), IVORY)
    d = ImageDraw.Draw(im)
    ph = 760
    im.paste(cover(load('i-029-048'), W, ph, 0.5, 0.5), (0, 0))
    top = im.crop((0, 0, W, 260))
    layer, mask = gradient(W, 260, 170, 0, 0)
    im.paste(Image.composite(layer, top, mask), (0, 0))
    d = ImageDraw.Draw(im)
    brand(d, W, 70, WHITE)
    y = headline(d, [[('LIVING ', 'c'), ('perfectly', 'i'), (' COMPOSED', 'c')]], W / 2, ph + 55, 66, TEAL, accent=SOFT)
    body(d, 'Light‑filled homes with panoramic views of sea, skyline and sky.', W / 2, y + 10, W - 240, 24, SOFT)
    cols = [('1 BEDROOM', '64'), ('2 BEDROOMS', '107'), ('3 BEDROOMS', '173')]
    cw = (W - 140) / 3
    for k, (lab, m2) in enumerate(cols):
        cx = 70 + cw * k + cw / 2
        tracked(d, (cx, ph + 260), lab, font('sans', 20, 600), TEAL, 3, 'c')
        d.text((cx, ph + 300), 'from', font=font('it', 28), fill=SOFT, anchor='ma')
        fm = font('serif', 78, 400)
        tw = d.textlength(m2, font=fm)
        d.text((cx - 22, ph + 425), m2, font=fm, fill=TEAL, anchor='ms')
        d.text((cx - 22 + tw / 2 + 6, ph + 425), 'm²', font=font('serif', 36), fill=TEAL, anchor='ls')
        if k:
            d.line((70 + cw * k, ph + 265, 70 + cw * k, ph + 430), fill=(200, 208, 206), width=1)
    footer(d, W, H, 7, N, SOFT)
    save(im, f'{C}/07-residences.jpg')

    photo_slide('i-043-066', 0.5, 0.5,
                [[('EXCLUSIVE LIVING', 'c')], [('at new heights', 'i')]],
                'Only six Sky Villas with private pools, Bay Villas by the lagoon, and a single crowning Penthouse.',
                8, f'{C}/08-sky-villas.jpg', scrim_a=150)

    # 9 location
    im = cover(load('i-048-078'), W, H, 0.42, 0.5)
    im = darken(im, 90, 225, 0.0)
    d = ImageDraw.Draw(im)
    brand(d, W, 70, WHITE)
    y = headline(d, [[('AL REEM ', 'c'), ('Island', 'i')], [('the future', 'i'), (' CITY CENTRE', 'c')]],
                 W / 2, 230, 78, WHITE, accent=(214, 232, 236))
    rule(d, W / 2, y + 28, 60, (214, 232, 236))
    rows = [('10', 'The Galleria & ADGM'), ('10', 'Saadiyat Island'), ('20', 'Louvre Abu Dhabi'),
            ('20', 'Guggenheim & Zayed National Museum'), ('30', 'Abu Dhabi International Airport'), ('70', 'Dubai')]
    yy = y + 95
    for mins, place in rows:
        d.text((300, yy + 52), mins, font=font('serif', 64), fill=WHITE, anchor='rs')
        tracked(d, (315, yy + 22), 'MIN', font('sans', 18, 600), (214, 232, 236), 3)
        d.text((400, yy + 48), place, font=font('it', 38), fill=WHITE, anchor='ls')
        yy += 92
    footer(d, W, H, 9, N, (225, 232, 234))
    save(im, f'{C}/09-location.jpg')

    # 10 CTA
    im = cover(load('i-010-020'), W, H, 0.5, 0.3)
    im = darken(im, 20, 225, 0.42)
    d = ImageDraw.Draw(im)
    brand(d, W, 70, WHITE)
    y = headline(d, [[('YOUR ', 'c'), ('private resort', 'i')], [('AWAITS', 'c')]], W / 2, H - 560, 86, WHITE, accent=(214, 232, 236))
    rule(d, W / 2, y + 26, 60, (214, 232, 236))
    body(d, 'Send us a DM for the brochure, floor plans and payment plan.', W / 2, y + 58, W - 260, 27, (240, 244, 245))
    # button
    bw, bh = 440, 78
    bx, by = (W - bw) / 2, y + 170
    d.rounded_rectangle((bx, by, bx + bw, by + bh), radius=39, outline=WHITE, width=2)
    tracked(d, (W / 2, by + 25), 'REGISTER YOUR INTEREST', font('sans', 21, 600), WHITE, 4, 'c')
    footer(d, W, H, 10, N, (225, 232, 234))
    save(im, f'{C}/10-cta.jpg')


# ------------------------------------------------------------------ single posts
POSTS = [
    ('i-016-030', 0.5, 0.5, [[('As daylight ', 'i'), ('FADES', 'c')]], 'the pool terrace invites peaceful moments under the evening sky.', 'evening-pool'),
    ('i-017-031', 0.25, 0.5, [[('BETWEEN ', 'c'), ('sun & shade', 'i')]], 'Moments drift softly, with laughter carrying through the day into evening calm.', 'lounge'),
    ('i-011-021', 0.62, 0.5, [[('STEPS AWAY ', 'c'), ('from', 'i')], [('the PROMENADE', 'c')]], 'Cafés, dining terraces and boutiques — from slow mornings by the sea to dinners under the stars.', 'promenade'),
    ('i-020-035', 0.38, 0.5, [[('MORE THAN ', 'c'), ('a game', 'i')]], 'The private padel court — a social moment and a refined expression of lifestyle.', 'padel'),
    ('i-027-046', 0.82, 0.5, [[('DESIGNED ', 'c'), ('for the rhythm', 'i')], [('of modern living', 'i')]], None, 'terrace'),
    ('i-034-056', 0.5, 0.5, [[('BAY VILLAS', 'c')], [('a lifestyle by the shore', 'i')]], 'Three and four‑bedroom villas opening onto the lagoon and the sea.', 'bay-villas'),
    ('i-040-063', 0.55, 0.5, [[('AN ELEVATED ', 'c'), ('expression', 'i')], [('of waterfront living', 'i')]], None, 'sky-villa'),
    ('i-025-044', 0.3, 0.5, [[('THE ARRIVAL ', 'c'), ('experience', 'i')]], 'A timeless prelude to life inside.', 'arrival'),
]


def posts():
    P = os.path.join(OUT, '2-single-posts')
    for k, (n, fx, fy, lines, text, slug) in enumerate(POSTS, 1):
        photo_slide(n, fx, fy, lines, text, 0, f'{P}/{k:02d}-{slug}.jpg', total=0,
                    darkness=(30, 205, 0.45), scrim_a=140)


# ------------------------------------------------------------------ stories
def stories():
    SW, SH = 1080, 1920
    P = os.path.join(OUT, '3-stories')

    def base(n, fx, fy, dk=(60, 220, 0.35), sa=120):
        im = cover(load(n), SW, SH, fx, fy)
        im = darken(im, *dk)
        im = scrim(im, SH - 960, SH - 380, alpha=sa)
        layer, mask = gradient(SW, 360, 130, 0, 0.0)
        top = im.crop((0, 0, SW, 360))
        im.paste(Image.composite(layer, top, mask), (0, 0))
        d = ImageDraw.Draw(im)
        brand(d, SW, 200, WHITE, 40)  # below IG top bar safe zone
        return im, d

    im, d = base('i-009-019', 0.45, 0.5)
    y = headline(d, [[('A NEW ', 'c'), ('iconic', 'i')], [('destination', 'i'), (' IN', 'c')], [('ABU DHABI', 'c')]],
                 SW / 2, SH - 900, 110, WHITE, accent=(214, 232, 236))
    rule(d, SW / 2, y + 30, 70, (214, 232, 236))
    tracked(d, (SW / 2, y + 66), 'WATERFRONT LIVING ON AL REEM ISLAND', font('sans', 26, 400), WHITE, 4, 'c')
    save(im, f'{P}/01-story-launch.jpg')

    im, d = base('i-015-029', 0.6, 0.5, sa=175)
    y = headline(d, [[('YOUR ', 'c'), ('Riviera', 'i')]], SW / 2, SH - 900, 110, WHITE, accent=(214, 232, 236))
    rule(d, SW / 2, y + 30, 70, (214, 232, 236))
    items = ['4 swimming pools', 'Spa, sauna & ice bath', 'Padel court & gyms', 'Cinema & kids’ club', 'Waterfront promenade']
    yy = y + 75
    for it in items:
        d.text((SW / 2, yy), it, font=font('it', 46), fill=WHITE, anchor='ma')
        yy += 68
    save(im, f'{P}/02-story-amenities.jpg')

    im, d = base('i-001-000', 0.42, 0.5, sa=185)
    y = headline(d, [[('YOUR ', 'c'), ('private resort', 'i')], [('AWAITS', 'c')]], SW / 2, SH - 900, 100, WHITE, accent=(214, 232, 236))
    rule(d, SW / 2, y + 30, 70, (214, 232, 236))
    body(d, '1, 2 & 3‑bedroom residences and exclusive villas.', SW / 2, y + 66, SW - 240, 32, WHITE)
    bw, bh = 520, 92
    bx, by = (SW - bw) / 2, y + 220
    d.rounded_rectangle((bx, by, bx + bw, by + bh), radius=46, fill=WHITE)
    tracked(d, (SW / 2, by + 30), 'DM “RIVIERA” FOR DETAILS', font('sans', 24, 600), TEAL, 3, 'c')
    save(im, f'{P}/03-story-cta.jpg')


# ------------------------------------------------------------------ clean photos
CLEAN = [('i-009-019', 'towers-night'), ('i-007-015', 'aerial-marina'), ('i-005-013', 'facade-sea'),
         ('i-008-016', 'sky-terraces-skyline'), ('i-012-022', 'pool-deck'), ('i-015-029', 'pool-skyline'),
         ('i-016-030', 'pool-evening'), ('i-011-021', 'promenade'), ('i-017-031', 'indoor-lounge'),
         ('i-018-032', 'rooftop-bar'), ('i-020-035', 'padel-court'), ('i-022-038', 'yoga-studio'),
         ('i-024-042', 'family-cafe'), ('i-025-044', 'arrival'), ('i-026-045', 'lobby'),
         ('i-027-046', 'balcony-sunset'), ('i-029-048', 'living-room'), ('i-030-051', 'dining'),
         ('i-031-052', 'bedroom'), ('i-033-055', 'villas-aerial'), ('i-034-056', 'bay-villa-terrace'),
         ('i-035-057', 'villa-living'), ('i-036-058', 'villa-bedroom'), ('i-038-061', 'villa-lounge'),
         ('i-040-063', 'sky-villa-living'), ('i-042-065', 'villa-bathroom'), ('i-043-066', 'sky-villa-pool'),
         ('i-044-067', 'penthouse-pool'), ('i-001-000', 'lifestyle-yacht'), ('i-048-078', 'al-reem-skyline')]


def clean():
    P = os.path.join(OUT, '4-clean-photos')
    os.makedirs(P, exist_ok=True)
    for k, (n, slug) in enumerate(CLEAN, 1):
        im = load(n)
        # 4:5 crop for feed + full landscape original
        save(cover(im, 1080, 1350, 0.5, 0.5), f'{P}/4x5/{k:02d}-{slug}.jpg')
        im.save(f'{P}/{k:02d}-{slug}-full.jpg', quality=93)


if __name__ == '__main__':
    if os.path.exists(OUT):
        for sub in ['1-carousel', '2-single-posts', '3-stories', '4-clean-photos']:
            shutil.rmtree(os.path.join(OUT, sub), ignore_errors=True)
    carousel(); posts(); stories(); clean()
    print('done')
