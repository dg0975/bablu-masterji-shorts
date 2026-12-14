"""The recurring Instagram science-skit cast (owner, 14 Dec 2026: "new character m comedy skit", new engine).
Made once on 14 Dec 2026; every later Instagram run reuses this file unchanged, so the people look the same every
day. Add a person only when a skit needs one, and add them here (and to README.md beside this file).

    from cast import instagram as ig
    info = ig.vicky(c, x, y, s, t=t, stick=1.0, **pose)       # any toon.Villager pose / toon.Walker.at(t) values

Each function draws the person (toon.Villager) and then the signature prop in the hand, and returns the dict
Villager.draw returns (head, top, hands, mouth, feet). Sizes: grown-ups stand at s 0.9-0.97, Tinku at about 0.66.
Voices (Gemini) are in VOICES; give every beat a `style` that starts with that person's STYLE.
"""
import math

from gn import toon

# ------------------------------------------------------------------ the looks
# Masterji: the science voice. Tall, long face, salt-and-pepper hair, round glasses, thick black moustache,
# a bottle-green sweater over a white shirt collar, brown trousers, a small pot belly. Prop: a long bamboo pointer (chhadi).
MASTERJI = toon.Villager(skin='#b77a50', kurta='#2e6b4f', lower='#6b4a32', lower_kind='pants', hair='#55524f',
                         moustache='#1c1512', glasses=True, face='long', eye=0.9, sleeves='full', collar='#f4f0e6', belly=0.45)
# Vicky: 19, the cousin who thinks he is a famous influencer. Quiff, stubble, yellow jacket over a black tee, blue jeans.
# Prop: a selfie stick with his phone, always filming.
VICKY = toon.Villager(skin='#c68a5e', kurta='#f2b632', lower='#3d5a8a', lower_kind='pants', hair='#1c1512', hair_style='quiff',
                      stubble=True, face='long', eye=0.95, sleeves='full', collar='#26262e')
# Tinku: 10, the cheeky kid who roasts everyone and wins the argument. Big head, red t-shirt, green school-bag straps,
# grey school trousers. Prop: a yo-yo that never stops.
TINKU = toon.Villager(skin='#d49a6a', kurta='#e0412f', lower='#6f7480', lower_kind='pants', hair='#1c1512', face='round',
                      eye=1.3, sleeves='half', straps='#2a9d8f', headsize=1.32)
# Pammi Bua: 40s, the dramatic aunty; every small thing is a TV-serial tragedy. Plump, hair in a bun, magenta saree
# with a gold pallu over the shoulder. Prop: a round hand fan (pankhi) she waves at every shock.
BUA = toon.Villager(skin='#c48558', kurta='#d81b60', lower='#c2185b', lower_kind='saree', hair='#1c1512', hair_style='bun',
                    scarf='#f2b632', face='round', eye=1.1, sleeves='half', belly=0.65)
# Nanaji: 70s, sweet and half-deaf, always with his little radio. White hair and moustache, glasses, cream kurta,
# white dhoti, brown shawl. Prop: a walking stick (and the radio in the other hand when he sits).
NANAJI = toon.Villager(skin='#b07650', kurta='#efe6cf', lower='#f4f0e6', lower_kind='dhoti', hair='#e9e6df', old=True,
                       moustache='#f2efe8', glasses=True, face='long', eye=0.85, sleeves='full', scarf='#7a5236')

VOICES = {
    'masterji': dict(name='Masterji', engine='gemini', gvoice='Charon',
                     style='Masterji, a funny and warm Indian school teacher in his 50s, confident, lively and clear'),
    'vicky': dict(name='Vicky', engine='gemini', gvoice='Sadachbia',
                  style='Vicky, a 19-year-old Indian college boy who thinks he is a famous influencer, vlogging into a selfie stick, loud vlogger energy'),
    'tinku': dict(name='Tinku', engine='gemini', gvoice='Autonoe',
                  style='Tinku, a cheeky 10-year-old Indian boy with a high, childlike voice, sassy and deadpan'),
    'bua': dict(name='Pammi Bua', engine='gemini', gvoice='Pulcherrima',
                style='Pammi Bua, a dramatic Indian aunty in her 40s, loud TV-serial drama, comic wailing'),
    'nanaji': dict(name='Nanaji', engine='gemini', gvoice='Schedar',
                   style='Nanaji, a sweet, slightly deaf Indian grandfather in his 70s, slow to catch on, warm and funny'),
}
SCALE = dict(masterji=0.97, vicky=0.94, tinku=0.66, bua=0.9, nanaji=0.88)


# ------------------------------------------------------------------ the props
def _dir(info, s, flip, turn, back):
    """Which way the hand points out, on screen: to where the person faces."""
    f = -1.0 if flip else 1.0
    return f * (1.0 if turn >= 0 else -1.0) if not back else 0.0


def selfie_stick(c, hand, s, d, t=0.0, lift=1.0, glow=True):
    """A selfie stick from the hand up and out (d = +1 right, -1 left) with the phone turned to its owner."""
    hx, hy = hand
    ang = math.radians(48 + 6 * math.sin(t * 1.7)) * lift
    L = 300 * s
    px, py = hx + d * L * math.sin(ang), hy - L * math.cos(ang)
    c.stroke([(hx, hy), (px, py)], 9 * s, '#2b2b33')
    c.oval(hx, hy, 12 * s, 12 * s, '#1a1a20', 2)
    w, h = 64 * s, 112 * s
    pts = [(px - w / 2, py - h / 2), (px + w / 2, py - h / 2), (px + w / 2, py + h / 2), (px - w / 2, py + h / 2)]
    c.poly(pts, '#1b1b22', 3)
    if glow:                                          # the screen faces him; a red REC dot blinks on the back
        on = (t * 1.6) % 1.0 < 0.6
        c.oval(px + d * 18 * s, py - 36 * s, 8 * s, 8 * s, '#ff3b30' if on else '#5a1a18', 0)
    return (px, py)


