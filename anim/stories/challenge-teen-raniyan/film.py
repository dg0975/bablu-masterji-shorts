"""'Teen Naazuk Raniyaan' (Baital Pachisi, Vikram-Betaal): the first "Betaal ka Sawaal" challenge Short (owner, 16 Dec
2026: Mon-Fri challenge stories from real sources, 45-60 s, rotating Birbal se Tez? / Betaal ka Sawaal / Chor Pakdo).
New engine, Naani narrates off screen, Vikram and Betaal from anim/cast/betaal.py (our own looks, never a TV serial's).
Raja Vikram carries Betaal through the night forest; Betaal tells a tale: a king had three very delicate queens. A lotus
petal falls on the first and hurts her ("pankhudi kitni bhaari thi!"), the second gets blisters sitting in the
moonlight (a maid runs in with a parasol against the moon), the third gets blisters on her hands just from hearing a
pestle pounding far away. The story stops: Betaal asks "sabse naazuk rani kaun?" (1, 2 or 3, with a 3-2-1). Vikram:
the third, the other two were touched by something, she only heard a sound. Sahi jawab 3; but Vikram spoke, so Betaal
flies back to his tree. Seekh: dhyaan se suno, jawab chhoti baat mein chhupa hota hai.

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
from PIL import Image, ImageDraw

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
from cast import betaal as vb  # noqa: E402

LINES = json.loads((HERE / 'voice' / 'lines.json').read_text())
WHO = ['betaal', 'narrator', 'narrator', 'rani', 'narrator', 'narrator', 'betaal', 'narrator', 'vikram', 'betaal', 'narrator']
END_BIG, END_SUB = os.environ.get('END_BIG', 'NAYA CHALLENGE'), os.environ.get('END_SUB', 'KAL SHAAM 6 BAJE')
YELLOW = (255, 214, 10)
GAP = 0.15
COUNT = 2.4                                       # the 3-2-1 after "comment karo!"

# ------------------------------------------------------------------ the people
SC = vb.SCALE
# the king of the tale (Raja Dharmadhvaj in the source): white turban with a gold band, purple jama, grey moustache
RAJA = toon.Villager(skin='#c48a5c', kurta='#5b2a86', lower='#f2e6c8', lower_kind='pants', hair='#d9d4cc', turban='#f4efe2',
                     moustache='#d9d4cc', face='round', sleeves='full', scarf='#e8b53a', belly=0.5, old=True)
# the three queens: pink (1), sky blue (2), marigold (3), each with a small gold tiara
RANI1 = toon.Villager(skin='#d9a27a', kurta='#f08cb4', lower='#d6457e', lower_kind='saree', hair='#1c1512', hair_style='bun',
                      scarf='#f2c531', face='round', eye=1.15, sleeves='half')
RANI2 = toon.Villager(skin='#c98d5f', kurta='#9fd3f0', lower='#3f8fc4', lower_kind='saree', hair='#1c1512', hair_style='bun',
                      scarf='#f4efe2', face='long', eye=1.05, sleeves='half')
RANI3 = toon.Villager(skin='#d49a6a', kurta='#f6d35a', lower='#e8872a', lower_kind='saree', hair='#1c1512', hair_style='bun',
                      scarf='#d0233a', face='round', eye=1.0, sleeves='half', belly=0.2)
DAASI = toon.Villager(skin='#b87a50', kurta='#7fbf6a', lower='#3f7a3a', lower_kind='saree', hair='#1c1512', hair_style='bun',
                      scarf='#e8b53a', face='long', eye=0.95, sleeves='half')
GAONWALI = toon.Villager(skin='#a86e44', kurta='#c0563f', lower='#8a3a2a', lower_kind='saree', hair='#1c1512', hair_style='bun',
                         scarf='#e8b53a', face='round', sleeves='half')
GUARD = toon.Villager(skin='#a86e44', kurta='#2e5a8a', lower='#e9dfc6', lower_kind='pants', turban='#c0392b', moustache='#1c1512',
                      face='long', sleeves='full')
RANIS = (RANI1, RANI2, RANI3)
FY = 1640.0                                       # the forest path


def L(n):
    return LINES[n - 1]


def wt(n, word):
    for w in L(n)['words']:
        if w['w'].strip('!?,.।:').startswith(word):
            return w['t']
    raise KeyError(f'{word} not in line {n}')


def read_wav(path):
    o = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'],
                       capture_output=True, check=True).stdout
    return np.frombuffer(o, np.int16).astype(np.float64) / 32768


# ================================================================== timeline
def plan():
    T = {}
    cuts = []
    t = 0.0

    def shot(sid, place, at=None):
        cuts.append((sid, t if at is None else at, place))

    def line(n, before=GAP):
        nonlocal t
        t += before
        T[f'l{n}'] = t
        t += L(n)['dur']

    shot('open', 'van')                             # cold open: Vikram carries Betaal through the night forest
    line(1, 0.15)
    t += 0.2
    shot('mahal', 'mahal')                          # "a king had three queens": the palace
    T['mahal'] = t
    line(2, 0.15)
    T['teeno'] = T['l2'] + wt(2, 'तीन') - 0.2
    shot('teeno', 'darbar', at=T['teeno'])          # the king and his three queens, numbered
    t += 0.3
    shot('talaab', 'talaab')                        # queen 1 by the lotus pond
    T['talaab'] = t
    line(3, 0.15)
    T['petal'] = T['l3'] + 0.1
    T['land'] = T['l3'] + wt(3, 'चोट') - 0.15
    line(4, 0.15)
    t += 0.2
    shot('chhat', 'chhat')                          # queen 2 on the moonlit roof
    T['chhat'] = t
    line(5, 0.15)
    T['chhale2'] = T['l5'] + wt(5, 'छाले') - 0.1
    T['chhatri'] = t + 0.05                         # the maid runs in with a parasol against the moon
    t += 1.4
    shot('gaon', 'gaon')                            # far away a woman pounds grain
    T['gaon'] = t
    line(6, 0.15)
    T['sun'] = T['l6'] + wt(6, 'सुनी') + 0.35
    shot('kaksh', 'kaksh', at=T['sun'])             # queen 3 in her room hears it
    T['chhale3'] = T['l6'] + wt(6, 'छाले') - 0.1
    t += 0.25
    shot('poochh', 'van')                           # Betaal floats round to face Vikram and asks
    T['poochh'] = t
    line(7, 0.3)
    t += 0.1
    shot('sawaal', 'sawaal')                        # the pause: 1, 2 ya 3?
    T['sawaal'] = t
    line(8, 0.15)
    T['count'] = t + 0.1
    t = T['count'] + COUNT
    shot('uttar', 'van')                            # Vikram answers
    T['uttar'] = t
    line(9, 0.25)
    t += 0.1
    shot('jawab', 'jawab')                          # "Sahi jawab!"
    T['jawab'] = t
    line(10, 0.15)
    T['udaa'] = T['l10'] + wt(10, 'पर') - 0.1
    shot('udaa', 'van', at=T['udaa'])               # ...and he flies back to his tree
    t += 0.35
    shot('ped', 'ped')                              # the old banyan: Betaal hangs there again, Vikram walks back to it
    T['ped'] = t
    line(11, 0.15)
    T['seekh'] = T['l11']
    T['card'] = t + 0.35
    T['end'] = T['card'] + EndText.LEN
    cuts.sort(key=lambda c: c[1])
    shots = [dict(id=a, start=s, end=(cuts[i + 1][1] if i + 1 < len(cuts) else T['end']), place=p)
             for i, (a, s, p) in enumerate(cuts)]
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


def shot_at(t):
    return next((x for x in SHOTS if x['start'] <= t < x['end']), SHOTS[-1])


def clamp(u):
    return min(1.0, max(0.0, u))


def alive(P, who, t, ph):
    m = mouth(who, t)
    P = dict(P)
    P['bob'] = P.get('bob', 0) + 4 * math.sin(2 * math.pi * t / 3.1 + ph) + 6 * m
    P['lean'] = P.get('lean', 0) + 0.8 * math.sin(2 * math.pi * t / 4.3 + ph)
    P['head'] = P.get('head', 0) + 1.5 * math.sin(2 * math.pi * t / 3.7 + ph) + 2.5 * m * math.sin(2 * math.pi * 2.2 * t)
    P['blink'] = max(P.get('blink', 0), toon.blink_at(t, ph))
    P['mouth'] = m
    return P


def tiara(c, info, s):
    tx, ty = info['top']
    pts = [(tx - 46 * s, ty + 40 * s), (tx - 30 * s, ty + 6 * s), (tx - 14 * s, ty + 26 * s), (tx, ty - 8 * s), (tx + 14 * s, ty + 26 * s),
           (tx + 30 * s, ty + 6 * s), (tx + 46 * s, ty + 40 * s)]
    c.poly(pts, '#f2c531', 2.5)
    c.oval(tx, ty + 18 * s, 6 * s, 6 * s, '#d0233a', 0)


def chhale(c, pts, s, u):
    """Little red blisters popping up round the given points (0..1)."""
    if u <= 0:
        return
    for k, (x, y) in enumerate(pts):
        for q in range(3):
            a = k * 2.1 + q * 2.3
            r = (9 + 3 * q) * s * ease_out(clamp(u * 3 - q * 0.4))
            if r > 0.5:
                c.oval(x + 34 * s * math.cos(a), y + 30 * s * math.sin(a), r, r, '#ff5a5a', 2)
    life.mark(c, 'chhale')


# ================================================================== where people go
VX = 430.0                                        # where Vikram stops in the forest
OPEN_WALK = toon.Walker([(0.0, 130, FY, SC['vikram']), (T['mahal'] + 0.3, 600, FY, SC['vikram'])], rest=0.6)
POOCHH_WALK = toon.Walker([(T['poochh'] - 0.2, 300, FY, SC['vikram']), (T['poochh'] + 0.9, VX, FY, SC['vikram'], 0.6),
                           (T['udaa'] + 0.25, VX, FY, SC['vikram'], 0.6), (T['udaa'] + 1.5, 600, FY, SC['vikram'], 0.6)], rest=0.6)
PED_WALK = toon.Walker([(T['ped'] - 0.2, 380, 1720, 0.72), (T['ped'] + 3.5, 560, 1500, 0.6)], rest=0.0)
BX, BY = 780.0, 1180.0                            # Betaal floating in front of Vikram
DAASI_RUN = toon.Walker([(T['chhatri'] - 0.1, 1240, 1660, 0.8), (T['chhatri'] + 0.9, 720, 1660, 0.8, -0.6)], rest=-0.6)


def betaal_pos(t, vx, vy, vs):
    """On Vikram's back, or floating in front of him (in the 'poochh' and 'uttar' shots), or flying off."""
    back = (vx - 92 * vs, vy - 905 * vs, 0.6)
    if t < T['poochh']:
        return back + (0.6,)
    u = ease(clamp((t - T['poochh'] - 0.1) / 0.9))
    front = (BX, BY, 0.8)
    if t < T['udaa']:
        p = [back[i] + (front[i] - back[i]) * u for i in range(3)]
        p[0] += 120 * math.sin(math.pi * u)                    # up and over his shoulder, not through his head
        p[1] -= 320 * math.sin(math.pi * u)
        return tuple(p) + (0.6 if u < 0.5 else -0.6,)
    f = ease(clamp((t - T['udaa']) / 1.6))                       # away to the branch, still facing Vikram, laughing
    return (BX + 260 * f, BY - 520 * f, 0.8 - 0.35 * f, -0.6)


