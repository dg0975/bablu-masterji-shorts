"""'2026 Recap': the Instagram comedy-science skit of 14 Dec 2026 (new engine, new cast from anim/cast/instagram.py).
Trend: the December "2026 recap" reels. Vicky vlogs his 2026 recap, Tinku says he slept all year, Pammi Bua wails
"365 din, kaam zero", Vicky says he travelled, Tinku: "bistar se fridge tak". Masterji, passing in the lane: Vicky is
right, with the Earth he went once round the Sun, about 94 crore km. Vicky: "space traveller!" Tinku: "94 crore km
ghoome, phir bhi college late!" Vicky, back to the camera: "guys, ye bhi recap mein daalo" (loops to the start).
Fact: in one year the Earth goes once round the Sun, about 940 million km, at about 30 km/s (ESA, NASA).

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
WHO = ['vicky', 'tinku', 'bua', 'vicky', 'tinku', 'masterji', 'vicky', 'tinku', 'vicky']
YELLOW = (255, 214, 10)
GAP = 0.18


def L(n):
    return LINES[n - 1]


def wt(n, word):
    """When a word of line n is spoken, from the start of the line."""
    return next(w['t'] for w in L(n)['words'] if w['w'].startswith(word))


def read_wav(path):
    o = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'],
                       capture_output=True, check=True).stdout
    return np.frombuffer(o, np.int16).astype(np.float64) / 32768


# ================================================================== timeline
def plan():
    T = {'l1': 0.12}
    T['l2'] = T['l1'] + L(1)['dur'] + GAP
    T['wide'] = T['l2'] + L(2)['dur'] + 0.05          # Bua sweeps in through the door
    T['l3'] = T['wide'] + 0.55
    T['l4'] = T['l3'] + L(3)['dur'] + GAP
    T['phone'] = T['l4'] + L(4)['dur'] + 0.05          # insert: the recap on his phone, bed -> fridge
    T['l5'] = T['phone'] + 0.15
    T['slide'] = T['l5'] + wt(5, 'फ्रिज') - 0.1
    T['lane'] = T['l5'] + L(5)['dur'] + 0.2            # outside: Masterji walking past stops at the window
    T['l6'] = T['lane'] + 0.75
    T['space'] = T['l6'] + wt(6, 'धरती') - 0.05        # insert: the Earth round the Sun, the fact on signs
    T['sign1'] = T['l6'] + wt(6, 'चक्कर')
    T['sign2'] = T['l6'] + wt(6, 'चौरानवे')
    T['sign3'] = T['l6'] + L(6)['dur'] - 0.2
    T['wide2'] = T['l6'] + L(6)['dur'] + 0.45          # back in the room
    T['l7'] = T['wide2'] + 0.15
    T['l8'] = T['l7'] + L(7)['dur'] + GAP
    T['late'] = T['l8'] + wt(8, 'लेट')
    T['vlog2'] = T['l8'] + L(8)['dur'] + 0.35          # Vicky turns back to his phone
    T['l9'] = T['vlog2'] + 0.15
    T['card'] = T['l9'] + L(9)['dur'] + 0.3
    T['end'] = T['card'] + EndText.LEN
    cuts = [('vlog', 0.0, 'room'), ('wide', T['wide'], 'room'), ('phone', T['phone'], 'phone'), ('lane', T['lane'], 'lane'),
            ('space', T['space'], 'space'), ('wide2', T['wide2'], 'room'), ('vlog2', T['vlog2'], 'room')]
    shots = [dict(id=a, start=s, end=(cuts[i + 1][1] if i + 1 < len(cuts) else T['end']), place=p) for i, (a, s, p) in enumerate(cuts)]
    lines = [dict(n=n, who=WHO[n - 1], start=T[f'l{n}'], **L(n)) for n in range(1, 10)]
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


# ================================================================== where people stand
VX, TX, BX, FY = 450.0, 820.0, 175.0, 1600.0          # Vicky, Tinku, Bua; the floor line
BUA_IN = toon.Walker([(T['wide'] - 0.05, -150, FY, ig.SCALE['bua']), (T['l3'] - 0.02, BX, FY, ig.SCALE['bua'], toon.TALK)],
                     rest=toon.TALK)
MASTER_WALK = toon.Walker([(T['lane'] - 0.4, -120, 1640, ig.SCALE['masterji']), (T['l6'] - 0.05, 470, 1640, ig.SCALE['masterji'], 0.55)],
                          rest=0.55)


def vicky_turn(t):
    """Right (to Tinku and his phone) in the cold open, left to Bua once she is in, back to the phone on his left."""
    return track(t, [(0, toon.face_to(VX, TX)), (T['wide'] + 0.3, toon.face_to(VX, TX)), (T['l3'] + 0.5, toon.face_to(VX, TX)),
                     (T['l3'] + 0.85, toon.face_to(VX, BX)), (TOTAL, toon.face_to(VX, BX))])


def vicky_pose(t):
    V0 = dict(la1=10, la2=8, ra1=10, ra2=8, brow=-0.1, smile=0.6, look=0.0)
    right = dict(V0, rf=72, ra1=18, ra2=26)           # arm up and out with the selfie stick (facing right)
    left = dict(V0, lf=72, la1=18, la2=26)            # (facing left)
    hip = dict(V0, la1=34, la2=-112)                  # the free hand on the hip
    proud = dict(left, ra1=26, ra2=-128, smile=0.9, brow=-0.3, head=-4)      # hand on the chest
    sulk = dict(left, lf=30, la1=8, la2=10, ra1=8, ra2=6, smile=-0.6, brow=0.8, head=6, lean=3)
    k = [(0, dict(right, ra1=40, smile=1.0, brow=-0.4)), (0.25, dict(right, smile=1.0)), (T['l2'] - 0.1, right),
         (T['l2'] + 0.3, dict(right, smile=-0.2, brow=0.5)), (T['wide'], dict(right, smile=-0.2, brow=0.5)),
         (T['l3'] + 0.5, dict(right, smile=-0.3, brow=0.7)), (T['l3'] + 0.9, dict(left, smile=-0.3, brow=0.7)),
         (T['l4'] - 0.1, dict(left, smile=-0.1, brow=0.3)), (T['l4'] + 0.25, dict(left, **{k_: v for k_, v in hip.items() if k_[0] == 'r'}, smile=0.5, brow=-0.4)),
         (T['phone'], dict(left, smile=0.5, brow=-0.4)),
         (T['wide2'], dict(left, smile=0.9, brow=-0.3)), (T['l7'] + 0.25, proud), (T['l8'] + 0.3, proud), (T['late'] - 0.1, dict(proud, smile=0.3)),
         (T['late'] + 0.3, sulk), (T['vlog2'] + 0.05, sulk), (T['l9'] + 0.15, dict(left, smile=1.0, brow=-0.4)), (TOTAL, dict(left, smile=1.0, brow=-0.4))]
    P = dict(track(t, k))
    if t < 0.8:                                       # cold open: he bounces into the shout
        P['bob'] = 30 * math.sin(math.pi * min(1.0, t / 0.4)) * math.exp(-t * 2)
    return P


def tinku_pose(t):
    K0 = dict(la1=34, la2=-112, ra1=10, ra2=12, brow=-0.3, smile=0.5, look=0.0)          # one hand on the hip, yo-yo hand down
    point = dict(K0, lf=60, la1=20, la2=10, smile=0.7)
    giggle = dict(K0, la1=40, la2=-120, smile=1.0, brow=-0.6, head=5)
    k = [(0, dict(K0, smile=0.3, brow=0.4)), (T['l2'] - 0.1, dict(K0, smile=0.4)), (T['l2'] + 0.2, point), (T['l2'] + L(2)['dur'], point),
         (T['l2'] + L(2)['dur'] + 0.4, K0), (T['l8'] - 0.1, K0), (T['l8'] + 0.25, point), (T['late'] - 0.2, point), (T['late'] + 0.2, giggle),
         (TOTAL, giggle)]
    P = dict(track(t, k))
    if t > T['late']:
        P['bob'] = P.get('bob', 0) + 5 * abs(math.sin(2 * math.pi * 3.2 * t)) * math.exp(-(t - T['late']) * 0.7)
    return P


def bua_pose(t):
    B0 = dict(la1=100, la2=50, ra1=10, ra2=8, brow=0.6, smile=-0.3, look=0.0)        # fan up
    wail = dict(B0, ra1=150, ra2=100, brow=1.0, smile=-0.8, head=-8, lean=-4)        # back of the hand to the forehead
    laugh = dict(B0, ra1=30, ra2=-120, brow=-0.4, smile=1.0, head=6, lean=4)
    k = [(T['wide'], B0), (T['l3'] - 0.05, B0), (T['l3'] + 0.25, wail), (T['l3'] + L(3)['dur'] - 0.2, wail),
         (T['l4'] + 0.2, dict(B0, brow=0.9, smile=-0.6)), (T['l7'] + 0.4, dict(B0, brow=0.9, smile=-0.6)),
         (T['late'] + 0.05, dict(B0, brow=0.2, smile=0.2)), (T['late'] + 0.35, laugh), (TOTAL, laugh)]
    P = dict(track(t, k))
    if t > T['late']:
        P['bob'] = P.get('bob', 0) + 6 * abs(math.sin(2 * math.pi * 2.6 * t))
    return P


# ================================================================== the places
def baithak(c, t):
    """Their living room by day: mint walls, a window on the lane with sky and a neem tree, a ceiling fan, a wall clock,
    a 2026 calendar whose pages flutter in the fan's wind, a sofa with a sleeping cat, a door on the left."""
    with c.far(0.5):                                  # the sky and the tree outside the window move less than the room
        c.vgrad(0, 1100, '#8fd0f2', '#d9f0fb')
        life.clouds(c, t, y=420, n=3, speed=14, seed=3, scale=0.6)
        life.birds(c, t, n=3, y=470, speed=60, seed=4, size=0.7)
        life.tree(c, 860, 1180, h=600, t=t, kind='round', seed=2, wind=1.2, leaf='#4a9a44')
    c.poly([(0, 0), (1080, 0), (1080, 380), (0, 380)], '#a8dccb', 0)
    c.poly([(0, 380), (640, 380), (640, 1250), (0, 1250)], '#a8dccb', 0)
    c.poly([(1000, 380), (1080, 380), (1080, 1250), (1000, 1250)], '#a8dccb', 0)
    c.poly([(640, 960), (1000, 960), (1000, 1250), (640, 1250)], '#a8dccb', 0)
    c.poly([(0, 0), (1080, 0), (1080, 60), (0, 60)], '#f4efe2', 3)
    # the window on the lane: frame, bars, a curtain
    c.poly([(640, 380), (1000, 380), (1000, 960), (640, 960)], None, 6, '#7a5636')
    for x in (700, 760, 820, 880, 940):
        c.stroke([(x, 384), (x, 956)], 4, '#6b6f78')
    c.poly([(620, 950), (1020, 950), (1020, 985), (620, 985)], '#7a5636', 3)
    life.curtain(c, 1000, 360, 120, 620, t, color='#e07b39', wind=1.2)
    # the door on the left, open on the lane
    c.poly([(30, 520), (230, 520), (230, 1250), (30, 1250)], '#f6e7c1', 0)
    c.poly([(30, 1060), (230, 1060), (230, 1250), (30, 1250)], '#c9b48a', 0)
    c.poly([(30, 520), (230, 520), (230, 1250), (30, 1250)], None, 6, '#7a5636')
    # the 2026 calendar: its pages lift in the wind from the fan
    c.poly([(330, 430), (520, 430), (520, 690), (330, 690)], '#fbfaf5', 3)
    c.poly([(330, 430), (520, 430), (520, 500), (330, 500)], '#e0412f', 3)
    lift = 0.5 + 0.5 * math.sin(t * 3.3)
    c.poly([(332, 690), (518, 690), (518 - 10 * lift, 690 - 40 * lift), (332 + 8 * lift, 690 - 46 * lift)], '#e9e4d6', 2)
    for r in range(3):
        for k in range(5):
            c.oval(360 + k * 34, 540 + r * 40, 9, 9, '#c9c2b0' if (r * 5 + k) % 7 else '#e0412f', 0)
    life.mark(c, 'calendar')
    life.clock(c, 560, 220, t, r=52, hour=4.0, pendulum=False)
    life.fan(c, 540, 60, t, r=170)
    # floor, skirting, the sofa with the cat
    c.poly([(0, 1250), (1080, 1250), (1080, 1920), (0, 1920)], '#e8d2a6', 0)
    for k in range(-6, 10):
        c.stroke([(540 + (k * 140 - 540) * 0.6 + 120, 1250), (k * 170 - 160, 1920)], 2.5, '#d4bb8a')
    for y in (1360, 1500, 1680):
        c.stroke([(0, y), (1080, y)], 2.5, '#d4bb8a')
    c.poly([(0, 1235), (1080, 1235), (1080, 1255), (0, 1255)], '#8fbfae', 0)
    c.blob([(560, 1260), (580, 1110), (1060, 1110), (1080, 1260), (1080, 1330), (560, 1330)], '#7b4fa0', 3, n=4)
    c.poly([(570, 1220), (1070, 1220), (1070, 1300), (570, 1300)], '#6a418c', 3)
    life.cat(c, 1000, 1218, 0.55, t, flip=True, color='#e8a050', eyes='#3a7a3a')
    c.oval(320, 1480, 260, 40, '#d9c19a', 0)          # a rug under them


