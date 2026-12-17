"""The recurring "Betaal ka Sawaal" cast (Baital Pachisi, Vikram-Betaal), made 17 Dec 2026 for
`stories/challenge-teen-raniyan`. Our own looks, never a TV serial's. Later Betaal stories reuse this file unchanged, so
Vikram and Betaal look the same every time; the people inside each tale are new for every story (in its film.py).

    from cast import betaal as vb
    info = vb.vikram(c, x, y, vb.SCALE['vikram'], t=t, turn=..., **pose)      # VIKRAM.draw + his turban brooch
    face = vb.betaal(c, x, y, vb.SCALE['betaal'], t=t, turn=0.6, mouth=m, mood='grin')

Betaal is never a pale Villager: he is a figure of his own (a friendly-spooky spirit with no legs, a wispy tail, wild
white hair, pointy ears, big yellow eyes, pale green skin, a ragged purple wrap). He floats; his hair flickers like a
flame and his tail sways. Give him a pale green glow at night (`glow()` before he is drawn, or
`toon.night(..., glows=[(x, y, 380, (0.35, 0.6, 0.45), 0.5)])`).
"""
import math

from gn import toon, life
from gn.toon import INK, mixc

# Vikram: the brave young king who carries Betaal. Saffron turban with a gold brooch, royal-blue angrakha, gold stole,
# cream trousers, long face, black moustache and a short beard (stubble).
VIKRAM = toon.Villager(skin='#b7774a', kurta='#1f4e8c', lower='#efe2c4', lower_kind='pants', hair='#16110f', turban='#e8872a',
                       moustache='#16110f', face='long', sleeves='full', scarf='#e8b53a', stubble=True, eye=1.0)
SKIN, SKIN_SH = '#a9cdb4', '#86ad95'
HAIR, WRAP, WRAP_SH, EYE = '#f4f6f2', '#6a3f8f', '#4f2d6e', '#ffd84a'
SCALE = dict(vikram=0.86, betaal=0.8)

N = 'a warm, lively Indian grandmother (Naani) telling a quick, playful story to her grandchildren, clear and bright, quiz-show energy'
VOICES = {
    'narrator': dict(name='Naani', engine='gemini', gvoice='Gacrux', offscreen=True, rate=1, style=N),
    'vikram': dict(name='Vikram', engine='gemini', gvoice='Orus', rate=1,
                   style='Raja Vikram, a brave, calm and wise young king in his 30s, firm, warm, confident voice'),
    'betaal': dict(name='Betaal', engine='gemini', gvoice='Algenib', rate=1,
                   style="Betaal, a mischievous old spirit who rides on the king's back, raspy, creaky, playful and teasing voice "
                         'with a cackle, spooky but friendly, never frightening for children'),
}


def vikram(c, x, y, s=SCALE['vikram'], t=0.0, **pose):
    """Vikram, drawn with VIKRAM.draw, plus the gold brooch with a small white plume on his turban."""
    info = VIKRAM.draw(c, x, y, s, t=t, **pose)
    tx, ty = info['top']
    jx, jy = tx, ty + 58 * s
    sw = 5 * math.sin(t * 2.4)
    c.blob([(jx - 5 * s, jy), (jx - 14 * s + sw * s, jy - 60 * s), (jx + sw * s, jy - 100 * s), (jx + 12 * s, jy - 52 * s)], '#f8f6ef', 2.5, n=5)
    c.oval(jx, jy, 15 * s, 16 * s, '#e8b53a', 2.5)
    c.oval(jx, jy, 8 * s, 9 * s, '#2a9d8f', 0)
    return info


def glow(c, x, y, s, a=0.22):
    """A soft pale-green glow around Betaal (draw it before him)."""
    for k, r in enumerate((430, 330)):
        life._veil(c, [(x + r * s * math.cos(q * math.pi / 14), y - 200 * s + r * 1.15 * s * math.sin(q * math.pi / 14)) for q in range(28)],
                   '#cfeedd', a * (0.6 + 0.4 * k))


def _note(c, x, s, facing, mouth):
    c.stats['people'] += 1
    c.stats['size'] = max(c.stats['size'], s * c.z)
    c.stats['cast'].append([round(x, 1), round(s, 3), round(facing, 3), round(mouth, 2)])