def vikram_pose(t):
    V0 = dict(la1=10, la2=8, ra1=12, ra2=10, brow=-0.1, smile=0.3, look=0.0)
    carry = dict(V0, la1=40, la2=-120, ra1=40, ra2=-120, brow=0.1, smile=0.2)     # hands up holding Betaal's arms
    listen = dict(V0, la1=34, la2=-112, ra1=34, ra2=-112, smile=0.2, brow=0.3)    # hands on hips, thinking
    sure = dict(V0, rf=70, ra2=-10, la1=20, la2=-40, smile=0.6, brow=-0.3)       # a finger up: "teesri!"
    grab = dict(V0, rf=80, ra2=0, lf=60, la2=10, brow=0.8, smile=-0.3)
    k = [(0, carry), (T['poochh'], carry), (T['poochh'] + 0.6, listen), (T['l9'] - 0.2, listen), (T['l9'] + 0.2, sure),
         (T['udaa'], sure), (T['udaa'] + 0.3, grab), (TOTAL, grab)]
    return dict(track(t, k))


def betaal_mood(t):
    if t < T['poochh']:
        return 'grin'
    if t < T['uttar']:
        return 'sly'
    if t < T['l9'] + L(9)['dur'] - 0.3:
        return 'sly' if t < T['l9'] + 1.2 else 'shock'
    return 'laugh'


def draw_vikram(c, t, pos):
    P = alive(vikram_pose(t), 'vikram', t, 0.4)
    if pos['pace'] < 0.05 and not pos['back']:
        pos = dict(pos, turn=0.6)
    return vb.vikram(c, t=t, **pos, **P)


def draw_betaal(c, t, vx, vy, vs, front=False):
    x, y, s, turn = betaal_pos(t, vx, vy, vs)
    m = mouth('betaal', t)
    if front:
        vb.glow(c, x, y, s, 0.16)
    mood = betaal_mood(t)
    arms = (40, 95) if t < T['poochh'] else None
    return vb.betaal(c, x, y, s, t=t, turn=turn, mouth=m, mood=mood, blink=toon.blink_at(t, 2.2), arms=arms)


# ================================================================== places
def arch(c, x, y, w, h, fill, line='#7a4a2a'):
    pts = [(x, y + h)] + [(x + w / 2 - w / 2 * math.cos(a), y + w / 2 - (w / 2 + 40) * math.sin(a)) for a in np.linspace(0, math.pi, 14)] + [(x + w, y + h)]
    c.poly(pts, fill, 3.5, line)


