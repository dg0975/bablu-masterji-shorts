"""'Trian': the Instagram comedy-science skit of 16 Dec 2026 (new engine, cast from anim/cast/instagram.py).
Trend: "Trian", the made-up third time of day between day and night, from the "third option" wave of invented
words on Instagram (pord, sicnorp, pleccative numbers, trian; ThePrint 12 Dec, NewsD 14 Dec 2026).
Dusk in the lane: Pammi Bua calls Tinku in, Tinku (yo-yo going): "Trian hai Bua! Abhi raat nahi!" Bua: "Haaye! Ye
Trian kaun si bala hai?" Vicky walks in filming the sky: "Guys! Trian mein aasmaan hara ho jaata hai!" Bua (her
white washing on the roof): "Hara?! Mere safed kapde!" Masterji at the corner lamp post, pointer to the sky: "Hara
nahi, ye godhuli hai! Suraj doobne ke baad bhi upar ki hawa dhoop bikherti hai, lagbhag pachchees minute." Tinku:
"Pachchees minute? Bua, bye!" and runs. The sky goes dark, the lamp comes on, Bua with her chappal raised: "Tinku!
Trian khatam, chappal shuru!" Tinku freezes mid-run and turns back (loop to the first frame).
Fact: after sunset sunlight still reaches the upper atmosphere, which scatters it down, so the sky stays lit
(civil twilight, sun up to 6 deg below the horizon); in India in December it lasts about 23-26 minutes
(timeanddate.com "Different types of twilight"; duration computed for 13-29 N, 16 Dec).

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
WHO = ['tinku', 'bua', 'vicky', 'bua', 'masterji', 'tinku', 'bua']
YELLOW = (255, 214, 10)
GAP = 0.18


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
    T['wide'] = T['l2'] + L(2)['dur'] + 0.15           # Vicky walks in, filming the sky
    T['l3'] = T['wide'] + 0.35
    T['chhat'] = T['l3'] + L(3)['dur'] + 0.1           # insert: Bua's white washing on the roof, flashing green
    T['l4'] = T['chhat'] + 0.2
    T['gate'] = T['l4'] + L(4)['dur'] + 0.25           # the corner: Masterji under the lamp post
    T['l5'] = T['gate'] + 0.9
    T['sci'] = T['l5'] + wt(5, 'सूरज') - 0.1          # insert: the sun below the horizon still lights the upper air
    T['sign1'] = T['l5'] + wt(5, 'ऊपर')
    T['sign2'] = T['l5'] + wt(5, 'पच्चीस')
    T['back'] = T['l5'] + L(5)['dur'] + 0.35           # back in the lane, darker
    T['l6'] = T['back'] + 0.25
    T['run'] = T['l6'] + wt(6, 'बाय') - 0.1            # Tinku runs off
    T['lamp'] = T['l6'] + L(6)['dur'] + 0.1            # the street lamp comes on: night
    T['l7'] = T['lamp'] + 0.35
    T['chap'] = T['l7'] + wt(7, 'चप्पल') - 0.2        # the chappal goes up
    T['freeze'] = T['l7'] + L(7)['dur'] - 0.2          # Tinku freezes and turns back (loop)
    T['card'] = T['l7'] + L(7)['dur'] + 1.1
    T['end'] = T['card'] + EndText.LEN
    cuts = [('open', 0.0, 'gali'), ('wide', T['wide'], 'gali'), ('chhat', T['chhat'], 'chhat'), ('gate', T['gate'], 'nukkad'),
            ('sci', T['sci'], 'science'), ('back', T['back'], 'gali_raat')]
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


def dusk(t):
    """How far the evening has gone: 0 = just after sunset (orange sky), 1 = night (lamp on, stars)."""
    return float(np.clip(0.12 + 0.5 * t / T['back'], 0, 0.62) if t < T['back'] else
                 0.62 + 0.38 * ease(min(1.0, max(0.0, (t - T['back']) / max(0.5, T['lamp'] + 0.3 - T['back'])))))


# ================================================================== where people stand
BX, KX, VX, FY = 300.0, 540.0, 920.0, 1600.0          # Bua, Tinku, Vicky; the ground line
VICKY_IN = toon.Walker([(T['wide'] - 0.2, 1280, FY, ig.SCALE['vicky']), (T['l3'] + 0.9, VX, FY, ig.SCALE['vicky'], toon.face_to(VX, BX))],
                       rest=toon.face_to(VX, BX))
MASTER_WALK = toon.Walker([(T['gate'] - 0.6, 1200, 1640, ig.SCALE['masterji']),
                           (T['l5'] + 0.1, 640, 1640, ig.SCALE['masterji'], -0.5)], rest=-0.5)
RX, RY, RS = 620.0, 1310.0, 0.44                   # where Tinku's run up the lane stops when the chappal comes out
TINKU_RUN = toon.Walker([(T['run'], KX, FY, ig.SCALE['tinku']), (T['freeze'], RX, RY, RS),
                         (T['freeze'] + 0.45, RX, RY, RS, toon.face_to(RX, BX, 0.7))], rest=toon.face_to(RX, BX, 0.7))


def bua_pose(t):
    """Pammi Bua at her door: the fan in one hand; the other arm acts. At the end the chappal goes up."""
    B0 = dict(la1=30, la2=-60, ra1=20, ra2=-100, brow=0.2, smile=0.1, look=0.0)
    call = dict(B0, ra1=70, ra2=40, brow=-0.4, smile=-0.2)                             # "andar aa!": arm out
    shock = dict(B0, ra1=150, ra2=30, brow=0.9, smile=-0.7, head=-6)                   # hand to the head
    gasp = dict(B0, ra1=120, ra2=120, brow=1.0, smile=-0.9, head=6, lean=-4)            # hand on the cheek, recoiling
    hands = dict(B0, ra1=40, ra2=-120, brow=0.4, smile=-0.2)
    chap = dict(B0, ra1=165, ra2=20, brow=-0.9, smile=-0.4, head=-4, lean=3)            # chappal raised high
    k = [(0, call), (T['l2'] - 0.1, call), (T['l2'] + 0.25, shock), (T['wide'] + 0.4, shock), (T['l3'] + 0.8, hands),
         (T['chhat'], gasp), (T['gate'], gasp), (T['back'], hands), (T['run'] + 0.4, dict(call, brow=0.0)),
         (T['chap'] - 0.3, dict(call, ra1=90)), (T['chap'] + 0.05, dict(chap, ra1=178, ra2=-10)), (T['chap'] + 0.3, chap), (TOTAL, chap)]
    P = dict(track(t, k))
    if T['l2'] <= t < T['wide'] + 0.6:
        P['bob'] = P.get('bob', 0) + 4 * math.sin(t * 12)                              # shaking with drama
    if t >= T['chap']:
        P['ra1'] += 6 * math.sin(t * 14) * math.exp(-(t - T['chap']) * 1.5)              # shakes it
    return P


def tinku_pose(t):
    K0 = dict(la1=34, la2=-112, ra1=14, ra2=10, brow=-0.3, smile=0.6, look=0.0)          # yo-yo hand down, a hand on the hip
    plead = dict(K0, la1=60, la2=-30, ra1=60, ra2=-30, brow=0.7, smile=0.7)               # "abhi raat nahi!"
    smug = dict(K0, brow=-0.5, smile=0.9)
    yay = dict(K0, la1=150, la2=20, ra1=150, ra2=20, brow=-0.3, smile=1.0)
    froze = dict(K0, la1=60, la2=10, ra1=60, ra2=10, brow=1.0, smile=-0.8)
    k = [(0, dict(plead, la1=40)), (0.35, plead), (T['l1'] + L(1)['dur'], plead), (T['l1'] + L(1)['dur'] + 0.4, smug),
         (T['l3'] + 0.3, dict(K0, brow=0.4, smile=0.3)), (T['back'], smug), (T['l6'] + 0.2, smug),
         (T['run'] - 0.1, yay), (T['run'] + 0.3, K0), (T['freeze'] - 0.05, K0), (T['freeze'] + 0.2, froze), (TOTAL, froze)]
    P = dict(track(t, k))
    if t < 0.9:                                       # cold open: he hops into the line
        P['bob'] = 34 * math.sin(math.pi * min(1.0, t / 0.35)) * math.exp(-t * 2.2)
    if T['freeze'] <= t < T['freeze'] + 0.5:
        P['bob'] = P.get('bob', 0) + 16 * math.sin(math.pi * (t - T['freeze']) / 0.5)
    return P


def vicky_pose(t):
    V0 = dict(la1=10, la2=8, ra1=10, ra2=8, brow=-0.1, smile=0.8, look=0.0)
    left = dict(V0, lf=20, la1=16, la2=40)            # the selfie stick up in front of him
    hype = dict(left, ra1=150, ra2=10, smile=1.0, brow=-0.5)                             # other arm up at the sky
    shrug = dict(left, ra1=40, ra2=-60, smile=0.2, brow=0.6)
    k = [(0, left), (T['l3'] + 0.2, left), (T['l3'] + 0.6, hype), (T['l3'] + L(3)['dur'], hype),
         (T['l3'] + L(3)['dur'] + 0.4, left), (T['back'], shrug), (TOTAL, shrug)]
    return dict(track(t, k))


def chappal(c, hand, s, t):
    """Bua's blue rubber chappal, held up by the toe."""
    hx, hy = hand
    a = 0.35 + 0.15 * math.sin(t * 14) * math.exp(-max(0.0, t - T['chap']) * 1.5)
    pts = [(-26, -10), (26, -10), (30, 90), (24, 150), (-24, 150), (-30, 90)]
    q = [(hx + (px * math.cos(a) - py * math.sin(a)) * s, hy - 10 * s + (px * math.sin(a) + py * math.cos(a)) * s - 150 * s) for px, py in pts]
    c.blob(q, '#2f7fc1', 3, n=4)
    m = [(hx + (px * math.cos(a) - py * math.sin(a)) * s, hy - 160 * s + (px * math.sin(a) + py * math.cos(a)) * s) for px, py in ((0, 30), (-20, 70), (0, 30), (20, 70))]
    c.stroke(m[:2], 6 * s, '#f4f0e6', n=1)
    c.stroke(m[2:], 6 * s, '#f4f0e6', n=1)