def betaal(c, x, y, s=SCALE['betaal'], t=0.0, turn=0.6, mouth=0.0, mood='grin', blink=0.0, arms=None, rot=0.0, bob=None,
           tail=1.0, note=True):
    """Betaal. (x, y) is his waist (he floats: the wispy tail hangs below it, the head is about 380*s above it); s his
    size (0.8 is about as tall as Vikram's upper body). turn -1 .. 1: which way he looks (his face and eyes shift that
    way; 0.6 = towards someone on the right). mouth 0 .. 1 opens the grin (from the voice). mood: 'grin' (toothy, sly),
    'laugh' (eyes squeezed shut, mouth wide), 'sly' (half lids), 'shock' (eyes huge). arms = (left, right) lift in
    degrees from hanging (default from the mood). rot (deg) tilts the whole figure (180 = hanging upside down from a
    branch). Returns dict(face, hand_l, hand_r, top)."""
    if note:
        _note(c, x, s, turn, mouth)
    bb = 14 * math.sin(2 * math.pi * t / 1.8) if bob is None else bob
    ra = math.radians(rot)
    cr, sr = math.cos(ra), math.sin(ra)
    fx = max(-1.0, min(1.0, turn)) * 34

    def P(px, py):
        py = py - bb
        return (x + (px * cr - py * sr) * s, y + (px * sr + py * cr) * s)

    M = lambda pts: [P(px, py) for px, py in pts]
    sgn = 1 if turn >= 0 else -1
    # the wispy tail (no legs): a teardrop that curls away behind the way he faces, swaying
    sw = 26 * math.sin(2 * math.pi * t / 1.6) * tail
    tl = [(-72, -10), (-66, 110), (-30, 220), (-sgn * 10 + sw * 0.5, 300), (-sgn * 70 + sw, 350), (-sgn * 110 + sw, 330),
          (-sgn * 70 + sw * 0.8, 300), (20, 210), (56, 110), (72, -10)]
    c.blob(M(tl), SKIN, 3.5, n=5)
    c.stroke(M([(-20, 40), (-10 + sw * 0.2, 180), (-sgn * 40 + sw * 0.6, 290)]), 3, SKIN_SH, n=4)
    # the body: thin, a little hunched
    c.blob(M([(-74, 0), (-88, -120), (-76, -220), (0, -262), (76, -220), (88, -120), (74, 0)]), SKIN, 3.5, n=6)
    for k in range(3):                                # ribs: he is a bony old spirit
        c.stroke(M([(-44 + fx * 0.3, -150 + 26 * k), (-10 + fx * 0.3, -140 + 26 * k)]), 3, SKIN_SH, n=1)
        c.stroke(M([(10 + fx * 0.3, -140 + 26 * k), (44 + fx * 0.3, -150 + 26 * k)]), 3, SKIN_SH, n=1)
    # the ragged purple wrap round the waist
    hem = []
    for k in range(9):
        px = 90 - 180 * k / 8
        hem.append((px, 70 + (24 if k % 2 else 0) + 6 * math.sin(t * 5 + k)))
    c.poly(M([(-92, -40), (92, -40)] + hem), WRAP, 3.5)
    c.stroke(M([(-92, -28), (92, -28)]), 6, WRAP_SH, n=1)
    # arms: thin tubes with long three-fingered hands
    a_l, a_r = arms if arms is not None else {'grin': (30, 40), 'laugh': (120, 120), 'sly': (20, 60), 'shock': (140, 140)}.get(mood, (30, 30))
    hands = {}
    for side, ang in ((-1, a_l), (1, a_r)):
        a = math.radians(ang + 6 * math.sin(t * 3.1 + side))
        sx, sy = side * 70, -210
        ex, ey = sx + side * 120 * math.sin(a), sy + 120 * math.cos(a)
        b = a + math.radians(35)
        hx, hy = ex + side * 110 * math.sin(b), ey + 110 * math.cos(b)
        c.tube(M([(sx, sy), (ex, ey), (hx, hy)]), 30, SKIN, 3)
        for q in (-1, 0, 1):
            fa = b + q * 0.45
            c.stroke(M([(hx, hy), (hx + side * 46 * math.sin(fa), hy + 46 * math.cos(fa))]), 13, INK, n=1)
            c.stroke(M([(hx, hy), (hx + side * 44 * math.sin(fa), hy + 44 * math.cos(fa))]), 8, SKIN, n=1)
        hands[side] = P(hx, hy)
    # the head: big, with pointy ears and a flame of wild white hair
    hcx, hcy = fx * 0.4, -380
    for side in (-1, 1):
        ear = 1.0 if side == sgn else 0.8
        c.blob(M([(hcx + side * 95, hcy - 10), (hcx + side * 175 * ear, hcy - 90), (hcx + side * 110, hcy + 40)]), SKIN, 3, n=3)
    spikes = []
    for k in range(11):
        a = math.pi * (1.05 + 0.9 * k / 10)
        r = 120 + (70 + 26 * math.sin(t * 7 + k * 1.7)) * (1 if k % 2 else 0.45)
        spikes.append((hcx + r * math.cos(a), hcy - 20 + r * math.sin(a)))
    c.blob(M([(hcx - 118, hcy - 10)] + spikes + [(hcx + 118, hcy - 10)]), HAIR, 3.5, n=3)
    c.oval(*P(hcx, hcy), 112 * s, 122 * s, SKIN, 3.5, rot=-rot)
    # the face
    ex0, ey0 = hcx + fx, hcy - 10
    big = {'shock': 1.3, 'sly': 1.0}.get(mood, 1.05)
    for side in (-1, 1):
        cx_, cy_ = P(ex0 + side * 44, ey0)
        if mood == 'laugh':
            c.stroke(M([(ex0 + side * 44 - 26, ey0 + 6), (ex0 + side * 44, ey0 - 16), (ex0 + side * 44 + 26, ey0 + 6)]), 8, INK, n=3)
            continue
        ry = 34 * big * (1 - 0.9 * blink) * (0.55 if mood == 'sly' else 1)
        c.oval(cx_, cy_, 30 * big * s, max(2, ry) * s, EYE, 3)
        if ry > 8:
            lk = fx * 0.35
            c.oval(*P(ex0 + side * 44 + lk, ey0 + 2), 12 * s, min(14, ry * 0.7) * s, INK, 0)
        if mood == 'sly':                             # heavy lids
            c.stroke(M([(ex0 + side * 44 - 32, ey0 - 12), (ex0 + side * 44 + 32, ey0 - 12)]), 6, INK, n=1)
        tilt = {'grin': 14, 'sly': 18, 'shock': -12}.get(mood, 0)
        by = ey0 - (62 if mood == 'shock' else 48)
        c.stroke(M([(ex0 + side * 44 - side * 30, by + tilt * 0.5), (ex0 + side * 44 + side * 28, by - tilt * 0.5)]), 9, INK, n=1)
    # a long hooked nose
    c.blob(M([(ex0 - 8, ey0 + 10), (ex0 + sgn * 30, ey0 + 56), (ex0 + sgn * 10, ey0 + 70), (ex0 - sgn * 8, ey0 + 60)]), SKIN_SH, 2.5, n=3)
    # the grin: wide, with a row of square teeth; mouth opens it
    op = max(mouth, 0.55 if mood == 'laugh' else 0.0)
    mw, my = 62, ey0 + 92
    lip = [(ex0 - mw, my - 8), (ex0 - mw * 0.5, my + 6), (ex0, my + 10), (ex0 + mw * 0.5, my + 6), (ex0 + mw, my - 8)]
    low = [(ex0 + mw * 0.7, my + 10 + 34 * op), (ex0, my + 18 + 46 * op), (ex0 - mw * 0.7, my + 10 + 34 * op)]
    c.poly(M(lip + low), '#3a1f2e', 3)
    for k in range(4):
        tx = ex0 - mw * 0.6 + k * mw * 0.4
        c.poly(M([(tx - 13, my - 2 + abs(k - 1.5) * -3), (tx + 13, my - 2 + abs(k - 1.5) * -3), (tx + 13, my + 16), (tx - 13, my + 16)]),
               '#fbf8ec', 1.5)
    if op > 0.25:
        c.oval(*P(ex0, my + 10 + 36 * op), 22 * s, 10 * s * op, '#e06a7a', 0)
    return dict(face=P(ex0, ey0), hand_l=hands[-1], hand_r=hands[1], top=P(hcx, hcy - 190))
