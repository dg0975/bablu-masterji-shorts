"""'Bhoot ka Six Seven': "Golu aur Bhoot" episode 1 (YouTube + Facebook horror-comedy, made 14 Dec 2026), new engine,
cast from anim/cast/golu_aur_bhoot.py. Trend: the "67" / "six seven" meme (say the number, hands going up and down like
a scale: "so-so").
Night, power cut. Bhoot rises behind Golu's bed: "Bhooo! Dar laga?" Golu, shaking: "Six, seven!" Bhoot, insulted: "I am
a full ten-number ghost!" Golu runs into the courtyard; Gupta ji storms in with his "imported" torch, which dies (the tag
says MADE IN GALI No. 4); Bhoot: "your torch is six-seven too!" Dadi comes out with her lantern: "kaun hai re?" Bhoot
moans at her; Dadi, deadpan: "six-seven. Pehle ye monkey cap pehen, thand hai!" and pulls her maroon monkey cap and a
muffler on him. The light comes back: Bhoot, meek in the cap, to Golu: "ab bol, dar laga?" Golu: "six, seven!" (loops).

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
from cast import golu_aur_bhoot as gb  # noqa: E402

LINES = json.loads((HERE / 'voice' / 'lines.json').read_text())
WHO = ['bhoot', 'golu', 'bhoot', 'gupta', 'bhoot', 'dadi', 'bhoot', 'dadi', 'bhoot', 'golu']
NEXT_DAY = os.environ.get('NEXT_DAY', 'SHUKRAVAAR')   # the next comedy day after the day it goes live (Mon -> BUDHVAAR, Wed -> SHUKRAVAAR, Fri -> SOMVAAR)
YELLOW = (255, 214, 10)
GAP = 0.15


def L(n):
    return LINES[n - 1]


def wt(n, word):
    return next(w['t'] for w in L(n)['words'] if w['w'].startswith(word))


def read_wav(path):
    o = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'],
                       capture_output=True, check=True).stdout
    return np.frombuffer(o, np.int16).astype(np.float64) / 32768


# ================================================================== timeline
def plan():
    T = {'l1': 0.12}
    T['l2'] = T['l1'] + L(1)['dur'] + GAP
    T['k2'] = T['l2'] + L(2)['dur'] + 0.1               # closer: Bhoot puffs up, insulted
    T['l3'] = T['k2'] + 0.1
    T['run'] = T['l3'] + L(3)['dur'] + 0.1              # the courtyard: Golu runs out, Gupta ji storms in
    T['l4'] = T['run'] + 1.0
    T['torch'] = T['l4'] + L(4)['dur'] + 0.15           # insert: the torch dies
    T['dead'] = T['torch'] + 0.75
    T['dark'] = T['torch'] + 1.55                       # back in the dark courtyard
    T['l5'] = T['dark'] + 0.2
    T['dadi'] = T['l5'] + L(5)['dur'] + 0.15            # Dadi's door opens
    T['l6'] = T['dadi'] + 0.7
    T['face'] = T['l6'] + L(6)['dur'] + 0.1             # Dadi and Bhoot face to face
    T['l7'] = T['face'] + 0.2
    T['l8'] = T['l7'] + L(7)['dur'] + 0.2
    T['cap'] = T['l8'] + wt(8, 'पहन') - 0.25
    T['light'] = T['l8'] + L(8)['dur'] + 0.4            # the power comes back
    T['l9'] = T['light'] + 0.45
    T['l10'] = T['l9'] + L(9)['dur'] + 0.15
    T['card'] = T['l10'] + L(10)['dur'] + 0.6
    T['end'] = T['card'] + EndText.LEN
    cuts = [('kamra', 0.0, 'kamra'), ('kamra2', T['k2'], 'kamra'), ('run', T['run'], 'aangan'), ('torch', T['torch'], 'torch'),
            ('dark', T['dark'], 'aangan'), ('dadi', T['dadi'], 'dadi-dwar'), ('face', T['face'], 'aangan'),
            ('light', T['light'], 'aangan-roshni')]
    shots = [dict(id=a, start=s, end=(cuts[i + 1][1] if i + 1 < len(cuts) else T['end']), place=p) for i, (a, s, p) in enumerate(cuts)]
    lines = [dict(n=n, who=WHO[n - 1], start=T[f'l{n}'], **L(n)) for n in range(1, 11)]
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


def sixseven(t, amp=24.0, rate=2.6):
    """The "67" hands: both forearms out, palms up, going up and down in turn like a scale."""
    w = math.sin(2 * math.pi * rate * t)
    return dict(lf=88 + 1.2 * amp * w, rf=88 - 1.2 * amp * w, la1=26, la2=-40, ra1=26, ra2=-40)


def shiver(t, k=1.0):
    return dict(lean=1.6 * k * math.sin(2 * math.pi * 11 * t), bob=2.5 * k * math.sin(2 * math.pi * 9 * t))


# ================================================================== where people stand
FY = 1640.0
# kamra: Golu beside his bed, Bhoot rising behind its foot
KG, KB = 300.0, 760.0
# courtyard: Golu runs out of his door; Gupta ji storms in from the gate; later he hides behind Golu
GOLU_RUN = toon.Walker([(T['run'] - 0.2, 170, 1520, 0.6, 0.0), (T['run'] + 0.9, 420, FY, gb.SCALE['golu'], toon.face_to(420, 160))],
                       rest=toon.face_to(420, 160))
GUPTA_IN = toon.Walker([(T['run'] + 0.1, 1180, FY, gb.SCALE['gupta']), (T['l4'] + 1.4, 780, FY, gb.SCALE['gupta'], toon.face_to(780, 160)),
                        (T['dark'] + 0.9, 780, FY, gb.SCALE['gupta'], toon.face_to(780, 160)),
                        (T['dark'] + 1.6, 560, FY - 20, gb.SCALE['gupta'], toon.face_to(560, 160))],
                       rest=toon.face_to(780, 160))
# Dadi comes out of her door
DADI_OUT = toon.Walker([(T['dadi'] + 0.2, 620, 1560, 0.8, 0.0), (T['dadi'] + 1.6, 520, FY, gb.SCALE['dadi'], -toon.TALK)], rest=-toon.TALK)
# face to face (the courtyard from nearer): Golu, Gupta ji, Bhoot, Dadi
FG, FU, FB, FD = 150.0, 300.0, 470.0, 760.0
# the light: Golu, Bhoot, Dadi, Gupta ji
LG, LB, LD, LU = 250.0, 520.0, 770.0, 960.0


def bhoot_x(t):
    sid = shot_at(t)['id']
    if sid in ('kamra', 'kamra2'):
        return KB, 1450.0
    if sid in ('run', 'dark'):
        u = ease((t - T['run'] - 0.4) / 1.4)
        return 60 + 100 * u + 12 * math.sin(t * 1.3), FY - 10
    if sid == 'face':
        u = ease((t - T['l7']) / 0.8)               # he glides up to her for his moan
        return FB + 60 * u, FY
    return LB, FY


def shot_at(t):
    return next((x for x in SHOTS if x['start'] <= t < x['end']), SHOTS[-1])


# ================================================================== poses
def golu_pose(t):
    hug = dict(la1=20, la2=-122, ra1=20, ra2=-122, brow=0.9, smile=-0.6, look=0.0)
    P = dict(hug)
    if speaking(2, t, 0.1) or (T['l2'] <= t < T['k2'] + 0.6):
        P = dict(hug, **sixseven(t), smile=-0.4, brow=1.0)
    if T['k2'] + 0.6 <= t < T['run']:
        P = dict(hug, brow=1.0, smile=-0.8)
    if t >= T['light']:
        grin = dict(la1=10, la2=8, ra1=10, ra2=8, brow=-0.4, smile=1.0)
        P = dict(grin, **sixseven(t, 26, 2.8)) if t >= T['l10'] - 0.15 else grin
    if T['light'] > t:
        P.update({k: P.get(k, 0) + v for k, v in shiver(t, 1.0 if t < T['face'] else 0.5).items()})
    return P


def golu_hugging(t):
    if T['light'] <= t:
        return None
    if T['l2'] - 0.1 <= t < T['k2'] + 0.6:
        return None
    return 1.0


def gupta_pose(t):
    brag = dict(la1=30, la2=-110, rf=55, ra1=12, ra2=10, brow=-0.5, smile=0.9, head=-4)
    scared = dict(la1=40, la2=-60, ra1=40, ra2=-60, brow=1.0, smile=-0.8, lean=-8, bob=-60)
    laugh = dict(la1=30, la2=-120, ra1=12, ra2=10, brow=-0.3, smile=1.0, head=5)
    k = [(0, brag), (T['torch'], brag), (T['dark'] + 0.6, dict(brag, smile=-0.3, brow=0.7)), (T['dark'] + 1.0, scared), (T['light'], scared),
         (T['light'] + 0.5, laugh), (TOTAL, laugh)]
    P = dict(track(t, k))
    if T['dark'] + 1.0 < t < T['light']:
        P.update({kk: P.get(kk, 0) + v for kk, v in shiver(t, 1.6).items()})
    return P


def dadi_pose(t):
    D0 = dict(la1=10, la2=8, ra1=12, ra2=10, brow=0.4, smile=-0.4, look=0.0)
    stern = dict(D0, lf=40, brow=-0.6, smile=-0.6)
    deadpan = dict(D0, **sixseven(t, 14, 1.6), brow=-0.2, smile=-0.2)
    capon = dict(D0, lf=95, la1=30, la2=40, brow=-0.3, smile=0.3)
    happy = dict(D0, brow=-0.4, smile=0.9)
    if t < T['l7']:
        return stern if speaking(6, t) else D0
    if t < T['l8']:
        return dict(D0, brow=-0.3, smile=-0.3)
    if t < T['cap'] - 0.3:
        return deadpan
    if t < T['light']:
        return capon if t < T['cap'] + 0.9 else happy
    return happy


def bhoot_state(t):
    """mood, arms, squash, rise, cap, turn of Bhoot at time t."""
    sid = shot_at(t)['id']
    st = dict(mood='spooky', arms=None, squash=0.0, rise=1.0, cap=0.0, turn=-0.5, lift=None)
    if sid in ('kamra', 'kamra2'):
        st['rise'] = ease_out(min(1.0, (t + 0.15) / 0.55))
        st['turn'] = -0.55
        if t >= T['k2'] - 0.25:
            st['mood'] = 'shocked' if t < T['l3'] + 0.4 else 'proud'
            st['squash'] = -0.25 * math.exp(-max(0, t - T['l3'] - 0.5) * 3) if t > T['l3'] + 0.4 else 0.15
            st['arms'] = (-10, -10) if st['mood'] == 'proud' else None
    elif sid == 'run':
        st['mood'] = 'spooky' if t < T['l4'] + 0.3 else 'shocked'
        st['turn'] = 0.5
    elif sid == 'dark':
        st['mood'] = 'happy'
        st['turn'] = 0.55
        st['arms'] = (-30 + 15 * math.sin(t * 9), -30 - 15 * math.sin(t * 9))
        st['squash'] = 0.12 * math.sin(t * 14)
    elif sid == 'face':
        st['turn'] = 0.6
        if t < T['l8']:
            st['mood'] = 'spooky'
        elif t < T['cap']:
            st['mood'] = 'shocked'
        else:
            st['mood'] = 'meek'
            st['cap'] = ease_out(min(1.0, (t - T['cap']) / 0.4))
            st['arms'] = (-25, -25)
    else:
        st.update(mood='meek' if not speaking(10, t, 0.2) and t < T['l10'] + L(10)['dur'] else 'happy', cap=1.0, turn=-0.55, arms=(-20, -20))
        if speaking(9, t):
            st['mood'] = 'spooky'
            st['arms'] = (50, 50)
    return st


# ================================================================== places
def kamra(c, t):
    """Golu's bedroom at night in a power cut: moonlight through the window, the curtain lifting, a still fan, a wall
    clock, his bed with a blue checked sheet, a school bag, a cat on the cupboard."""
    with c.far(0.45):
        c.vgrad(0, 1100, '#162042', '#2c3a68')
        life.stars(c, t, n=24, box=(600, 300, 1000, 900), seed=4)
        life.moon(c, 820, 520, r=70, t=t)
        life.clouds(c, t, y=640, n=2, speed=12, seed=8, scale=0.45, color='#4a5a86', shade='#3a4874')
    c.poly([(0, 0), (1080, 0), (1080, 380), (0, 380)], '#9fb7d8', 0)
    c.poly([(0, 380), (620, 380), (620, 1300), (0, 1300)], '#9fb7d8', 0)
    c.poly([(1020, 380), (1080, 380), (1080, 1300), (1020, 1300)], '#9fb7d8', 0)
    c.poly([(620, 960), (1020, 960), (1020, 1300), (620, 1300)], '#9fb7d8', 0)
    c.poly([(620, 380), (1020, 380), (1020, 960), (620, 960)], None, 6, '#6b4a30')
    for x in (700, 780, 860, 940):
        c.stroke([(x, 384), (x, 956)], 4, '#5a5f6b')
    c.poly([(600, 950), (1040, 950), (1040, 985), (600, 985)], '#6b4a30', 3)
    life.curtain(c, 1020, 360, 120, 640, t, color='#c75b4a', wind=1.6)
    life.fan(c, 420, 40, t, r=170, speed=0.0)
    life.clock(c, 260, 560, t, r=56, hour=12.0, pendulum=True)
    c.poly([(40, 700), (220, 700), (220, 1300), (40, 1300)], '#8a5a3c', 3)          # the cupboard, the cat on it
    c.stroke([(130, 700), (130, 1300)], 3)
    life.cat(c, 140, 700, 0.5, t, color='#1b181d', eyes='#d7e04a')
    c.poly([(0, 1300), (1080, 1300), (1080, 1920), (0, 1920)], '#b89c7a', 0)
    for y in (1420, 1560, 1740):
        c.stroke([(0, y), (1080, y)], 2.5, '#a48868')
    c.poly([(0, 1288), (1080, 1288), (1080, 1308), (0, 1308)], '#7f97b8', 0)


def bed_front(c, t):
    """The bed, drawn after Bhoot so he rises from behind it."""
    c.poly([(470, 1380), (1060, 1380), (1060, 1600), (470, 1600)], '#7a5032', 3.5)
    c.poly([(470, 1330), (1060, 1330), (1060, 1420), (470, 1420)], '#4f86d9', 3)
    for x in range(500, 1060, 60):
        c.stroke([(x, 1332), (x, 1418)], 3, '#3c68b4')
    c.poly([(1030, 1200), (1080, 1200), (1080, 1640), (1030, 1640)], '#6a4428', 3)
    for x in (490, 1040):
        c.poly([(x - 14, 1600), (x + 14, 1600), (x + 14, 1680), (x - 14, 1680)], '#6a4428', 3)


def aangan(c, t, lit=False):
    """Their courtyard at night: the back wall with Golu's door on the left, the gate on the right, a neem tree over the
    wall, washing on a line, a hand pump, a charpai, the moon, bats; with lit=True the bulb over the door is on."""
    with c.far(0.35):
        c.vgrad(0, 1000, '#141c3c' if not lit else '#1d2a52', '#2e3c6c')
        life.stars(c, t, n=36, box=(0, 0, 1080, 700), seed=2)
        life.moon(c, 860, 300, r=80, t=t)
        life.bats(c, t, n=3, y=420, speed=-110, seed=3, size=0.8)
    with c.far(0.6):
        life.tree(c, 700, 1100, h=720, t=t, kind='banyan', seed=5, wind=1.4, leaf='#2f5a3a', trunk='#4a3628')
    c.poly([(-200, 760), (1300, 760), (1300, 1440), (-200, 1440)], '#d9b98f', 3)
    c.poly([(-200, 740), (1300, 740), (1300, 780), (-200, 780)], '#b89670', 3)
    # Golu's door (left), a window, the gate (right)
    c.poly([(90, 980), (270, 980), (270, 1440), (90, 1440)], '#3a2a20', 5, '#6b4a30')
    c.poly([(380, 1000), (540, 1000), (540, 1180), (380, 1180)], '#2a2a3a' if not lit else '#f6d27a', 5, '#6b4a30')
    for x in (420, 460, 500):
        c.stroke([(x, 1004), (x, 1176)], 4, '#5a5f6b')
    c.poly([(840, 900), (1080, 900), (1080, 1440), (840, 1440)], '#46505c', 5, '#2a2f38')
    for x in range(860, 1080, 36):
        c.stroke([(x, 910), (x, 1430)], 5, '#2a2f38')
    life.bulb(c, 180, 860, t, length=90, lit=1.0 if lit else 0.0, swing=0.5)
    life.clothesline(c, 300, 840, 820, 880, t, n=4, seed=6, wind=1.6)
    # the ground, a hand pump, a charpai
    c.poly([(-400, 1440), (1500, 1440), (1500, 2800), (-400, 2800)], '#a8916e', 0)
    for y in (1520, 1640, 1800, 2000, 2250):
        c.stroke([(-200, y), (1300, y)], 2.5, '#97805e')
    c.poly([(640, 1300), (668, 1300), (668, 1460), (640, 1460)], '#5f6b75', 3)
    c.stroke([(654, 1306), (710, 1270), (760, 1286)], 10, '#5f6b75')
    c.poly([(940, 1470), (1180, 1470), (1180, 1500), (940, 1500)], '#8a5a36', 3)
    for x in (950, 1170):
        c.stroke([(x, 1500), (x, 1560)], 8, '#8a5a36')
    life.cat(c, 1040, 1468, 0.45, t, flip=True, color='#e8a050', eyes='#3a7a3a')


def dadi_dwar(c, t):
    """The other side of the courtyard: Dadi's door with a carved frame, a niche, her slippers on the step, the
    washing line, a moth round her lantern."""
    with c.far(0.4):
        c.vgrad(0, 900, '#141c3c', '#2e3c6c')
        life.stars(c, t, n=20, box=(0, 0, 1080, 500), seed=7)
        life.clouds(c, t, y=300, n=2, speed=10, seed=9, scale=0.5, color='#3c4a78', shade='#2e3a64')
    c.poly([(0, 560), (1080, 560), (1080, 1460), (0, 1460)], '#cfae84', 3)
    c.poly([(0, 540), (1080, 540), (1080, 590), (0, 590)], '#ad8c64', 3)
    open_ = ease((t - T['dadi']) / 0.6)
    c.poly([(520, 900), (760, 900), (760, 1460), (520, 1460)], mixc('#1a140f', '#f2b860', 0.8 * open_), 6, '#6b4a30')
    dw = 240 * (1 - 0.8 * open_)                      # the door swings in
    c.poly([(520, 900), (520 + dw, 900 + 30 * open_), (520 + dw, 1460 - 30 * open_), (520, 1460)], '#7a4f2e', 4)
    c.poly([(480, 860), (800, 860), (800, 900), (480, 900)], '#6b4a30', 3)
    c.poly([(220, 1050), (330, 1050), (330, 1180), (220, 1180)], '#6e5236', 4)   # a niche with a small lamp jar
    c.oval(275, 1150, 22, 26, '#c06a3c', 3)
    life.clothesline(c, -40, 700, 460, 760, t, n=3, seed=11, wind=1.6)
    c.poly([(0, 1460), (1080, 1460), (1080, 1920), (0, 1920)], '#a8916e', 0)
    c.poly([(500, 1460), (780, 1460), (790, 1500), (490, 1500)], '#9a8466', 3)
    life.motes(c, t, n=8, box=(420, 1000, 820, 1400), seed=3, color='#ffe39a')
    life.dog(c, 160, 1640, 0.55, t, wag=0.4, color='#c98a4a')


def torch_insert(c, t):
    """Gupta ji's torch filling the frame: the beam flickers, sputters and dies."""
    c.vgrad(0, 1920, '#10142a', '#1c2240')
    life.mark(c, 'torch flicker')
    on = torch_on(t)
    if on > 0:
        life._veil(c, [(560, 940), (560, 1020), (-300, 1700), (-300, 260)], '#fff3b0', 0.45 * on)
    Q = lambda pts: [(560 + (px - 560) * 1.35, 980 + (py - 980) * 1.35) for px, py in pts]
    c.poly(Q([(560, 880), (1000, 920), (1000, 1040), (560, 1080)]), '#c8ccd4', 5)
    c.poly(Q([(700, 893), (760, 898), (760, 1062), (700, 1067)]), '#f2c230', 3)
    c.oval(560, 980, 56, 136, mixc('#555a66', '#fff8d0', on), 5)
    c.oval(1150, 980, 105, 96, gb.GUPTA.skin, 4)          # his fist
    for k in range(3):
        c.stroke([(1090 + k * 30, 910 + k * 10), (1094 + k * 30, 1050 - k * 6)], 4, mixc(gb.GUPTA.skin, '#5a3320', 0.3))
    # a little paper tag on a string: flips over when it dies (its words are put on by Composer.frame)
    sw = 6 * math.sin(t * 4)
    c.stroke([(780, 1110), (790 + sw, 1240)], 3, '#efe6cf')
    c.poly([(600 + sw, 1240), (980 + sw, 1240), (980 + sw, 1360), (600 + sw, 1360)], '#fbf6e8', 4)
    life.motes(c, t, n=6, box=(100, 700, 560, 1300), seed=5, color='#8890b8')


