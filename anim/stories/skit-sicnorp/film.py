"""'Sicnorp': the Instagram comedy-science skit of 15 Dec 2026 (new engine, cast from anim/cast/instagram.py).
Trend: "sicnorp", the made-up third button on the incoming-call screen (beside Accept and Decline) from the
"Third Option Theory" wave of invented words on Instagram (pord, trian, sicnorp; ThePrint 12 Dec, Daily Jagran /
NewsD 14 Dec 2026).
Winter morning in the courtyard: Nanaji in woollen gloves jabs his ringing phone, nothing happens. Tinku: "Nanaji,
sicnorp daba do!" Nanaji: "hara button daba raha hoon, phone sunta hi nahi!" Vicky walks in vlogging: "Guys! Nanaji
ka phone sicnorp mode mein hai!" Nanaji (half-deaf): "Picnic? Kaun ja raha hai picnic pe?" Masterji in the lane:
"Dastane utariye! Touch screen ungli ki halki bijli pehchanti hai, oon use rok deta hai." Glove off, tap: "Hello?
Loan? Nahi chahiye!" Glove back on: "Ab samjha... asli sicnorp to ye dastana hai!" The phone rings again (loop).
Fact: a capacitive touchscreen senses the tiny charge drawn by a bare (conducting) finger; ordinary gloves do not
conduct, so the screen does not feel them (McGill Office for Science and Society, "Electric Feel").

    python3 film.py plan | stills 0,0.5,1 | video
"""
import json
import math
import os
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).parent
ANIM = HERE.parents[1]
for _p in (ANIM / 'video', ANIM, HERE):
    sys.path.insert(0, str(_p))
import sfx  # noqa: E402
from build import variety, EndText  # noqa: E402
from build import (font, layout_words, render_text_block, blit, pill, plain, write_wav, smooth,  # noqa: E402
                   KALAM, POP_B, POP_M, ANTON, W, H, FPS, SR)
from gn import toon, life  # noqa: E402
from gn.toon import mixc  # noqa: E402
from gn.rigs import track, ease, ease_out  # noqa: E402
from cast import instagram as ig  # noqa: E402

LINES = json.loads((HERE / 'voice' / 'lines.json').read_text())
WHO = ['tinku', 'nanaji', 'vicky', 'nanaji', 'masterji', 'nanaji', 'nanaji']
YELLOW = (255, 214, 10)
GAP = 0.18
WOOL, WOOL2 = '#d8343c', '#f4efe2'                     # Nanaji's red woollen gloves with a white band


def L(n):
    return LINES[n - 1]


def wt(n, word):
    """When a word of line n is spoken, from the start of the line."""
    for w in L(n)['words']:
        if w['w'].strip('!?,.।').startswith(word):
            return w['t']
    raise KeyError(f'{word} not in line {n}')


def read_wav(path):
    o = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'],
                       capture_output=True, check=True).stdout
    return np.frombuffer(o, np.int16).astype(np.float64) / 32768


# ================================================================== timeline
def plan():
    T = {'l1': 0.10}
    T['l2'] = T['l1'] + L(1)['dur'] + GAP
    T['ins'] = T['l2'] + wt(2, 'दबा') - 0.15            # insert: the gloved thumb jabbing the screen, the SICNORP? button
    T['wide'] = T['l2'] + L(2)['dur'] + 0.2            # Vicky walks in, filming
    T['l3'] = T['wide'] + 0.4
    T['l4'] = T['l3'] + L(3)['dur'] + GAP
    T['gate'] = T['l4'] + L(4)['dur'] + 0.2            # the lane: Masterji passing the gate
    T['l5'] = T['gate'] + 1.0
    T['sci'] = T['l5'] + wt(5, 'टच') - 0.1             # insert: finger vs glove on the screen, the fact on signs
    T['sign1'] = T['l5'] + wt(5, 'बिजली')
    T['sign2'] = T['l5'] + wt(5, 'ऊन')
    T['wide2'] = T['l5'] + L(5)['dur'] + 0.3           # back in the courtyard: the glove comes off
    T['off'] = T['wide2'] + 0.2
    T['tap'] = T['off'] + 0.55
    T['l6'] = T['tap'] + 0.3
    T['l7'] = T['l6'] + L(6)['dur'] + 0.35
    T['on'] = T['l7'] - 0.3                            # the glove goes back on
    T['proud'] = T['l7'] + wt(7, 'असली') - 0.1
    T['ring2'] = T['l7'] + L(7)['dur'] + 0.2           # it rings again: loops to the first frame
    T['card'] = T['ring2'] + 1.3
    T['end'] = T['card'] + EndText.LEN
    cuts = [('open', 0.0, 'aangan'), ('ins', T['ins'], 'phone'), ('wide', T['wide'], 'aangan'), ('gate', T['gate'], 'gali'),
            ('sci', T['sci'], 'science'), ('wide2', T['wide2'], 'aangan'), ('ring', T['ring2'], 'aangan')]
    shots = [dict(id=a, start=s, end=(cuts[i + 1][1] if i + 1 < len(cuts) else T['end']), place=p) for i, (a, s, p) in enumerate(cuts)]
    lines = [dict(n=n, who=WHO[n - 1], start=T[f'l{n}'], **L(n)) for n in range(1, len(WHO) + 1)]
    return shots, lines, T


SHOTS, VLINES, T = plan()
TOTAL = T['end']
TALK = {}


def mouth(who, t):
    for Lr in VLINES:
        if Lr['who'] == who and Lr['start'] <= t < Lr['start'] + Lr['dur']:
            if Lr['n'] not in TALK:
                TALK[Lr['n']] = toon.talk_curve(read_wav(HERE / 'voice' / f"{Lr['key']}.wav"), SR, FPS)
            cur = TALK[Lr['n']]
            return float(cur[min(len(cur) - 1, int((t - Lr['start']) * FPS))])
    return 0.0


