"""The recurring "Golu aur Bhoot" cast (YouTube + Facebook horror-comedy, Mon/Wed/Fri 6 PM; owner, 12 and 14 Dec 2026).
Made once on 14 Dec 2026 (episode 1, anim/stories/comedy-six-seven); every later episode reuses this file unchanged,
so Golu, Dadi, Gupta ji and Bhoot look the same every time. Add a person or a prop only when an episode needs one,
and add them here (and to README.md beside this file).

    from cast import golu_aur_bhoot as gb
    info = gb.golu(c, x, y, t=t, turn=..., pillow=1.0, **pose)     # any toon.Villager pose / toon.Walker.at(t) values
    info = gb.bhoot(c, x, y, t=t, turn=0.4, mouth=m, mood='spooky', cap=0.0)

The people are toon.Villager figures with their signature prop; each function returns Villager.draw's dict. Bhoot is a
figure of his own (a friendly white bedsheet ghost with a blue-striped hem), never a pale Villager.
Voices (Gemini) are in VOICES; start every beat's `style` with that person's style, then add the moment.
"""
import math

from gn import toon
from gn.toon import mixc

# ------------------------------------------------------------------ the looks
# Golu: 10, the darpok (scaredy-cat) hero. Big round head, big eyes, a short black mop of hair, a blue night suit.
# Prop: his pillow (takiya), hugged tight whenever he is scared.
GOLU = toon.Villager(skin='#d29a6c', kurta='#4f86d9', lower='#3c68b4', lower_kind='pants', hair='#1c1512', face='round',
                     eye=1.38, sleeves='full', headsize=1.34)
# Dadi: 70s, fearless and bossy, afraid of nothing (ghosts included). White hair in a bun, round glasses, round face,
# a white saree with a purple shawl. Props: her walking stick (or a lantern at night).
DADI = toon.Villager(skin='#b9835c', kurta='#f3eee2', lower='#ece5d4', lower_kind='saree', hair='#ebe8e2', hair_style='bun',
                     old=True, glasses=True, face='round', eye=0.92, sleeves='full', scarf='#7d4fa6', belly=0.25)
# Gupta ji: 50s, the show-off neighbour; everything he owns is "imported". Stout, thick moustache, oiled hair, a shiny
# maroon kurta, cream trousers, a gold chain. Prop: his big "imported" torch.
GUPTA = toon.Villager(skin='#c48a5c', kurta='#8e1f3f', lower='#efe6cf', lower_kind='pants', hair='#1c1512', moustache='#1c1512',
                      face='long', eye=0.9, sleeves='full', belly=0.9)

SHEET, SHEET_SH, STRIPE = '#f7f8fb', '#d6deec', '#3f74c4'
CAP, CAP_SH, MUFFLER = '#9c2b3a', '#7a1f2c', '#f2b632'

VOICES = {
    'golu': dict(name='Golu', engine='gemini', gvoice='Zephyr',
                 style='Golu, a scaredy-cat 10-year-old Indian boy, cheeky Gen Z kid, high childlike voice'),
    'dadi': dict(name='Dadi', engine='gemini', gvoice='Gacrux',
                 style='Dadi, a fearless, witty Indian grandmother, warm but bossy, afraid of nothing'),
    'gupta': dict(name='Gupta ji', engine='gemini', gvoice='Fenrir',
                  style='Gupta ji, a loud, show-off Indian neighbour uncle who brags that everything he owns is imported'),
    'bhoot': dict(name='Bhoot', engine='gemini', gvoice='Umbriel',
                  style='Bhoot, a friendly, silly cartoon ghost who tries hard to sound spooky but is soft at heart, wobbly hollow voice, comic'),
}
SCALE = dict(golu=0.68, dadi=0.86, gupta=0.95, bhoot=0.9)       # bhoot: about Dadi's height at 0.9


def _dir(flip, turn, back):
    f = -1.0 if flip else 1.0
    return 0.0 if back else f * (1.0 if turn >= 0 else -1.0)