NEIGHBOUR = toon.Villager(skin='#b9794c', kurta='#4f8fbf', lower='#f1ecdf', lower_kind='saree', hair='#1c1512', hair_style='bun',
                          scarf='#4f8fbf', sleeves='half')


def gali(c, t):
    """The lane outside their house in the afternoon: a row of bright houses, a wire with birds, washing on a balcony,
    a neighbour with a pot, a dog; their window with its curtain on the right."""
    with c.far(0.35):
        c.vgrad(0, 900, '#7cc4ee', '#d4eefa')
        life.clouds(c, t, y=260, n=4, speed=16, seed=5, scale=0.8)
        life.birds(c, t, n=4, y=330, speed=80, seed=6)
    with c.far(0.7):
        for k, (x0, x1, top, col) in enumerate(((-120, 260, 560, '#f2c14e'), (260, 560, 480, '#e8846b'), (560, 820, 600, '#8fc7a8'))):
            c.poly([(x0, top), (x1, top), (x1, 1300), (x0, 1300)], col, 3)
            for wx in (x0 + 60, x1 - 130):
                c.poly([(wx, top + 120), (wx + 70, top + 120), (wx + 70, top + 230), (wx, top + 230)], '#3a4a66', 3)
        life.clothesline(c, 280, 620, 540, 600, t, n=4, seed=3, wind=1.3)
        c.stroke([(-100, 470), (1200, 420)], 2.5, '#2a2024')
        life.perched(c, 640, 444, 0.8, t, seed=1)
        life.perched(c, 720, 441, 0.8, t, seed=2)
    c.poly([(820, 420), (1180, 420), (1180, 1320), (820, 1320)], '#a8dccb', 3)        # their house, the window
    c.poly([(880, 560), (1080, 560), (1080, 980), (880, 980)], '#5a4632', 5, '#7a5636')
    for x in (920, 960, 1000, 1040):
        c.stroke([(x, 564), (x, 976)], 4, '#6b6f78')
    life.curtain(c, 880, 560, 90, 380, t, color='#e07b39', wind=1.0)
    c.poly([(0, 1300), (1080, 1300), (1080, 1920), (0, 1920)], '#cdb48a', 0)
    c.poly([(0, 1300), (1080, 1300), (1080, 1330), (0, 1330)], '#a8906a', 0)
    life.passerby(c, t, NEIGHBOUR, x0=1180, x1=-160, y=1360, s=0.42, t0=T['lane'] - 2.0, speed=1.2, carry='pot')
    life.dog(c, 760, 1500, 0.6, t, flip=True, wag=1.0, color='#c98a4a')
    with c.far(1.2):
        life.grass(c, -100, 1180, 1910, t, n=10, h=70, seed=4, wind=1.2, color='#5e9a3a')


