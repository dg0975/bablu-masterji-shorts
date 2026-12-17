"""'GM time': the Instagram comedy-science skit of 17 Dec 2026 (new engine, cast from anim/cast/instagram.py).
Trend: "GM time", the made-up third time of day beside AM and PM ("6:24 GM"), from the Instagram "third option"
wave of invented words (pord, sicnorp, trian, pleccative numbers, GM time; ThePrint 12 Dec 2026).
Winter noon on the roof: Nanaji dozes on his feet in the sun, his radio on the parapet. Vicky walks in vlogging:
"GM time, guys! Na AM, na PM!" Nanaji wakes: "GM? Good morning? Bhari dopahar mein?" Tinku (yo-yo going): "Nanaji,
GM mein parchhai gayab ho jaati hai!" Nanaji looks down at his tiny shadow: "Haaye! Meri parchhai kaun le gaya?"
Masterji on the next roof, pointer to the sun: "Koi nahi le gaya! Dopahar mein suraj sabse upar hota hai, to
parchhai sabse chhoti. AM-PM ka M yahi dopahar hai!" (a board: the sun climbs its arc, the shadow shrinks; AM, M,
PM). Nanaji: "Achha, M maane meal time! Khana lao!" Tinku: "Nanaji ke teen time: khana, sona, phir sona." Nanaji
dozes off again on his feet (loop to the first frame).
Fact: a.m. = ante meridiem (before midday), p.m. = post meridiem (after midday); at (solar) noon the Sun crosses
the meridian and is at its highest, so shadows are the shortest of the day (NIST "Times of day" FAQ;
timeanddate.com "What is solar noon?").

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
WHO = ['vicky', 'nanaji', 'tinku', 'nanaji', 'masterji', 'nanaji', 'tinku']
YELLOW = (255, 214, 10)
GAP = 0.18


def L(n):
    return LINES[n - 1]


def wt(n, word):
    """When a word of line n is spoken, from the start of the line."""
    for w in L(n)['words']:
        if w['w'].strip('!?,.।:\'"').startswith(word):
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
    T['wake'] = T['l2'] - 0.3                          # Nanaji jolts awake
    T['talk'] = T['l2'] - 0.05                          # cut to the two-shot on the roof
    T['l3'] = T['l2'] + L(2)['dur'] + GAP
    T['farsh'] = T['l3'] + L(3)['dur'] + 0.1           # insert: Nanaji's feet and his tiny shadow
    T['l4'] = T['farsh'] + 0.15
    T['padosi'] = T['l4'] + L(4)['dur'] + 0.2          # the next roof: Masterji with his pointer
    T['l5'] = T['padosi'] + 0.4
    T['sci'] = T['l5'] + wt(5, 'दोपहर') - 0.1          # the board: the sun climbs its arc, the shadow shrinks
    T['sign1'] = T['l5'] + wt(5, 'छोटी')
    T['sign2'] = T['l5'] + wt(5, 'AM')
    T['back'] = T['l5'] + L(5)['dur'] + 0.3            # back on the roof
    T['l6'] = T['back'] + 0.15
    T['khana'] = T['l6'] + wt(6, 'खाना') - 0.1
    T['l7'] = T['l6'] + L(6)['dur'] + GAP
    T['doze'] = T['l7'] + wt(7, 'फिर')                 # Nanaji dozes off again (loop)
    T['card'] = T['l7'] + L(7)['dur'] + 0.75
    T['end'] = T['card'] + EndText.LEN
    cuts = [('open', 0.0, 'chhat'), ('talk', T['talk'], 'chhat'), ('farsh', T['farsh'], 'farsh'), ('padosi', T['padosi'], 'padosi'),
            ('sci', T['sci'], 'science'), ('back', T['back'], 'chhat'), ('roast', T['l7'] - 0.05, 'chhat')]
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


def alive(P, who, t, ph):
    m = mouth(who, t)
    P = dict(P)
    P['bob'] = P.get('bob', 0) + 4 * math.sin(2 * math.pi * t / 3.1 + ph) + 6 * m
    P['lean'] = P.get('lean', 0) + 0.8 * math.sin(2 * math.pi * t / 4.3 + ph)
    P['head'] = P.get('head', 0) + 1.5 * math.sin(2 * math.pi * t / 3.7 + ph) + 2.5 * m * math.sin(2 * math.pi * 2.2 * t)
    P['blink'] = max(P.get('blink', 0), toon.blink_at(t, ph))
    P['mouth'] = m
    return P


def asleep(t):
    """0 = awake, 1 = dozing (eyes shut, head down): asleep at the start, awake from the jolt, asleep again at the end."""
    if t < T['wake']:
        return 1.0
    if t < T['doze']:
        return max(0.0, 1.0 - (t - T['wake']) / 0.12)
    return ease(min(1.0, (t - T['doze']) / 0.8))


# ================================================================== where people stand
NX, KX, VX, FY = 270.0, 545.0, 905.0, 1600.0           # Nanaji, Tinku, Vicky; the roof floor line
VICKY_IN = toon.Walker([(-0.8, 1230, FY, ig.SCALE['vicky']), (T['l2'] - 0.1, VX, FY, ig.SCALE['vicky'], toon.face_to(VX, NX))],
                       rest=toon.face_to(VX, NX))
MX, MY = 600.0, 1640.0
MASTER_WALK = toon.Walker([(T['padosi'] - 0.5, 900, MY, ig.SCALE['masterji']),
                           (T['l5'] + 0.2, MX, MY, ig.SCALE['masterji'], -0.5)], rest=-0.5)


def nanaji_pose(t):
    """Nanaji on his stick in the winter sun: dozing, jolted awake, looking for his shadow, calling for food, dozing again."""
    N0 = dict(la1=12, la2=10, ra1=18, ra2=-20, brow=0.0, smile=0.3, look=0.0)
    doze = dict(N0, head=12, smile=0.4, brow=-0.2)
    jolt = dict(N0, la1=60, la2=20, brow=1.0, smile=-0.3, head=-6, lean=-3)
    huh = dict(N0, la1=40, la2=-110, brow=0.7, smile=-0.1, head=-8)                    # hand cupped to the ear
    look = dict(N0, la1=50, la2=30, brow=1.0, smile=-0.8, head=16, lean=8)            # bent over, looking for it
    calm = dict(N0, la1=20, la2=-80, brow=-0.1, smile=0.8)
    call = dict(N0, la1=110, la2=-120, brow=-0.3, smile=0.9, head=-8)                   # hand at the mouth: "khana lao!"
    k = [(0, doze), (T['wake'] - 0.05, doze), (T['wake'] + 0.12, jolt), (T['wake'] + 0.45, jolt), (T['l2'] + 0.6, huh),
         (T['l3'], huh), (T['l3'] + L(3)['dur'] - 0.4, dict(N0, brow=0.8, smile=-0.4)), (T['farsh'], look), (T['padosi'], look),
         (T['back'], dict(calm, smile=0.5)), (T['l6'] + 0.3, calm), (T['khana'] - 0.15, calm), (T['khana'] + 0.15, call),
         (T['l7'] - 0.1, call), (T['l7'] + 0.4, calm), (T['doze'], calm), (T['doze'] + 0.8, doze), (TOTAL, doze)]
    P = dict(track(t, k))
    z = asleep(t)
    P['blink'] = z
    if z > 0.5:
        P['bob'] = P.get('bob', 0) - 6 * math.sin(2 * math.pi * t / 2.6) ** 2                # slow sleepy nods
    if T['wake'] <= t < T['wake'] + 0.5:
        P['bob'] = P.get('bob', 0) + 26 * math.sin(math.pi * (t - T['wake']) / 0.5)          # jumps a little
    if T['farsh'] <= t < T['padosi']:
        P['head'] += 5 * math.sin(t * 7)                                                     # searching left and right
    return P


def tinku_pose(t):
    K0 = dict(la1=14, la2=10, ra1=34, ra2=-112, brow=-0.3, smile=0.6, look=0.0)          # yo-yo hand down, a hand on the hip
    point = dict(K0, la1=40, la2=0, lf=55, brow=-0.5, smile=0.9)                         # points at Nanaji's feet
    smug = dict(K0, brow=-0.5, smile=0.9)
    roast = dict(K0, la1=50, la2=-40, brow=-0.6, smile=1.0, head=-5)
    k = [(0, K0), (T['l3'] - 0.2, K0), (T['l3'] + 0.25, point), (T['l3'] + L(3)['dur'], point), (T['l3'] + L(3)['dur'] + 0.3, smug),
         (T['l7'] - 0.1, smug), (T['l7'] + 0.3, roast), (TOTAL, roast)]
    P = dict(track(t, k))
    if t < 1.0:                                      # bobbing with the yo-yo from frame 1
        P['bob'] = P.get('bob', 0) + 10 * math.sin(t * 7)
    return P


def vicky_pose(t):
    V0 = dict(la1=10, la2=8, ra1=10, ra2=8, brow=-0.1, smile=0.9, look=0.0)
    left = dict(V0, lf=20, la1=16, la2=40)            # the selfie stick up in front of him
    hype = dict(left, ra1=150, ra2=10, smile=1.0, brow=-0.5)
    shrug = dict(left, ra1=40, ra2=-60, smile=0.2, brow=0.6)
    k = [(0, hype), (T['l1'] + L(1)['dur'], hype), (T['l2'] + 0.3, left), (T['back'], shrug), (T['l7'] + 0.5, dict(shrug, smile=0.8)),
         (TOTAL, dict(shrug, smile=0.8))]
    return dict(track(t, k))


def shadow(c, x, y, s, length=0.18, floor='#c48a5c'):
    """A short noon shadow on the roof floor, falling a little to the right and back."""
    w = 70 * s
    L_ = 1000 * s * length
    c.blob([(x - w * 0.6, y - 4), (x + w * 0.5, y - 8), (x + w + L_ * 0.7, y + 6), (x + w * 0.2 + L_ * 0.6, y + 22), (x - w * 0.5, y + 10)],
           mixc(floor, '#3a2a30', 0.62), 0, n=4)


# ================================================================== the places
def noon_sky(c, t, top=0, bottom=1300):
    c.vgrad(top, bottom, '#5fb3ec', '#cde9f7')
    sx, sy = 120, 560                               # the winter noon sun, high up
    for q in range(12):
        a = q * math.pi / 6 + t * 0.5
        r0, r1 = 92 + 6 * math.sin(t * 3 + q), 130 + 10 * math.sin(t * 3 + q)
        c.stroke([(sx + r0 * math.cos(a), sy + r0 * math.sin(a)), (sx + r1 * math.cos(a), sy + r1 * math.sin(a))], 10, '#ffd60a', n=1)
    c.oval(sx, sy, 78, 78, '#ffc928', 4)
    life.mark(c, 'sun rays')


def kites(c, t, pts):
    for j, (x, y, col) in enumerate(pts):
        kx, ky = x + 22 * math.sin(t * 1.3 + j), y + 14 * math.sin(t * 1.9 + 2 * j)
        a = 0.25 * math.sin(t * 1.6 + j)
        q = [(0, -40), (32, 0), (0, 44), (-32, 0)]
        c.poly([(kx + px * math.cos(a) - py * math.sin(a), ky + px * math.sin(a) + py * math.cos(a)) for px, py in q], col, 3)
        c.stroke([(kx, ky + 44), (kx - 10 * math.sin(t * 3 + j), ky + 100), (kx + 6, ky + 150)], 3, '#f4f0e6')
    life.mark(c, 'kites')


def radio_on_parapet(c, t, x, y):
    ig.radio(c, (x, y), 0.9, t)
    for q in range(3):                              # little music notes floating up
        u = (t * 0.55 + q / 3) % 1.0
        nx, ny = x + 40 + 60 * u + 12 * math.sin(t * 3 + q), y - 160 - 220 * u
        c.oval(nx, ny, 11, 8, '#2a2024', 0)
        c.stroke([(nx + 9, ny), (nx + 9, ny - 36)], 4, '#2a2024', n=1)
    life.mark(c, 'radio notes')


def chhat(c, t):
    """Their roof at winter noon: blue sky and a high sun, kites, birds, the next roofs with a water tank and a
    clothesline, the low parapet with Nanaji's radio and a cat asleep in the sun, terracotta floor."""
    with c.far(0.3):
        noon_sky(c, t)
        life.clouds(c, t, y=330, n=3, speed=12, seed=4, scale=0.75)
        life.birds(c, t, n=5, y=470, speed=-60, seed=9, size=0.7)
        kites(c, t, [(760, 560, '#e0412f'), (980, 420, '#2f7fc1')])
    with c.far(0.6):
        for x0, x1, top, col in ((-80, 300, 1050, '#f2c14e'), (300, 640, 1110, '#8fc7a8'), (640, 1250, 1020, '#e8846b')):
            c.poly([(x0, top), (x1, top), (x1, 1400), (x0, 1400)], col, 3)
            for wx in (x0 + 60, x1 - 140):
                c.poly([(wx, top + 80), (wx + 70, top + 80), (wx + 70, top + 180), (wx, top + 180)], '#3a4a66', 3)
        c.blob([(820, 1020), (820, 900), (1000, 900), (1000, 1020)], '#2b2b33', 3, n=4)          # a black water tank
        c.oval(910, 900, 90, 20, '#3a3a44', 3)
        life.clothesline(c, 340, 1000, 640, 1010, t, n=4, seed=3, wind=1.0)
        life.perched(c, 120, 1048, 0.8, t, seed=1)
        life.tree(c, 1020, 1110, h=380, t=t, kind='round', seed=6, wind=0.9)
    # the parapet behind them
    c.poly([(-60, 1240), (1140, 1240), (1140, 1380), (-60, 1380)], '#e9c7a8', 3)
    c.poly([(-60, 1222), (1140, 1222), (1140, 1252), (-60, 1252)], '#c98f7a', 3)
    radio_on_parapet(c, t, 110, 1222)
    life.cat(c, 760, 1222, 0.55, t, color='#e0a05a', eyes='#e0a05a')
    # the roof floor: terracotta tiles
    c.poly([(-60, 1380), (1140, 1380), (1140, 1920), (-60, 1920)], '#d9a679', 0)
    for j in range(8):
        c.stroke([(-60, 1420 + j * 64), (1140, 1420 + j * 64)], 2, '#c48a5c', n=1)
    for j in range(-6, 14):
        c.stroke([(540 + j * 110, 1380), (540 + j * 170, 1920)], 2, '#c48a5c', n=1)