# ------------------------------------------------------------------ props
def pillow(c, info, s, hug=1.0):
    """Golu's pillow hugged in front of his tummy (hug 0 .. 1: 1 = squeezed tight)."""
    (lx, ly), (rx, ry) = info['hand_l'], info['hand_r']
    cx, cy = (lx + rx) / 2, (ly + ry) / 2 + 10 * s
    w, h = 120 * s * (1 - 0.12 * hug), 86 * s * (1 + 0.08 * hug)
    c.blob([(cx - w, cy - h), (cx, cy - h * 0.8), (cx + w, cy - h), (cx + w * 0.82, cy), (cx + w, cy + h), (cx, cy + h * 0.8),
            (cx - w, cy + h), (cx - w * 0.82, cy)], '#f6d6e0', 3, n=5)
    c.stroke([(cx - w * 0.5, cy - h * 0.3), (cx + w * 0.45, cy + h * 0.25)], 2.5, '#e3a8bc')
    for px, py in ((-0.45, 0.3), (0.3, -0.35)):
        c.oval(cx + px * w, cy + py * h, 9 * s, 9 * s, '#e88aa8', 0)
    for hx, hy in (info['hand_l'], info['hand_r']):   # his fingers over the pillow
        c.oval(hx, hy, 20 * s, 18 * s, GOLU.skin, 2.5)


def walking_stick(c, hand, s, ground_y):
    hx, hy = hand
    c.tube([(hx, hy - 20 * s), (hx + 12 * s, ground_y)], 12 * s, '#6e4a2c', 2.5)
    c.stroke([(hx - 28 * s, hy - 24 * s), (hx, hy - 30 * s)], 12 * s, '#6e4a2c')


def lantern(c, hand, s, t=0.0, lit=1.0):
    """Dadi's hurricane lantern hanging from her hand."""
    hx, hy = hand
    sw = 0.06 * math.sin(t * 2.3)
    bx, by = hx + 70 * s * math.sin(sw), hy + 70 * s * math.cos(sw)
    c.stroke([(hx, hy), (bx, by - 50 * s)], 3, '#3a3a40')
    c.oval(bx, by - 50 * s, 26 * s, 12 * s, None, 3, '#3a3a40')
    c.poly([(bx - 34 * s, by - 40 * s), (bx + 34 * s, by - 40 * s), (bx + 28 * s, by - 28 * s), (bx - 28 * s, by - 28 * s)], '#c0392b', 2.5)
    c.oval(bx, by + 12 * s, 30 * s, 40 * s, mixc('#e8e2c8', '#ffd76a', lit), 3)
    if lit > 0:
        c.oval(bx, by + 18 * s, 9 * s * (1 + 0.15 * math.sin(t * 17)), 16 * s, '#ff9a2e', 0)
    c.poly([(bx - 34 * s, by + 52 * s), (bx + 34 * s, by + 52 * s), (bx + 30 * s, by + 72 * s), (bx - 30 * s, by + 72 * s)], '#c0392b', 2.5)
    return (bx, by + 12 * s)


def gold_chain(c, info, s, d):
    hx, hy = info['head']
    cx, cy = hx + 8 * s * d, hy + 168 * s
    for k in range(9):
        a = math.pi * (0.15 + 0.7 * k / 8)
        c.oval(cx + 52 * s * math.cos(a), cy + 34 * s * math.sin(a), 7 * s, 6 * s, '#f2c230', 1.5, '#a07818')
    c.oval(cx, cy + 40 * s, 14 * s, 14 * s, '#f2c230', 2, '#a07818')


def big_torch(c, hand, s, d, aim=0.0, on=1.0):
    """Gupta ji's chunky "imported" torch, pointing the way he faces (d = +1 right, -1 left), tilted up by `aim`
    (radians). Returns the lens and the beam direction for torch_beam()."""
    hx, hy = hand
    a = -aim
    ux, uy = d * math.cos(a), math.sin(a)
    L = 150 * s
    back = (hx - ux * 40 * s, hy - uy * 40 * s)
    lens = (hx + ux * L, hy + uy * L)
    nx, ny = -uy, ux
    w0, w1 = 26 * s, 42 * s
    c.poly([(back[0] + nx * w0, back[1] + ny * w0), (lens[0] + nx * w1, lens[1] + ny * w1),
            (lens[0] - nx * w1, lens[1] - ny * w1), (back[0] - nx * w0, back[1] - ny * w0)], '#c8ccd4', 3)
    c.poly([(hx + ux * 70 * s + nx * 34 * s, hy + uy * 70 * s + ny * 34 * s), (hx + ux * 92 * s + nx * 36 * s, hy + uy * 92 * s + ny * 36 * s),
            (hx + ux * 92 * s - nx * 36 * s, hy + uy * 92 * s - ny * 36 * s), (hx + ux * 70 * s - nx * 34 * s, hy + uy * 70 * s - ny * 34 * s)],
           '#f2c230', 2)                              # the gold "IMPORTED" band
    c.oval(lens[0], lens[1], 14 * s, w1, mixc('#6c6f78', '#fff6c8', on), 3, rot=math.atan2(uy, ux))
    c.oval(hx, hy, 22 * s, 20 * s, GUPTA.skin, 2.5)  # his fist round the handle
    return lens, (ux, uy)