def torch_on(t):
    """How bright Gupta ji's torch is: full, then three sputters, then dead."""
    if t < T['torch'] + 0.15:
        return 1.0
    if t >= T['dead']:
        return 0.0
    u = (t - T['torch'] - 0.15) / (T['dead'] - T['torch'] - 0.15)
    return float((math.sin(u * 40) > 0.2) * (1 - u))


# ================================================================== camera
def blend(a, b, u):
    return tuple(a[i] + (b[i] - a[i]) * u for i in range(3))


def camera(s, t):
    lt, d = t - s['start'], s['end'] - s['start']
    u = ease(lt / d)
    sid = s['id']
    if sid == 'kamra':
        two = [(KG, FY, gb.SCALE['golu']), (KB, 1450, 0.95)]
        return blend(toon.framing(two, 0.98, lead=20, head_room=0.24), toon.framing(two, 1.05, lead=60, head_room=0.24), u)
    if sid == 'kamra2':
        two = [(KG, FY, gb.SCALE['golu']), (KB, 1450, 0.95)]
        return blend(toon.framing(two, 1.12, lead=90), toon.framing(two, 1.2, lead=120), u)
    if sid == 'run':
        ppl = [(160, FY, 0.95), (420, FY, 0.68), (780, FY, 0.95)]
        return blend(toon.framing(ppl, 0.92, lead=60), toon.framing(ppl, 0.98, lead=40), u)
    if sid == 'dark':
        ppl = [(160, FY, 0.95), (420, FY, 0.68), (700, FY, 0.95)]
        return blend(toon.framing(ppl, 0.98, lead=0), toon.framing(ppl, 1.05, lead=-30), u)
    if sid == 'dadi':
        return blend((1.0, 640, 1180), (1.08, 600, 1200), u)
    if sid == 'face':
        two = [(FB, FY, 0.95), (FD, FY, gb.SCALE['dadi'])]
        return blend(toon.framing(two, 1.1, lead=0), toon.framing(two, 1.2, lead=40), u)
    if sid == 'torch':
        return 1.0 + 0.05 * u, 800, 1040
    ppl = [(LG, FY, 0.68), (LB, FY, 0.95), (LD, FY, 0.86)]
    return blend(toon.framing(ppl, 1.0, lead=20), toon.framing(ppl, 1.1, lead=-20), u)


