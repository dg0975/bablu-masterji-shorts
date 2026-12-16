"""'Chhoti Lakeer' (Akbar-Birbal folk tale): the first "Birbal se Tez?" challenge Short (owner, 16 Dec 2026: Mon-Fri
challenge-format stories from real sources, 45-60 s, with the "Aap kya karte?" A/B pause). New engine, Naani narrates
off screen, Akbar, Birbal and the court clerk Chhote Lal are our own looks (never a TV serial's).
Akbar draws a line on the darbar wall: "make it shorter, but do not touch it!" Chhote Lal thinks only magic can do it,
then tries to blow it shorter (it does not budge). The story stops: "Birbal se pehle aap batao: A ya B?" (A: cover half of it with a
cloth, B: draw a longer line beside it). Birbal, without touching it, draws a much longer line beside it; the first
line now looks short. Sahi jawab B. Seekh: kisi ko chhota karne ki bajaye, khud ko bada banao.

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
from cast import akbar_birbal as ab  # noqa: E402

LINES = json.loads((HERE / 'voice' / 'lines.json').read_text())
WHO = ['akbar', 'narrator', 'darbari', 'darbari', 'akbar', 'narrator', 'birbal', 'narrator', 'darbari', 'akbar', 'narrator']
END_BIG, END_SUB = os.environ.get('END_BIG', 'NAYA CHALLENGE'), os.environ.get('END_SUB', 'KAL SHAAM 6 BAJE')
YELLOW = (255, 214, 10)
GAP = 0.15
COUNT = 2.1                                       # the silent 3-2-1 after "A ya B?"

# ------------------------------------------------------------------ the people: anim/cast/akbar_birbal.py
AKBAR, BIRBAL, CHHOTE, SABHA1, SABHA2, GUARD = ab.AKBAR, ab.BIRBAL, ab.CHHOTE, ab.SABHA1, ab.SABHA2, ab.GUARD
SC = ab.SCALE
FY = 1660.0                                       # the darbar floor line
AX, CX0, CXW, BX = 760.0, 470.0, 380.0, 1010.0    # Akbar; Chhote Lal at first and at the wall; Birbal
PANEL = (20.0, 520.0, 450.0, 860.0)              # the plastered wall panel (x0, y0, x1, y1), above the people's heads
LINE1 = (150.0, 330.0, 650.0)                     # Akbar's line: x0, x1, y
LINE2 = (50.0, 420.0, 770.0)                     # Birbal's line: x0, x1, y


def L(n):
    return LINES[n - 1]


def wt(n, word):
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

    shot('open', 'darbar')                          # cold open: Akbar's challenge, the line already on the wall
    line(1, 0.1)
    t += 0.15
    shot('mahal', 'mahal')                          # "one day, in the darbar..."
    T['mahal'] = t
    line(2, 0.2)
    T['draw1'] = T['l2'] + wt(2, 'लकीर') - 0.25
    shot('deewar1', 'deewar', at=T['draw1'] - 0.1)  # his hand draws the line
    t += 0.2
    shot('two', 'darbar')                           # Chhote Lal: "only a magician..."
    T['two'] = t
    line(3, 0.2)
    T['walk_c'] = T['l3'] + L(3)['dur'] - 0.2       # he trots to the wall
    line(4, 0.35)
    T['blow'] = T['l4'] + L(4)['dur'] + 0.1         # cheeks puffed: phoooo
    t = T['blow'] + 0.8
    shot('wide', 'darbar-wide')                     # the line does not budge; everyone scratches heads
    T['wide'] = t
    t += 1.5
    shot('aangan', 'aangan')                        # Birbal crosses the palace courtyard
    T['aangan'] = t
    t += 1.5
    shot('aaye', 'darbar')                          # he walks into the darbar; Akbar turns to him
    T['aaye'] = t
    line(5, 0.5)
    t += 0.2
    shot('sawaal', 'sawaal')                        # the pause: "Aap kya karte?" A / B
    T['sawaal'] = t
    line(6, 0.2)
    T['count'] = t + 0.1
    t = T['count'] + COUNT
    shot('birbal', 'darbar')
    T['birbal'] = t
    line(7, 0.25)
    t += 0.1
    shot('deewar2', 'deewar')                       # his hand draws a much longer line beside it
    T['deewar2'] = t
    line(8, 0.2)
    T['draw2'] = T['l8'] + wt(8, 'कहीं') - 0.1
    T['drawn2'] = T['draw2'] + 1.3
    t = max(t, T['drawn2'] + 0.5)
    shot('wah', 'darbar')                           # Chhote Lal sees it
    T['wah'] = t
    line(9, 0.15)
    line(10, 0.25)                                  # Akbar laughs
    t += 0.2
    shot('jawab', 'jawab')                          # "Sahi jawab tha B!"
    T['jawab'] = t
    line(11, 0.2)
    T['seekh'] = T['l11'] + wt(11, 'सीख') - 0.15
    shot('shaam', 'mahal-shaam', at=T['seekh'])     # the lesson over the palace at dusk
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


def alive(P, who, t, ph):
    m = mouth(who, t)
    P = dict(P)
    P['bob'] = P.get('bob', 0) + 4 * math.sin(2 * math.pi * t / 3.1 + ph) + 6 * m
    P['lean'] = P.get('lean', 0) + 0.8 * math.sin(2 * math.pi * t / 4.3 + ph)
    P['head'] = P.get('head', 0) + 1.5 * math.sin(2 * math.pi * t / 3.7 + ph) + 2.5 * m * math.sin(2 * math.pi * 2.2 * t)
    P['blink'] = max(P.get('blink', 0), toon.blink_at(t, ph))
    P['mouth'] = m
    return P


# ================================================================== where people go
CHHOTE_WALK = toon.Walker([(T['walk_c'], CX0, FY, SC['chhote']), (T['walk_c'] + 1.0, CXW, FY, SC['chhote'], -0.6),
                           (T['wide'] - 0.05, CXW, FY, SC['chhote'], -0.6), (T['wide'] + 1.4, 460, FY, SC['chhote'], 0.5),
                           (T['aaye'], 460, FY, SC['chhote'], 0.5)], rest=0.5)
BIRBAL_IN = toon.Walker([(T['aaye'] - 0.1, 1260, FY, SC['birbal']), (T['aaye'] + 1.1, BX, FY, SC['birbal'], toon.face_to(BX, AX))],
                        rest=toon.face_to(BX, AX))
BIRBAL_AANGAN = toon.Walker([(T['aangan'] - 0.2, 1180, 1500, 0.62), (T['aangan'] + 2.2, 520, 1420, 0.58)], rest=-0.6)


def chhote_x(t):
    if t < T['walk_c']:
        return dict(x=CX0, y=FY, s=SC['chhote'], turn=toon.face_to(CX0, AX), walk=None, pace=0.0, back=False)
    return CHHOTE_WALK.at(t)


def akbar_pose(t):
    A0 = dict(la1=10, la2=8, ra1=12, ra2=10, brow=-0.1, smile=0.6, look=0.0)
    show = dict(A0, la1=160, la2=12, smile=0.8, brow=-0.3)                  # a hand raised high at the line: "this line!"
    no = dict(A0, ra1=40, ra2=-60, smile=0.5, brow=0.2)                     # a finger raised: "no touching!"
    hips = dict(A0, la1=34, la2=-112, ra1=34, ra2=-112, smile=0.5)          # hands on hips, amused
    call = dict(A0, la1=60, la2=-20, smile=0.8)
    laugh = dict(A0, la1=40, la2=-90, ra1=70, ra2=30, smile=1.0, brow=-0.5, head=-6)
    k = [(0, show), (T['l1'] + wt(1, 'पर') - 0.1, show), (T['l1'] + wt(1, 'पर') + 0.25, no), (T['mahal'], no),
         (T['two'], hips), (T['aaye'] + 0.6, hips), (T['l5'], call), (T['sawaal'], call),
         (T['birbal'], dict(A0, smile=0.4, brow=0.2)), (T['wah'] + 0.4, dict(A0, brow=0.4, smile=0.3)), (T['l10'], laugh), (T['jawab'], laugh),
         (TOTAL, laugh)]
    P = dict(track(t, k))
    if speaking(10, t):
        P['bob'] = P.get('bob', 0) + 7 * abs(math.sin(2 * math.pi * 3.0 * t))    # a big royal laugh
    return P


def akbar_turn(t):
    if t < T['two']:
        return toon.face_to(AX, CX0)
    if t < T['aaye'] + 0.4:
        return toon.face_to(AX, chhote_x(t)['x'])
    return toon.face_to(AX, BX)


def chhote_pose(t):
    C0 = dict(la1=10, la2=8, ra1=10, ra2=8, brow=0.3, smile=0.2, look=0.0)
    beg = dict(C0, la1=40, la2=-110, ra1=40, ra2=-110, brow=0.8, smile=-0.2)      # hands folded: "huzoor..."
    puff = dict(C0, la1=20, la2=-40, ra1=20, ra2=-40, brow=-0.6, smile=0.3, head=-10)
    scratch = dict(C0, ra1=150, ra2=140, brow=0.8, smile=-0.4, head=6)            # scratching his head
    wow = dict(C0, la1=120, la2=40, ra1=120, ra2=40, brow=0.9, smile=0.9, head=-8)
    k = [(0, dict(C0, brow=0.7, smile=-0.2)), (T['l3'], beg), (T['l4'] - 0.1, beg), (T['l4'] + 0.3, dict(C0, la1=60, la2=-10, smile=0.8)),
         (T['blow'], puff), (T['wide'] + 0.2, puff), (T['wide'] + 0.6, scratch), (T['aaye'], scratch), (T['aaye'] + 1.0, C0),
         (T['wah'], C0), (T['l9'] + 0.2, wow), (T['l10'], wow), (T['l10'] + 0.6, dict(C0, smile=0.7)), (TOTAL, dict(C0, smile=0.7))]
    P = dict(track(t, k))
    if t >= T['wide'] + 0.6 and t < T['aaye']:
        P['ra2'] += 14 * math.sin(t * 14)                                         # the scratch
    return P


def birbal_pose(t):
    B0 = dict(la1=10, la2=8, ra1=10, ra2=8, brow=-0.2, smile=0.7, look=0.0)
    bow = dict(B0, la1=40, la2=-110, ra1=40, ra2=-110, smile=0.6, head=8)
    easy = dict(B0, la1=70, la2=-20, smile=0.9, brow=-0.4)
    k = [(0, B0), (T['l5'] + L(5)['dur'], B0), (T['l5'] + L(5)['dur'] + 0.4, bow), (T['birbal'], bow), (T['l7'] + 0.2, easy),
         (T['deewar2'], easy), (T['wah'], dict(B0, smile=0.9)), (TOTAL, dict(B0, smile=0.9))]
    return dict(track(t, k))


def blowing(t):
    """Chhote Lal blowing at the wall: 0..1."""
    if T['blow'] <= t < T['blow'] + 1.05:
        return math.sin(math.pi * (t - T['blow']) / 1.05)
    return 0.0


# ================================================================== props
def draw_akbar(c, x, y, t, s=None, **kw):
    s = s or SC['akbar']
    P = alive(akbar_pose(t), 'akbar', t, 0.4)
    P.update(kw)
    info = AKBAR.draw(c, x, y, s, t=t, **P)
    ab.royal(c, info, s, t)
    return info


def draw_chhote(c, t):
    pos = chhote_x(t)
    P = alive(chhote_pose(t), 'darbari', t, 1.3)
    b = blowing(t)
    if b > 0:
        P['mouth'] = 0.1
    if pos['pace'] < 0.05 and not pos['back']:
        if b > 0 or (T['l4'] + L(4)['dur'] <= t < T['wide']):
            pos = dict(pos, turn=-0.6)                    # at the wall, facing it
        elif t >= T['wide'] and t < T['aaye']:
            pos = dict(pos, turn=0.35)
        elif t >= T['aaye']:
            pos = dict(pos, turn=toon.face_to(pos['x'], AX, 0.6 if speaking(9, t) else 0.4))
    info = CHHOTE.draw(c, t=t, **pos, **P)
    if b > 0:                                             # puffed cheeks and the gust towards the wall
        hx, hy = info['mouth']
        s = pos['s']
        c.oval(hx - 18 * s, hy - 4 * s, 30 * s * (0.6 + 0.4 * b), 24 * s * (0.6 + 0.4 * b), mixc(CHHOTE.skin, '#e06a5a', 0.25), 2)
        for q in range(3):
            u = ((t - T['blow']) * 2.2 + q / 3) % 1.0
            gx = hx - 60 * s - 300 * u
            gy = hy - 40 * s - 180 * u - 30 * q
            c.stroke([(gx + 50, gy + 10), (gx, gy - 4 * math.sin(u * 6)), (gx - 50, gy + 10)], 5 * (1 - u) + 1, '#ffffff', n=3)
        life.mark(c, 'gust')
    return info


def draw_birbal(c, t, walker=None, **kw):
    pos = (walker or BIRBAL_IN).at(t)
    P = alive(birbal_pose(t), 'birbal', t, 2.1)
    if pos['pace'] < 0.05 and not pos['back']:
        pos = dict(pos, turn=toon.face_to(pos['x'], AX))
    P.update(kw)
    return BIRBAL.draw(c, t=t, **pos, **P)


# ================================================================== places
def arch(c, x, y, w, h, fill, line='#7a4a2a'):
    pts = [(x, y + h)] + [(x + w / 2 - w / 2 * math.cos(a), y + w / 2 - (w / 2 + 40) * math.sin(a)) for a in np.linspace(0, math.pi, 14)] + [(x + w, y + h)]
    c.poly(pts, fill, 3.5, line)


def lines_on_wall(c, t, second=0.0):
    """The two charcoal lines on the panel; second = 0..1 how much of Birbal's line is drawn."""
    x0, x1, y = LINE1
    c.stroke([(x0, y), (x1, y)], 17, '#22181c', n=1)
    if second > 0:
        a0, a1, y2 = LINE2
        c.stroke([(a0, y2), (a0 + (a1 - a0) * second, y2)], 17, '#22181c', n=1)