def speaking(n, t, pad=0.0):
    Lr = VLINES[n - 1]
    return Lr['start'] - pad <= t < Lr['start'] + Lr['dur'] + pad


def ringing(t):
    return t < T['tap'] or T['ring2'] <= t < T['card'] + 0.4


def alive(P, who, t, ph):
    m = mouth(who, t)
    P = dict(P)
    P['bob'] = P.get('bob', 0) + 4 * math.sin(2 * math.pi * t / 3.1 + ph) + 6 * m
    P['lean'] = P.get('lean', 0) + 0.8 * math.sin(2 * math.pi * t / 4.3 + ph)
    P['head'] = P.get('head', 0) + 1.5 * math.sin(2 * math.pi * t / 3.7 + ph) + 2.5 * m * math.sin(2 * math.pi * 2.2 * t)
    P['blink'] = max(P.get('blink', 0), toon.blink_at(t, ph))
    P['mouth'] = m
    return P


# ================================================================== where people stand
NX, KX, VX, FY = 290.0, 600.0, 950.0, 1600.0          # Nanaji, Tinku, Vicky; the ground line
VICKY_IN = toon.Walker([(T['wide'] - 0.15, 1260, FY, ig.SCALE['vicky']), (T['l3'] + 0.9, VX, FY, ig.SCALE['vicky'], toon.face_to(VX, NX))],
                       rest=toon.face_to(VX, NX))
MASTER_WALK = toon.Walker([(T['gate'] - 0.5, 1240, 1640, ig.SCALE['masterji']),
                           (T['l5'] + 0.05, 700, 1640, ig.SCALE['masterji'], -0.55)], rest=-0.55)


def nanaji_pose(t):
    """Phone in the right hand in front of the chest, the left (gloved) hand jabbing at it; he looks down at it."""
    N0 = dict(ra1=30, ra2=-100, la1=30, la2=-112, brow=0.6, smile=-0.3, look=0.1, head=8, turn=0.42)
    jab = dict(N0)
    ear = dict(N0, la1=150, la2=135, brow=0.3, smile=0.2, head=-6, turn=toon.face_to(NX, VX, 0.62))       # hand cupped at the ear
    show = dict(N0, la1=60, la2=-60, brow=-0.2, smile=0.6, head=-4, turn=0.5)                             # bare hand up: "dekho"
    call = dict(N0, ra1=150, ra2=140, la1=18, la2=8, brow=0.2, smile=0.0, head=-5, turn=0.5)             # phone at the ear
    proud = dict(N0, ra1=20, ra2=-60, la1=140, la2=40, brow=-0.5, smile=1.0, head=-8, turn=0.5)           # gloved hand held up
    k = [(0, jab), (T['l3'] - 0.2, jab), (T['l3'] + 0.25, dict(jab, head=-4, turn=toon.face_to(NX, VX, 0.5), brow=0.2)),
         (T['l4'] - 0.15, dict(jab, head=-4, turn=toon.face_to(NX, VX, 0.55), brow=0.2)), (T['l4'] + 0.3, ear), (T['gate'], ear),
         (T['wide2'], dict(N0, brow=0.2, smile=0.0)), (T['off'] + 0.3, show), (T['tap'] - 0.05, dict(N0, la2=-100, smile=0.3, brow=0.0)),
         (T['tap'] + 0.15, dict(N0, la2=-112, smile=0.3)), (T['l6'] + 0.05, call), (T['l7'] - 0.35, call),
         (T['l7'] - 0.05, dict(N0, brow=0.0, smile=0.2)), (T['proud'], dict(N0, brow=-0.3, smile=0.6)), (T['proud'] + 0.3, proud),
         (T['ring2'] + 0.2, proud), (T['ring2'] + 0.55, dict(proud, turn=0.1, smile=1.0)), (TOTAL, dict(proud, turn=0.1, smile=1.0))]
    P = dict(track(t, k))
    if ringing(t) and t < T['wide2']:                  # the jabbing: three quick pokes, a pause, again
        u = (t * 3.2) % 1.6
        P['la2'] += -18 * max(0.0, math.sin(min(u, 1.0) * math.pi * 3)) if u < 1.0 else 0
        P['la1'] += 6 * math.sin(t * 9.0)
    if speaking(6, t):                                 # "nahi chahiye!": a firm shake of the head
        lt = t - T['l6']
        P['head'] += 7 * math.sin(lt * 16) * math.exp(-max(0.0, lt - wt(6, 'नहीं')) * 2) * (lt > wt(6, 'नहीं') - 0.1)
    return P


def tinku_pose(t):
    K0 = dict(la1=10, la2=12, ra1=34, ra2=-112, brow=-0.3, smile=0.5, look=0.0)          # facing left: yo-yo hand down, a hand on the hip
    point = dict(K0, lf=62, la1=20, la2=10, smile=0.2, brow=0.6)
    palm = dict(K0, la1=150, la2=150, ra1=34, ra2=-112, smile=0.8, brow=-0.4, head=10)   # facepalm, laughing
    k = [(0, dict(point, lf=40)), (0.3, point), (T['l1'] + L(1)['dur'], point), (T['l1'] + L(1)['dur'] + 0.4, K0),
         (T['l4'] + 0.3, dict(K0, smile=0.9, brow=-0.5)), (T['gate'], dict(K0, smile=0.9, brow=-0.5)),
         (T['wide2'], K0), (T['proud'] + 0.2, K0), (T['proud'] + 0.6, palm), (TOTAL, palm)]
    P = dict(track(t, k))
    if t < 0.9:                                       # cold open: he hops into the shout
        P['bob'] = 34 * math.sin(math.pi * min(1.0, t / 0.35)) * math.exp(-t * 2.2)
    if t > T['proud'] + 0.5:
        P['bob'] = P.get('bob', 0) + 5 * abs(math.sin(2 * math.pi * 3.0 * t))
    return P