def phone_insert(c, t):
    """Vicky's phone filling the frame, his '2026 RECAP' reel: slide 1 = asleep in bed, slide 2 = at the open fridge."""
    c.vgrad(0, 1920, '#a8dccb', '#7fb8a8')
    for k in range(9):                                # the room behind, out of focus: soft lights drifting
        x = (k * 173 + 40 * t * (1 + k % 3)) % 1300 - 110
        c.oval(x, 300 + (k * 211) % 1400, 70 + 20 * (k % 3), 70 + 20 * (k % 3), mixc('#c5ebe0', '#fff5d6', (k % 2) * 0.6), 0)
    life.mark(c, 'bokeh')
    life.mark(c, 'reel')
    sx0, sy0, sx1, sy1 = 280, 420, 800, 1560
    r_ = 60
    body = []
    for cx_, cy_, a0 in ((800, 390, -90), (800, 1590, 0), (280, 1590, 90), (280, 390, 180)):
        for k in range(7):
            a = math.radians(a0 + 15 * k)
            body.append((cx_ + r_ * math.cos(a), cy_ + r_ * math.sin(a)))
    c.poly(body, '#1b1b22', 5)
    keep = c.im.copy()
    sw = ease((t - T['slide']) / 0.3)               # swipe to the second slide
    c.poly([(sx0, sy0), (sx1, sy0), (sx1, sy1), (sx0, sy1)], '#20242e', 0)
    for i in (0, 1):
        ox = (sx1 - sx0) * (i - sw)
        if abs(ox) > (sx1 - sx0):
            continue
        cx = (sx0 + sx1) / 2 + ox
        if i == 0:                                    # asleep in bed, Zzz
            c.poly([(cx - 250, sy0 + 160), (cx + 250, sy0 + 160), (cx + 250, sy1 - 260), (cx - 250, sy1 - 260)], '#2c3e66', 0)
            c.oval(cx + 120, sy0 + 300, 60, 60, '#f3efd6', 0)
            c.poly([(cx - 220, 1050), (cx + 220, 1050), (cx + 220, 1160), (cx - 220, 1160)], '#8a5a3c', 3)
            c.blob([(cx - 160, 1050), (cx - 120, 960), (cx + 200, 960), (cx + 220, 1050)], '#3f8fc4', 3, n=4)
            c.oval(cx - 150, 990, 70, 30, '#f4f0e6', 3)
            c.oval(cx - 140, 950, 42, 40, '#c68a5e', 3)
            c.blob([(cx - 180, 930), (cx - 150, 890), (cx - 110, 900), (cx - 100, 935)], '#1c1512', 0)
            for q in range(3):
                u = (t * 0.8 + q / 3) % 1.0
                zx, zy, zs = cx - 60 + 80 * u, 880 - 160 * u, 14 + 10 * u
                c.stroke([(zx - zs, zy - zs), (zx + zs, zy - zs), (zx - zs, zy + zs), (zx + zs, zy + zs)], 4, '#f4f0e6', n=1)
        else:                                         # the open fridge, glowing
            c.poly([(cx - 250, sy0 + 160), (cx + 250, sy0 + 160), (cx + 250, sy1 - 260), (cx - 250, sy1 - 260)], '#e9d9b8', 0)
            c.poly([(cx - 120, 640), (cx + 120, 640), (cx + 120, 1250), (cx - 120, 1250)], '#f4f6f8', 4)
            c.poly([(cx - 100, 660), (cx + 100, 660), (cx + 100, 1230), (cx - 100, 1230)], '#fffbe0', 0)
            for y in (820, 980, 1120):
                c.stroke([(cx - 100, y), (cx + 100, y)], 4, '#c9d2dc')
            c.oval(cx - 40, 790, 30, 26, '#e0412f', 2)
            c.poly([(cx + 10, 920), (cx + 60, 920), (cx + 60, 978), (cx + 10, 978)], '#f2b632', 2)
            c.poly([(cx + 120, 640), (cx + 200, 600), (cx + 200, 1300), (cx + 120, 1250)], '#dfe4ea', 3)
            c.oval(cx - 70 + 6 * math.sin(t * 9), 1090, 34, 30, '#c68a5e', 3)            # his hand going in
    q = c.P([(sx0, sy0), (sx1, sy1)]) >> 4             # nothing of the slides outside the screen
    m = np.ones(c.im.shape[:2], bool)
    m[max(0, q[0][1]):q[1][1], max(0, q[0][0]):q[1][0]] = False
    c.im[m] = keep[m]
    c.poly([(sx0, sy0), (sx1, sy0), (sx1, sy0 + 90), (sx0, sy0 + 90)], '#e0412f', 0)
    c.oval(540, 365, 40, 9, '#3a3a44', 0)
    bar = min(1.0, max(0.0, (t - T['phone']) / (T['lane'] - T['phone'])))
    c.poly([(sx0 + 20, sy1 - 40), (sx0 + 20 + (sx1 - sx0 - 40) * bar, sy1 - 40), (sx0 + 20 + (sx1 - sx0 - 40) * bar, sy1 - 28),
            (sx0 + 20, sy1 - 28)], '#ffffff', 0)