def padosi(c, t):
    """The next roof: Masterji's, a little higher: flower pots swaying, a white water tank, a pigeon coop, kites,
    a clothesline with his green sweaters."""
    with c.far(0.3):
        c.vgrad(0, 1300, '#6cbcf0', '#d6eef9')
        life.clouds(c, t, y=280, n=4, speed=14, seed=7, scale=0.85)
        life.birds(c, t, n=6, y=380, speed=70, seed=3)
        kites(c, t, [(260, 520, '#f2b632'), (880, 640, '#7c5aa8')])
    with c.far(0.6):
        for x0, x1, top, col in ((-80, 360, 1000, '#b39ddb'), (360, 760, 1080, '#f2c14e'), (760, 1250, 980, '#8fc7a8')):
            c.poly([(x0, top), (x1, top), (x1, 1400), (x0, 1400)], col, 3)
        life.tree(c, 120, 1120, h=460, t=t, kind='palm', seed=2, wind=1.0)
        life.smoke(c, 560, 1060, t, n=5, rise=220, drift=40, seed=5, size=0.5)
    c.poly([(-60, 1280), (1140, 1280), (1140, 1420), (-60, 1420)], '#cfe3d4', 3)              # his parapet, pale green
    c.poly([(-60, 1262), (1140, 1262), (1140, 1292), (-60, 1292)], '#8fb8a0', 3)
    c.blob([(820, 1262), (820, 1080), (1030, 1080), (1030, 1262)], '#f1efe8', 3, n=4)          # white water tank
    c.oval(925, 1080, 105, 22, '#dcd8cc', 3)
    life.clothesline(c, -40, 1080, 380, 1100, t, n=3, seed=8, wind=1.1, colors=('#2e6b4f', '#f4f0e6', '#2e6b4f'))
    for j, (px, col) in enumerate(((210, '#e0412f'), (330, '#f2b632'), (450, '#d81b60'))):     # flower pots on the parapet
        c.poly([(px - 34, 1262), (px + 34, 1262), (px + 26, 1200), (px - 26, 1200)], '#b5562a', 3)
        sw = 8 * math.sin(t * 2.2 + j)
        c.stroke([(px, 1200), (px + sw, 1130)], 5, '#4f9a48', n=1)
        c.oval(px + sw, 1120, 22, 22, col, 3)
        c.oval(px + sw, 1120, 8, 8, '#f4f0e6', 0)
    life.mark(c, 'flowers in the wind')
    life.perched(c, 640, 1262, 1.0, t, seed=5)
    c.poly([(-60, 1420), (1140, 1420), (1140, 1920), (-60, 1920)], '#cbb8a0', 0)
    for j in range(8):
        c.stroke([(-60, 1460 + j * 62), (1140, 1460 + j * 62)], 2, '#b39f86', n=1)
    life.dog(c, 980, 1560, 0.5, t, wag=1.0, color='#f2ede4', flip=True)