def vicky_pose(t):
    V0 = dict(la1=10, la2=8, ra1=10, ra2=8, brow=-0.1, smile=0.8, look=0.0)
    left = dict(V0, lf=34, la1=16, la2=40)            # the selfie stick held up in front of him (to the left, where he faces)
    hype = dict(left, ra1=60, ra2=-40, smile=1.0, brow=-0.5)
    lol = dict(left, ra1=34, ra2=-112, smile=1.0, brow=-0.4, head=6)
    k = [(0, left), (T['l3'] + 0.2, left), (T['l3'] + 0.55, hype), (T['l3'] + L(3)['dur'], hype), (T['l3'] + L(3)['dur'] + 0.4, left),
         (T['l4'] + 0.6, dict(left, smile=0.4, brow=0.6)), (T['wide2'], left), (T['proud'] + 0.3, left), (T['proud'] + 0.7, lol), (TOTAL, lol)]
    return dict(track(t, k))


# ================================================================== props on Nanaji
PHONE_W, PHONE_H = 62.0, 112.0


def phone(c, hand, s, t, at_ear=False):
    """His phone in the right hand: buzzing and glowing while it rings."""
    hx, hy = hand
    buzz = 3.5 * math.sin(t * 70) if ringing(t) else 0.0
    w, h = PHONE_W * s, PHONE_H * s
    cx, cy = hx + buzz, hy - h * (0.2 if at_ear else 0.38)
    c.poly([(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)], '#1b1b22', 3)
    if not at_ear:
        lit = '#7fd3ff' if ringing(t) else '#3a5f7a'
        c.poly([(cx - w / 2 + 6 * s, cy - h / 2 + 8 * s), (cx + w / 2 - 6 * s, cy - h / 2 + 8 * s), (cx + w / 2 - 6 * s, cy + h / 2 - 8 * s),
                (cx - w / 2 + 6 * s, cy + h / 2 - 8 * s)], lit, 0)
        if ringing(t):
            c.oval(cx - 12 * s, cy + 30 * s, 8 * s, 8 * s, '#3cc85a', 0)
            c.oval(cx + 12 * s, cy + 30 * s, 8 * s, 8 * s, '#e0412f', 0)
    if ringing(t):                                    # ring waves
        for q in range(2):
            u = (t * 1.8 + q * 0.5) % 1.0
            r = (40 + 70 * u) * s
            c.stroke([(cx + r * math.cos(a), cy - 20 * s + r * math.sin(a)) for a in np.linspace(-1.1, -0.3, 6)], 4 * (1 - u) + 1, '#ffd60a', n=2)
            c.stroke([(cx - r * math.cos(a), cy - 20 * s + r * math.sin(a)) for a in np.linspace(-1.1, -0.3, 6)], 4 * (1 - u) + 1, '#ffd60a', n=2)
        life.mark(c, 'ringing phone')


def glove(c, hand, s, rot=0.0):
    hx, hy = hand
    c.oval(hx, hy, 30 * s, 34 * s, WOOL, 3, rot=rot)
    c.stroke([(hx - 26 * s, hy + 20 * s), (hx + 26 * s, hy + 20 * s)], 9 * s, WOOL2, n=1)
    c.oval(hx + 22 * s, hy - 6 * s, 11 * s, 16 * s, WOOL, 2.5, rot=0.5)          # the thumb
    for k in (-12, 0, 12):                            # the knit
        c.stroke([(hx + k * s, hy - 24 * s), (hx + k * s, hy + 10 * s)], 2, '#a8242c', n=1)


def glove_left(t):
    """Where the left glove is: 'hand' (on), or a point of its flight off and back on (0 = on the hand, 1 = on his shoulder)."""
    if t < T['off']:
        return 0.0
    if t < T['on']:
        return min(1.0, (t - T['off']) / 0.35)
    return max(0.0, 1.0 - (t - T['on']) / 0.35)


def draw_nanaji(c, x, y, t, P):
    P = dict(P)
    at_ear = P['ra1'] > 110
    info = ig.nanaji(c, x, y, t=t, prop=None, **P)
    s = ig.SCALE['nanaji']
    phone(c, info['hand_r'], s, t, at_ear)
    glove(c, info['hand_r'], s)
    u = glove_left(t)
    if u <= 0.0:
        glove(c, info['hand_l'], s)
    else:                                             # flies in an arc to his shoulder (shawl) and back
        sh = (info['head'][0] - 70 * s, info['head'][1] + 170 * s)
        hx, hy = info['hand_l']
        gx = hx + (sh[0] - hx) * ease(u)
        gy = hy + (sh[1] - hy) * ease(u) - 90 * s * math.sin(math.pi * u)
        glove(c, (gx, gy), s, rot=4 * u)
    return info


# ================================================================== the places
WINTER_SKY = ('#9fd3f0', '#eaf6fb')