def scr(c, x, y):
    return ((x - c.cx) * c.z + c.w / 2, (y - c.cy) * c.z + c.h / 2)


# ================================================================== drawing a frame
def draw_bhoot(c, t, x, y):
    st = bhoot_state(t)
    m = mouth('bhoot', t)
    info = gb.bhoot(c, x, y, t=t, turn=st['turn'], mouth=m, mood=st['mood'], arms=st['arms'], cap=st['cap'], rise=st['rise'],
                    squash=st['squash'] + 0.05 * m, blink=toon.blink_at(t, 0.8) if st['mood'] in ('spooky', 'meek') else 0.0)
    return info


def scene(t):
    s = shot_at(t)
    sid = s['id']
    c = toon.Canvas(W, H, free=sid in ('run', 'dark', 'face', 'light', 'torch'))
    c.cam(*camera(s, t))
    glows = []
    night_k = 1.0
    if sid in ('kamra', 'kamra2'):
        kamra(c, t)
        bi = draw_bhoot(c, t, KB, 1450)
        bed_front(c, t)
        PG = alive(golu_pose(t), 'golu', t, 0.3)
        gb.golu(c, KG, FY, t=t, turn=toon.face_to(KG, KB), pillow_hug=golu_hugging(t), **PG)
        glows = [(*scr(c, 820, 670), 520, (0.25, 0.3, 0.45), 0.5), (*scr(c, *bi['face']), 380, (0.35, 0.42, 0.6), 0.45)]
    elif sid in ('run', 'dark'):
        aangan(c, t)
        bx, by = bhoot_x(t)
        bi = draw_bhoot(c, t, bx, by)
        PU = alive(gupta_pose(t), 'gupta', t, 1.2)
        PG = alive(golu_pose(t), 'golu', t, 0.3)
        gw = GUPTA_IN.at(t)
        ggo = GOLU_RUN.at(t)
        on = torch_on(t) if t >= T['torch'] else 1.0
        order = [('u', gw), ('g', ggo)] if t > T['dark'] + 1.2 else [('g', ggo), ('u', gw)]
        gi = None
        for who, w in order:
            if who == 'u':
                gi = gb.gupta(c, t=t, aim=0.12, on=on, **w, **PU)
            else:
                gb.golu(c, t=t, pillow_hug=golu_hugging(t), **{k: v for k, v in w.items()}, **PG)
        if gi and 'lens' in gi and on > 0:
            gb.torch_beam(c, gi['lens'], gi['beam'], length=900, a=0.32 * on)
            glows.append((*scr(c, *gi['lens']), 520, (0.7, 0.65, 0.4), 0.55 * on))
        glows += [(*scr(c, 860, 300), 420, (0.25, 0.3, 0.45), 0.4), (*scr(c, *bi['face']), 420, (0.35, 0.42, 0.6), 0.5)]
    elif sid == 'torch':
        torch_insert(c, t)
        on = torch_on(t)
        glows = [(*scr(c, 560, 980), 700, (0.8, 0.75, 0.45), 0.7 * on)]
        night_k = 0.75
    elif sid == 'dadi':
        dadi_dwar(c, t)
        PD = alive(dadi_pose(t), 'dadi', t, 2.1)
        di = gb.dadi(c, t=t, prop='lantern', **DADI_OUT.at(t), **PD)
        o = ease((t - T['dadi']) / 0.6)
        glows = [(*scr(c, 640, 1200), 520, (0.9, 0.7, 0.35), 0.7 * o)]
        if 'lantern' in di:
            glows.append((*scr(c, *di['lantern']), 420, (0.95, 0.75, 0.4), 0.8))
    elif sid == 'face':
        aangan(c, t)
        PG = alive(golu_pose(t), 'golu', t, 0.3)
        PU = alive(gupta_pose(t), 'gupta', t, 1.2)
        PD = alive(dadi_pose(t), 'dadi', t, 2.1)
        gb.gupta(c, FU, FY - 20, t=t, turn=toon.face_to(FU, FD, 0.35), on=0.0, aim=-0.3, **PU)
        gb.golu(c, FG, FY, t=t, turn=toon.face_to(FG, FD, 0.35), pillow_hug=1.0, **PG)
        bx, by = bhoot_x(t)
        bi = draw_bhoot(c, t, bx, by)
        di = gb.dadi(c, FD, FY, t=t, prop='lantern', turn=toon.face_to(FD, bx), **PD)
        glows = [(*scr(c, *bi['face']), 420, (0.35, 0.42, 0.6), 0.5), (*scr(c, 860, 300), 420, (0.25, 0.3, 0.45), 0.4)]
        if 'lantern' in di:
            glows.append((*scr(c, *di['lantern']), 480, (0.95, 0.75, 0.4), 0.8))
    else:                                             # the light is back
        aangan(c, t, lit=True)
        PG = alive(golu_pose(t), 'golu', t, 0.3)
        PU = alive(gupta_pose(t), 'gupta', t, 1.2)
        PD = alive(dadi_pose(t), 'dadi', t, 2.1)
        gb.gupta(c, LU, FY - 10, t=t, turn=toon.face_to(LU, LB, 0.35), on=0.0, aim=-0.3, **PU)
        gb.dadi(c, LD, FY, t=t, prop='stick', turn=toon.face_to(LD, LB), **PD)
        bi = draw_bhoot(c, t, LB, FY)
        gb.golu(c, LG, FY, t=t, turn=toon.face_to(LG, LB), **PG)
        u = ease_out(min(1.0, (t - T['light']) / 0.25))
        night_k = 1.0 - 0.72 * u
        glows = [(*scr(c, 180, 900), 900, (0.9, 0.8, 0.5), 0.6 * u)]
    img = c.out()
    img = toon.night(img, night_k, tint=(0.42, 0.5, 0.86), vignette=0.55, glows=glows)
    if sid in ('run', 'dark', 'face', 'kamra', 'kamra2'):
        o = life.over(img)
        life.fireflies(o, t, n=8, box=(0, 1150, 1080, 1700), seed=4)
        img = o.out()
    return img, s