ORBIT = (540.0, 790.0, 400.0, 160.0)


def earth_at(t):
    a = 2.2 + (t - T['space']) * 0.9
    cx, cy, rx, ry = ORBIT
    return cx + rx * math.cos(a), cy + ry * math.sin(a), a


def space(c, t):
    """The Earth going round the Sun on its yearly path, with Vicky asleep on top of it."""
    c.vgrad(0, 1920, '#0b1030', '#1b2558')
    life.stars(c, t, n=70, box=(0, 0, 1080, 1920), seed=3)
    cx, cy, rx, ry = ORBIT
    pts = [(cx + rx * math.cos(k * math.pi / 40), cy + ry * math.sin(k * math.pi / 40)) for k in range(81)]
    for k in range(0, 80, 2):
        c.stroke([pts[k], pts[k + 1]], 3, '#6f7fb8', n=1)
    ex, ey, a = earth_at(t)
    behind = math.sin(a) < 0
    def sun():
        for k in range(12):                           # turning rays
            th = k * math.pi / 6 + t * 0.6
            c.poly([(cx + 120 * math.cos(th - 0.12), cy + 120 * math.sin(th - 0.12)), (cx + 190 * math.cos(th), cy + 190 * math.sin(th)),
                    (cx + 120 * math.cos(th + 0.12), cy + 120 * math.sin(th + 0.12))], '#ffb02e', 0)
        c.oval(cx, cy, 130, 130, '#ffcf3a', 4, '#e0861a')
        c.oval(cx - 40, cy - 40, 40, 30, '#ffe58a', 0)
        for sg in (-1, 1):                            # a friendly face
            c.oval(cx + sg * 40, cy - 10, 10, 14, '#7a3a10', 0)
        c.stroke([(cx - 40, cy + 40), (cx, cy + 58), (cx + 40, cy + 40)], 6, '#7a3a10')
    def earth():
        r = 80
        c.oval(ex, ey, r, r, '#2f7fc1', 4)
        c.blob([(ex - 50, ey - 30), (ex - 10, ey - 60), (ex + 20, ey - 30), (ex - 10, ey + 10), (ex - 40, ey + 20)], '#4caf50', 0)
        c.blob([(ex + 20, ey + 20), (ex + 60, ey + 10), (ex + 50, ey + 50), (ex + 20, ey + 55)], '#4caf50', 0)
        c.oval(ex, ey, r, r, None, 4)
        # Vicky's bed on top of the world, Vicky asleep
        bx, by = ex, ey - r - 10
        c.poly([(bx - 70, by - 4), (bx + 70, by - 4), (bx + 70, by + 18), (bx - 70, by + 18)], '#8a5a3c', 3)
        c.blob([(bx - 40, by - 4), (bx - 30, by - 34), (bx + 60, by - 34), (bx + 70, by - 4)], '#f2b632', 3, n=4)
        c.oval(bx - 50, by - 22, 22, 20, '#c68a5e', 3)
        c.blob([(bx - 72, by - 36), (bx - 56, by - 58), (bx - 30, by - 50), (bx - 30, by - 34)], '#1c1512', 0)
        for q in range(2):
            u = (t * 0.9 + q / 2) % 1.0
            zx, zy, zs = bx - 30 + 40 * u, by - 70 - 70 * u, 8 + 6 * u
            c.stroke([(zx - zs, zy - zs), (zx + zs, zy - zs), (zx - zs, zy + zs), (zx + zs, zy + zs)], 3, '#ffffff', n=1)
    if behind:
        earth(); sun()
    else:
        sun(); earth()
    life.mark(c, 'orbit')