def aangan(c, t):
    """Their courtyard on a sunny winter morning: a pink-washed wall with a door (a curtain in the breeze) and a window,
    a quilt and sweaters drying on the line, a charpai with a sleeping cat, a coal angithi with a kettle steaming,
    hens pecking, a neem tree over the wall, clouds and birds."""
    with c.far(0.35):
        c.vgrad(0, 1000, *WINTER_SKY)
        life.clouds(c, t, y=300, n=3, speed=12, seed=7, scale=0.7)
        life.birds(c, t, n=3, y=380, speed=55, seed=8, size=0.7)
        for k in range(5):                            # soft winter-sun rays from the top left
            a = 0.55 + 0.08 * k
            c.poly([(-60, -60), (-60 + 2400 * math.cos(a - 0.02), -60 + 2400 * math.sin(a - 0.02)),
                    (-60 + 2400 * math.cos(a + 0.02), -60 + 2400 * math.sin(a + 0.02))], mixc('#eaf6fb', '#fff6c8', 0.5 + 0.3 * math.sin(t * 0.9 + k)), 0)
    with c.far(0.6):
        life.tree(c, 930, 1000, h=620, t=t, kind='round', seed=4, wind=0.9, leaf='#4a9a44')
        c.poly([(-200, 720), (1300, 720), (1300, 1000), (-200, 1000)], '#e7b8a8', 3)          # the far side of the courtyard wall
        for x in range(-200, 1300, 90):
            c.stroke([(x, 720), (x, 1000)], 1.5, '#d49c8a', n=1)
    # the house: wall, door with a curtain, window
    c.poly([(-40, 560), (640, 560), (640, 1260), (-40, 1260)], '#f2c9b8', 3)
    c.poly([(-40, 540), (660, 540), (660, 580), (-40, 580)], '#c98f7a', 3)
    c.poly([(70, 760), (250, 760), (250, 1260), (70, 1260)], '#5a3a2a', 4)
    life.curtain(c, 70, 760, 180, 470, t, color='#2a9d8f', wind=0.7)
    c.poly([(390, 760), (560, 760), (560, 960), (390, 960)], '#3a4a66', 5, '#7a5636')
    for x in (432, 474, 516):
        c.stroke([(x, 764), (x, 956)], 4, '#6b6f78')
    # washing line: a quilt and sweaters in the sun
    life.clothesline(c, 600, 820, 1090, 780, t, n=4, seed=11, wind=0.8, colors=('#e8b53a', '#7c5aa8', '#d9534f', '#3f8fc4'))
    # the ground
    c.poly([(-40, 1250), (1120, 1250), (1120, 1920), (-40, 1920)], '#e3c99a', 0)
    for k in range(10):
        c.stroke([(-40, 1290 + k * 70), (1120, 1290 + k * 70)], 2, '#d2b583', n=1)
    # charpai with a sleeping cat, behind on the right
    c.poly([(660, 1270), (1060, 1270), (1060, 1300), (660, 1300)], '#8a5a3c', 3)
    for x in (670, 1050):
        c.stroke([(x, 1300), (x, 1380)], 9, '#6b4a2e', n=1)
    for k in range(9):
        c.stroke([(680 + k * 44, 1272), (700 + k * 44, 1298)], 2, '#d9c19a', n=1)
    c.blob([(700, 1272), (720, 1236), (900, 1232), (930, 1272)], '#7c5aa8', 3, n=4)                 # a folded razai
    life.cat(c, 990, 1268, 0.5, t, flip=True, color='#e8a050', eyes='#3a7a3a')
    # the angithi with a steaming kettle, left front
    c.poly([(-10, 1410), (110, 1410), (95, 1500), (5, 1500)], '#6b6f78', 3)
    life.fire(c, 50, 1405, t, s=0.5, sparks=3, seed=2)
    c.blob([(10, 1395), (20, 1340), (90, 1340), (100, 1395)], '#c9d2dc', 3, n=4)
    life.smoke(c, 100, 1330, t, n=5, rise=260, drift=40, color='#f4f4f4', to='#eaf6fb', seed=3, size=0.6)
    # hens pecking at the back
    life.hen(c, 520, 1320, 0.45, t, seed=1)
    life.hen(c, 600, 1335, 0.42, t, flip=True, seed=2)


NEIGHBOUR = toon.Villager(skin='#b9794c', kurta='#8a5a9a', lower='#f1ecdf', lower_kind='pants', hair='#1c1512', scarf='#e8b53a',
                          sleeves='full', moustache='#1c1512')


def gali(c, t):
    """The lane outside: their courtyard wall with the open green gate on the left, bright houses across, a kite in
    the winter sky, birds on the wire, a neighbour in a muffler with a bundle, a dog."""
    with c.far(0.3):
        c.vgrad(0, 900, *WINTER_SKY)
        life.clouds(c, t, y=250, n=4, speed=15, seed=5, scale=0.8)
        life.birds(c, t, n=4, y=330, speed=70, seed=6)
        kx, ky = 760 + 40 * math.sin(t * 0.8), 300 + 25 * math.sin(t * 1.3)          # a kite dancing
        c.poly([(kx, ky - 60), (kx + 45, ky), (kx, ky + 60), (kx - 45, ky)], '#e0412f', 3)
        c.stroke([(kx, ky - 60), (kx, ky + 60)], 2, '#7a1f1a', n=1)
        c.stroke([(kx, ky + 60), (kx - 20 * math.sin(t * 3), ky + 110), (kx + 10, ky + 150)], 3, '#f2b632')
        c.stroke([(kx, ky + 60), (1300, 1100)], 1.2, '#f4f0e6', n=1)
        life.mark(c, 'kite')
    with c.far(0.65):
        for k, (x0, x1, top, col) in enumerate(((380, 640, 520, '#f2c14e'), (640, 900, 600, '#8fc7a8'), (900, 1250, 500, '#e8846b'))):
            c.poly([(x0, top), (x1, top), (x1, 1280), (x0, 1280)], col, 3)
            for wx in (x0 + 50, x1 - 120):
                c.poly([(wx, top + 110), (wx + 70, top + 110), (wx + 70, top + 220), (wx, top + 220)], '#3a4a66', 3)
        c.stroke([(-100, 470), (1300, 430)], 2.5, '#2a2024')
        life.perched(c, 700, 448, 0.8, t, seed=1)
        life.perched(c, 780, 446, 0.8, t, seed=2)
    # their courtyard wall and the open gate, left
    c.poly([(-60, 760), (380, 760), (380, 1330), (-60, 1330)], '#f2c9b8', 3)
    c.poly([(-60, 740), (400, 740), (400, 780), (-60, 780)], '#c98f7a', 3)
    c.poly([(150, 860), (380, 860), (380, 1330), (150, 1330)], '#7a6a5a', 0)                 # the opening
    c.poly([(380, 860), (470, 900), (470, 1300), (380, 1330)], '#2f8f5a', 3)               # the gate leaf, swung open
    for k in range(4):
        y = 920 + k * 100
        c.stroke([(384, y), (466, y + 30)], 3, '#1f6a40', n=1)
    life.tree(c, 60, 860, h=520, t=t, kind='round', seed=9, wind=1.0, leaf='#4a9a44')
    c.poly([(-60, 1320), (1300, 1320), (1300, 1920), (-60, 1920)], '#cdb48a', 0)
    c.poly([(-60, 1320), (1300, 1320), (1300, 1350), (-60, 1350)], '#a8906a', 0)
    life.passerby(c, t, NEIGHBOUR, x0=-160, x1=1260, y=1380, s=0.42, t0=T['gate'] - 1.2, speed=1.3, carry='bundle')
    life.dog(c, 960, 1520, 0.6, t, flip=True, wag=1.0, color='#c98a4a')
    with c.far(1.2):
        life.grass(c, -100, 1180, 1910, t, n=10, h=70, seed=4, wind=1.2, color='#5e9a3a')