def van(c, t, tree_x=930.0):
    """The night forest: a deep blue sky with the moon and stars, bats, far dark hills, an old banyan with hanging roots
    on the right, bushes, fog drifting over the path, fireflies (drawn later, over the night grade)."""
    with c.far(0.3):
        c.vgrad(-200, 1400, '#1b2550', '#3d5590')
        life.stars(c, t, n=50, box=(-300, -100, 1400, 900), seed=4)
        life.moon(c, 260, 360, 95, t, color='#f6f1d4', cloud='#2a3a6e')
        life.bats(c, t, n=4, y=520, speed=-90, seed=7, size=0.8)
    with c.far(0.55):
        c.blob([(-400, 1200), (-100, 980), (200, 1060), (520, 930), (860, 1040), (1200, 960), (1500, 1200)], '#24345e', 0, n=8)
        for k in range(7):
            life.tree(c, -200 + k * 260, 1230, h=360 + 60 * (k % 3), t=t, kind='round', seed=40 + k, wind=0.6, leaf='#1f3a4a',
                      trunk='#1a2530', line=2.0)
    c.poly([(-400, 1220), (1500, 1220), (1500, 2100), (-400, 2100)], '#2f5a3a', 0)
    c.poly([(100, 1220), (420, 1220), (900, 2100), (-300, 2100)], '#8a7350', 3)            # the path
    life.tree(c, tree_x, 1460, h=1100, t=t, kind='banyan', seed=3, wind=0.5, leaf='#2c5a3a', trunk='#5a4030')
    for k, (x, y) in enumerate(((-40, 1500), (1120, 1600), (250, 1330))):
        life.tree(c, x, y, h=200, t=t, kind='bush', seed=20 + k, wind=0.8, leaf='#2f6a3e')
    life.fog(c, t, y0=1300, y1=1620, n=4, seed=2, color='#b9c6e0', a=0.22, speed=22)
    with c.far(1.25):
        life.grass(c, -200, 1300, 1960, t, n=16, h=90, seed=5, color='#244a30')


def mahal(c, t):
    """The tale's palace by day: white marble with pink sandstone trim, three onion domes, flags, a garden with a fountain,
    a guard walking past."""
    with c.far(0.3):
        c.vgrad(0, 1300, '#8fd0f2', '#e9f6fb')
        life.clouds(c, t, y=320, n=3, speed=14, seed=12, scale=0.8)
        life.birds(c, t, n=5, y=440, speed=55, seed=13, size=0.8)
    wall, trim = '#f4efe6', '#e29a86'
    with c.far(0.6):
        c.poly([(-300, 800), (1400, 800), (1400, 1260), (-300, 1260)], wall, 3, '#9a6a5a')
        c.poly([(-300, 790), (1400, 790), (1400, 830), (-300, 830)], trim, 3, '#9a6a5a')
        for k, x in enumerate((170, 540, 910)):
            big = 1.5 if x == 540 else 1.0
            c.poly([(x - 95 * big, 800), (x + 95 * big, 800), (x + 95 * big, 660 - 30 * big), (x - 95 * big, 660 - 30 * big)], wall, 3, '#9a6a5a')
            c.blob([(x - 105 * big, 640 - 30 * big), (x - 120 * big, 540 - 40 * big), (x - 50 * big, 460 - 70 * big), (x, 380 - 110 * big),
                    (x + 50 * big, 460 - 70 * big), (x + 120 * big, 540 - 40 * big), (x + 105 * big, 640 - 30 * big)], '#fbf8f2', 3, n=6)
            c.stroke([(x, 380 - 110 * big), (x, 330 - 120 * big)], 5, '#e8b53a', n=1)
            for q in (-1, 1):
                arch(c, x + q * 50 * big - 25, 700 - 20 * big, 50, 90, '#5a6fa0', '#9a6a5a')
        life.flag(c, 170, 520, h=180, t=t, color='#d0233a', length=110)
        life.flag(c, 910, 520, h=180, t=t + 0.6, color='#2a9d8f', length=110)
        arch(c, 440, 950, 200, 310, trim, '#9a6a5a')
        c.poly([(475, 1040), (605, 1040), (605, 1260), (475, 1260)], '#6b3a22', 3)
        for x in (150, 930):
            arch(c, x - 60, 960, 120, 210, '#5a6fa0', '#9a6a5a')
    c.poly([(-300, 1250), (1400, 1250), (1400, 2000), (-300, 2000)], '#8cc05a', 0)
    c.poly([(380, 1300), (700, 1300), (860, 2000), (220, 2000)], '#e8d9b5', 3)
    c.oval(540, 1640, 180, 50, '#d9c59a', 3.5, '#9a6a3a')
    c.oval(540, 1632, 150, 34, '#6fb1d6', 2)
    for k in range(8):
        u = (t * 1.2 + k / 8) % 1.0
        side = -1 if k % 2 else 1
        c.oval(540 + side * 120 * u, 1520 - 110 * math.sin(math.pi * u) + 100 * u, 6, 8, '#cfeaf8', 1.5)
    life.mark(c, 'fountain')
    for x, y, h in ((110, 1430, 360), (970, 1430, 360), (30, 1720, 520), (1050, 1720, 520)):
        sw = 6 * math.sin(t * 1.1 + x)
        c.blob([(x - 45, y), (x - 40 + sw * 0.3, y - h * 0.6), (x + sw, y - h), (x + 40 + sw * 0.3, y - h * 0.6), (x + 45, y)], '#2f6e3a', 3, n=6)
    life.butterflies(c, t, n=2, box=(150, 1300, 930, 1700), seed=6)
    life.passerby(c, t, GUARD, x0=-140, x1=1220, y=1330, s=0.3, t0=T['mahal'] - 1.5, speed=1.3)


SCREEN = {}


def darbar(c, t):
    """Inside the palace: a hall of cusped arches opening on the garden, gold lamps on chains, teal curtains swaying,
    dust in the light, a striped carpet; the king and his three queens."""
    with c.far(0.4):
        c.vgrad(0, 1300, '#9fd3f0', '#eaf6fb')
        life.clouds(c, t, y=420, n=3, speed=14, seed=21, scale=0.6)
        life.birds(c, t, n=3, y=560, speed=60, seed=22, size=0.6)
    with c.far(0.75):
        c.poly([(-300, 330), (1400, 330), (1400, 1330), (-300, 1330)], '#f1e4cf', 0)
        for k in range(-1, 6):
            x = -110 + k * 260
            arch(c, x + 30, 640, 180, 600, '#bfe3f5', '#b0786a')
            c.poly([(x + 40, 1080), (x + 200, 1080), (x + 200, 1240), (x + 40, 1240)], '#cfe2a8', 0)
            life.tree(c, x + 120, 1200, h=260, t=t, kind='round', seed=50 + k, wind=0.8, leaf='#5a9a48')
        for k in range(-1, 7):
            x = -110 + k * 260 - 30
            c.poly([(x, 400), (x + 56, 400), (x + 56, 1250), (x, 1250)], '#f4efe6', 3, '#b0786a')
        c.poly([(-300, 330), (1400, 330), (1400, 410), (-300, 410)], '#e29a86', 3, '#9a6a5a')
        for k in range(5):
            life.curtain(c, -40 + k * 260 + 40, 420, 70, 520, t + k, color='#2a9d8f', wind=0.9)
        life.lantern(c, 300, 410, t, length=180, lit=True, swing=0.6)
        life.lantern(c, 800, 410, t + 1.1, length=180, lit=True, swing=0.6)
        c.poly([(-300, 1250), (1400, 1250), (1400, 1340), (-300, 1340)], '#e29a86', 3, '#9a6a5a')
    c.poly([(-300, 1330), (1400, 1330), (1400, 2000), (-300, 2000)], '#ecdcbc', 0)
    c.poly([(40, 1440), (1040, 1440), (1200, 1900), (-120, 1900)], '#2e5a8a', 3)
    for k in range(4):
        c.stroke([(80 + k * 10, 1480 + k * 100), (1000 - k * 10 + k * 40, 1480 + k * 100)], 6, '#e8b53a', n=1)
    life.motes(c, t, n=14, box=(0, 420, 1080, 1300), seed=8, color='#fff2c4')
    # the king on the left, the queens 1-2-3 to his right
    sweep = ease(clamp((t - T['teeno'] - 0.1) / 0.5))
    RAJA.draw(c, 190, 1650, 0.84, t=t, turn=0.45, smile=0.8, brow=-0.2, la1=10, la2=8, ra1=10 + 80 * sweep, ra2=8 - 30 * sweep,
              blink=toon.blink_at(t, 0.3), bob=3 * math.sin(t * 2), headturn=0.2)
    SCREEN.clear()
    for k, (R, x) in enumerate(zip(RANIS, (450, 680, 910))):
        pop = clamp((t - T['teeno'] - 0.15 * k) / 0.3)
        info = R.draw(c, x, 1650, 0.76, t=t, turn=-0.35 + 0.35 * pop * (1 if k == 1 else 0), smile=0.5 + 0.3 * pop,
                      la1=40, la2=-110, ra1=40, ra2=-110, blink=toon.blink_at(t, 1.1 + k), bob=3 * math.sin(t * 2.2 + k), head=4 * pop)
        tiara(c, info, 0.76)
        tx, ty = info['top']
        SCREEN[k] = ((tx - c.cx) * c.z + W / 2, (ty - c.cy) * c.z + H / 2)