def darbar(c, t, second=0.0):
    """The darbar hall: sandstone arches with the blue sky and birds behind them, swaying red curtains, brass lamps
    on chains, dust in the sunbeams, a carpet, the raised throne under a canopy at the back, the plastered wall panel
    with the line."""
    with c.far(0.4):
        c.vgrad(0, 1300, '#9fd3f0', '#eaf6fb')
        life.clouds(c, t, y=330, n=3, speed=12, seed=3, scale=0.7)
        life.birds(c, t, n=4, y=470, speed=60, seed=5, size=0.7)
        for k in range(4):                            # far domes seen through the arches
            c.oval(130 + k * 290, 880, 90, 70, '#f3e3c4', 3)
            c.poly([(40 + k * 290, 880), (220 + k * 290, 880), (220 + k * 290, 1000), (40 + k * 290, 1000)], '#f3e3c4', 3)
    with c.far(0.75):                                 # the back wall with open arches (garden and sky beyond)
        c.poly([(-300, 300), (1400, 300), (1400, 1330), (-300, 1330)], '#e9b98a', 0)
        for k in range(-1, 6):
            x = -120 + k * 270
            arch(c, x + 30, 620, 190, 620, '#bfe3f5', '#9a6a3a')
            c.poly([(x + 40, 1060), (x + 210, 1060), (x + 210, 1240), (x + 40, 1240)], '#cfe2a8', 0)
            life.tree(c, x + 125, 1180, h=300, t=t, kind='round', seed=10 + k, wind=0.8, leaf='#5a9a48')
        for k in range(-1, 7):                        # pillars between the arches
            x = -120 + k * 270 - 30
            c.poly([(x, 380), (x + 60, 380), (x + 60, 1250), (x, 1250)], '#d9a06a', 3, '#9a6a3a')
            c.poly([(x - 10, 360), (x + 70, 360), (x + 70, 395), (x - 10, 395)], '#c98a52', 3, '#9a6a3a')
        c.poly([(-300, 300), (1400, 300), (1400, 380), (-300, 380)], '#c98a52', 3, '#9a6a3a')
        for k in range(5):                            # the curtains in the arches
            life.curtain(c, -60 + k * 270 + 30 + 20, 400, 70, 560, t + k, color='#b02a3a', wind=0.9)
        for k in range(3):                            # pigeons on the cornice
            life.perched(c, 200 + k * 330, 300, 0.7, t, color='#8a93a8', seed=k + 1)
        c.poly([(-300, 1250), (1400, 1250), (1400, 1340), (-300, 1340)], '#c98a52', 3, '#9a6a3a')
    with c.far(0.85):                                 # the throne under its canopy at the back
        c.poly([(640, 980), (1000, 980), (1000, 1320), (640, 1320)], '#a3343e', 3)
        c.poly([(600, 940), (1040, 940), (1020, 990), (620, 990)], '#e8b53a', 3)
        for x in (640, 1000):
            c.stroke([(x, 990), (x, 1320)], 14, '#e8b53a', n=1)
        c.blob([(700, 1320), (700, 1160), (820, 1100), (940, 1160), (940, 1320)], '#e8b53a', 3, n=6)
        c.blob([(730, 1320), (730, 1180), (820, 1135), (910, 1180), (910, 1320)], '#7a1f3d', 2.5, n=6)
        life.lantern(c, 560, 380, t, length=200, lit=True, swing=0.6)
        life.lantern(c, 1080, 380, t + 1.3, length=200, lit=True, swing=0.6)
    # the plastered panel on the near wall, left, with the line(s)
    x0, y0, x1, y1 = PANEL
    c.poly([(x0 - 26, y0 - 26), (x1 + 26, y0 - 26), (x1 + 26, y1 + 26), (x0 - 26, y1 + 26)], '#c98a52', 3.5, '#7a4a2a')
    c.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], '#f6efdf', 3)
    for k in range(6):
        c.oval(x0 + 40 + k * 90, y0 - 13, 8, 8, '#e8b53a', 1.5)
    lines_on_wall(c, t, second)
    # the floor and the carpet
    c.poly([(-300, 1330), (1400, 1330), (1400, 2000), (-300, 2000)], '#e3c99a', 0)
    for k in range(8):
        c.stroke([(-300, 1360 + k * 80), (1400, 1360 + k * 80)], 2, '#d2b583', n=1)
    c.poly([(80, 1420), (1000, 1420), (1180, 1900), (-100, 1900)], '#9c2a35', 3)
    c.poly([(130, 1450), (950, 1450), (1110, 1860), (-30, 1860)], None, 4, '#e8b53a')
    life.motes(c, t, n=14, box=(0, 400, 1080, 1300), seed=3, color='#fff2c4')