def phone_insert(c, t):
    """His phone filling the frame: UNKNOWN NUMBER calling, the green and red buttons and, between them, a wobbly
    purple SICNORP? button; a red woollen thumb pokes the green one and nothing happens."""
    c.vgrad(0, 1920, '#efe6cf', '#d9ccb0')            # his kurta behind, out of focus
    for k in range(8):
        x = (k * 173 + 30 * t * (1 + k % 3)) % 1300 - 110
        c.oval(x, 300 + (k * 233) % 1400, 60 + 20 * (k % 3), 60 + 20 * (k % 3), mixc('#f6efdc', '#fff9e6', (k % 2) * 0.6), 0)
    life.mark(c, 'bokeh')
    bz = 5 * math.sin(t * 70)                         # the whole phone buzzes
    sx0, sy0, sx1, sy1 = 270 + bz, 380, 810 + bz, 1500
    c.poly([(sx0 - 30, sy0 - 40), (sx1 + 30, sy0 - 40), (sx1 + 30, sy1 + 40), (sx0 - 30, sy1 + 40)], '#1b1b22', 5)
    c.poly([(sx0, sy0), (sx1, sy0), (sx1, sy1), (sx0, sy1)], '#20305a', 0)
    cx = (sx0 + sx1) / 2
    for q in range(3):                                # rings round the caller's picture
        u = (t * 1.2 + q / 3) % 1.0
        c.oval(cx, 690, 90 + 120 * u, 90 + 120 * u, None, 5 * (1 - u) + 1, '#7fd3ff')
    c.oval(cx, 690, 90, 90, '#6b7fa8', 4, '#f4f0e6')
    c.oval(cx, 665, 34, 34, '#f4f0e6', 0)
    c.blob([(cx - 60, 760), (cx - 50, 715), (cx + 50, 715), (cx + 60, 760)], '#f4f0e6', 0, n=4)
    life.mark(c, 'ringing phone')
    # the buttons
    c.oval(sx0 + 110, 1330, 62, 62, '#3cc85a', 4, '#f4f0e6')
    c.oval(sx1 - 110, 1330, 62, 62, '#e0412f', 4, '#f4f0e6')
    wob = 1 + 0.08 * math.sin(t * 7)
    c.oval(cx, 1170, 64 * wob, 64 / wob, '#8e44ad', 5, '#ffd60a', rot=0.15 * math.sin(t * 5))
    # the red woollen thumb, poking the green button again and again
    u = (t * 3.2) % 1.6
    poke = max(0.0, math.sin(min(u, 1.0) * math.pi * 3)) if u < 1.0 else 0.0
    gx, gy = sx0 + 150 + 40 * (1 - poke), 1470 - 120 * poke
    c.tube([(gx + 140, gy + 380), (gx + 60, gy + 140), (gx, gy)], 120, WOOL, 4)
    c.oval(gx, gy, 66, 74, WOOL, 4, rot=-0.4)
    for k in (-28, 0, 28):
        c.stroke([(gx + k, gy - 50), (gx + k + 30, gy + 60)], 3, '#a8242c', n=1)
    c.stroke([(gx + 60, gy + 250), (gx + 220, gy + 200)], 24, WOOL2, n=1)
    if poke > 0.8:                                    # nothing happens: a grey "?" puff where he pokes
        c.oval(gx - 60, gy - 110, 26, 26, '#c9c2b0', 3)


def science(c, t):
    """The fact as a picture: a bare finger on the screen pulls a little spark of charge (the screen lights up, a
    tick); the woollen glove next to it stops the sparks (a cross)."""
    c.vgrad(0, 1920, '#183a5a', '#2a6a8a')
    for k in range(14):                               # drifting specks
        x = (k * 97 + 25 * t * (1 + k % 3)) % 1180 - 50
        y = (k * 211 + 40 * t) % 1900
        c.oval(x, y, 6, 6, '#5fa8d0', 0)
    life.mark(c, 'specks')
    # the screen, seen from above as a glass slab with its grid of wires
    c.poly([(80, 1060), (1000, 1060), (1040, 1180), (40, 1180)], '#9fd6f2', 4)
    for k in range(1, 12):
        x0 = 80 + k * 920 / 12
        c.stroke([(x0, 1062), (x0 - 40 + 80 * k / 12, 1178)], 2, '#5aa6d0', n=1)
    for y in (1090, 1120, 1150):
        c.stroke([(70, y), (1010, y)], 2, '#5aa6d0', n=1)
    lt = t - T['sci']
    down = ease_out(min(1.0, lt / 0.5))
    # left: the bare finger
    fx, fy = 300, 1060 - 260 * (1 - down)
    c.tube([(fx + 40, fy - 600), (fx + 10, fy - 250), (fx, fy - 40)], 110, '#c68a5e', 4)
    c.oval(fx + 18, fy - 70, 30, 22, '#f2d3b8', 2)
    # right: the gloved finger
    gx, gy = 780, 1060 - 260 * (1 - down)
    c.tube([(gx - 40, gy - 600), (gx - 10, gy - 250), (gx, gy - 46)], 140, WOOL, 4)
    for k in range(5):
        c.stroke([(gx - 60, gy - 520 + k * 100), (gx + 60, gy - 500 + k * 100)], 3, '#a8242c', n=1)
    c.stroke([(gx - 80, gy - 560), (gx + 70, gy - 540)], 30, WOOL2, n=1)
    if down > 0.95:
        for q in range(3):                            # sparks: up into the finger, stopped at the glove
            u = (t * 2.4 + q / 3) % 1.0
            for x0, top, ok in ((fx, fy - 30, True), (gx, gy - 20, False)):
                yb = 1065 - (1065 - (top if ok else top + 30)) * u
                x1 = x0 - 40 + q * 40
                if ok or u < 0.85:
                    zz = [(x1, 1065), (x1 + 12, (1065 + yb) / 2 + 8), (x1 - 10, (1065 + yb) / 2 - 8), (x1 + 4, yb)]
                    c.stroke(zz, 6, '#ffd60a', n=1)
        r = 60 + 60 * ((t * 1.5) % 1.0)              # the screen answers the finger: a ripple and a tick
        c.oval(fx, 1120, r, r * 0.3, None, 4, '#ffffff')
        c.stroke([(fx - 160, 900), (fx - 120, 940), (fx - 50, 850)], 16, '#3cc85a', n=1)
        c.stroke([(gx + 90, 850), (gx + 170, 930)], 16, '#e0412f', n=1)          # a cross for the glove
        c.stroke([(gx + 170, 850), (gx + 90, 930)], 16, '#e0412f', n=1)
    life.mark(c, 'sparks')