def torch_beam(c, lens, u, length=900.0, spread=0.32, a=0.35):
    """The torch's light: a see-through cone from the lens (draw it after the scene, before toon.night)."""
    from gn import life
    if a <= 0:
        return
    (lx, ly), (ux, uy) = lens, u
    nx, ny = -uy, ux
    far = (lx + ux * length, ly + uy * length)
    w = length * math.tan(spread)
    life._veil(c, [(lx + nx * 30, ly + ny * 30), (far[0] + nx * w, far[1] + ny * w), (far[0] - nx * w, far[1] - ny * w),
                   (lx - nx * 30, ly - ny * 30)], '#fff3b0', a)
    life.mark(c, 'torch beam')


# ------------------------------------------------------------------ Bhoot
def bhoot(c, x, y, s=SCALE['bhoot'], t=0.0, turn=0.0, mouth=0.0, mood='spooky', lift=None, arms=None, blink=0.0,
          cap=0.0, rise=1.0, squash=0.0, look=None):
    """Bhoot: a friendly, slightly silly ghost in an old white bedsheet with two blue stripes at the hem. He floats
    (bobbing; `lift` overrides how high), his hem ripples, and his face shows his mood:
        'spooky'  brows down, arms up, trying to scare          'proud'  chin up, eyes half shut, smug
        'shocked' eyes huge, tiny pupils, brows up              'meek'   brows up and sad, small mouth
        'happy'   eyes smiling, cheeks up
    (x, y) is the ground under him, s his size (0.9 = about Dadi's height). turn -1 .. 1 shifts his face to the side
    he looks at. mouth 0 .. 1 opens it (from the voice). arms = (left, right) lift of the sheet-arms in degrees (default
    from the mood). cap 0 .. 1 pulls Dadi's maroon monkey cap and a muffler on him. rise 0 .. 1 grows him up out of the
    floor (an entrance). squash -1 .. 1 squashes (+) or stretches (-) him for takes. Returns where his face and hands are."""
    u = s
    bob = 18 * math.sin(2 * math.pi * t / 1.9)
    lift = (70 + bob) if lift is None else lift
    sx = 1 + 0.18 * squash
    sy = (1 - 0.18 * squash) * max(0.02, rise)
    fx = max(-1.0, min(1.0, turn)) * 58
    sway = 6 * math.sin(2 * math.pi * t / 2.7)

    def P(px, py):                                    # py upwards-negative from the hem line, before lift
        k = -py / 900.0
        return (x + (px * sx + sway * k) * u, y - lift * u + py * sy * u)

    M = lambda pts: [P(px, py) for px, py in pts]
    from gn import life
    sw_ = 150 * u * (1 - 0.25 * min(1, lift / 180))
    life._veil(c, [(x + sw_ * math.cos(k * math.pi / 12), y + 22 * u * math.sin(k * math.pi / 12)) for k in range(24)], '#000000', 0.28)
    if rise <= 0.02:
        return dict(face=P(fx, -640), hand_l=P(-200, -460), hand_r=P(200, -460), top=P(0, -900))
    # the hem: four scallops that ripple
    hem = []
    for k in range(17):
        px = 190 - 380 * k / 16
        hem.append((px, 14 * math.sin(k * math.pi / 2 + t * 6.0) + (22 if k % 4 == 2 else 0)))
    body = [(-190, -40), (-178, -420), (-150, -700), (-92, -850), (0, -900), (92, -850), (150, -700), (178, -420), (190, -40)] + hem
    c.blob(M(body), SHEET, 3.5, n=5)
    c.blob(M([(60, -860), (150, -700), (178, -420), (190, -40)] + hem[:6] + [(120, -300), (110, -620)]), SHEET_SH, 0, n=5)
    for off, wd in ((70, 14), (108, 9)):              # two blue stripes along the hem (an old chaadar)
        c.stroke(M([(px * 0.99, py - off) for px, py in hem]), wd, STRIPE, n=3)
    for px in (-90, 20, 120):                         # cloth folds
        c.stroke(M([(px, -560), (px * 1.08, -300), (px * 1.12, -110)]), 2.5, '#c3cbda')
    # sheet-arms: little flaps out of the sides
    a_l, a_r = arms if arms is not None else {'spooky': (70, 70), 'proud': (-10, 20), 'shocked': (110, 110), 'meek': (-25, -25),
                                               'happy': (35, 45)}.get(mood, (10, 10))
    hands = {}
    for sg, ang in ((-1, a_l), (1, a_r)):
        a = math.radians(ang + 4 * math.sin(t * 5 + sg))
        bx, by = sg * 150, -560
        tip = (bx + sg * 150 * math.cos(a), by - 150 * math.sin(a) + 40)
        mid = (bx + sg * 80 * math.cos(a * 0.6), by - 70 * math.sin(a * 0.6) + 10)
        c.blob(M([(bx, by - 60), mid, tip, (tip[0] - sg * 22, tip[1] + 34), (bx + sg * 30, by + 70)]), SHEET, 3, n=4)
        hands[sg] = P(*tip)
    # the face
    ex, ey = fx, -660
    eyes = {'spooky': (40, 50, 0.9), 'proud': (40, 22, 0.8), 'shocked': (50, 66, 0.45), 'meek': (38, 46, 0.8), 'happy': (40, 14, 0.9)}
    rx, ry, pu = eyes.get(mood, (40, 48, 0.85))
    ry *= (1 - 0.9 * blink)
    lk = fx / 58 * 14 if look is None else look * 16
    for sg in (-1, 1):
        cx_, cy_ = P(ex + sg * 62, ey)
        if mood == 'happy':
            c.stroke(M([(ex + sg * 62 - 34, ey + 8), (ex + sg * 62, ey - 22), (ex + sg * 62 + 34, ey + 8)]), 9, '#1d1b24')
        else:
            c.oval(cx_, cy_, rx * u, ry * u, '#ffffff', 3.5)
            if ry > 8:
                pr = 24 * pu * u
                c.oval(cx_ + lk * u, cy_ + (6 if mood == 'meek' else 4) * u, pr, min(pr, ry * u * 0.8), '#1d1b24', 0)
                c.oval(cx_ + lk * u + 7 * u, cy_ - 5 * u, 6 * u, 6 * u, '#ffffff', 0)
            if mood == 'proud':                       # heavy smug lids
                c.poly(M([(ex + sg * 62 - 44, ey - 26), (ex + sg * 62 + 44, ey - 26), (ex + sg * 62 + 44, ey - 2), (ex + sg * 62 - 44, ey - 2)]),
                       SHEET, 0)
                c.stroke(M([(ex + sg * 62 - 42, ey - 2), (ex + sg * 62 + 42, ey - 2)]), 5, '#1d1b24')
        # brows
        tilt = {'spooky': 22, 'proud': -8, 'shocked': -10, 'meek': -24, 'happy': -6}.get(mood, 0)
        by_ = ey - {'shocked': 92, 'meek': 74}.get(mood, 70)
        c.stroke(M([(ex + sg * 62 - sg * 36, by_ + tilt * 0.5), (ex + sg * 62 + sg * 30, by_ - tilt * 0.5)]), 9, '#1d1b24', n=1)
    for sg in (-1, 1):                                # rosy cheeks
        cx_, cy_ = P(ex + sg * 100, ey + 62)
        c.oval(cx_, cy_, 26 * u, 15 * u, '#f6b8c4', 0)
    # mouth
    mx, my = P(ex, ey + 96)
    m = max(0.0, min(1.0, mouth))
    if mood in ('happy', 'proud') and m < 0.25:
        c.stroke(M([(ex - 46, ey + 84), (ex, ey + 108), (ex + 46, ey + 84)]), 7, '#1d1b24')
    else:
        w_ = {'spooky': 46, 'shocked': 30, 'meek': 22}.get(mood, 34) * u
        h_ = (10 + 52 * m + (26 if mood == 'shocked' else 0)) * u
        c.oval(mx, my + h_ * 0.3, w_, h_, '#5a1f2a', 3.5)
        if h_ > 22 * u:
            c.oval(mx, my + h_ * 0.75, w_ * 0.55, h_ * 0.3, '#e0607a', 0)
    # Dadi's monkey cap and a muffler
    if cap > 0:
        k = min(1.0, cap)
        top = -900 - 40 * (1 - k)
        capb = [(-170, -560), (-182, -720), (-120, -860), (0, top - 18), (120, -860), (182, -720), (170, -560)]
        drop = 260 * (1 - k)                          # pulled down over him
        c.blob(M([(px, py - drop) for px, py in capb] + [(150, -520 - drop), (0, -505 - drop), (-150, -520 - drop)]), CAP, 3.5, n=4)
        for r in range(4):                            # knit ribs
            c.stroke(M([(-150 + r * 100, -600 - drop), (-140 + r * 95, -820 - drop)]), 3, CAP_SH)
        if k > 0.6:                                   # the face opening
            c.blob(M([(ex - 120, ey - 70), (ex, ey - 112), (ex + 120, ey - 70), (ex + 130, ey + 60), (ex, ey + 150), (ex - 130, ey + 60)]),
                   SHEET, 3, n=5)
            for sg in (-1, 1):
                cx_, cy_ = P(ex + sg * 62, ey)
                if mood == 'happy':
                    c.stroke(M([(ex + sg * 62 - 34, ey + 8), (ex + sg * 62, ey - 22), (ex + sg * 62 + 34, ey + 8)]), 9, '#1d1b24')
                else:
                    c.oval(cx_, cy_, rx * u, max(1.0, ry * u), '#ffffff', 3.5)
                    if ry > 8:
                        c.oval(cx_ + lk * u, cy_ + 6 * u, 22 * pu * u, min(22 * pu * u, ry * u * 0.8), '#1d1b24', 0)
                c.stroke(M([(ex + sg * 62 - 32, ey - 70 + (8 if sg < 0 else -8) * (1 if mood == 'meek' else 0)),
                            (ex + sg * 62 + 30, ey - 76 + (-8 if sg < 0 else 8) * (1 if mood == 'meek' else 0))]), 8, '#1d1b24', n=1)
                cx2, cy2 = P(ex + sg * 98, ey + 60)
                c.oval(cx2, cy2, 22 * u, 13 * u, '#f6b8c4', 0)
            if mood in ('happy', 'proud') and m < 0.25:
                c.stroke(M([(ex - 40, ey + 84), (ex, ey + 104), (ex + 40, ey + 84)]), 7, '#1d1b24')
            else:
                h_ = (8 + 46 * m) * u
                c.oval(mx, my + h_ * 0.3, 24 * u, h_, '#5a1f2a', 3)
        c.oval(*P(0, top - 40 - drop), 40 * u, 38 * u, MUFFLER, 3)          # the pom-pom
        if k > 0.6:                                   # the muffler round his "neck"
            c.blob(M([(-176, -520), (0, -490), (176, -520), (180, -450), (0, -425), (-180, -450)]), MUFFLER, 3, n=4)
            c.blob(M([(90, -470), (140, -460), (150, -300 + 10 * math.sin(t * 3)), (100, -300 + 10 * math.sin(t * 3))]), MUFFLER, 3, n=3)
            for yy in (-455, -400, -345):
                c.stroke(M([(96, yy), (146, yy + 4)]), 6, CAP)
    return dict(face=P(ex, ey), mouth=(mx, my), hand_l=hands[-1], hand_r=hands[1], top=P(0, -900))