def sabha(c, t, scratch=0.0):
    """Two courtiers at the back by the pillars (they scratch their heads when stumped)."""
    for k, (who, x, ph) in enumerate(((SABHA1, 120, 0.3), (SABHA2, 980, 1.7))):
        P = dict(la1=10, la2=8, ra1=10 + 140 * scratch, ra2=8 + 130 * scratch, brow=0.6 * scratch, smile=0.3 - 0.6 * scratch,
                 blink=toon.blink_at(t, ph), bob=3 * math.sin(t * 2 + ph))
        if scratch > 0.5:
            P['ra2'] += 12 * math.sin(t * 13 + ph)
        who.draw(c, x, 1360, 0.5, t=t, turn=0.35 if x < 540 else -0.35, **P)


def mahal(c, t, dusk=0.0):
    """The palace from outside: sandstone walls, a big gate, domes and kiosks, flags streaming, birds over it, a
    garden with cypress trees and a long pool in front; dusk 0..1 turns it golden."""
    with c.far(0.3):
        c.vgrad(0, 1300, mixc('#8fd0f2', '#f39a5a', dusk), mixc('#e9f6fb', '#ffd9a0', dusk))
        if dusk > 0:
            c.oval(540, 1000, 120, 120, '#ffe08a', 0)
        life.clouds(c, t, y=300, n=3, speed=14, seed=2, scale=0.8, color=mixc('#ffffff', '#ffc9a0', dusk))
        life.birds(c, t, n=5, y=420, speed=60, seed=3, size=0.8)
    wall, dark = mixc('#e2a46a', '#c97a4a', dusk * 0.6), mixc('#b8743e', '#8a4a2a', dusk * 0.6)
    with c.far(0.6):
        c.poly([(-300, 760), (1400, 760), (1400, 1250), (-300, 1250)], wall, 3, '#7a4a2a')
        for x in range(-300, 1400, 60):              # battlements
            c.poly([(x, 730), (x + 36, 730), (x + 36, 762), (x, 762)], wall, 2.5, '#7a4a2a')
        for k, x in enumerate((140, 540, 940)):      # domes on kiosks
            big = 1.6 if x == 540 else 1.0
            c.poly([(x - 90 * big, 760), (x + 90 * big, 760), (x + 90 * big, 640 - 30 * big), (x - 90 * big, 640 - 30 * big)], wall, 3, '#7a4a2a')
            c.blob([(x - 100 * big, 610 - 30 * big), (x - 80 * big, 500 - 60 * big), (x, 430 - 90 * big), (x + 80 * big, 500 - 60 * big),
                    (x + 100 * big, 610 - 30 * big)], mixc('#f4ead8', '#ffd9a8', dusk), 3, n=6)
            c.stroke([(x, 430 - 90 * big), (x, 380 - 100 * big)], 5, '#e8b53a', n=1)
        life.flag(c, 140, 470, h=200, t=t, color='#e8872a', length=120)
        life.flag(c, 940, 470, h=200, t=t + 0.7, color='#2e8b57', length=120)
        arch(c, 430, 900, 220, 350, dark)           # the gate
        c.poly([(470, 1000), (610, 1000), (610, 1250), (470, 1250)], '#6b3a22', 3)
        for x in (140, 940):
            arch(c, x - 50, 900, 100, 200, dark)
    c.poly([(-300, 1250), (1400, 1250), (1400, 2000), (-300, 2000)], mixc('#8cc05a', '#7a9a4a', dusk), 0)
    c.poly([(330, 1300), (750, 1300), (900, 2000), (180, 2000)], mixc('#d9c59a', '#c9a57a', dusk), 3)
    life.water(c, 420, 660, 1380, 1900, t, color=mixc('#6fb1d6', '#e0a070', dusk * 0.6), seed=2,
               shape=[(470, 1380), (610, 1380), (680, 1900), (400, 1900)])
    for x, y, h in ((120, 1420, 380), (960, 1420, 380), (40, 1700, 520), (1040, 1700, 520)):     # cypress trees
        sw = 6 * math.sin(t * 1.1 + x)
        c.blob([(x - 45, y), (x - 40 + sw * 0.3, y - h * 0.6), (x + sw, y - h), (x + 40 + sw * 0.3, y - h * 0.6), (x + 45, y)],
               '#2f6e3a', 3, n=6)
    life.mark(c, 'trees')
    life.butterflies(c, t, n=2, box=(100, 1300, 980, 1700), seed=4)
    if dusk == 0:
        life.passerby(c, t, GUARD, x0=1220, x1=-140, y=1360, s=0.3, t0=T['mahal'] - 2.0, speed=1.2)