# ================================================================== text and the final frame
class Composer:
    def __init__(self):
        self.badge = pill('GOLU AUR BHOOT  ·  EP 1', font(POP_B, 36), fill=(98, 40, 140, 235))
        self.hook1 = plain('BHOOT SE BHI', font(ANTON, 110), fg=(255, 255, 255, 255), stroke=9)
        self.hook2 = plain('SIX SEVEN?!', font(ANTON, 150), fg=YELLOW + (255,), stroke=10)
        self.handle = plain('@bablu.masterji', font(POP_M, 30), fg=(255, 255, 255, 190), stroke=2)
        self.card = EndText('GOLU AUR BHOOT', f'{NEXT_DAY} SHAAM 6 BAJE')
        self.tag1 = plain('IMPORTED', font(ANTON, 80), fg=(40, 30, 30, 255))
        self.tag2 = plain('MADE IN GALI No. 4', font(ANTON, 50), fg=(200, 30, 30, 255))
        self.ten = plain('10/10 BHOOT!', font(ANTON, 90), fg=(255, 255, 255, 255), stroke=7)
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
        if s['id'] == 'light' and lt < 0.12:          # the bulb snaps on
            out = np.clip(out.astype(np.float32) * (1.5 - 4 * lt), 0, 255).astype(np.uint8)
        if t >= T['card']:
            out = self.card.draw(out, t - T['card'])
            blit(out, self.handle, W // 2 - self.handle.shape[1] // 2, 1838, 1.0)
            return out
        blit(out, self.badge, W // 2 - self.badge.shape[1] // 2, 60, 1.0)
        a = min(1.0, max(0.0, (T['k2'] + 0.5 - t) / 0.35))          # the hook, from the very first frame
        if a > 0:
            pop = 1 + 0.10 * math.exp(-t / 0.15) * math.cos(t * 20)
            h2 = cv2.resize(self.hook2, None, fx=pop, fy=pop, interpolation=cv2.INTER_LINEAR)
            blit(out, self.hook1, W // 2 - self.hook1.shape[1] // 2, 230 - self.hook1.shape[0] // 2, a)
            blit(out, h2, W // 2 - h2.shape[1] // 2, 375 - h2.shape[0] // 2, a)
        if s['id'] == 'kamra2' and t > T['l3'] + wt(3, 'दस') - 0.05 and t < T['run'] - 0.1:
            u = t - (T['l3'] + wt(3, 'दस') - 0.05)
            sc = 0.4 + 0.6 * ease_out(min(1.0, u / 0.2))
            im = cv2.resize(self.ten, None, fx=sc, fy=sc, interpolation=cv2.INTER_LINEAR)
            blit(out, im, W // 2 - im.shape[1] // 2, 300 - im.shape[0] // 2, min(1.0, u / 0.1))
        if s['id'] == 'torch':
            z, cx, cy = camera(s, t)
            sw = 6 * math.sin(t * 4)
            x0, y0 = int((790 + sw - cx) * z + W / 2), int((1300 - cy) * z + H / 2)
            tag = self.tag1 if t < T['dead'] else self.tag2
            blit(out, tag, x0 - tag.shape[1] // 2, y0 - tag.shape[0] // 2, 1.0)
        for it in self.subs:
            if it['start'] - 0.05 <= t < it['end']:
                k = sum(1 for x in it['times'] if x <= t) - 1
                img = it['states'][k + 1]
                fade = min(1.0, (t - it['start'] + 0.05) / 0.12, (it['end'] - t) / 0.12)
                blit(out, img, W // 2 - img.shape[1] // 2, 1690 - img.shape[0] // 2, fade)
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
        if e > s:
            out[:, s:e] += x[:, :e - s] * g

    for Lr in VLINES:
        put(sfx.voice(read_wav(HERE / 'voice' / f"{Lr['key']}.wav")), Lr['start'], 1.0)
        vo[int(Lr['start'] * SR):int((Lr['start'] + Lr['dur']) * SR)] = 1
    env = smooth(smooth(vo, int(SR * 0.12)), int(SR * 0.12))
    put(sfx.whoosh(0.5), 0.0, 0.5)                    # he rises
    for s in SHOTS[1:]:
        put(sfx.whoosh(0.3), s['start'] - 0.08, 0.25)
    put(sfx.crickets(T['light']), 0.0, 0.18)          # the night
    put(sfx.wind(T['light'], 0.6), 0.0, 0.12)
    k = 0
    while T['run'] + k * 0.2 < T['run'] + 1.0:        # Golu running out
        put(sfx.footstep(0.7), T['run'] + 0.05 + k * 0.2, 0.4)
        k += 1
    for k in range(5):                                # Gupta ji stomping in
        put(sfx.footstep(1.0), T['run'] + 0.3 + k * 0.4, 0.5)
    for k in range(3):                                # the torch sputters
        put(sfx.click(), T['torch'] + 0.2 + k * 0.17, 0.5)
    put(sfx.sting(), T['dead'], 0.22)
    for k in range(4):                                # Gupta ji scuttles behind Golu
        put(sfx.footstep(0.6), T['dark'] + 0.95 + k * 0.15, 0.4)
    put(sfx.click(), T['dadi'] + 0.05, 0.4)           # her door
    put(sfx.plop(), T['cap'] + 0.15, 0.7)             # the cap goes on
    put(sfx.click(), T['light'], 0.7)                 # the light comes on
    # the tune: a spooky music box in the dark, a funny tune once the light is back
    d_ = T['light']
    tn1 = sfx.tune(TOTAL + 1, 'eerie', seed=67)
    tn2 = sfx.tune(TOTAL + 1, 'funky', seed=1467)
    m = min(n, tn1.shape[1], tn2.shape[1])
    ts = np.arange(m) / SR
    xf = np.clip((ts - d_) / 0.5, 0, 1)
    fade = np.clip(ts / 0.6, 0, 1) * np.clip((TOTAL - ts) / 0.8, 0, 1)
    duck = (1 - 0.35 * np.clip(env[:m], 0, 1))
    out[:, :m] += (tn1[:, :m] * 0.13 * (1 - xf) + tn2[:, :m] * 0.14 * xf) * duck * fade
    out = np.tanh(out * 1.1) * 0.9
    return out[:, :int(TOTAL * SR)]


# ================================================================== main
def main(argv):
    cmd = argv[0] if argv else 'plan'
    if cmd == 'plan':
        for s in SHOTS:
            print(f"{s['id']:7s} {s['start']:6.2f} {s['end']:6.2f}  {s['place']}")
        for Lr in VLINES:
            print(f"  L{Lr['n']} {Lr['who']:6s} {Lr['start']:6.2f}-{Lr['start'] + Lr['dur']:6.2f}  {Lr['text']}")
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
        final = out / f'Golu_aur_Bhoot_Six_Seven_{NEXT_DAY}.mp4'
        tmp = out / 'final.part.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(vid), '-i', str(HERE / 'mix.wav'), '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                        '-shortest', '-movflags', '+faststart', str(tmp)], check=True)
        os.replace(tmp, final)
        print('done', final, round(TOTAL, 2))


if __name__ == '__main__':
    main(sys.argv[1:])