def lotus(c, x, y, s, t, ph):
    b = 4 * math.sin(t * 1.6 + ph)
    c.oval(x, y + 10 + b, 70 * s, 22 * s, '#4f9a48', 2.5)
    for a, col in ((-0.7, '#f6a8c8'), (0.7, '#f6a8c8'), (-0.3, '#f8c0d8'), (0.3, '#f8c0d8'), (0, '#fbd6e6')):
        c.blob([(x, y + b), (x + 60 * s * math.sin(a) - 18 * s, y - 50 * s * math.cos(a) + b), (x + 74 * s * math.sin(a), y - 78 * s * math.cos(a) + b),
                (x + 60 * s * math.sin(a) + 18 * s, y - 50 * s * math.cos(a) + b)], col, 2.5, n=4)


def talaab(c, t):
    """The palace garden: a lotus pond with pads and pink lotuses bobbing, a marble rail, a pavilion with a dome,
    trees in the wind, butterflies, a peacock-blue sky with clouds."""
    with c.far(0.3):
        c.vgrad(0, 1200, '#86c9ef', '#e6f5fb')
        life.clouds(c, t, y=300, n=3, speed=16, seed=31, scale=0.8)
        life.birds(c, t, n=4, y=420, speed=70, seed=32, size=0.7)
    with c.far(0.6):
        c.poly([(-300, 1000), (1400, 1000), (1400, 1240), (-300, 1240)], '#f4efe6', 3, '#9a6a5a')
        for k in range(10):
            c.poly([(-280 + k * 170, 960), (-220 + k * 170, 960), (-220 + k * 170, 1010), (-280 + k * 170, 1010)], '#e29a86', 2.5, '#9a6a5a')
        c.poly([(780, 700), (1060, 700), (1060, 1000), (780, 1000)], '#f4efe6', 3, '#9a6a5a')              # the pavilion
        c.blob([(760, 700), (780, 600), (920, 520), (1060, 600), (1080, 700)], '#fbf8f2', 3, n=6)
        arch(c, 850, 790, 140, 210, '#5a6fa0', '#9a6a5a')
        for k in range(4):
            life.tree(c, -100 + k * 260, 1010, h=380, t=t, kind='round', seed=60 + k, wind=1.0, leaf='#4f9a48')
    c.poly([(-300, 1230), (1400, 1230), (1400, 2000), (-300, 2000)], '#9cc95e', 0)
    life.water(c, -300, 1400, 1760, 2000, t, color='#5fa8d0', seed=3)
    for k, (x, y) in enumerate(((120, 1840), (380, 1900), (700, 1830), (960, 1890))):
        c.oval(x + 40, y + 30, 60, 16, '#3f8a3a', 2)
        lotus(c, x, y, 0.8, t, k)
    life.mark(c, 'lotus')
    c.poly([(-300, 1730), (1400, 1730), (1400, 1760), (-300, 1760)], '#f4efe6', 3, '#9a6a5a')            # the marble rim
    life.butterflies(c, t, n=3, box=(80, 1250, 1000, 1600), seed=9)


def chhat(c, t):
    """The palace roof at night: a huge full moon, stars, a parapet with little domed kiosks, lanterns on poles,
    a pennant in the breeze, potted plants."""
    with c.far(0.3):
        c.vgrad(-200, 1400, '#182450', '#34508a')
        life.stars(c, t, n=50, box=(-300, -100, 1400, 900), seed=14)
        life.moon(c, 820, 470, 170, t, color='#fbf6dc', cloud='#2a3a6e', drift=20)
        life.bats(c, t, n=3, y=700, speed=70, seed=15, size=0.7)
    with c.far(0.6):                                   # far domes of the town
        for k in range(5):
            x = -150 + k * 330
            c.poly([(x - 120, 1300), (x + 120, 1300), (x + 120, 1180), (x - 120, 1180)], '#2a3a66', 0)
            c.blob([(x - 70, 1180), (x - 60, 1110), (x, 1060), (x + 60, 1110), (x + 70, 1180)], '#2a3a66', 0, n=6)
    c.poly([(-300, 1260), (1400, 1260), (1400, 2000), (-300, 2000)], '#d9c4a0', 0)
    for k in range(9):
        c.stroke([(-300, 1300 + k * 80), (1400, 1300 + k * 80)], 2, '#c9b28a', n=1)
    c.poly([(-300, 1150), (1400, 1150), (1400, 1270), (-300, 1270)], '#f1e4cf', 3, '#9a6a5a')            # the parapet
    for k in range(13):
        c.oval(-260 + k * 130, 1210, 30, 30, '#cdb795', 2)
    for x in (60, 1030):                                                                                  # kiosks
        for q in (-1, 1):
            c.stroke([(x + q * 70, 1150), (x + q * 70, 920)], 14, '#f1e4cf', n=1)
        c.blob([(x - 110, 930), (x - 90, 860), (x, 800), (x + 90, 860), (x + 110, 930)], '#fbf8f2', 3, n=6)
    life.lantern(c, 60, 940, t, length=110, lit=True, swing=0.8)
    life.lantern(c, 1030, 940, t + 0.8, length=110, lit=True, swing=0.8)
    life.flag(c, 1030, 640, h=160, t=t, color='#e8872a', length=100)
    for k, x in enumerate((240, 880)):
        c.poly([(x - 50, 1360), (x + 50, 1360), (x + 36, 1450), (x - 36, 1450)], '#b5613a', 3)
        life.tree(c, x, 1360, h=180, t=t, kind='bush', seed=70 + k, wind=0.9, leaf='#3f7a3a')


GAON_DX = {}