def aangan(c, t):
    """The palace courtyard: a fountain splashing, pigeons pecking, potted plants, a gallery of arches behind."""
    with c.far(0.35):
        c.vgrad(0, 900, '#9fd3f0', '#eaf6fb')
        life.clouds(c, t, y=260, n=3, speed=16, seed=8, scale=0.7)
        life.birds(c, t, n=3, y=380, speed=70, seed=9, size=0.7)
    with c.far(0.7):
        c.poly([(-300, 560), (1400, 560), (1400, 1360), (-300, 1360)], '#e9b98a', 3, '#9a6a3a')
        for k in range(-1, 7):
            arch(c, -150 + k * 220, 800, 160, 520, '#b8743e', '#9a6a3a')
        life.curtain(c, 300, 830, 100, 420, t, color='#2a9d8f', wind=0.8)
        life.curtain(c, 740, 830, 100, 420, t + 2, color='#2a9d8f', wind=0.8, side=-1)
        c.poly([(-300, 520), (1400, 520), (1400, 580), (-300, 580)], '#c98a52', 3, '#9a6a3a')
    c.poly([(-300, 1340), (1400, 1340), (1400, 2000), (-300, 2000)], '#f0dfc0', 0)
    for k in range(12):                               # chequered floor lines
        c.stroke([(-300 + k * 140, 1340), (-700 + k * 200, 2000)], 2, '#e0c99a', n=1)
    c.oval(540, 1720, 300, 90, '#d9c59a', 4, '#9a6a3a')            # the fountain
    c.oval(540, 1710, 260, 70, '#6fb1d6', 2.5)
    c.poly([(520, 1710), (560, 1710), (556, 1560), (524, 1560)], '#e9dcc0', 3)
    for k in range(10):                               # its water arcs
        u = (t * 1.3 + k / 10) % 1.0
        side = -1 if k % 2 else 1
        x = 540 + side * 160 * u
        y = 1550 - 160 * math.sin(math.pi * min(1.0, u * 1.1)) + 150 * u
        c.oval(x, y, 7, 9, '#cfeaf8', 1.5)
    life.mark(c, 'fountain')
    for k, x in enumerate((60, 1020)):
        c.poly([(x - 50, 1500), (x + 50, 1500), (x + 36, 1600), (x - 36, 1600)], '#b5613a', 3)
        life.tree(c, x, 1500, h=220, t=t, kind='bush', seed=30 + k, wind=0.9, leaf='#4f9a3a')
    for k in range(3):                                # pigeons pecking
        px = 220 + k * 120 + 10 * math.sin(t * 0.7 + k)
        py = 1800 + 20 * k
        peck = 10 * max(0.0, math.sin(t * 5 + k * 2))
        c.oval(px, py, 30, 20, '#8a93a8', 2.5)
        c.oval(px + 26, py - 18 + peck, 13, 13, '#8a93a8', 2.5)
        c.poly([(px + 36, py - 18 + peck), (px + 48, py - 14 + peck), (px + 36, py - 10 + peck)], '#e8a050', 1.5)
    life.mark(c, 'pigeons')