# ================================================================== the places
def sky(c, t, k, top=0, bottom=1200):
    """The evening sky: orange and pink at the horizon, deep blue above; darker with k."""
    hi = mixc('#5a6fb8', '#16204a', k)
    lo = mixc('#f6a35c', '#3a3f78', min(1.0, k * 1.2))
    c.vgrad(top, bottom, hi, lo)
    if k < 0.8:                                       # the glow band where the sun went down
        c.oval(540, bottom - 40, 900, 170, mixc('#ffc27a', lo, k * 1.25), 0)
    if k > 0.45:
        life.stars(c, t, n=int(10 + 30 * (k - 0.45) / 0.55), box=(0, 0, 1080, bottom - 300), seed=3)


NEIGHBOUR = toon.Villager(skin='#b9794c', kurta='#8a5a9a', lower='#f1ecdf', lower_kind='pants', hair='#1c1512', scarf='#e8b53a',
                          sleeves='full', moustache='#1c1512')
DOODHWALA = toon.Villager(skin='#a86b44', kurta='#f1ecdf', lower='#f4f0e6', lower_kind='dhoti', hair='#1c1512', turban='#e8872a',
                          moustache='#1c1512', sleeves='half')


def gali(c, t, k=None):
    """Their lane at dusk: Bua's house on the left (door with a curtain, a lit window), bright houses across with
    windows lighting up one by one, a street lamp, birds flying home, a cow, a passer-by, smoke from a chulha."""
    k = dusk(t) if k is None else k
    with c.far(0.3):
        sky(c, t, k, 0, 1000)
        life.clouds(c, t, y=330, n=3, speed=10, seed=4, scale=0.7, color=mixc('#f8b6a0', '#4a4f88', k), shade=mixc('#e08c7a', '#3a3f70', k))
        life.birds(c, t, n=5, y=420, speed=-60, seed=9, size=0.7)
    with c.far(0.6):
        life.tree(c, 980, 1000, h=560, t=t, kind='round', seed=4, wind=0.8, leaf=mixc('#3f8a3c', '#1f3a34', k))
        cols = ('#f2c14e', '#8fc7a8', '#e8846b', '#b39ddb')
        for j, (x0, x1, top) in enumerate(((330, 600, 560), (600, 860, 640), (860, 1250, 540))):
            c.poly([(x0, top), (x1, top), (x1, 1290), (x0, 1290)], mixc(cols[j], '#2e2f4e', 0.6 * k), 3)
            for q, wx in enumerate((x0 + 50, x1 - 120)):
                on = k > 0.25 + 0.12 * ((j * 2 + q) % 5) + 0.02 * math.sin(t)
                c.poly([(wx, top + 110), (wx + 70, top + 110), (wx + 70, top + 220), (wx, top + 220)], '#ffd77a' if on else '#3a4a66', 3)
        life.mark(c, 'windows lighting up')
        life.smoke(c, 700, 640, t, n=5, rise=240, drift=50, color=mixc('#d9d6d0', '#6a6a8a', k), to=mixc('#f2b48a', '#2a2f5a', k), seed=3, size=0.6)
        c.stroke([(-100, 520), (1300, 480)], 2.5, '#2a2024')
        life.perched(c, 720, 497, 0.8, t, seed=1)
        life.perched(c, 800, 494, 0.8, t, seed=2)
    # Bua's house, left: wall, door with a curtain, a window
    c.poly([(-40, 600), (330, 600), (330, 1300), (-40, 1300)], mixc('#f2c9b8', '#3a3550', 0.55 * k), 3)
    c.poly([(-40, 580), (350, 580), (350, 620), (-40, 620)], mixc('#c98f7a', '#2a2540', 0.5 * k), 3)
    c.poly([(80, 820), (250, 820), (250, 1300), (80, 1300)], '#5a3a2a', 4)
    life.curtain(c, 80, 820, 170, 470, t, color='#2a9d8f', wind=0.6)
    c.poly([(40, 660), (160, 660), (160, 780), (40, 780)], '#ffd77a' if k > 0.3 else '#3a4a66', 4, '#7a5636')
    # the street lamp
    c.stroke([(560, 1290), (560, 760)], 10, '#3a3a44')
    c.stroke([(560, 770), (640, 760)], 7, '#3a3a44')
    lit = float(np.clip((t - T['lamp']) / 0.15, 0, 1)) if t >= T['lamp'] else 0.0
    if T['lamp'] <= t < T['lamp'] + 0.4:
        lit *= 0.5 + 0.5 * (math.sin(t * 60) > 0)                                       # a flicker as it comes on
    life.bulb(c, 640, 762, t, length=50, lit=lit, swing=0.4)
    # the ground
    c.poly([(-40, 1290), (1120, 1290), (1120, 1920), (-40, 1920)], mixc('#d9bf92', '#4a4560', 0.6 * k), 0)
    for j in range(9):
        c.stroke([(-40, 1330 + j * 70), (1120, 1330 + j * 70)], 2, mixc('#c9ad80', '#3c3852', 0.6 * k), n=1)
    life.cow(c, 1010, 1440, 0.42, t, flip=True)
    life.passerby(c, t, DOODHWALA, x0=-160, x1=1260, y=1360, s=0.4, t0=0.0, speed=1.1, every=12.0, carry='pot')
    life.dog(c, 140, 1440, 0.5, t, wag=1.0, color='#c98a4a')
    with c.far(1.2):
        life.grass(c, -100, 1180, 1910, t, n=10, h=70, seed=4, wind=1.0, color=mixc('#5e9a3a', '#2a3a3a', k))