# ================================================================== camera and frames
def camera(s, t):
    lt, d = t - s['start'], s['end'] - s['start']
    u = ease(lt / d)
    sid = s['id']
    if sid == 'open':
        two = [(NX, FY, 0.88), (KX, FY, 0.66)]
        z0, x0, y0 = toon.framing(two, 1.12, lead=-30, head_room=0.27)
        z1, x1, y1 = toon.framing(two, 1.22, lead=-50, head_room=0.25)
        return z0 + (z1 - z0) * u, x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
    if sid == 'wide':
        three = [(NX, FY, 0.88), (KX, FY, 0.66), (VX, FY, 0.94)]
        z0, x0, y0 = toon.framing(three, 0.98, lead=20)
        z1, x1, y1 = toon.framing(three, 1.05, lead=-10)
        return z0 + (z1 - z0) * u, x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
    if sid in ('wide2', 'ring'):
        three = [(NX, FY, 0.88), (KX, FY, 0.66), (VX, FY, 0.94)]
        if sid == 'wide2':
            z0, x0, y0 = toon.framing(three, 1.02, lead=-40)
            z1, x1, y1 = toon.framing(three, 1.1, lead=-90)
        else:
            z0, x0, y0 = toon.framing([(NX, FY, 0.88), (KX, FY, 0.66)], 1.2, lead=-40)
            z1, x1, y1 = toon.framing([(NX, FY, 0.88), (KX, FY, 0.66)], 1.3, lead=-60)
        return z0 + (z1 - z0) * u, x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
    if sid == 'gate':
        mw = MASTER_WALK.at(t)
        z, x, y = toon.framing([(mw['x'], mw['y'], mw['s'])], 1.0, lead=-80)
        return z, x, y
    if sid == 'ins':
        return 1.0 + 0.06 * u, 540, 960
    return 1.0 + 0.05 * u, 540, 960                     # science


def scene(t):
    s = next((x for x in SHOTS if x['start'] <= t < x['end']), SHOTS[-1])
    sid = s['id']
    c = toon.Canvas(W, H)
    c.cam(*camera(s, t))
    if sid in ('open', 'wide', 'wide2', 'ring'):
        aangan(c, t)
        PN = alive(nanaji_pose(t), 'nanaji', t, 0.4)
        PK = alive(tinku_pose(t), 'tinku', t, 2.0)
        draw_nanaji(c, NX, FY, t, PN)
        if sid == 'open' or t >= T['wide']:
            tl = toon.TALK if (speaking(1, t) or speaking(2, t) or speaking(6, t) or speaking(7, t) or t < T['wide']) else 0.45
            ig.tinku(c, KX, FY, t=t, turn=toon.face_to(KX, NX, tl), **PK)
        if sid != 'open':
            PV = alive(vicky_pose(t), 'vicky', t, 0.3)
            if t < T['l3'] + 0.95:
                ig.vicky(c, t=t, stick=0.22, **VICKY_IN.at(t), **PV)
            else:
                ig.vicky(c, VX, FY, t=t, stick=0.22, turn=toon.face_to(VX, NX), **PV)
    elif sid == 'ins':
        phone_insert(c, t)
    elif sid == 'gate':
        gali(c, t)
        up = track(t, [(T['l5'], 0.0), (T['l5'] + 0.3, 0.0), (T['l5'] + 0.7, 0.8), (TOTAL, 0.8)])
        P = dict(la1=10, la2=8, ra1=track(t, [(T['l5'], 8), (T['l5'] + 0.6, 60), (TOTAL, 60)]), ra2=20, brow=-0.2, smile=0.7,
                 look=-0.2, head=-3 if t > T['l5'] else 0)
        P = alive(P, 'masterji', t, 0.7)
        ig.masterji(c, t=t, up=up, **MASTER_WALK.at(t), **P)
    else:
        science(c, t)
    return c.out(), s