# ================================================================== camera and frames
def camera(s, t):
    lt, d = t - s['start'], s['end'] - s['start']
    u = ease(lt / d)
    sid = s['id']
    if sid in ('vlog', 'vlog2'):
        two = [(VX, FY, 0.94), (TX, FY, 0.66)] if sid == 'vlog' else [(BX, FY, 0.9), (VX, FY, 0.94)]
        hr = 0.27 if sid == 'vlog' else 0.16
        z0, x0, y0 = toon.framing(two, 1.1, lead=40 if sid == 'vlog' else 60, head_room=hr)
        z1, x1, y1 = toon.framing(two, 1.2, lead=20 if sid == 'vlog' else 90, head_room=hr)
        return z0 + (z1 - z0) * u, x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
    if sid in ('wide', 'wide2'):
        three = [(BX, FY, 0.9), (VX, FY, 0.94), (TX, FY, 0.66)]
        lead = -60 if sid == 'wide' else 40
        z0, x0, y0 = toon.framing(three, 1.0, lead=lead * 0.3)
        z1, x1, y1 = toon.framing(three, 1.08, lead=lead)
        return z0 + (z1 - z0) * u, x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
    if sid == 'phone':
        return 1.0 + 0.06 * u, 540, 990
    if sid == 'lane':
        mw = MASTER_WALK.at(t)
        z, x, y = toon.framing([(mw['x'], mw['y'], mw['s'])], 1.05, lead=120)
        return z, x, y
    return 1.0 + 0.08 * u, 540, 960                     # space