def gaon(c, t):
    """Far from the palace: a village yard at night. A hut with a lit doorway and smoke from its roof, a woman pounding
    grain with a long pestle in a stone mortar (dham, dham), a cat on the wall, the palace small on the hill behind."""
    with c.far(0.3):
        c.vgrad(-200, 1400, '#1a2350', '#3a4f86')
        life.stars(c, t, n=40, box=(-300, -100, 1400, 800), seed=24)
        life.moon(c, 200, 330, 70, t, color='#f6f1d4', cloud='#2a3a6e')
    with c.far(0.5):                                   # the palace far away on its hill, one window lit
        c.blob([(-300, 1150), (300, 980), (700, 900), (1100, 960), (1500, 1150)], '#2a3c6a', 0, n=8)
        c.poly([(700, 900), (900, 900), (900, 800), (700, 800)], '#3b4f80', 0)
        c.blob([(740, 800), (800, 730), (860, 800)], '#3b4f80', 0, n=5)
        c.oval(800, 850, 12, 16, '#ffd98a', 0)
    c.poly([(-300, 1150), (1400, 1150), (1400, 2000), (-300, 2000)], '#5a4a36', 0)
    c.poly([(560, 1050), (1300, 1050), (1300, 1500), (560, 1500)], '#b9875a', 3.5)                       # the hut
    c.poly([(520, 1070), (930, 860), (1340, 1070)], '#8a6a3a', 3.5)
    for k in range(8):
        c.stroke([(560 + k * 100, 1070 - 30 * (k < 4) * k * 0), (600 + k * 90, 1060)], 2, '#6a4a2a', n=1)
    c.poly([(820, 1240), (960, 1240), (960, 1500), (820, 1500)], '#ffcf6a', 3)                            # the lit doorway
    life.smoke(c, 1120, 940, t, n=6, rise=260, drift=50, color='#8a90a8', to='#3a4f86', seed=3, size=0.8)
    c.poly([(-300, 1260), (420, 1260), (420, 1330), (-300, 1330)], '#7a6a5a', 3)                          # a mud wall
    life.cat(c, 120, 1262, 0.55, t)
    life.lantern(c, 760, 1100, t, length=90, lit=True, swing=0.5)
    # the mortar and the woman pounding
    mx, my = 380, 1700
    u = 0.5 - 0.5 * math.cos(2 * math.pi * (t - T['gaon']) / 0.62)          # 0 down, 1 up
    c.poly([(mx - 70, my - 120), (mx + 70, my - 120), (mx + 55, my), (mx - 55, my)], '#8a8a8a', 3)
    c.oval(mx, my - 120, 70, 16, '#5a5048', 2.5)
    pose = dict(turn=0.6, la1=40, la2=-100, ra1=40, ra2=-100, lf=30 + 70 * u, rf=30 + 70 * u)
    if 'dx' not in GAON_DX:                           # where her hands come for this pose, so the pestle sits in them
        c0 = toon.Canvas(W, H)
        i0 = GAONWALI.draw(c0, 0, 0, 0.62, **dict(pose, lf=65, rf=65))
        GAON_DX['dx'] = (i0['hand_l'][0] + i0['hand_r'][0]) / 2
    info = GAONWALI.draw(c, mx - GAON_DX['dx'], my + 10, 0.62, t=t, brow=-0.2, smile=0.3, blink=toon.blink_at(t, 0.8),
                         bob=-6 * (1 - u), **pose)
    hy = (info['hand_l'][1] + info['hand_r'][1]) / 2
    bot = my - 130 - 200 * u
    c.stroke([(mx, min(hy - 120, bot - 300)), (mx, bot)], 18, '#6b4a2e', n=1)
    c.stroke([(mx, bot - 30), (mx, bot)], 20, '#c9a57a', n=1)
    for hand in (info['hand_l'], info['hand_r']):
        c.oval(mx + (6 if hand is info['hand_r'] else -6), hand[1], 13, 13, GAONWALI.skin, 2)
    life.mark(c, 'musal')
    life.fireflies(c, t, n=8, box=(0, 1200, 1080, 1700), seed=12)


def kaksh(c, t):
    """Queen 3's room at night: a window with the moon and the far village, a curtain blowing in, a hanging lamp, a
    canopied bed, a carpet."""
    c.vgrad(0, 1920, '#e8c9a0', '#d9b080')
    c.poly([(560, 520), (960, 520), (960, 1060), (560, 1060)], '#1c2a58', 4, '#7a4a2a')                    # the window
    with c.far(0.6):
        life.stars(c, t, n=14, box=(560, 520, 960, 900), seed=33)
    c.oval(860, 640, 54, 54, '#fbf6dc', 0)
    c.blob([(560, 1060), (680, 960), (800, 990), (960, 940), (960, 1060)], '#2a3c6a', 0, n=6)
    c.oval(700, 1000, 8, 10, '#ffcf6a', 0)
    arch(c, 540, 470, 440, 610, None, '#7a4a2a')
    life.curtain(c, 560, 500, 130, 600, t, color='#c0392b', wind=1.4)
    life.curtain(c, 960, 500, 130, 600, t + 1.5, color='#c0392b', wind=1.4, side=-1)
    life.lantern(c, 300, 200, t, length=260, lit=True, swing=0.7)
    c.poly([(-100, 1080), (380, 1080), (380, 1500), (-100, 1500)], '#8e1f3f', 3.5)                       # the bed
    c.poly([(-120, 700), (400, 700), (380, 780), (-100, 780)], '#e8b53a', 3)
    for x in (-80, 360):
        c.stroke([(x, 780), (x, 1500)], 16, '#e8b53a', n=1)
    c.oval(150, 1100, 160, 50, '#f4efe2', 3)
    c.poly([(-300, 1500), (1400, 1500), (1400, 2000), (-300, 2000)], '#b58a5a', 0)
    c.poly([(200, 1560), (1000, 1560), (1120, 1900), (80, 1900)], '#2e5a8a', 3)
    life.motes(c, t, n=10, box=(450, 500, 1050, 1300), seed=4, color='#fff2c4')
    # the sound of the pestle coming in through the window: rings
    if t < T['chhale3'] + 0.3:
        for k in range(3):
            u = ((t - T['sun']) / 0.62 + k / 3) % 1.0
            r = 40 + 380 * u
            c.stroke([(760 - r * math.cos(a), 800 + r * math.sin(a) * 0.8) for a in np.linspace(-0.9, 0.9, 12)], 8 * (1 - u) + 1, '#fff2c4', n=1)
        life.mark(c, 'rings')
    ears = ease(clamp((t - T['sun'] - 0.05) / 0.35))
    palms = ease(clamp((t - T['chhale3'] + 0.25) / 0.35))
    a1 = 150 * ears * (1 - palms) + 70 * palms
    a2 = 140 * ears * (1 - palms) - 90 * palms
    info = RANI3.draw(c, 480, 1720, 0.92, t=t, turn=0.35 - 0.35 * palms, la1=8 + a1, la2=6 + a2, ra1=8 + a1, ra2=6 + a2,
                      brow=0.9, smile=-0.6 * ears, blink=max(ears * (1 - palms) * 0.9, toon.blink_at(t, 0.5)),
                      head=-6 * ears * (1 - palms) + 4 * math.sin(t * 9) * ears * (1 - palms), bob=3 * math.sin(t * 2))
    tiara(c, info, 0.92)
    chhale(c, [info['hand_l'], info['hand_r']], 0.92, clamp((t - T['chhale3']) / 0.6))