def deewar(c, t, sid):
    """Close on the panel: a hand with a piece of charcoal draws the line (Akbar's, or Birbal's beside it)."""
    c.vgrad(0, 1920, '#c98a52', '#b8743e')
    c.poly([(40, 380), (1040, 380), (1040, 1420), (40, 1420)], '#f6efdf', 4, '#7a4a2a')
    for k in range(14):                               # specks of light drifting over the plaster
        x = (k * 97 + 22 * t * (1 + k % 3)) % 1000 + 40
        y = 420 + (k * 211 + 30 * t) % 960
        c.oval(x, y, 5, 5, '#fff7dc', 0)
    life.mark(c, 'motes')
    y1, y2 = 760, 1040
    if sid == 'deewar1':
        u = ease(min(1.0, max(0.0, (t - T['draw1']) / 1.1)))
        xa, xb = 320, 760
        end = xa + (xb - xa) * u
        c.stroke([(xa, y1), (end, y1)], 26, '#22181c', n=1)
        hand = (end, y1)
        sleeve, skin = '#7a1f3d', AKBAR.skin
    else:
        c.stroke([(320, y1), (760, y1)], 26, '#22181c', n=1)
        u = ease(min(1.0, max(0.0, (t - T['draw2']) / (T['drawn2'] - T['draw2']))))
        xa, xb = 90, 990
        end = xa + (xb - xa) * u
        if u > 0:
            c.stroke([(xa, y2), (end, y2)], 26, '#22181c', n=1)
        hand = (end if u > 0 else xa, y2)
        sleeve, skin = '#f4efe2', BIRBAL.skin
        if t > T['drawn2'] + 0.1:                     # the two lines labelled
            a = min(1.0, (t - T['drawn2'] - 0.1) / 0.3)
    hx, hy = hand
    hx += 6 * math.sin(t * 9)
    c.tube([(hx + 380, hy + 760), (hx + 160, hy + 260), (hx + 40, hy + 50)], 150, sleeve, 4)
    c.oval(hx + 30, hy + 40, 70, 60, skin, 4)
    c.stroke([(hx + 4, hy + 8), (hx - 4, hy - 4)], 22, '#22181c', n=1)          # the charcoal
    life.mark(c, 'hand')