def scene(t):
    s = next((x for x in SHOTS if x['start'] <= t < x['end']), SHOTS[-1])
    sid = s['id']
    c = toon.Canvas(W, H)
    c.cam(*camera(s, t))
    if sid in ('vlog', 'wide', 'wide2', 'vlog2'):
        baithak(c, t)
        PB = alive(bua_pose(t), 'bua', t, 1.1)
        PV = alive(vicky_pose(t), 'vicky', t, 0.3)
        PT = alive(tinku_pose(t), 'tinku', t, 2.0)
        if sid != 'vlog':
            if t < T['l3']:
                ig.bua(c, t=t, **BUA_IN.at(t), **PB)
            else:
                ig.bua(c, BX, FY, t=t, turn=toon.face_to(BX, VX), **PB)
        ig.vicky(c, VX, FY, t=t, turn=vicky_turn(t), **PV)
        tl = 0.45 if sid in ('wide', 'wide2') and not speaking(2, t) and not speaking(5, t) and not speaking(8, t) else toon.TALK
        ig.tinku(c, TX, FY, t=t, turn=toon.face_to(TX, VX, tl), **PT)
    elif sid == 'phone':
        phone_insert(c, t)
    elif sid == 'lane':
        gali(c, t)
        lt = t - T['l6']
        up = track(t, [(T['l6'], 0.0), (T['l6'] + 0.5, 0.0), (T['l6'] + 1.0, 0.8), (TOTAL, 0.8)])
        P = dict(la1=10, la2=8, ra1=track(t, [(T['l6'], 8), (T['l6'] + 0.9, 60), (TOTAL, 60)]), ra2=20, brow=-0.2, smile=0.7,
                 look=0.2, head=-3 if lt > 0 else 0)
        P = alive(P, 'masterji', t, 0.7)
        ig.masterji(c, t=t, up=up, **MASTER_WALK.at(t), **P)
    else:
        space(c, t)
    return c.out(), s