# ------------------------------------------------------------------ the people, each with the prop
def _pose(kw):
    return kw.get('flip', False), kw.get('turn', 0.0), kw.get('back', False), kw.get('t', 0.0)


def golu(c, x, y, s=SCALE['golu'], pillow_hug=None, **kw):
    """Golu; pillow_hug 0 .. 1 draws the pillow hugged in front of him (pose his arms in, e.g. la1=20, la2=-120,
    ra1=20, ra2=-120)."""
    info = GOLU.draw(c, x, y, s, **kw)
    flip, turn, back, t = _pose(kw)
    if pillow_hug is not None and not back:
        pillow(c, info, s, pillow_hug)
    return info


def dadi(c, x, y, s=SCALE['dadi'], prop='stick', lit=1.0, **kw):
    info = DADI.draw(c, x, y, s, **kw)
    flip, turn, back, t = _pose(kw)
    d = _dir(flip, turn, back) or 1.0
    if prop == 'stick':
        walking_stick(c, info['hand_r'] if d > 0 else info['hand_l'], s, y)
    elif prop == 'lantern' and not back:
        info['lantern'] = lantern(c, info['hand_l'] if d > 0 else info['hand_r'], s, t, lit)
    return info


def gupta(c, x, y, s=SCALE['gupta'], torch=True, aim=0.0, on=1.0, **kw):
    info = GUPTA.draw(c, x, y, s, **kw)
    flip, turn, back, t = _pose(kw)
    if back:
        return info
    d = _dir(flip, turn, back) or 1.0
    gold_chain(c, info, s, d if abs(turn) > 0.2 else 0)
    if torch:
        info['lens'], info['beam'] = big_torch(c, info['hand_r'] if d > 0 else info['hand_l'], s, d, aim, on)
    return info


DRAW = dict(golu=golu, dadi=dadi, gupta=gupta, bhoot=bhoot)