def pointer(c, hand, s, d, t=0.0, up=0.0):
    """Masterji's long bamboo pointer: out from the hand, tip raised by `up` (0 level .. 1 pointing up)."""
    hx, hy = hand
    a = math.radians(-10 - 70 * up + 3 * math.sin(t * 2.1))
    L = 360 * s
    tip = (hx + d * L * math.cos(a), hy + L * math.sin(a))
    c.stroke([(hx - d * 30 * s * math.cos(a), hy - 30 * s * math.sin(a)), tip], 10 * s, '#c9a25a')
    c.stroke([(hx, hy), tip], 3 * s, '#8a6a32')
    for k in (0.3, 0.6):                              # bamboo joints
        jx, jy = hx + d * L * k * math.cos(a), hy + L * k * math.sin(a)
        c.oval(jx, jy, 6 * s, 6 * s, '#8a6a32', 0)
    return tip


def hand_fan(c, hand, s, t=0.0, wave=1.0):
    """Bua's round woven hand fan (pankhi), waving."""
    hx, hy = hand
    a = math.radians(-60 + 35 * wave * math.sin(t * 13.0))
    cx, cy = hx + 95 * s * math.sin(a), hy - 95 * s * math.cos(a)
    c.stroke([(hx, hy), (cx, cy)], 8 * s, '#8a5a2a')
    c.oval(cx, cy, 70 * s, 62 * s, '#e3b04b', 3, rot=a)
    c.oval(cx, cy, 46 * s, 40 * s, '#c2185b', 2, rot=a)
    c.oval(cx, cy, 18 * s, 16 * s, '#e3b04b', 0, rot=a)
    return (cx, cy)


def yoyo(c, hand, s, t=0.0):
    """Tinku's yo-yo going up and down on its string."""
    hx, hy = hand
    u = 0.5 - 0.5 * math.cos(2 * math.pi * t / 0.9)
    yy = hy + (40 + 190 * u) * s
    c.stroke([(hx, hy), (hx, yy)], 2, '#f4f0e6')
    c.oval(hx, yy, 26 * s, 26 * s, '#2f7fc1', 3)
    c.oval(hx, yy, 10 * s, 10 * s, '#f2b632', 0)
    return (hx, yy)


def walking_stick(c, hand, s, ground_y):
    hx, hy = hand
    c.tube([(hx, hy - 20 * s), (hx + 14 * s, ground_y)], 12 * s, '#7a5236', 2.5)
    c.stroke([(hx - 30 * s, hy - 26 * s), (hx, hy - 30 * s)], 12 * s, '#7a5236')


def radio(c, hand, s, t=0.0):
    hx, hy = hand
    c.poly([(hx - 50 * s, hy - 70 * s), (hx + 50 * s, hy - 70 * s), (hx + 50 * s, hy + 10 * s), (hx - 50 * s, hy + 10 * s)], '#a8432c', 3)
    c.oval(hx - 18 * s, hy - 30 * s, 22 * s * (1 + 0.06 * math.sin(t * 20)), 22 * s, '#3a2c22', 2)
    c.stroke([(hx + 30 * s, hy - 70 * s), (hx + 60 * s, hy - 150 * s)], 3, '#55524f')


# ------------------------------------------------------------------ the people, each with the prop
def _pose(kw):
    return kw.get('flip', False), kw.get('turn', 0.0), kw.get('back', False), kw.get('t', 0.0)


def masterji(c, x, y, s=SCALE['masterji'], up=0.0, prop=True, **kw):
    info = MASTERJI.draw(c, x, y, s, **kw)
    flip, turn, back, t = _pose(kw)
    if prop and not back:
        info['prop'] = pointer(c, info['hand_r'], s, _dir(info, s, flip, turn, back) or 1.0, t, up)
    return info


def vicky(c, x, y, s=SCALE['vicky'], stick=1.0, **kw):
    info = VICKY.draw(c, x, y, s, **kw)
    flip, turn, back, t = _pose(kw)
    if stick > 0 and not back:
        d = _dir(info, s, flip, turn, back) or 1.0
        hand = info['hand_r'] if d > 0 else info['hand_l']
        info['prop'] = selfie_stick(c, hand, s, d, t, stick)
    return info


def tinku(c, x, y, s=SCALE['tinku'], prop=True, **kw):
    info = TINKU.draw(c, x, y, s, **kw)
    flip, turn, back, t = _pose(kw)
    if prop and not back:
        d = _dir(info, s, flip, turn, back) or 1.0
        info['prop'] = yoyo(c, info['hand_l'] if d > 0 else info['hand_r'], s, t)
    return info


def bua(c, x, y, s=SCALE['bua'], wave=1.0, prop=True, **kw):
    info = BUA.draw(c, x, y, s, **kw)
    flip, turn, back, t = _pose(kw)
    if prop and not back:
        d = _dir(info, s, flip, turn, back) or 1.0
        info['prop'] = hand_fan(c, info['hand_l'] if d > 0 else info['hand_r'], s, t, wave)
    return info


def nanaji(c, x, y, s=SCALE['nanaji'], prop='stick', **kw):
    info = NANAJI.draw(c, x, y, s, **kw)
    flip, turn, back, t = _pose(kw)
    if prop == 'stick':
        walking_stick(c, info['hand_r'], s, y)
    elif prop == 'radio':
        radio(c, info['hand_r'], s, t)
    return info


DRAW = dict(masterji=masterji, vicky=vicky, tinku=tinku, bua=bua, nanaji=nanaji)