def burst(c, t, t0, c1, c2, k1, k2, spin=0.25):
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
        return blend((1.0, 500, 1040), (1.05, 510, 1040), u)
    if sid == 'two':
        return blend((1.05, 520, 1100), (1.1, 480, 1100), u)
    if sid == 'wide':
        return blend((0.9, 540, 1060), (0.94, 540, 1060), u)
    if sid in ('aaye', 'birbal'):
        return blend((0.96, 590, 1060), (0.99, 600, 1060), u)
    if sid == 'wah':
        return blend((0.95, 590, 1060), (0.97, 580, 1060), u)
    if sid == 'mahal':
        return blend((1.0, 540, 960), (1.06, 540, 1000), u)
    if sid == 'shaam':
        return blend((1.04, 540, 980), (1.0, 540, 960), u)
    if sid == 'aangan':
        return blend((1.0, 640, 1060), (1.04, 560, 1060), u)
    return 1.0 + 0.04 * u, 540, 960


# ================================================================== a frame
def scene(t):
    s = shot_at(t)
    sid = s['id']
    c = toon.Canvas(W, H, free=True)
    c.cam(*camera(s, t))
    night_k = 0.0
    if sid in ('open', 'two', 'wide', 'aaye', 'birbal', 'wah'):
        second = 1.0 if t >= T['drawn2'] else 0.0
        darbar(c, t, second)
        if sid == 'wide':
            sabha(c, t, scratch=ease(min(1.0, max(0.0, (t - T['wide'] - 0.5) / 0.4))))
        elif sid == 'wah':
            sabha(c, t, 0.0)
        draw_akbar(c, AX, FY, t, turn=akbar_turn(t))
        draw_chhote(c, t)
        if t >= T['aaye']:
            draw_birbal(c, t)
    elif sid in ('mahal', 'shaam'):
        mahal(c, t, dusk=1.0 if sid == 'shaam' else 0.0)
        night_k = 0.35 if sid == 'shaam' else 0.0
    elif sid == 'aangan':
        aangan(c, t)
        draw_birbal(c, t, walker=BIRBAL_AANGAN, smile=0.8)
    elif sid in ('deewar1', 'deewar2'):
        deewar(c, t, sid)
    elif sid == 'sawaal':
        burst(c, t, s['start'], '#ffd23f', '#ff9f1c', '#ffe680', '#ffc233')
    elif sid == 'jawab':
        burst(c, t, s['start'], '#9be37a', '#3cb85a', '#c4f0a8', '#6fd27a', spin=-0.25)
    img = c.out()
    if night_k > 0:
        img = toon.night(img, night_k, tint=(0.95, 0.62, 0.55), vignette=0.4, glows=[(540, 1000, 600, (0.6, 0.35, 0.15), 0.5)])
    return img, s