def card_bg(c, t, t0, c1, c2, k1, k2, spin=0.25):
    c.vgrad(0, 1920, c1, c2)
    cx_, cy_ = 540, 960
    for k in range(18):
        a0 = k * 2 * math.pi / 18 + spin * (t - t0)
        c.poly([(cx_, cy_), (cx_ + 1600 * math.cos(a0), cy_ + 1600 * math.sin(a0)),
                (cx_ + 1600 * math.cos(a0 + 0.17), cy_ + 1600 * math.sin(a0 + 0.17))], k1 if k % 2 else k2, 0)
    life.motes(c, t, n=10, box=(100, 300, 980, 1500), seed=9, color='#ffffff')


# ================================================================== camera
def blend(a, b, u):
    return tuple(a[i] + (b[i] - a[i]) * u for i in range(3))


def camera(s, t):
    sid = s['id']
    u = ease((t - s['start']) / max(0.1, s['end'] - s['start']))
    if sid == 'open':
        x = OPEN_WALK.at(t)['x']
        return 0.94 + 0.02 * u, 0.6 * x + 220, 1040
    if sid in ('poochh', 'uttar'):
        return blend((0.98, 600, 1140), (1.03, 610, 1150), u)
    if sid == 'udaa':
        return blend((1.0, 620, 1120), (0.94, 660, 1060), u)
    if sid == 'ped':
        return blend((1.0, 620, 1000), (0.96, 600, 1000), u)
    if sid == 'mahal':
        return blend((1.0, 540, 960), (1.06, 540, 1000), u)
    if sid == 'teeno':
        return blend((1.0, 560, 1120), (1.05, 580, 1120), u)
    if sid == 'talaab':
        return blend((1.0, 560, 1160), (1.06, 560, 1170), u)
    if sid == 'chhat':
        return blend((1.0, 560, 1080), (1.04, 600, 1060), u)
    if sid == 'gaon':
        return blend((1.05, 500, 1180), (1.0, 560, 1100), u)
    if sid == 'kaksh':
        return blend((1.0, 560, 1140), (1.06, 540, 1160), u)
    return 1.0 + 0.04 * u, 540, 960


# ================================================================== a frame
def petal_xy(t):
    """The lotus petal drifting in on the breeze and landing on queen 1's shoulder."""
    u = clamp((t - T['petal']) / max(0.3, T['land'] - T['petal']))
    x = 1000 - 590 * u + 60 * math.sin(u * 9)
    y = 760 + 440 * ease(u) + 40 * math.sin(u * 7)
    return x, y, u


def scene(t):
    s = shot_at(t)
    sid = s['id']
    c = toon.Canvas(W, H, free=True)
    c.cam(*camera(s, t))
    night = None
    if sid in ('open', 'poochh', 'uttar', 'udaa'):
        van(c, t)
        pos = OPEN_WALK.at(t) if sid == 'open' else POOCHH_WALK.at(t)
        if sid == 'open':                                          # on his back: Betaal behind him
            draw_betaal(c, t, pos['x'], FY, SC['vikram'])
            draw_vikram(c, t, pos)
        else:
            draw_vikram(c, t, pos)
            draw_betaal(c, t, pos['x'], FY, SC['vikram'], front=True)
        bx, by, bs, _ = betaal_pos(t, pos['x'], FY, SC['vikram'])
        sx, sy = (bx - c.cx) * c.z + W / 2, (by - 200 * bs - c.cy) * c.z + H / 2
        night = (0.5, [(sx, sy, 420 * c.z, (0.3, 0.55, 0.4), 0.55)], True)
    elif sid == 'ped':
        van(c, t, tree_x=700)
        sw = 8 * math.sin(t * 1.7)
        vb.betaal(c, 900 + sw, 760, 0.55, t=t, turn=-0.4, mood='laugh' if t < T['l11'] + 1.5 else 'grin', rot=180 + sw * 0.6,
                  bob=0, note=False)
        c.stroke([(900, 560), (900 + sw, 600)], 6, '#5a4030', n=1)
        pos = PED_WALK.at(t)
        vb.vikram(c, t=t, **pos, **alive(dict(la1=10, la2=8, ra1=10, ra2=8, smile=0.4), 'vikram', t, 0.4))
        sx, sy = (900 - c.cx) * c.z + W / 2, (680 - c.cy) * c.z + H / 2
        night = (0.5, [(sx, sy, 300 * c.z, (0.3, 0.55, 0.4), 0.5)], True)
    elif sid == 'mahal':
        mahal(c, t)
    elif sid == 'teeno':
        darbar(c, t)
    elif sid == 'talaab':
        talaab(c, t)
        hit = clamp((t - T['land']) / 0.4)
        swoon = ease(hit) * (1 - 0.5 * ease(clamp((t - T['l4'] - 0.2) / 0.5)))
        P1 = alive(dict(turn=0.6, la1=10 + 140 * hit, la2=8 + 130 * hit, ra1=20, ra2=-30, brow=0.9 * hit - 0.1, smile=0.5 - 1.1 * hit,
                        lean=-14 * swoon, head=-10 * swoon), 'rani', t, 1.0)
        info = RANI1.draw(c, 430, 1690, 0.86, t=t, **P1)
        tiara(c, info, 0.86)
        if hit > 0:                                                # dizzy stars round her head
            hx, hy = info['top']
            for k in range(3):
                a = t * 5 + k * 2.1
                x, y = hx + 90 * math.cos(a), hy - 10 + 26 * math.sin(a)
                c.poly([(x + 16 * math.cos(q * math.pi / 5 - math.pi / 2) * (1 if q % 2 == 0 else 0.45),
                         y + 16 * math.sin(q * math.pi / 5 - math.pi / 2) * (1 if q % 2 == 0 else 0.45)) for q in range(10)], '#ffd84a', 2)
            life.mark(c, 'stars-dizzy')
        fanning = 0.5 + 0.5 * math.sin(t * (14 if hit > 0 else 5))
        dinfo = DAASI.draw(c, 760, 1690, 0.82, t=t, turn=-0.6, la1=20, la2=-30, ra1=60 + 50 * fanning, ra2=20, brow=0.6 * hit,
                           smile=0.4 - 0.6 * hit, blink=toon.blink_at(t, 2.0), bob=3 * math.sin(t * 2.3))
        fx, fy = dinfo['hand_r']
        c.stroke([(fx, fy), (fx - 10, fy - 140)], 7, '#6b4a2e', n=1)                # the hand fan
        c.oval(fx - 14, fy - 200, 70, 80, '#2a9d8f', 3, rot=-10 + 20 * fanning)
        c.oval(fx - 14, fy - 200, 30, 36, '#e8b53a', 0)
        life.mark(c, 'pankha')
        if t < T['land'] + 0.1:                                    # the petal
            px, py, u = petal_xy(t)
            if t >= T['petal'] - 0.4:
                rot = 40 * math.sin(t * 6)
                c.oval(px, py, 26, 14, '#f6a8c8', 2.5, rot=rot)
        else:
            px, py = info['hand_l'][0] + 10, info['hand_l'][1] - 20
            c.oval(px, py, 26, 14, '#f6a8c8', 2.5, rot=20)
    elif sid == 'chhat':
        chhat(c, t)
        r = clamp((t - T['chhale2']) / 0.5)
        P2 = alive(dict(turn=0.35 if t < T['chhatri'] + 0.5 else 0.6, la1=10 + 60 * r, la2=8 - 100 * r, ra1=10 + 60 * r, ra2=8 - 100 * r,
                        brow=0.9 * r, smile=0.5 - (1.1 * r if t < T['chhatri'] + 1.0 else 0.0), head=6 * r), 'none', t, 0.7)
        info = RANI2.draw(c, 440, 1700, 0.88, t=t, **P2)
        tiara(c, info, 0.88)
        chhale(c, [info['hand_l'], info['hand_r']], 0.88, r)
        if t >= T['chhatri'] - 0.1:
            dpos = DAASI_RUN.at(t)
            dinfo = DAASI.draw(c, t=t, **dpos, la1=20, la2=-30, ra1=150, ra2=10, smile=0.6, brow=0.3, blink=toon.blink_at(t, 2.0))
            hx, hy = dinfo['hand_r']
            toon.umbrella(c, hx, hy, 0.62, tilt=-30, color='#e86a9a')
            life.mark(c, 'chhatri')
        sx, sy = (440 - c.cx) * c.z + W / 2, (900 - c.cy) * c.z + H / 2
        night = (0.45, [(sx, sy, 520 * c.z, (0.35, 0.4, 0.5), 0.45)], False)
    elif sid == 'gaon':
        gaon(c, t)
        night = (0.45, [((890 - c.cx) * c.z + W / 2, (1380 - c.cy) * c.z + H / 2, 420 * c.z, (0.7, 0.45, 0.15), 0.6)], False)
    elif sid == 'kaksh':
        kaksh(c, t)
    elif sid == 'sawaal':
        card_bg(c, t, s['start'], '#4f2d6e', '#1d1640', '#5a3a86', '#3a2660')
        vb.betaal(c, 950, 1580 + 20 * math.sin(t * 2), 0.5, t=t, turn=-0.5, mood='sly', mouth=0, note=False)
    elif sid == 'jawab':
        card_bg(c, t, s['start'], '#9be37a', '#3cb85a', '#c4f0a8', '#6fd27a', spin=-0.25)
    img = c.out()
    if night:
        k, glows, ff = night
        img = toon.night(img, k, tint=(0.62, 0.7, 1.0), vignette=0.45, glows=glows)
        if ff:
            c2 = life.over(img)
            life.fireflies(c2, t, n=12, box=(0, 1100, 1080, 1800), seed=5)
            img = c2.out()
    return img, s