SCI_GROUND = 1380.0
SCI_MAN = 640.0
ARC_C, ARC_RX, ARC_RY = 540.0, 430.0, 560.0           # the sun's day arc: apex at y 820


def sun_u(t):
    """Where the sun is on its arc: 0 = early morning (low on the left), 1 = midday (the top)."""
    return ease(min(1.0, max(0.0, (t - T['sci'] - 0.2) / max(0.8, T['sign1'] - T['sci'] - 0.1))))


def science(c, t):
    """The fact as a picture: the day's arc of the sun with AM on the left, M at the top, PM on the right; the sun
    climbs to the top and the shadow of a little Nanaji (a stick with a head) shrinks to its shortest."""
    c.vgrad(0, 1920, '#bfe3f7', '#fff3d6')
    life.birds(c, t, n=3, y=1290, speed=60, seed=4, size=0.6)
    # the arc, dashed, from horizon to horizon
    for q in range(26):
        a0, a1 = math.pi * q / 26, math.pi * (q + 0.55) / 26
        p0 = (ARC_C - ARC_RX * math.cos(a0), SCI_GROUND - ARC_RY * math.sin(a0))
        p1 = (ARC_C - ARC_RX * math.cos(a1), SCI_GROUND - ARC_RY * math.sin(a1))
        c.stroke([p0, p1], 6, '#e08c2a', n=1)
    # ground
    c.poly([(-60, SCI_GROUND), (1140, SCI_GROUND), (1140, 1920), (-60, 1920)], '#9ccf72', 3)
    life.grass(c, -60, 1140, SCI_GROUND + 6, t, n=16, h=40, seed=3, color='#5e9a3a')
    # the sun on its arc
    phi = math.radians(28) + (math.pi / 2 - math.radians(28)) * sun_u(t)
    sx, sy = ARC_C - ARC_RX * math.cos(phi), SCI_GROUND - ARC_RY * math.sin(phi)
    for q in range(10):
        a = q * math.pi / 5 + t * 0.8
        c.stroke([(sx + 72 * math.cos(a), sy + 72 * math.sin(a)), (sx + 98 * math.cos(a), sy + 98 * math.sin(a))], 8, '#ffb02e', n=1)
    c.oval(sx, sy, 58, 58, '#ffd60a', 4)
    # the little man and his shadow (the ray over his head to the ground)
    Hm = 300.0
    hx, hy = SCI_MAN, SCI_GROUND - Hm
    dy = hy - sy
    tip = SCI_MAN + 900 if dy <= 1 else min(SCI_MAN + 900, sx + (hx - sx) * (SCI_GROUND - sy) / dy)
    c.poly([(SCI_MAN - 16, SCI_GROUND - 6), (tip, SCI_GROUND - 10), (tip, SCI_GROUND + 30), (SCI_MAN - 16, SCI_GROUND + 32)], '#2c4a2a', 0)
    for q in range(8):                               # the sun ray, dashes running along it
        u = (t * 0.9 + q / 8) % 1.0
        ax, ay = sx + (tip - sx) * u, sy + (SCI_GROUND - sy) * u
        bx, by = sx + (tip - sx) * min(1.0, u + 0.05), sy + (SCI_GROUND - sy) * min(1.0, u + 0.05)
        c.stroke([(ax, ay), (bx, by)], 5, '#ffb02e', n=1)
    c.tube([(SCI_MAN, SCI_GROUND), (SCI_MAN, hy + 70)], 34, '#efe6cf', 3)             # a little Nanaji: cream kurta
    c.oval(SCI_MAN, hy + 40, 40, 40, '#b07650', 3)
    c.blob([(SCI_MAN - 34, hy + 22), (SCI_MAN - 26, hy), (SCI_MAN + 26, hy), (SCI_MAN + 34, hy + 22)], '#e9e6df', 3, n=4)
    c.stroke([(SCI_MAN + 30, hy + 110), (SCI_MAN + 44, SCI_GROUND)], 8, '#7a5236', n=1)
    life.mark(c, 'sun moving')
    life.mark(c, 'shadow shrinking')
    return (sx, sy), tip