# ================================================================== text overlays
def card_img(letter, text, fill, w=900, h=200, ok=None):
    """An answer card: a letter badge and the answer in two lines."""
    im = Image.new('RGBA', (w, h + 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 16, w - 1, h + 15), radius=34, fill=(42, 32, 36, 200))
    d.rounded_rectangle((0, 0, w - 9, h - 1), radius=34, fill=fill + (255,), outline=(42, 32, 36, 255), width=6)
    d.ellipse((24, h // 2 - 70, 164, h // 2 + 70), fill=(42, 32, 36, 255))
    d.text((94, h // 2 + 2), letter, font=font(ANTON, 110), fill=(255, 214, 10, 255), anchor='mm')
    fl = font(POP_B, 46)
    rows = text.split('\n')
    for k, r in enumerate(rows):
        d.text((200, h // 2 + (k - (len(rows) - 1) / 2) * 58), r, font=fl, fill=(42, 32, 36, 255), anchor='lm')
    if ok:
        d.line([(w - 130, h // 2), (w - 95, h // 2 + 40), (w - 35, h // 2 - 45)], fill=(30, 140, 60, 255), width=22, joint='curve')
    return np.asarray(im).astype(np.float32) / 255


class Composer:
    def __init__(self):
        self.badge = pill('BIRBAL SE TEZ?  ·  AKBAR-BIRBAL', font(POP_B, 34), fill=(176, 42, 58, 235))
        self.hook1 = plain('IS LAKEER KO CHHOTA KARO', font(ANTON, 76), fg=(255, 255, 255, 255), stroke=8)
        self.hook2 = plain('BINA CHHUE!', font(ANTON, 140), fg=YELLOW + (255,), stroke=10)
        self.q = plain('AAP KYA KARTE?', font(ANTON, 120), fg=(255, 255, 255, 255), stroke=9)
        self.qs = plain('COMMENT MEIN LIKHO: A YA B', font(POP_B, 46), fg=(42, 32, 36, 255))
        self.cA = card_img('A', 'Aadhi lakeer ko\nkapde se dhak do', (255, 255, 255))
        self.cB = card_img('B', 'Bagal mein ek lambi\nlakeer kheench do', (255, 255, 255))
        self.cBok = card_img('B', 'Bagal mein ek lambi\nlakeer kheench do', (196, 240, 168), ok=True)
        self.sahi = plain('SAHI JAWAB', font(ANTON, 150), fg=(255, 255, 255, 255), stroke=10)
        self.nums = {n: plain(str(n), font(ANTON, 300), fg=YELLOW + (255,), stroke=14) for n in (3, 2, 1)}
        self.seekh = plain('SEEKH', font(ANTON, 150), fg=YELLOW + (255,), stroke=10)
        self.l1 = plain('PEHLI LAKEER', font(POP_B, 44), fg=(224, 65, 47, 255), stroke=3)
        self.l2 = plain('BIRBAL KI LAKEER', font(POP_B, 44), fg=(30, 140, 60, 255), stroke=3)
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

    def center(self, out, img, y, a=1.0):
        blit(out, img, W // 2 - img.shape[1] // 2, int(y - img.shape[0] // 2), a)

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
            self.center(out, self.hook1, 205, a)
            self.center(out, h2, 325, a)
        if sid == 'sawaal':
            self.center(out, self.pop(self.q, lt), 380)
            self.center(out, self.pop(self.cA, lt - 0.5), 700)
            self.center(out, self.pop(self.cB, lt - 0.9), 960)
            self.center(out, self.qs, 1160, min(1.0, max(0.0, (lt - 1.3) / 0.3)))
            if t >= T['count']:
                k = int((t - T['count']) / (COUNT / 3))
                n = 3 - min(2, k)
                v = ((t - T['count']) % (COUNT / 3)) / (COUNT / 3)
                im = self.pop(self.nums[n], v * 1.2)
                self.center(out, im, 1420, 1.0 - max(0.0, (v - 0.8) / 0.2))
        if sid == 'jawab':
            self.center(out, self.pop(self.sahi, lt), 560)
            self.center(out, self.pop(self.cBok, lt - 0.25), 860)
        if sid == 'deewar2' and t > T['drawn2'] + 0.1:
            a2 = min(1.0, (t - T['drawn2'] - 0.1) / 0.3)
            self.center(out, self.l1, 760 - 175, a2)
            self.center(out, self.l2, 1040 + 185, a2)
        if sid == 'shaam':
            self.center(out, self.pop(self.seekh, t - T['seekh']), 360)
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
    put(sfx.whoosh(1.0), T['draw1'], 0.25)                         # charcoal on plaster
    put(sfx.whoosh(1.3), T['draw2'], 0.3)
    put(sfx.wind(1.0, 0.8), T['blow'], 0.35)                       # Chhote Lal's mighty blow
    for k in range(5):                                             # footsteps: Chhote Lal to the wall, Birbal in
        put(sfx.footstep(0.6), T['walk_c'] + 0.1 + k * 0.2, 0.3)
    for k in range(6):
        put(sfx.footstep(0.6), T['aangan'] + 0.1 + k * 0.33, 0.25)
        put(sfx.footstep(0.6), T['aaye'] + k * 0.25, 0.25)
    put(sfx.sting(), T['sawaal'] - 0.05, 0.14)                     # the challenge
    for k in range(3):                                             # the 3-2-1 ticks
        put(sfx.click(), T['count'] + k * COUNT / 3, 0.6)
        put(sfx.beep(), T['count'] + k * COUNT / 3, 0.12)
    put(sfx.doorbell(), T['jawab'] - 0.02, 0.2)                    # the right answer
    put(sfx.plop(), T['drawn2'], 0.4)
    tn = sfx.tune(TOTAL + 1, 'desi', seed=1216)                    # the tune, soft under the whole film
    m = min(n, tn.shape[1])
    ts = np.arange(m) / SR
    fade = np.clip(ts / 0.4, 0, 1) * np.clip((TOTAL - ts) / 0.8, 0, 1)
    duck = (1 - 0.4 * np.clip(env[:m], 0, 1))
    hush = 1 - 0.6 * ((ts >= T['count']) & (ts < T['count'] + COUNT))        # quieter under the countdown
    out[:, :m] += tn[:, :m] * 0.16 * duck * fade * hush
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
        final = out / 'Birbal_Chhoti_Lakeer.mp4'
        tmp = out / 'final.part.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(vid), '-i', str(HERE / 'mix.wav'), '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                        '-shortest', '-movflags', '+faststart', str(tmp)], check=True)
        os.replace(tmp, final)
        print('done', final, round(TOTAL, 2))


if __name__ == '__main__':
    main(sys.argv[1:])