# ================================================================== text overlays
def card_img(letter, text, fill, w=900, h=180, ok=None):
    """An answer card: a number badge and the answer in one or two lines."""
    im = Image.new('RGBA', (w, h + 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 16, w - 1, h + 15), radius=34, fill=(42, 32, 36, 200))
    d.rounded_rectangle((0, 0, w - 9, h - 1), radius=34, fill=fill + (255,), outline=(42, 32, 36, 255), width=6)
    d.ellipse((24, h // 2 - 64, 152, h // 2 + 64), fill=(42, 32, 36, 255))
    d.text((88, h // 2 + 2), letter, font=font(ANTON, 100), fill=(255, 214, 10, 255), anchor='mm')
    fl = font(POP_B, 48)
    rows = text.split('\n')
    for k, r in enumerate(rows):
        d.text((190, h // 2 + (k - (len(rows) - 1) / 2) * 58), r, font=fl, fill=(42, 32, 36, 255), anchor='lm')
    if ok:
        d.line([(w - 130, h // 2), (w - 95, h // 2 + 40), (w - 35, h // 2 - 45)], fill=(30, 140, 60, 255), width=22, joint='curve')
    return np.asarray(im).astype(np.float32) / 255


class Composer:
    def __init__(self):
        self.badge = pill('BETAAL KA SAWAAL  ·  BAITAL PACHISI', font(POP_B, 34), fill=(106, 63, 143, 235))
        self.hook1 = plain('SABSE NAAZUK RANI', font(ANTON, 96), fg=(255, 255, 255, 255), stroke=8)
        self.hook2 = plain('KAUN?', font(ANTON, 170), fg=YELLOW + (255,), stroke=10)
        self.q1 = plain('SABSE NAAZUK', font(ANTON, 110), fg=(255, 255, 255, 255), stroke=9)
        self.q2 = plain('RANI KAUN?', font(ANTON, 130), fg=YELLOW + (255,), stroke=10)
        self.qs = plain('COMMENT MEIN LIKHO: 1, 2 YA 3', font(POP_B, 46), fg=(255, 255, 255, 255), stroke=3)
        self.cards = [card_img('1', 'Pankhudi gire\nto chot', (255, 255, 255)),
                      card_img('2', 'Chaandni mein\nchhaale', (255, 255, 255)),
                      card_img('3', 'Sirf awaaz se\nchhaale', (255, 255, 255))]
        self.c3ok = card_img('3', 'Sirf awaaz se\nchhaale', (196, 240, 168), ok=True)
        self.sahi = plain('SAHI JAWAB', font(ANTON, 150), fg=(255, 255, 255, 255), stroke=10)
        self.nums = {n: plain(str(n), font(ANTON, 260), fg=YELLOW + (255,), stroke=14) for n in (3, 2, 1)}
        self.seekh = plain('SEEKH', font(ANTON, 150), fg=YELLOW + (255,), stroke=10)
        self.tags = [pill(f'RANI {k}', font(POP_B, 40), fill=col + (240,), fg=(42, 32, 36, 255))
                     for k, col in ((1, (240, 140, 180)), (2, (159, 211, 240)), (3, (246, 211, 90)))]
        self.dham = plain('DHAM!', font(ANTON, 110), fg=(255, 230, 160, 255), stroke=8)
        self.handle = plain('@bablu.masterji', font(POP_M, 30), fg=(255, 255, 255, 190), stroke=2)
        self.card = EndText(END_BIG, END_SUB)
        f = font(KALAM, 66)
        self.subs = []
        for Lr in VLINES:
            ws = [w['w'] for w in Lr['words']]
            rows, space_ = layout_words(ws, f)
            for mw in range(900, 300, -30):
                r2, sp2 = layout_words(ws, f, mw)
                if len(r2) != len(rows):
                    break
                rows, space_ = r2, sp2
            states = [render_text_block(rows, space_, f, (lambda i, k=k: YELLOW + (255,) if i == k else (255, 255, 255, 255)), lh=88)
                      for k in range(-1, len(ws))]
            self.subs.append(dict(start=Lr['start'], end=Lr['start'] + Lr['dur'] + 0.15, times=[Lr['start'] + w['t'] for w in Lr['words']],
                                  states=states))

    def pop(self, img, u):
        sc = 0.5 + 0.5 * ease_out(min(1.0, max(0.0, u / 0.25)))
        return cv2.resize(img, None, fx=sc, fy=sc, interpolation=cv2.INTER_LINEAR)

    def center(self, out, img, y, a=1.0, x=None):
        x = W // 2 if x is None else x
        blit(out, img, int(x - img.shape[1] // 2), int(y - img.shape[0] // 2), a)

    def frame(self, t):
        out, s = scene(t)
        out = np.ascontiguousarray(out)
        sid = s['id']
        lt = t - s['start']
        if lt < 0.08 and s['start'] > 0:
            out = (out * (0.6 + 5 * lt)).astype(np.uint8)
        if t >= T['card']:
            out = self.card.draw(out, t - T['card'])
            self.center(out, self.handle, 1853)
            return out
        self.center(out, self.badge, 92)
        a = min(1.0, max(0.0, (T['mahal'] - 0.1 - t) / 0.3))          # the hook, from the very first frame
        if a > 0:
            pop = 1 + 0.10 * math.exp(-t / 0.15) * math.cos(t * 20)
            h2 = cv2.resize(self.hook2, None, fx=pop, fy=pop, interpolation=cv2.INTER_LINEAR)
            self.center(out, self.hook1, 215, a)
            self.center(out, h2, 360, a)
        if sid == 'teeno':
            for k, img in enumerate(self.tags):
                if k in SCREEN:
                    x, y = SCREEN[k]
                    self.center(out, self.pop(img, t - T['teeno'] - 0.15 * k), y - 60, x=min(W - 110, max(110, x)))
        if sid == 'talaab':
            self.center(out, self.tags[0], 230)
        if sid == 'chhat':
            self.center(out, self.tags[1], 230)
        if sid == 'kaksh':
            self.center(out, self.tags[2], 230)
        if sid == 'gaon':
            v = ((t - T['gaon']) / 0.62) % 1.0
            if v < 0.35:
                self.center(out, self.pop(self.dham, v * 1.5), 560, 1.0 - v / 0.35, x=620 + 90 * (int((t - T['gaon']) / 0.62) % 2))
        if sid == 'sawaal':
            self.center(out, self.pop(self.q1, lt), 330)
            self.center(out, self.pop(self.q2, lt - 0.15), 470)
            for k, img in enumerate(self.cards):
                self.center(out, self.pop(img, lt - 0.4 - 0.3 * k), 690 + 215 * k)
            self.center(out, self.qs, 1340, min(1.0, max(0.0, (lt - 1.4) / 0.3)))
            if t >= T['count']:
                k = int((t - T['count']) / (COUNT / 3))
                n = 3 - min(2, k)
                v = ((t - T['count']) % (COUNT / 3)) / (COUNT / 3)
                im = self.pop(self.nums[n], v * 1.2)
                self.center(out, im, 1520, 1.0 - max(0.0, (v - 0.85) / 0.15), x=420)
        if sid == 'jawab':
            self.center(out, self.pop(self.sahi, lt), 600)
            self.center(out, self.pop(self.c3ok, lt - 0.25), 880)
        if sid == 'ped':
            self.center(out, self.pop(self.seekh, t - T['seekh']), 330)
        for it in self.subs:
            if it['start'] - 0.05 <= t < it['end']:
                k = sum(1 for x in it['times'] if x <= t) - 1
                img = it['states'][k + 1]
                fade = min(1.0, (t - it['start'] + 0.05) / 0.12, (it['end'] - t) / 0.12)
                blit(out, img, W // 2 - img.shape[1] // 2, 1690 - img.shape[0] // 2, fade)
        self.center(out, self.handle, 1853)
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
        if e > s:
            out[:, s:e] += x[:, :e - s] * g

    for Lr in VLINES:
        put(sfx.voice(read_wav(HERE / 'voice' / f"{Lr['key']}.wav")), Lr['start'], 1.0)
        vo[int(Lr['start'] * SR):int((Lr['start'] + Lr['dur']) * SR)] = 1
    env = smooth(smooth(vo, int(SR * 0.12)), int(SR * 0.12))
    for s in SHOTS[1:]:
        put(sfx.whoosh(0.3), s['start'] - 0.08, 0.18)
    for s in SHOTS:                                                # crickets under the night places
        if s['place'] in ('van', 'ped', 'chhat', 'gaon', 'kaksh'):
            put(sfx.crickets(s['end'] - s['start']), s['start'], 0.12)
    for k in range(int((T['mahal'] - 0.3) / 0.42)):                # Vikram's footsteps in the forest
        put(sfx.footstep(0.6), 0.3 + k * 0.42, 0.25)
    put(sfx.plop(), T['land'], 0.5)                                # the mighty petal
    put(sfx.whoosh(0.5), T['land'] - 0.05, 0.2)
    for k in range(4):                                             # the maid's running feet
        put(sfx.footstep(0.6), T['chhatri'] + k * 0.22, 0.25)
    kk = 0
    while T['gaon'] + kk * 0.62 < T['chhale3']:                    # dham, dham: loud in the village, soft in the room
        tt = T['gaon'] + kk * 0.62
        put(sfx.footstep(1.0), tt, 0.7 if tt < T['sun'] else 0.3)
        kk += 1
    put(sfx.plop(), T['chhale3'], 0.3)
    put(sfx.whoosh(0.7), T['poochh'] + 0.1, 0.2)                   # Betaal floats round
    put(sfx.sting(), T['sawaal'] - 0.05, 0.14)                     # the challenge
    for k in range(3):                                             # the 3-2-1 ticks
        put(sfx.click(), T['count'] + k * COUNT / 3, 0.6)
        put(sfx.beep(), T['count'] + k * COUNT / 3, 0.12)
    put(sfx.doorbell(), T['jawab'] - 0.02, 0.2)                    # the right answer
    put(sfx.whoosh(1.2), T['udaa'], 0.3)                           # Betaal flies back to his tree
    tn = sfx.tune(TOTAL + 1, 'lofi', seed=1217)                    # the tune, soft under the whole film
    m = min(n, tn.shape[1])
    ts = np.arange(m) / SR
    fade = np.clip(ts / 0.4, 0, 1) * np.clip((TOTAL - ts) / 0.8, 0, 1)
    duck = (1 - 0.4 * np.clip(env[:m], 0, 1))
    hush = 1 - 0.6 * ((ts >= T['count']) & (ts < T['count'] + COUNT))        # quieter under the countdown
    out[:, :m] += tn[:, :m] * 0.15 * duck * fade * hush
    out = np.tanh(out * 1.1) * 0.9
    return out[:, :int(TOTAL * SR)]


# ================================================================== main
def main(argv):
    cmd = argv[0] if argv else 'plan'
    if cmd == 'plan':
        for s in SHOTS:
            print(f"{s['id']:8s} {s['start']:6.2f} {s['end']:6.2f}  {s['place']}")
        for Lr in VLINES:
            print(f"  L{Lr['n']} {Lr['who']:8s} {Lr['start']:6.2f}-{Lr['start'] + Lr['dur']:6.2f}  {Lr['text']}")
        line, bad = variety(SHOTS, TOTAL)
        print(line)
        for b in bad:
            print('  FIX:', b)
        print('pause at', round(T['sawaal'] / TOTAL * 100), '% (count', round(T['count'], 2), ')')
        print('total', round(TOTAL, 2))
        return
    C = Composer()
    if cmd == 'stills':
        outd = HERE / 'stills'
        outd.mkdir(exist_ok=True)
        for tv in [float(v) for v in argv[1].split(',')]:
            cv2.imwrite(str(outd / f't{tv:06.2f}.jpg'), cv2.cvtColor(C.frame(tv), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])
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
        final = out / 'Betaal_Teen_Raniyan.mp4'
        tmp = out / 'final.part.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(vid), '-i', str(HERE / 'mix.wav'), '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                        '-shortest', '-movflags', '+faststart', str(tmp)], check=True)
        os.replace(tmp, final)
        print('done', final, round(TOTAL, 2))


if __name__ == '__main__':
    main(sys.argv[1:])