def chhat(c, t):
    """Bua's roof at dusk: the parapet, a water tank, her white washing on the line; in her head it turns green."""
    k = dusk(t)
    with c.far(0.3):
        sky(c, t, k, 0, 1300)
        life.clouds(c, t, y=420, n=3, speed=14, seed=8, scale=0.8, color='#f8b6a0', shade='#e08c7a')
        life.birds(c, t, n=6, y=520, speed=-80, seed=5, size=0.8)
    with c.far(0.6):
        for x0, x1, top in ((-60, 260, 1050), (260, 520, 1120), (700, 1150, 1000)):       # roofs of the next houses
            c.poly([(x0, top), (x1, top), (x1, 1400), (x0, 1400)], mixc('#c98f7a', '#3a3550', 0.4), 3)
        c.blob([(760, 1000), (760, 880), (980, 880), (980, 1000)], '#2b2b33', 3, n=4)              # a black water tank
        c.oval(870, 880, 110, 22, '#3a3a44', 3)
    # the parapet
    c.poly([(-40, 1500), (1120, 1500), (1120, 1920), (-40, 1920)], '#e7b8a8', 3)
    c.poly([(-40, 1480), (1120, 1480), (1120, 1520), (-40, 1520)], '#c98f7a', 3)
    # the line and her washing: white kurtas, a dhoti, a white dupatta
    x0, y0, x1, y1 = -40, 760, 1120, 820
    c.stroke([(x0, y0), (540, y0 + 70), (x1, y1)], 3, '#2a2024')
    green = 0.0
    if t >= T['l4'] + wt(4, 'हरा') - 0.05:
        u = t - (T['l4'] + wt(4, 'हरा') - 0.05)
        green = 0.65 * (0.5 + 0.5 * math.sin(u * 14)) * min(1.0, u / 0.15)                       # in her head: green, white, green
    for j, (cx, w, h) in enumerate(((150, 170, 300), (390, 150, 360), (640, 190, 260), (880, 160, 320))):
        sw = 10 * math.sin(t * 2.6 + j) + 6 * math.sin(t * 5.1 + 2 * j)
        top = y0 + 70 * (1 - abs(cx - 540) / 580) - 6
        col = mixc('#f7f5ee', '#4fd06a', green)
        c.poly([(cx - w / 2, top), (cx + w / 2, top), (cx + w / 2 + sw, top + h), (cx - w / 2 + sw, top + h)], col, 3)
        c.stroke([(cx - 18, top), (cx - 18, top + 24)], 6, '#d9534f', n=1)                       # pegs
        c.stroke([(cx + 18, top), (cx + 18, top + 24)], 6, '#d9534f', n=1)
        if j % 2 == 0:
            c.poly([(cx - w / 2 - 50, top + 10), (cx - w / 2, top + 5), (cx - w / 2 + sw * 0.5, top + 110), (cx - w / 2 - 60, top + 90)], col, 3)
            c.poly([(cx + w / 2 + 50, top + 10), (cx + w / 2, top + 5), (cx + w / 2 + sw * 0.5, top + 110), (cx + w / 2 + 60, top + 90)], col, 3)
    life.mark(c, 'washing in the wind')
    life.perched(c, 300, 1478, 1.0, t, seed=4)
    life.perched(c, 820, 1478, 1.0, t, seed=6)