# ================================================================== camera and frames
def mix3(a, b, u):
    return tuple(x + (y - x) * u for x, y in zip(a, b))


THREE = [(NX, FY, ig.SCALE['nanaji']), (KX, FY, ig.SCALE['tinku']), (VX, FY, ig.SCALE['vicky'])]


def camera(s, t):
    lt, d = t - s['start'], s['end'] - s['start']
    u = ease(lt / d)
    sid = s['id']
    if sid == 'open':
        return mix3(toon.framing(THREE, 0.97, lead=60, head_room=0.3), toon.framing(THREE, 1.02, lead=20, head_room=0.3), u)
    if sid == 'talk':
        lead = -70 if t < T['l3'] else -30
        a = toon.framing(THREE, 1.06, lead=-70, head_room=0.24)
        b = toon.framing(THREE, 1.12, lead=lead, head_room=0.24)
        return mix3(a, b, u)
    if sid == 'farsh':
        return 1.45 + 0.06 * u, NX + 60, FY - 330 + 20 * u
    if sid == 'padosi':
        mw = MASTER_WALK.at(t)
        return mix3(toon.framing([(mw['x'], mw['y'], mw['s'])], 0.95, lead=-40), toon.framing([(MX, MY, mw['s'])], 1.0, lead=-60), u)
    if sid == 'back':
        return mix3(toon.framing(THREE, 1.04, lead=-40, head_room=0.24), toon.framing(THREE, 1.1, lead=-10, head_room=0.24), u)
    if sid == 'roast':                                # Tinku and Nanaji, a little closer; Vicky at the edge
        two = [(NX, FY, ig.SCALE['nanaji']), (KX, FY, ig.SCALE['tinku'])]
        return mix3(toon.framing(two, 1.15, lead=40, head_room=0.26), toon.framing(two, 1.22, lead=20, head_room=0.26), u)
    return 1.0 + 0.04 * u, 540, 960                     # science