def sign_img(top, big, col=(255, 214, 10)):
    """A pop-up sign board: wooden frame, the fact in big letters."""
    from PIL import Image, ImageDraw
    fb, fs = font(ANTON, 96), font(POP_B, 40)
    w = int(max(fb.getlength(big), fs.getlength(top))) + 90
    h = 210
    im = Image.new('RGBA', (w, h + 60), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((w // 2 - 70, h - 10, w // 2 - 50, h + 60), fill=(122, 82, 50, 255))
    d.rectangle((w // 2 + 50, h - 10, w // 2 + 70, h + 60), fill=(122, 82, 50, 255))
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=26, fill=(122, 82, 50, 255))
    d.rounded_rectangle((12, 12, w - 13, h - 13), radius=18, fill=(250, 244, 226, 255))
    d.text((w // 2, 52), top, font=fs, fill=(60, 40, 30, 255), anchor='mm')
    d.text((w // 2, 135), big, font=fb, fill=col + (255,) if len(col) == 3 else col, anchor='mm', stroke_width=4, stroke_fill=(42, 32, 36, 255))
    return np.asarray(im).astype(np.float32) / 255


class Composer:
    def __init__(self):
        self.badge = pill('VICKY KA VLOG · PART 1', font(POP_B, 34), fill=(224, 65, 47, 235))
        self.hook1 = plain('2026 RECAP:', font(ANTON, 128), fg=YELLOW + (255,), stroke=9)
        self.hook2 = plain('KAAM ZERO?', font(ANTON, 112), fg=(255, 255, 255, 255), stroke=9)
        self.handle = plain('@bablu.masterji', font(POP_M, 30), fg=(255, 255, 255, 190), stroke=2)
        self.card = EndText('KAL 4 BAJE', 'NAYA SAWAAL')
        self.signs = [(T['sign1'], sign_img('1 SAAL MEIN', 'SOORAJ KA 1 CHAKKAR'), 330),
                      (T['sign2'], sign_img('DHARTI KA SAFAR', '94 CRORE KM', (224, 65, 47)), 1150),
                      (T['sign3'], sign_img('SPEED', '30 KM / SECOND', (47, 127, 193)), 1390)]
        self.phone1 = plain('MY 2026 RECAP', font(ANTON, 54), fg=(255, 255, 255, 255), stroke=3)
        self.ph_lab = [plain('TRAVEL #1: BISTAR', font(ANTON, 64), fg=YELLOW + (255,), stroke=5),
                       plain('TRAVEL #2: FRIDGE', font(ANTON, 64), fg=YELLOW + (255,), stroke=5)]
        self.recap = plain('#2026RECAP', font(ANTON, 60), fg=(255, 255, 255, 255), stroke=5)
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
        if s['id'] == 'phone':
            blit(out, self.phone1, W // 2 - self.phone1.shape[1] // 2, 465 - self.phone1.shape[0] // 2, 1.0)
            lab = self.ph_lab[1 if t >= T['slide'] + 0.15 else 0]
            blit(out, lab, W // 2 - lab.shape[1] // 2, 1280 - lab.shape[0] // 2, 1.0)
        if s['id'] == 'space':
            for t0, im, y in self.signs:
                if t >= t0:
                    u = t - t0
                    sc = 0.85 * (0.3 + 0.7 * ease_out(min(1.0, u / 0.22))) + 0 * ease_out(min(1.0, u / 0.22)) + 0.08 * math.sin(min(u, 0.6) * 18) * math.exp(-u * 6)
                    si = cv2.resize(im, None, fx=sc, fy=sc, interpolation=cv2.INTER_LINEAR)
                    blit(out, si, W // 2 - si.shape[1] // 2, y - si.shape[0] // 2, min(1.0, u / 0.1))
        if s['id'] in ('vlog', 'vlog2') and a <= 0:        # the recording badge of his vlog (after the hook)
            on = (t * 1.6) % 1.0 < 0.6
            cv2.circle(out, (90, 175), 14, (235, 32, 32) if on else (120, 20, 20), -1, cv2.LINE_AA)
            blit(out, self.recap, 120, 175 - self.recap.shape[0] // 2, 1.0)
        for it in self.subs:
            if it['start'] - 0.05 <= t < it['end']:
                k = sum(1 for x in it['times'] if x <= t) - 1
                img = it['states'][k + 1]
                fade = min(1.0, (t - it['start'] + 0.05) / 0.12, (it['end'] - t) / 0.12)
                sy = 1670 if s['id'] == 'space' else 1560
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
    for k in range(3):
        put(sfx.footstep(0.7), T['wide'] + 0.1 + k * 0.17, 0.4)
    put(sfx.click(), T['phone'] + 0.05, 0.5)
    put(sfx.whoosh(0.25), T['slide'], 0.4)
    k = 0
    while T['lane'] + 0.1 + k * 0.5 < T['l6'] - 0.1:
        put(sfx.footstep(0.8), T['lane'] + 0.1 + k * 0.5, 0.45)
        k += 1
    for key in ('sign1', 'sign2', 'sign3'):
        put(sfx.plop(), T[key], 0.6)
    put(sfx.sting(), T['late'] + 0.1, 0.25)
    put(sfx.click(), T['late'] + 0.05, 0.5)
    tn = sfx.tune(TOTAL + 1, 'funky', seed=1214)      # a light, original funny tune under the whole skit
    m = min(n, tn.shape[1])
    fade = np.clip(np.arange(m) / (SR * 0.6), 0, 1) * np.clip((TOTAL - np.arange(m) / SR) / 0.8, 0, 1)
    out[:, :m] += tn[:, :m] * 0.14 * (1 - 0.35 * np.clip(env[:m], 0, 1)) * fade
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
        final = out / 'Skit_2026_Recap.mp4'
        tmp = out / 'final.part.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(vid), '-i', str(HERE / 'mix.wav'), '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                        '-shortest', '-movflags', '+faststart', str(tmp)], check=True)
        os.replace(tmp, final)
        print('done', final, round(TOTAL, 2))


if __name__ == '__main__':
    main(sys.argv[1:])