def nukkad(c, t):
    """The corner of the lane: a little kirana shop with a bulb, a tea kettle steaming, a lamp post, a kite stuck
    on the wire, people passing, a dog."""
    k = dusk(t)
    with c.far(0.3):
        sky(c, t, k, 0, 1000)
        life.clouds(c, t, y=280, n=4, speed=15, seed=5, scale=0.8, color='#f8b6a0', shade='#e08c7a')
        life.birds(c, t, n=4, y=360, speed=-70, seed=6)
    with c.far(0.65):
        c.poly([(-80, 600), (420, 600), (420, 1300), (-80, 1300)], mixc('#8fc7a8', '#2e3a4e', 0.5 * k), 3)
        c.poly([(420, 680), (760, 680), (760, 1300), (420, 1300)], mixc('#f2c14e', '#3e3a4e', 0.5 * k), 3)
        c.poly([(760, 560), (1200, 560), (1200, 1300), (760, 1300)], mixc('#e8846b', '#3a2f4e', 0.5 * k), 3)
        c.stroke([(-100, 470), (1300, 520)], 2.5, '#2a2024')
        kx = 820 + 8 * math.sin(t * 2.0)                                                          # a kite stuck on the wire
        c.poly([(kx, 430), (kx + 38, 490), (kx, 550), (kx - 38, 490)], '#e0412f', 3)
        c.stroke([(kx, 550), (kx - 12 * math.sin(t * 3), 610), (kx + 6, 660)], 3, '#f2b632')
        life.mark(c, 'kite')
    # the kirana shop, left: shutter up, shelves, a bulb
    c.poly([(-40, 900), (470, 900), (470, 1330), (-40, 1330)], '#5a3a2a', 4)
    c.poly([(-40, 860), (490, 860), (490, 910), (-40, 910)], '#d9534f', 3)
    for y in (1000, 1100, 1200):
        c.stroke([(0, y), (440, y)], 6, '#8a5a3c', n=1)
        for x in range(20, 430, 60):
            c.poly([(x, y - 50), (x + 40, y - 50), (x + 40, y), (x, y)], ('#e8b53a', '#3f8fc4', '#7cb342', '#d81b60')[(x // 60 + y // 100) % 4], 2)
    life.bulb(c, 230, 912, t, length=60, lit=1.0, swing=1.0)
    c.poly([(500, 1250), (700, 1250), (690, 1330), (510, 1330)], '#6b6f78', 3)                 # the tea stall's stove and kettle
    life.fire(c, 600, 1245, t, s=0.45, sparks=3, seed=4)
    c.blob([(555, 1232), (565, 1180), (640, 1180), (650, 1232)], '#c9d2dc', 3, n=4)
    life.smoke(c, 650, 1170, t, n=5, rise=240, drift=30, color='#f4f4f4', to='#f2b48a', seed=7, size=0.5)
    # the lamp post on the right
    c.stroke([(1000, 1330), (1000, 780)], 10, '#3a3a44')
    c.stroke([(1000, 790), (920, 780)], 7, '#3a3a44')
    life.bulb(c, 920, 782, t, length=50, lit=0.0, swing=0.4)
    c.poly([(-60, 1320), (1300, 1320), (1300, 1920), (-60, 1920)], mixc('#cdb48a', '#4a4560', 0.5 * k), 0)
    c.poly([(-60, 1320), (1300, 1320), (1300, 1350), (-60, 1350)], '#a8906a', 0)
    life.passerby(c, t, NEIGHBOUR, x0=1260, x1=-160, y=1390, s=0.42, t0=T['gate'] - 1.5, speed=1.3, carry='bundle')
    life.dog(c, 120, 1530, 0.6, t, wag=1.0, color='#e0c08a')
    with c.far(1.2):
        life.grass(c, -100, 1180, 1910, t, n=10, h=70, seed=4, wind=1.2, color='#5e9a3a')


def science(c, t):
    """The fact as a picture: the round Earth with our lane on top; the sun already below our horizon, its rays
    skim past the Earth and light the high air above us, which glows and sprinkles light down on the lane."""
    lt = t - T['sci']
    c.vgrad(0, 1920, '#101a3c', '#2a2f66')
    life.stars(c, t, n=40, box=(0, 0, 1080, 1900), seed=7)
    ex, ey, er = SCI_EARTH
    shell = er + 150
    c.oval(ex, ey, shell, shell, '#34427e', 0)             # the air round the Earth
    glow = 0.5 + 0.5 * math.sin(t * 3)
    a0, a1 = -1.95, -0.25                                  # the part of the air the sun still lights (upper right)
    outer = [(ex + shell * math.cos(a), ey + shell * math.sin(a)) for a in np.linspace(a0, a1, 40)]
    inner = [(ex + (er + 20) * math.cos(a), ey + (er + 20) * math.sin(a)) for a in np.linspace(a1, a0, 40)]
    c.poly(outer + inner, mixc('#ff9e57', '#ffd27a', glow), 0)
    c.oval(ex, ey, er, er, '#3f7fc4', 4)                   # the Earth: sea and land
    c.blob([(ex - 300, ey - 250), (ex - 120, ey - 430), (ex + 140, ey - 420), (ex + 260, ey - 200), (ex + 60, ey - 60), (ex - 200, ey - 80)], '#4f9a48', 3, n=6)
    c.blob([(ex - 380, ey + 120), (ex - 200, ey + 40), (ex - 60, ey + 200), (ex - 260, ey + 330)], '#4f9a48', 3, n=6)
    # our lane on top: a tiny house and a tiny Tinku with his yo-yo
    hx, hy = ex, ey - er
    c.poly([(hx - 50, hy + 4), (hx - 50, hy - 60), (hx, hy - 100), (hx + 50, hy - 60), (hx + 50, hy + 4)], '#f2c9b8', 3)
    c.poly([(hx - 14, hy + 4), (hx - 14, hy - 36), (hx + 14, hy - 36), (hx + 14, hy + 4)], '#5a3a2a', 2)
    c.oval(hx + 86, hy - 46, 14, 14, '#d49a6a', 2)
    c.poly([(hx + 74, hy - 32), (hx + 98, hy - 32), (hx + 96, hy), (hx + 76, hy)], '#e0412f', 2)
    # our horizon: a dashed line from the lane, the sun below it
    for q in range(11):
        x = hx + 70 + q * 55
        c.stroke([(x, hy), (x + 28, hy)], 4, '#c9d2dc', n=1)
    sx, sy = SCI_SUN[0], SCI_SUN[1] + 40 * min(1.0, lt / 6)
    for q in range(10):
        a = q * math.pi / 5 + t * 0.6
        c.stroke([(sx + 82 * math.cos(a), sy + 82 * math.sin(a)), (sx + 108 * math.cos(a), sy + 108 * math.sin(a))], 8, '#ffd60a', n=1)
    c.oval(sx, sy, 68, 68, '#ffb02e', 4)
    # the sun's rays: skimming past the Earth up to the high air above us (dashes running along them)
    for (tx, ty) in ((hx + 260, hy - 110), (hx + 120, hy - 140), (hx - 20, hy - 140)):
        for q in range(6):
            u = (t * 0.9 + q / 6) % 1.0
            ax, ay = sx + (tx - sx) * u, sy + (ty - sy) * u
            bx, by = sx + (tx - sx) * min(1.0, u + 0.08), sy + (ty - sy) * min(1.0, u + 0.08)
            c.stroke([(ax, ay), (bx, by)], 7, '#ffd60a', n=1)
    # light sprinkled down from the glowing air onto the lane
    for q in range(8):
        u = (t * 0.8 + q / 8) % 1.0
        c.oval(hx - 150 + q * 42 + 10 * math.sin(q + t), hy - 140 + 120 * u, 8, 8, '#fff2b8', 0)
    life.mark(c, 'sun rays')
    life.mark(c, 'light falling')


SCI_EARTH = (420.0, 1430.0, 470.0)                    # centre and radius: our lane on top at y 960
SCI_SUN = (930.0, 1130.0)                             # below our horizon, outside the Earth


# ================================================================== camera and frames
def mix3(a, b, u):
    return tuple(x + (y - x) * u for x, y in zip(a, b))


def camera(s, t):
    lt, d = t - s['start'], s['end'] - s['start']
    u = ease(lt / d)
    sid = s['id']
    two = [(BX, FY, ig.SCALE['bua']), (KX, FY, ig.SCALE['tinku'])]
    three = [(BX, FY, ig.SCALE['bua']), (KX, FY, ig.SCALE['tinku']), (VX, FY, ig.SCALE['vicky'])]
    if sid == 'open':
        return mix3(toon.framing(two, 1.0, lead=10, head_room=0.3), toon.framing(two, 1.1, lead=-20, head_room=0.28), u)
    if sid == 'wide':
        return mix3(toon.framing(three, 0.98, lead=30), toon.framing(three, 1.04, lead=0), u)
    if sid == 'back':
        if t < T['lamp']:
            return mix3(toon.framing(three, 1.0, lead=0), toon.framing(three, 1.02, lead=20), ease(min(1.0, (t - T['back']) / 1.5)))
        v = ease(min(1.0, (t - T['lamp']) / (T['end'] - T['lamp'])))
        return mix3(toon.framing(three, 1.02, lead=20), toon.framing([(BX, FY, 0.9), (RX, FY, 0.66)], 1.05, lead=0), v)
    if sid == 'gate':
        mw = MASTER_WALK.at(t)
        return toon.framing([(mw['x'], mw['y'], mw['s'])], 1.0, lead=-60)
    if sid == 'chhat':
        return 1.0 + 0.06 * u, 540, 960 - 30 * u
    return 1.0 + 0.05 * u, 540, 960                     # science


def scene(t):
    s = next((x for x in SHOTS if x['start'] <= t < x['end']), SHOTS[-1])
    sid = s['id']
    c = toon.Canvas(W, H)
    c.cam(*camera(s, t))
    if sid in ('open', 'wide', 'back'):
        gali(c, t)
        PB = alive(bua_pose(t), 'bua', t, 0.4)
        PK = alive(tinku_pose(t), 'tinku', t, 2.0)
        bua_face = toon.face_to(BX, VX if (sid == 'wide' and speaking(3, t, 0.2)) else KX)
        if sid == 'back' and t > T['run'] + 0.3:
            bua_face = toon.face_to(BX, RX)
        info = ig.bua(c, BX, FY, t=t, turn=bua_face, wave=0.0 if t >= T['chap'] - 0.3 else 1.0, **PB)
        if t >= T['chap'] - 0.3:
            chappal(c, info['hand_r'], ig.SCALE['bua'], t)
        if sid == 'back' and t >= T['run']:
            ig.tinku(c, t=t, **TINKU_RUN.at(t), **PK)
        else:
            tl = toon.face_to(KX, VX, 0.5) if (sid == 'wide' and speaking(3, t, 0.2)) else toon.face_to(KX, BX)
            ig.tinku(c, KX, FY, t=t, turn=tl, **PK)
        if sid != 'open':
            PV = alive(vicky_pose(t), 'vicky', t, 0.3)
            if sid == 'wide' and t < T['l3'] + 0.95:
                ig.vicky(c, t=t, stick=0.6, **VICKY_IN.at(t), **PV)
            else:
                ig.vicky(c, VX, FY, t=t, stick=0.6, turn=toon.face_to(VX, BX), **PV)
    elif sid == 'chhat':
        chhat(c, t)
    elif sid == 'gate':
        nukkad(c, t)
        up = track(t, [(T['l5'], 0.0), (T['l5'] + 0.3, 0.0), (T['l5'] + 0.8, 1.0), (TOTAL, 1.0)])
        P = dict(la1=10, la2=8, ra1=track(t, [(T['l5'], 8), (T['l5'] + 0.6, 80), (TOTAL, 80)]), ra2=20, brow=-0.2, smile=0.7,
                 look=-0.2, head=-6 if t > T['l5'] else 0)
        P = alive(P, 'masterji', t, 0.7)
        ig.masterji(c, t=t, up=up, **MASTER_WALK.at(t), **P)
    else:
        science(c, t)
    img = c.out()
    if sid == 'back' and t >= T['lamp'] - 0.2:        # night: the lamp and the lit windows glow
        lit = float(np.clip((t - T['lamp']) / 0.3, 0, 1))
        img = toon.night(img, 0.45, vignette=0.4, glows=[(*_screen(c, 640, 830), 420, (0.65, 0.55, 0.25), 0.7 * lit)])
    return img, s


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


class Composer:
    def __init__(self):
        self.badge = pill('TINKU KE BAHANE · PART 1', font(POP_B, 34), fill=(224, 65, 47, 235))
        self.hook1 = plain('DIN, RAAT YA', font(ANTON, 104), fg=(255, 255, 255, 255), stroke=9)
        self.hook2 = plain('TRIAN?', font(ANTON, 172), fg=YELLOW + (255,), stroke=10)
        self.handle = plain('@bablu.masterji', font(POP_M, 30), fg=(255, 255, 255, 190), stroke=2)
        self.card = EndText('KAL 4 BAJE', 'NAYA SAWAAL')
        self.signs = [(T['sign1'], sign_img('SURAJ NEECHE, PAR UPAR KI HAWA', 'ABHI BHI ROSHAN'), 320),
                      (T['sign2'], sign_img('GODHULI = ASLI "TRIAN"', 'LAGBHAG 25 MINUTE', (224, 65, 47)), 590)]
        self.lbl_sun = plain('SURAJ', font(ANTON, 54), fg=YELLOW + (255,), stroke=4)
        self.lbl_us = plain('HUM', font(ANTON, 54), fg=(255, 255, 255, 255), stroke=4)
        self.green = plain('HARA?!', font(ANTON, 120), fg=(80, 210, 100, 255), stroke=8)
        self.vlog = plain('#TRIAN', font(ANTON, 60), fg=(255, 255, 255, 255), stroke=5)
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
        a = min(1.0, max(0.0, (T['wide'] + 0.3 - t) / 0.35))       # the hook, big, from the very first frame
        if a > 0:
            pop = 1 + 0.12 * math.exp(-t / 0.18) * math.cos(t * 20) + 0.03 * math.sin(t * 5)
            h2 = cv2.resize(self.hook2, None, fx=pop, fy=pop, interpolation=cv2.INTER_LINEAR)
            blit(out, self.hook1, W // 2 - self.hook1.shape[1] // 2, 215 - self.hook1.shape[0] // 2, a)
            blit(out, h2, W // 2 - h2.shape[1] // 2, 360 - h2.shape[0] // 2, a)
        if s['id'] == 'chhat' and t >= T['l4'] + wt(4, 'हरा') - 0.05:
            u = t - (T['l4'] + wt(4, 'हरा') - 0.05)
            sc = 0.4 + 0.6 * ease_out(min(1.0, u / 0.2))
            g = cv2.resize(self.green, None, fx=sc, fy=sc, interpolation=cv2.INTER_LINEAR)
            blit(out, g, W // 2 - g.shape[1] // 2, 420 - g.shape[0] // 2, 1.0)
        if s['id'] == 'sci':
            c0 = 1.0 + 0.05 * ease(lt / (s['end'] - s['start']))
            sx, sy = (SCI_SUN[0] - 540) * c0 + 540, (SCI_SUN[1] + 40 - 960) * c0 + 960
            blit(out, self.lbl_sun, int(sx - self.lbl_sun.shape[1] // 2), int(sy + 110), 1.0)
            hx, hy = (SCI_EARTH[0] - 540) * c0 + 540, (SCI_EARTH[1] - SCI_EARTH[2] - 960) * c0 + 960
            blit(out, self.lbl_us, int(hx - 200 - self.lbl_us.shape[1] // 2), int(hy - 90), 1.0)
            for t0, im, y in self.signs:
                if t >= t0:
                    u = t - t0
                    sc = 0.85 * (0.3 + 0.7 * ease_out(min(1.0, u / 0.22))) + 0.08 * math.sin(min(u, 0.6) * 18) * math.exp(-u * 6)
                    si = cv2.resize(im, None, fx=sc, fy=sc, interpolation=cv2.INTER_LINEAR)
                    blit(out, si, W // 2 - si.shape[1] // 2, y - si.shape[0] // 2, min(1.0, u / 0.1))
        if s['id'] == 'wide' and a <= 0:                   # Vicky's vlog badge (after the hook)
            on = (t * 1.6) % 1.0 < 0.6
            cv2.circle(out, (90, 175), 14, (235, 32, 32) if on else (120, 20, 20), -1, cv2.LINE_AA)
            blit(out, self.vlog, 120, 175 - self.vlog.shape[0] // 2, 1.0)
        for it in self.subs:
            if it['start'] - 0.05 <= t < it['end']:
                k = sum(1 for x in it['times'] if x <= t) - 1
                img = it['states'][k + 1]
                fade = min(1.0, (t - it['start'] + 0.05) / 0.12, (it['end'] - t) / 0.12)
                sy = 1700 if s['id'] == 'sci' else 1560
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
    while T['wide'] + k * 0.42 < T['l3'] + 0.9:       # Vicky's steps
        put(sfx.footstep(0.7), T['wide'] + k * 0.42, 0.35)
        k += 1
    k = 0
    while T['gate'] - 0.5 + k * 0.5 < T['l5']:        # Masterji's steps
        put(sfx.footstep(0.8), T['gate'] - 0.4 + k * 0.5, 0.4)
        k += 1
    k = 0
    while T['run'] + k * 0.25 < T['run'] + 1.4:       # Tinku running off
        put(sfx.footstep(0.5), T['run'] + k * 0.25, 0.35)
        k += 1
    for key in ('sign1', 'sign2'):
        put(sfx.plop(), T[key], 0.6)
    put(sfx.plop(), T['l4'] + wt(4, 'हरा'), 0.5)
    put(sfx.click(), T['lamp'], 0.6)                  # the lamp comes on
    put(sfx.whoosh(0.3), T['chap'], 0.4)              # the chappal goes up
    put(sfx.sting(), T['freeze'], 0.22)
    tn = sfx.tune(TOTAL + 1, 'funky', seed=1216)      # a light, original funny tune under the whole skit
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
        final = out / 'Skit_Trian.mp4'
        tmp = out / 'final.part.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(vid), '-i', str(HERE / 'mix.wav'), '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                        '-shortest', '-movflags', '+faststart', str(tmp)], check=True)
        os.replace(tmp, final)
        print('done', final, round(TOTAL, 2))


if __name__ == '__main__':
    main(sys.argv[1:])