class Frame:
    head_n = None


def scene(t):
    s = next((x for x in SHOTS if x['start'] <= t < x['end']), SHOTS[-1])
    sid = s['id']
    c = toon.Canvas(W, H)
    c.cam(*camera(s, t))
    Frame.head_n = None
    Frame.sun = None
    Frame.shadow = None
    if sid in ('open', 'talk', 'back', 'roast', 'farsh'):
        chhat(c, t)
        PN = alive(nanaji_pose(t), 'nanaji', t, 0.4)
        PN['blink'] = max(PN['blink'], asleep(t))
        PK = alive(tinku_pose(t), 'tinku', t, 2.0)
        PV = alive(vicky_pose(t), 'vicky', t, 0.3)
        # who faces whom: Nanaji to Vicky when he answers him, else to Tinku; Tinku to whoever speaks
        n_face = toon.face_to(NX, VX if (speaking(2, t, 0.3) or t < T['l2']) else KX)
        if sid == 'farsh':
            n_face = 0.25
        k_face = toon.face_to(KX, VX if speaking(1, t, 0.2) else NX)
        vw = VICKY_IN.at(t)
        for x, sc in ((NX, ig.SCALE['nanaji']), (KX, ig.SCALE['tinku']), (vw['x'], ig.SCALE['vicky'])):
            shadow(c, x, FY, sc)
        info = ig.nanaji(c, NX, FY, t=t, turn=n_face, **PN)
        Frame.head_n = _screen(c, *info['top'])
        ig.tinku(c, KX, FY, t=t, turn=k_face, **PK)
        if t < T['l2'] + 0.2:
            ig.vicky(c, t=t, stick=0.3, **vw, **PV)
        else:
            ig.vicky(c, VX, FY, t=t, stick=0.3, turn=toon.face_to(VX, KX if speaking(3, t, 0.2) or speaking(7, t, 0.2) else NX), **PV)
    elif sid == 'padosi':
        padosi(c, t)
        up = track(t, [(T['l5'], 0.0), (T['l5'] + 0.3, 0.0), (T['l5'] + 0.8, 1.0), (TOTAL, 1.0)])
        P = dict(la1=10, la2=8, ra1=track(t, [(T['l5'], 8), (T['l5'] + 0.6, 80), (TOTAL, 80)]), ra2=20, brow=-0.2, smile=0.7,
                 look=-0.2, head=-6 if t > T['l5'] else 0)
        P = alive(P, 'masterji', t, 0.7)
        ig.masterji(c, t=t, up=up, **MASTER_WALK.at(t), **P)
    else:
        sun, tip = science(c, t)
        Frame.sun = _screen(c, *sun)
        Frame.shadow = _screen(c, min(940.0, (SCI_MAN + tip) / 2), SCI_GROUND + 70)
    if sid == 'farsh':
        Frame.shadow = _screen(c, NX + 120, FY + 12)
    return c.out(), s