def sign_img(top, big, col=(255, 214, 10)):
    """A pop-up sign board: wooden frame, the fact in big letters."""
    from PIL import Image, ImageDraw
    fb, fs = font(ANTON, 92), font(POP_B, 40)
    w = int(max(fb.getlength(big), fs.getlength(top))) + 90
    h = 210
    im = Image.new('RGBA', (w, h + 60), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((w // 2 - 70, h - 10, w // 2 - 50, h + 60), fill=(122, 82, 50, 255))
    d.rectangle((w // 2 + 50, h - 10, w // 2 + 70, h + 60), fill=(122, 82, 50, 255))
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=26, fill=(122, 82, 50, 255))
    d.rounded_rectangle((12, 12, w - 13, h - 13), radius=18, fill=(250, 244, 226, 255))
    d.text((w // 2, 52), top, font=fs, fill=(60, 40, 30, 255), anchor='mm')
    d.text((w // 2, 135), big, font=fb, fill=col + (255,), anchor='mm', stroke_width=4, stroke_fill=(42, 32, 36, 255))
    return np.asarray(im).astype(np.float32) / 255


class Composer:
    def __init__(self):
        self.badge = pill('NANAJI VS PHONE · PART 1', font(POP_B, 34), fill=(224, 65, 47, 235))
        self.hook1 = plain('SICNORP BUTTON', font(ANTON, 124), fg=YELLOW + (255,), stroke=9)
        self.hook2 = plain('KAHAN HAI?', font(ANTON, 112), fg=(255, 255, 255, 255), stroke=9)
        self.handle = plain('@bablu.masterji', font(POP_M, 30), fg=(255, 255, 255, 190), stroke=2)
        self.card = EndText('KAL 4 BAJE', 'NAYA SAWAAL')
        self.signs = [(T['sign1'], sign_img('TOUCH SCREEN PEHCHANTI HAI', 'UNGLI KI HALKI BIJLI'), 330),
                      (T['sign2'], sign_img('OON KA DASTANA', 'BIJLI BLOCK!', (224, 65, 47)), 1420)]
        self.caller = plain('UNKNOWN NUMBER', font(ANTON, 58), fg=(255, 255, 255, 255), stroke=3)
        self.calling = plain('calling...', font(POP_M, 38), fg=(200, 230, 255, 255), stroke=0)
        self.sic = plain('SICNORP?', font(ANTON, 50), fg=YELLOW + (255,), stroke=4)
        self.vlog = plain('#SICNORP', font(ANTON, 60), fg=(255, 255, 255, 255), stroke=5)
        f = font(KALAM, 70)
        self.subs = []
        for Lr in VLINES:
            ws = [w['w'] for w in Lr['words']]
            rows, space_ = layout_words(ws, f)
            for mw in range(900, 300, -30):
                r2, sp2 = layout_words(ws, f, mw)
                if len(r2) != len(rows):
                    break
                rows, space_ = r2, sp2
            states = [render_text_block(rows, space_, f, (lambda i, k=k: YELLOW + (255,) if i == k else (255, 255, 255, 255)), lh=92)
                      for k in range(-1, len(ws))]
            self.subs.append(dict(start=Lr['start'], end=Lr['start'] + Lr['dur'] + 0.15, times=[Lr['start'] + w['t'] for w in Lr['words']],
                                  states=states))

    def frame(self, t):
        out, s = scene(t)
        out = np.ascontiguousarray(out)
        lt = t - s['start']
        if lt < 0.08 and s['start'] > 0:
            out = (out * (0.6 + 5 * lt)).astype(np.uint8)
        if t >= T['card']:
            out = self.card.draw(out, t - T['card'])
            blit(out, self.handle, W // 2 - self.handle.shape[1] // 2, 1838, 1.0)
            return out
        blit(out, self.badge, W // 2 - self.badge.shape[1] // 2, 60, 1.0)
        a = min(1.0, max(0.0, (T['l2'] + 0.6 - t) / 0.35))         # the hook, big, from the very first frame
        if a > 0:
            pop = 1 + 0.10 * math.exp(-t / 0.15) * math.cos(t * 20)
            h1 = cv2.resize(self.hook1, None, fx=pop, fy=pop, interpolation=cv2.INTER_LINEAR)
            blit(out, h1, W // 2 - h1.shape[1] // 2, 235 - h1.shape[0] // 2, a)
            blit(out, self.hook2, W // 2 - self.hook2.shape[1] // 2, 365 - self.hook2.shape[0] // 2, a)
        if s['id'] == 'ins':
            bz = int(5 * math.sin(t * 70))
            blit(out, self.caller, W // 2 + bz - self.caller.shape[1] // 2, 870 - self.caller.shape[0] // 2, 1.0)
            blit(out, self.calling, W // 2 + bz - self.calling.shape[1] // 2, 945 - self.calling.shape[0] // 2, 1.0)
            blit(out, self.sic, W // 2 + bz - self.sic.shape[1] // 2, 1060 - self.sic.shape[0] // 2, 1.0)
        if s['id'] == 'sci':
            for t0, im, y in self.signs:
                if t >= t0:
                    u = t - t0
                    sc = 0.85 * (0.3 + 0.7 * ease_out(min(1.0, u / 0.22))) + 0.08 * math.sin(min(u, 0.6) * 18) * math.exp(-u * 6)
                    si = cv2.resize(im, None, fx=sc, fy=sc, interpolation=cv2.INTER_LINEAR)
                    blit(out, si, W // 2 - si.shape[1] // 2, y - si.shape[0] // 2, min(1.0, u / 0.1))
        if s['id'] in ('wide', 'wide2') and a <= 0:        # Vicky's vlog badge (after the hook)
            on = (t * 1.6) % 1.0 < 0.6
            cv2.circle(out, (90, 175), 14, (235, 32, 32) if on else (120, 20, 20), -1, cv2.LINE_AA)
            blit(out, self.vlog, 120, 175 - self.vlog.shape[0] // 2, 1.0)
        for it in self.subs:
            if it['start'] - 0.05 <= t < it['end']:
                k = sum(1 for x in it['times'] if x <= t) - 1
                img = it['states'][k + 1]
                fade = min(1.0, (t - it['start'] + 0.05) / 0.12, (it['end'] - t) / 0.12)
                sy = 1690 if s['id'] in ('sci', 'ins') else 1560
                blit(out, img, W // 2 - img.shape[1] // 2, sy - img.shape[0] // 2, fade)
        blit(out, self.handle, W // 2 - self.handle.shape[1] // 2, 1838, 1.0)
        return out


# ================================================================== sound
def ringtone(d, seed=15):
    """An original phone ring: a bright two-note 'tring-tring' pattern (code-made, no copied audio)."""
    n = int(d * SR)
    tt = np.arange(n) / SR
    out = np.zeros(n)
    for k in range(int(d / 1.6) + 1):
        for j, f in enumerate((1318.5, 1567.98, 1318.5, 1567.98)):
            t0 = k * 1.6 + j * 0.12
            s0, s1 = int(t0 * SR), int((t0 + 0.1) * SR)
            if s0 >= n:
                break
            s1 = min(n, s1)
            seg = tt[s0:s1] - t0
            out[s0:s1] += (np.sin(2 * np.pi * f * seg) + 0.3 * np.sin(4 * np.pi * f * seg)) * np.exp(-seg * 18) * 0.5
    return out


def mix():
    n = int(TOTAL * SR) + SR
    out = np.zeros((2, n))
    vo = np.zeros(n)

    def put(x, t, g=1.0):
        s = int(max(0.0, t) * SR)
        if x.ndim == 1:
            x = np.stack([x, x])
        e = min(n, s + x.shape[1])
        out[:, s:e] += x[:, :e - s] * g

    for Lr in VLINES:
        put(sfx.voice(read_wav(HERE / 'voice' / f"{Lr['key']}.wav")), Lr['start'], 1.0)
        vo[int(Lr['start'] * SR):int((Lr['start'] + Lr['dur']) * SR)] = 1
    env = smooth(smooth(vo, int(SR * 0.12)), int(SR * 0.12))
    duck = 1 - 0.6 * np.clip(env, 0, 1)
    # the phone ringing from frame 1 until he answers, and again at the end
    r1 = ringtone(T['gate'] + 0.1)
    m1 = min(len(r1), n)
    out[:, :m1] += r1[:m1] * 0.22 * duck[:m1]
    r1b = ringtone(max(0.1, T['tap'] - T['wide2']))
    s0 = int(T['wide2'] * SR)
    out[:, s0:s0 + len(r1b)] += r1b * 0.22 * duck[s0:s0 + len(r1b)]
    r2 = ringtone(T['card'] + 0.4 - T['ring2'])
    s0 = int(T['ring2'] * SR)
    m2 = min(len(r2), n - s0)
    out[:, s0:s0 + m2] += r2[:m2] * 0.25
    put(sfx.whoosh(0.35), 0.0, 0.45)
    for s in SHOTS[1:]:
        put(sfx.whoosh(0.3), s['start'] - 0.08, 0.3)
    k = 0
    while T['wide'] + k * 0.42 < T['l3'] + 0.9:       # Vicky's steps
        put(sfx.footstep(0.7), T['wide'] + k * 0.42, 0.35)
        k += 1
    k = 0
    while T['gate'] - 0.4 + k * 0.5 < T['l5']:        # Masterji's steps
        put(sfx.footstep(0.8), T['gate'] - 0.3 + k * 0.5, 0.4)
        k += 1
    for key in ('sign1', 'sign2'):
        put(sfx.plop(), T[key], 0.6)
    put(sfx.whoosh(0.3), T['off'], 0.35)              # the glove flies off ...
    put(sfx.click(), T['tap'], 0.6)                   # ... the tap that works
    put(sfx.whoosh(0.3), T['on'], 0.3)
    put(sfx.sting(), T['proud'] + 0.3, 0.22)
    tn = sfx.tune(TOTAL + 1, 'funky', seed=1215)      # a light, original funny tune under the whole skit
    m = min(n, tn.shape[1])
    fade = np.clip(np.arange(m) / (SR * 0.6), 0, 1) * np.clip((TOTAL - np.arange(m) / SR) / 0.8, 0, 1)
    out[:, :m] += tn[:, :m] * 0.13 * (1 - 0.35 * np.clip(env[:m], 0, 1)) * fade
    out = np.tanh(out * 1.1) * 0.9
    return out[:, :int(TOTAL * SR)]


# ================================================================== main
def main(argv):
    cmd = argv[0] if argv else 'plan'
    if cmd == 'plan':
        for s in SHOTS:
            print(f"{s['id']:7s} {s['start']:6.2f} {s['end']:6.2f}  {s['place']}")
        for Lr in VLINES:
            print(f"  L{Lr['n']} {Lr['who']:8s} {Lr['start']:6.2f}-{Lr['start'] + Lr['dur']:6.2f}  {Lr['text']}")
        line, bad = variety(SHOTS, TOTAL)
        print(line)
        for b in bad:
            print('  FIX:', b)
        print('total', round(TOTAL, 2))
        return
    C = Composer()
    if cmd == 'stills':
        outd = HERE / 'stills'
        outd.mkdir(exist_ok=True)
        for tv in [float(v) for v in argv[1].split(',')]:
            cv2.imwrite(str(outd / f't{tv:05.2f}.jpg'), cv2.cvtColor(C.frame(tv), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])
        return
    if cmd == 'video':
        out = HERE / 'out'
        out.mkdir(exist_ok=True)
        vid = HERE / 'video_noaudio.mp4'
        nf = int(round(TOTAL * FPS))
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                              '-i', '-', '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', str(vid)],
                             stdin=subprocess.PIPE)
        for k in range(nf):
            p.stdin.write(C.frame(k / FPS).tobytes())
            if k % 150 == 0:
                print('frame', k, '/', nf, flush=True)
        p.stdin.close()
        if p.wait() != 0:
            raise SystemExit('encode failed')
        write_wav(HERE / 'mix.wav', mix())
        final = out / 'Skit_Sicnorp.mp4'
        tmp = out / 'final.part.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(vid), '-i', str(HERE / 'mix.wav'), '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                        '-shortest', '-movflags', '+faststart', str(tmp)], check=True)
        os.replace(tmp, final)
        print('done', final, round(TOTAL, 2))


if __name__ == '__main__':
    main(sys.argv[1:])