def _screen(c, x, y):
    return ((x - c.cx) * c.z + W / 2, (y - c.cy) * c.z + H / 2)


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


def pop_scale(u):
    u = max(0.0, u)
    return (0.3 + 0.7 * ease_out(min(1.0, u / 0.22))) + 0.08 * math.sin(min(u, 0.6) * 18) * math.exp(-u * 6)


class Composer:
    def __init__(self):
        self.badge = pill('VICKY KA VLOG · PART 2', font(POP_B, 34), fill=(61, 90, 138, 235))
        self.hook1 = plain('ABHI', font(ANTON, 110), fg=(255, 255, 255, 255), stroke=9)
        self.hook2 = plain('GM TIME HAI?!', font(ANTON, 150), fg=YELLOW + (255,), stroke=10)
        self.handle = plain('@bablu.masterji', font(POP_M, 30), fg=(255, 255, 255, 190), stroke=2)
        self.card = EndText('KAL 4 BAJE', 'NAYA SAWAAL')
        self.signs = [(T['sign1'], sign_img('SURAJ SABSE UPAR =', 'PARCHHAI SABSE CHHOTI'), 300),
                      (T['sign2'], sign_img('AM = M SE PEHLE · PM = M KE BAAD', 'M = DOPAHAR', (224, 65, 47)), 560)]
        self.lbl = {k: plain(k, font(ANTON, 76), fg=(255, 255, 255, 255), stroke=6) for k in ('AM', 'PM')}
        self.lbl_m = plain('M', font(ANTON, 110), fg=YELLOW + (255,), stroke=7)
        self.gm = plain('#GMTIME', font(ANTON, 60), fg=(255, 255, 255, 255), stroke=5)
        self.zzz = [plain('Z', font(ANTON, 40 + 16 * i), fg=(255, 255, 255, 255), stroke=5) for i in range(3)]
        self.par = plain('PARCHHAI', font(ANTON, 56), fg=YELLOW + (255,), stroke=5)
        self.par_q = plain('PARCHHAI?', font(ANTON, 72), fg=YELLOW + (255,), stroke=6)
        self.q = plain('?!', font(ANTON, 110), fg=(255, 255, 255, 255), stroke=7)
        f = font(KALAM, 70)
        self.subs = []
        for Lr in VLINES:
            words = Lr['words']
            chunks, cur = [], []
            for w in words:                          # long lines in pieces of up to 5 words, cut after punctuation
                cur.append(w)
                if len(cur) >= 5 or (len(cur) >= 3 and w['w'][-1:] in '!?,.।'):
                    chunks.append(cur)
                    cur = []
            if cur:
                if chunks and len(cur) < 2:
                    chunks[-1] += cur
                else:
                    chunks.append(cur)
            for j, ch in enumerate(chunks):
                st = Lr['start'] + ch[0]['t']
                en = Lr['start'] + chunks[j + 1][0]['t'] if j + 1 < len(chunks) else Lr['start'] + Lr['dur'] + 0.15
                self._sub(f, [w['w'] for w in ch], [Lr['start'] + w['t'] for w in ch], st if j else Lr['start'], en, j == 0, j + 1 == len(chunks))

    def _sub(self, f, ws, times, start, end, fin=True, fout=True):
        if True:
            rows, space_ = layout_words(ws, f)
            for mw in range(900, 300, -30):
                r2, sp2 = layout_words(ws, f, mw)
                if len(r2) != len(rows):
                    break
                rows, space_ = r2, sp2
            states = [render_text_block(rows, space_, f, (lambda i, k=k: YELLOW + (255,) if i == k else (255, 255, 255, 255)), lh=92)
                      for k in range(-1, len(ws))]
            self.subs.append(dict(start=start, end=end, times=times, states=states, fin=fin, fout=fout))

    def frame(self, t):
        out, s = scene(t)
        out = np.ascontiguousarray(out)
        lt = t - s['start']
        if lt < 0.08 and s['start'] > 0 and s['place'] != 'chhat':
            out = (out * (0.6 + 5 * lt)).astype(np.uint8)
        if t >= T['card']:
            out = self.card.draw(out, t - T['card'])
            blit(out, self.handle, W // 2 - self.handle.shape[1] // 2, 1838, 1.0)
            return out
        blit(out, self.badge, W // 2 - self.badge.shape[1] // 2, 60, 1.0)
        # Zzz over a dozing Nanaji
        if Frame.head_n is not None and asleep(t) > 0.5 and s['id'] != 'farsh':
            hx, hy = Frame.head_n
            for i, z in enumerate(self.zzz):
                u = (t * 0.7 + i / 3) % 1.0
                blit(out, z, int(hx + 30 + 70 * u + 10 * math.sin(t * 4 + i)), int(hy - 30 - 160 * u), min(1.0, 3 * (1 - u)))
        if T['wake'] <= t < T['wake'] + 0.9 and Frame.head_n is not None:
            hx, hy = Frame.head_n
            sc = pop_scale(t - T['wake'])
            q = cv2.resize(self.q, None, fx=sc, fy=sc, interpolation=cv2.INTER_LINEAR)
            blit(out, q, int(hx + 60), int(hy - 40), min(1.0, (T['wake'] + 0.9 - t) / 0.2))
        a = min(1.0, max(0.0, (T['l3'] + 0.3 - t) / 0.35))       # the hook, big, from the very first frame
        if a > 0:
            pop = 1 + 0.12 * math.exp(-t / 0.18) * math.cos(t * 20) + 0.03 * math.sin(t * 5)
            h2 = cv2.resize(self.hook2, None, fx=pop, fy=pop, interpolation=cv2.INTER_LINEAR)
            blit(out, self.hook1, W // 2 - self.hook1.shape[1] // 2, 215 - self.hook1.shape[0] // 2, a)
            blit(out, h2, W // 2 - h2.shape[1] // 2, 355 - h2.shape[0] // 2, a)
        elif s['id'] in ('talk', 'back', 'roast'):                   # Vicky's vlog badge (after the hook)
            on = (t * 1.6) % 1.0 < 0.6
            cv2.circle(out, (90, 175), 14, (235, 32, 32) if on else (120, 20, 20), -1, cv2.LINE_AA)
            blit(out, self.gm, 120, 175 - self.gm.shape[0] // 2, 1.0)
        if Frame.shadow is not None:                     # point at the shadow
            sx_, sy_ = Frame.shadow
            im = self.par if s['id'] == 'sci' else self.par_q
            u = lt if s['id'] == 'farsh' else t - T['sci']
            sc = pop_scale(max(0.0, u - 0.3)) if u > 0.3 else 0.0
            if sc > 0:
                im = cv2.resize(im, None, fx=sc, fy=sc, interpolation=cv2.INTER_LINEAR)
                if s['id'] == 'sci':
                    blit(out, im, int(sx_ - im.shape[1] // 2), int(sy_ + 40 - im.shape[0] // 2), 1.0)
                else:                                   # the label beside the tiny shadow, an arrow to it
                    lx, ly = sx_ + 330, sy_ + 70
                    blit(out, im, int(lx - im.shape[1] // 2), int(ly - im.shape[0] // 2), 1.0)
                    cv2.arrowedLine(out, (int(lx - 170 * sc), int(ly)), (int(sx_ + 40), int(sy_ + 10)), (255, 214, 10), 10, cv2.LINE_AA, tipLength=0.3)
        if s['id'] == 'sci':
            c0 = 1.0 + 0.04 * ease(lt / (s['end'] - s['start']))
            scr = lambda x, y: ((x - 540) * c0 + 540, (y - 960) * c0 + 960)
            for key, ang in (('AM', 0.55), ('PM', math.pi - 0.55)):
                x, y = scr(ARC_C - (ARC_RX + 110) * math.cos(ang), SCI_GROUND - (ARC_RY + 30) * math.sin(ang))
                im = self.lbl[key]
                blit(out, im, int(x - im.shape[1] // 2), int(y - im.shape[0] // 2), 1.0)
            if sun_u(t) > 0.9:
                x, y = scr(ARC_C + 150, SCI_GROUND - ARC_RY - 20)
                sc = pop_scale(t - (T['sci'] + 0.2 + 0.9 * max(0.8, T['sign1'] - T['sci'] - 0.1)))
                m = cv2.resize(self.lbl_m, None, fx=sc, fy=sc, interpolation=cv2.INTER_LINEAR)
                blit(out, m, int(x - m.shape[1] // 2), int(y - m.shape[0] // 2), 1.0)
            for t0, im, y in self.signs:
                if t >= t0:
                    u = t - t0
                    sc = 0.85 * pop_scale(u)
                    si = cv2.resize(im, None, fx=sc, fy=sc, interpolation=cv2.INTER_LINEAR)
                    blit(out, si, W // 2 - si.shape[1] // 2, y - si.shape[0] // 2, min(1.0, u / 0.1))
        for it in self.subs:
            if it['start'] - (0.05 if it['fin'] else 0) <= t < it['end']:
                k = sum(1 for x in it['times'] if x <= t) - 1
                img = it['states'][k + 1]
                fade = min(1.0, (t - it['start'] + 0.05) / 0.12 if it['fin'] else 1.0, (it['end'] - t) / 0.12 if it['fout'] else 1.0)
                sy = 1700 if s['id'] in ('sci', 'farsh') else 1580
                blit(out, img, W // 2 - img.shape[1] // 2, sy - img.shape[0] // 2, fade)
        blit(out, self.handle, W // 2 - self.handle.shape[1] // 2, 1838, 1.0)
        return out


# ================================================================== sound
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
    put(sfx.whoosh(0.35), 0.0, 0.45)
    for s in SHOTS[1:]:
        put(sfx.whoosh(0.3), s['start'] - 0.08, 0.3)
    k = 0
    while -0.3 + k * 0.42 < T['l2'] - 0.1:              # Vicky's steps
        put(sfx.footstep(0.7), max(0.0, -0.3 + k * 0.42), 0.35)
        k += 1
    k = 0
    while T['padosi'] - 0.4 + k * 0.5 < T['l5'] + 0.1:  # Masterji's steps
        put(sfx.footstep(0.8), T['padosi'] - 0.4 + k * 0.5, 0.4)
        k += 1
    put(sfx.plop(), T['wake'], 0.6)                    # Nanaji jolts awake
    put(sfx.sting(), T['farsh'] + 0.1, 0.2)            # where is my shadow?!
    for key in ('sign1', 'sign2'):
        put(sfx.plop(), T[key], 0.6)
    tn = sfx.tune(TOTAL + 1, 'funky', seed=1217)      # a light, original funny tune under the whole skit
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
        final = out / 'Skit_GM_Time.mp4'
        tmp = out / 'final.part.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(vid), '-i', str(HERE / 'mix.wav'), '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                        '-shortest', '-movflags', '+faststart', str(tmp)], check=True)
        os.replace(tmp, final)
        print('done', final, round(TOTAL, 2))


if __name__ == '__main__':
    main(sys.argv[1:])
