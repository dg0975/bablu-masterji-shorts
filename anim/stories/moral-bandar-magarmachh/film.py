"""'Bandar aur Magarmachh' (Panchatantra, Book 4): the first "Bedtime Kahani" (MORAL_RUN.md), made 14 Dec 2026 as
the owner's demo for Tuesday 15 Dec. New engine, animals from anim/cast/animals.py, Naani narrates off screen.
A clever monkey on a jamun tree by the river feeds his friend the crocodile sweet jamuns; the crocodile's greedy
wife wants the monkey's "sweet heart"; the crocodile carries the monkey into the river on his back and blurts it
out; the monkey keeps calm ("my heart? I left it on the tree!"), they swim back, he leaps up the tree and ends the
friendship. Seekh: musibat mein ghabrao mat, thande dimaag se kaam lo.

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
from cast import animals as an  # noqa: E402

LINES = json.loads((HERE / 'voice' / 'lines.json').read_text())
WHO = ['narrator', 'bandar', 'magar', 'narrator', 'patni', 'magar', 'narrator', 'magar', 'bandar', 'magar', 'bandar', 'narrator']
END_BIG, END_SUB = os.environ.get('END_BIG', 'NAYI KAHANI'), os.environ.get('END_SUB', 'KAL SHAAM 6 BAJE')
YELLOW = (255, 214, 10)
GAP = 0.25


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
    T = {'l1': 0.35}
    T['l2'] = T['l1'] + L(1)['dur'] + 0.35
    T['throw'] = T['l2'] + 0.35                         # the jamun leaves his hand
    T['catch'] = T['throw'] + 0.9
    T['near'] = T['l2'] + L(2)['dur'] + 0.2            # nearer: the crocodile munching
    T['l3'] = T['near'] + 0.45
    T['ghar'] = T['l3'] + L(3)['dur'] + 0.35           # he swims home with jamuns; then the crocodiles' home
    T['l4'] = T['ghar'] + 0.3
    T['l5'] = T['l4'] + L(4)['dur'] + 0.3
    T['l6'] = T['l5'] + L(5)['dur'] + 0.35
    T['safar'] = T['l6'] + L(6)['dur'] + 0.35          # next day: off into the river with the monkey on his back
    T['l7'] = T['safar'] + 0.4
    T['beech'] = T['l7'] + L(7)['dur'] + 0.2           # the middle of the river
    T['l8'] = T['beech'] + 0.5
    T['l9'] = T['l8'] + L(8)['dur'] + 0.45
    T['calm'] = T['l9'] + wt(9, 'मेरा') - 0.15         # the shock turns into a sly calm
    T['l10'] = T['l9'] + L(9)['dur'] + 0.3
    T['wapas'] = T['l10'] + L(10)['dur'] + 0.25        # back at the tree
    T['leap'] = T['wapas'] + 0.9
    T['land'] = T['leap'] + 0.75
    T['l11'] = T['land'] + 0.3
    T['raat'] = T['l11'] + L(11)['dur'] + 0.45         # night: the lesson
    T['l12'] = T['raat'] + 0.5
    T['card'] = T['l12'] + L(12)['dur'] + 0.9
    T['end'] = T['card'] + EndText.LEN
    cuts = [('ped', 0.0, 'nadi-kinara'), ('ped2', T['near'], 'nadi-kinara'), ('raasta', T['ghar'], 'nadi-raasta'),
            ('ghar', T['l5'] - 0.3, 'magar-ghar'), ('gulp', T['l6'] - 0.2, 'ghabrahat'), ('ghar2', T['l6'] + 1.2, 'magar-ghar'), ('safar', T['safar'], 'safar'), ('beech', T['beech'], 'beech-nadi'),
            ('jhatka', T['l9'] - 0.15, 'jhatka'), ('beech2', T['l9'] + 1.1, 'beech-nadi'), ('wapas', T['wapas'], 'nadi-kinara'), ('raat', T['raat'], 'raat-kinara')]
    shots = [dict(id=a, start=s, end=(cuts[i + 1][1] if i + 1 < len(cuts) else T['end']), place=p) for i, (a, s, p) in enumerate(cuts)]
    lines = [dict(n=n, who=WHO[n - 1], start=T[f'l{n}'], **L(n)) for n in range(1, 13)]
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


# ================================================================== where they are
WL = 1430.0                       # the waterline in the river scenes
BRANCH = (520.0, 1010.0)          # where the monkey sits on the jamun branch
CROC_TREE = (470.0, WL + 60)      # the crocodile under the tree


def croc_tree_x(t):
    """Under the tree: he drifts a little; on the way back (wapas) he swims in from the left."""
    if shot_at(t)['id'] == 'wapas':
        u = ease((t - T['wapas']) / 0.9)
        return -150 + (CROC_TREE[0] + 40 + 150) * u
    return CROC_TREE[0] + 14 * math.sin(t * 0.8)


def jamun_arc(t):
    """The thrown jamun: from the monkey's hand down into the crocodile's open mouth."""
    u = (t - T['throw']) / (T['catch'] - T['throw'])
    if not 0 <= u <= 1:
        return None
    x0, y0 = BRANCH[0] + 70, BRANCH[1] - 260
    x1, y1 = CROC_TREE[0] + 380, WL - 150
    return x0 + (x1 - x0) * u, y0 + (y1 - y0) * u - 260 * math.sin(math.pi * u)


# ================================================================== places
def sky_day(c, t, warm=0.0):
    with c.far(0.3):
        c.vgrad(0, 1300, mixc('#8fd0f2', '#f6c58a', warm), mixc('#e9f6fb', '#fbe3b8', warm))
        c.oval(880, 300, 90, 90, '#fff3b0', 0)
        c.oval(880, 300, 70, 70, '#ffe066', 3)
        life.clouds(c, t, y=330, n=3, speed=14, seed=2, scale=0.8)
        life.birds(c, t, n=4, y=480, speed=60, seed=3, size=0.8)


def river(c, t, y0=WL - 120, y1=2400, color='#5fb2d8'):
    c.poly([(-600, y0), (1700, y0), (1700, y1), (-600, y1)], color, 0)
    hi = mixc(color, '#ffffff', 0.5)
    for k in range(14):
        yy = y0 + 40 + (k * 97) % (y1 - y0 - 60)
        xx = (k * 233 + 60 * t * (1 if k % 2 else -1)) % 1700 - 300
        c.stroke([(xx - 40, yy), (xx + 40, yy)], 4, hi)
    life.mark(c, 'water')


def water_front(c, x0, x1, y, t, color='#5fb2d8', a=0.55):
    """The water in front of whatever floats: covers it below the waterline, with a ripple edge."""
    pts = [(x0 + (x1 - x0) * k / 24, y + 8 * math.sin(k * 0.9 + t * 3)) for k in range(25)] + [(x1, y + 700), (x0, y + 700)]
    life._veil(c, pts, color, a)
    c.stroke(pts[:25], 3, mixc(color, '#ffffff', 0.6))


def jamun_tree(c, t, x=820.0, y=1250.0, branch=True):
    """A big jamun tree on the bank: a thick trunk, a long branch out over the water, purple jamuns in the leaves."""
    life.tree(c, x, y, h=1050, t=t, kind='round', seed=7, wind=0.8, leaf='#3f8a3c', trunk='#6b4a2e')
    if branch:
        c.tube([(x - 30, y - 600), (x - 180, y - 640), (BRANCH[0] - 60, BRANCH[1] - 10), (BRANCH[0] - 180, BRANCH[1] + 20)], 46, '#6b4a2e', 3.5)
        for k, (lx, ly) in enumerate(((BRANCH[0] - 170, BRANCH[1] - 40), (BRANCH[0] - 60, BRANCH[1] - 70), (x - 240, y - 690))):
            sw = 6 * math.sin(t * 1.3 + k)
            c.oval(lx + sw, ly, 110, 70, '#3f8a3c' if k % 2 else '#4c9a45', 3)
    r = np.random.default_rng(11)
    for k in range(26):                                # jamuns
        jx = x + r.uniform(-280, 280) + 3 * math.sin(t * 0.9 + k)
        jy = y - 760 + r.uniform(-220, 120)
        c.oval(jx, jy, 13, 16, '#3c1f4f', 2.5)
        c.oval(jx - 4, jy - 6, 3, 4, '#8a6fa8', 0)


def bank(c, t, x0, x1, y, h=140, color='#9ccf62', mud='#b58a5a'):
    c.poly([(x0, y - h), (x1, y - h), (x1, y + 40), (x0, y + 40)], color, 3)
    c.poly([(x0, y - 10), (x1, y - 10), (x1, y + 40), (x0, y + 40)], mud, 3)
    life.grass(c, x0, x1, y - h + 6, t, n=int((x1 - x0) / 50), h=44, seed=3, wind=1.0)


def reeds(c, x, y, t, n=5, seed=1):
    r = np.random.default_rng(seed)
    for k in range(n):
        h = r.uniform(140, 240)
        sw = 10 * math.sin(t * 1.4 + k + seed)
        bx = x + k * 26
        c.stroke([(bx, y), (bx + sw * 0.5, y - h * 0.6), (bx + sw, y - h)], 5, '#4f8a3a')
        c.oval(bx + sw, y - h - 18, 9, 26, '#8a5a34', 2.5)


def lotus(c, x, y, t, s=1.0):
    b = 4 * math.sin(t * 1.2 + x)
    c.oval(x, y + b, 70 * s, 22 * s, '#4c9a45', 3)
    for k in (-1, 0, 1):
        c.blob([(x + k * 18 * s, y - 8 * s + b), (x + k * 30 * s, y - 50 * s + b), (x + k * 6 * s, y - 40 * s + b)], '#f6a9c6', 2.5, n=4)


def nadi_kinara(c, t, night=False):
    """The riverbank with the jamun tree: sky, the far bank, the near bank under the tree, the river."""
    if night:
        with c.far(0.3):
            c.vgrad(0, 1300, '#13204a', '#2c3e70')
            life.stars(c, t, n=40, box=(0, 0, 1080, 900), seed=5)
            life.moon(c, 860, 560, r=80, t=t)
    else:
        sky_day(c, t)
    with c.far(0.6):
        c.poly([(-400, 1150), (1500, 1150), (1500, 1330), (-400, 1330)], '#8cc05a' if not night else '#30503a', 3)
        for k in range(5):
            life.tree(c, -200 + k * 320, 1200, h=300, t=t, kind='round' if k % 2 else 'bush', seed=20 + k, wind=0.6,
                      leaf='#5a9a48' if not night else '#244a30')
    bank(c, t, 560, 1500, 1310, h=120, color='#9ccf62' if not night else '#3a5e3a')
    river(c, t, color='#5fb2d8' if not night else '#2c4e78')
    jamun_tree(c, t)
    reeds(c, 1000, 1330, t, n=3, seed=4)
    lotus(c, 180, WL + 260, t, 0.9)
    lotus(c, 900, WL + 420, t, 1.1)
    if not night:
        life.butterflies(c, t, n=2, box=(560, 1050, 1050, 1250), seed=2)


def magar_ghar(c, t):
    """The crocodiles' home: a sandy bank with a den in it, reeds, lotus leaves, a heron on one leg."""
    sky_day(c, t, warm=0.25)
    with c.far(0.55):
        c.poly([(-400, 1000), (1500, 1000), (1500, 1250), (-400, 1250)], '#86b85a', 3)
        for k in range(4):
            life.tree(c, -100 + k * 380, 1060, h=360, t=t, kind='palm' if k % 2 else 'round', seed=30 + k, wind=0.8)
    river(c, t, y0=WL - 120)
    c.blob([(420, 1330), (560, 1180), (900, 1130), (1300, 1150), (1300, 1500), (500, 1480)], '#d9b277', 3.5, n=6)
    c.blob([(700, 1260), (760, 1180), (880, 1170), (940, 1250), (920, 1300), (720, 1300)], '#4a3424', 3, n=6)      # the den
    for k in range(4):
        c.oval(560 + k * 60, 1440 - (k % 2) * 20, 28, 10, '#b9925f', 0)
    reeds(c, 980, 1330, t, n=6, seed=9)
    reeds(c, 60, WL + 40, t, n=4, seed=2)
    lotus(c, 240, WL + 330, t, 1.0)
    lotus(c, 680, WL + 470, t, 0.8)
    life.perched(c, 1010, 1210, 0.9, t, color='#f2efe6', seed=2)


def raasta(c, t):
    """On the way home: a bend of the river at sunset, palms on the bank, a boat tied up, ducks."""
    sky_day(c, t, warm=0.6)
    with c.far(0.55):
        c.poly([(-500, 1150), (1600, 1150), (1600, 1300), (-500, 1300)], '#93b85a', 3)
        for k in range(5):
            life.tree(c, -150 + k * 300, 1230, h=420 if k % 2 else 340, t=t, kind='palm', seed=60 + k, wind=1.0)
    river(c, t, y0=1290, color='#6aaed0')
    c.poly([(760, 1330), (980, 1330), (950, 1370), (790, 1370)], '#8a5a36', 3)          # a little boat tied to a post
    c.stroke([(1000, 1250), (1000, 1380)], 9, '#6b4a2e')
    c.stroke([(980, 1335), (1000, 1300)], 2.5, '#efe6cf')
    for k in range(3):                                 # ducks paddling
        dx = (200 + k * 90 + 40 * t) % 1400 - 200
        dy = 1600 + 30 * k
        c.oval(dx, dy, 34, 18, '#f2efe6', 2.5)
        c.oval(dx + 26, dy - 22, 14, 14, '#f2efe6', 2.5)
        c.poly([(dx + 38, dy - 24), (dx + 52, dy - 20), (dx + 38, dy - 16)], '#f2a33a', 2)
    life.mark(c, 'birds')
    reeds(c, 40, 1340, t, n=4, seed=12)


def safar(c, t):
    """Into the river: the bank with the tree falls behind on the left, open water ahead."""
    sky_day(c, t)
    with c.far(0.5):
        c.poly([(-500, 1180), (1600, 1180), (1600, 1300), (-500, 1300)], '#8cc05a', 3)
        life.tree(c, 120, 1240, h=520, t=t, kind='round', seed=7, wind=0.6, leaf='#3f8a3c')
        for k in range(3):
            life.tree(c, 500 + k * 300, 1240, h=260, t=t, kind='bush', seed=40 + k, wind=0.6, leaf='#5a9a48')
    river(c, t, y0=1290)
    lotus(c, 900, WL + 300, t, 1.0)
    life.leaves(c, t, n=5, box=(0, 600, 1080, 1300), seed=3, wind=40)


def beech_nadi(c, t, near=False):
    """The middle of the river: only water to the far, low banks; a fish jumps, lotus pads drift."""
    sky_day(c, t, warm=0.1)
    with c.far(0.4):
        c.poly([(-600, 1080), (1700, 1080), (1700, 1130), (-600, 1130)], '#7aa85a', 2)
        for k in range(6):
            life.tree(c, -300 + k * 330, 1100, h=140, t=t, kind='bush', seed=50 + k, wind=0.5, leaf='#5a8a48')
    river(c, t, y0=1120, color='#55a9d2')
    u = (t * 0.45) % 1.0                               # a fish jumping now and then
    if u < 0.35:
        v = u / 0.35
        fx, fy = 180 + 240 * v, 1330 - 220 * math.sin(math.pi * v)
        a = math.cos(math.pi * v) * 0.8
        c.blob([(fx - 40 * math.cos(a), fy + 40 * math.sin(a)), (fx, fy - 18), (fx + 40 * math.cos(a), fy - 40 * math.sin(a)), (fx, fy + 18)],
               '#f2a33a', 3, n=4)
    lotus(c, 900, 1500, t, 1.0)
    lotus(c, 140, 1700, t, 1.2)
    life.birds(c, t, n=3, y=700, speed=90, seed=8, size=0.7)


# ================================================================== poses
def monkey_state(t):
    sid = shot_at(t)['id']
    m = mouth('bandar', t)
    st = dict(mood='happy', mouth=m, arm=0.0, wave=0.0, hold=None, look=0.0, lean=0.0, jump=0.0)
    if sid in ('ped', 'ped2'):
        if t < T['throw']:
            st.update(hold='jamun', arm=0.15 + 0.5 * ease((t - T['l2']) / 0.35) if t > T['l2'] else 0.15)
        elif t < T['throw'] + 0.4:
            st.update(arm=1.0)
        st['look'] = 0.8
        if t > T['catch']:
            st['mood'] = 'laugh' if t < T['catch'] + 1.0 else 'happy'
    elif sid in ('safar', 'beech'):
        st.update(mood='happy', wave=0.0, look=0.6)
    elif sid == 'beech2':
        st['mood'] = 'shock' if t < T['calm'] else 'sly'
        if t >= T['calm']:
            st['arm'] = 0.55                           # pointing back at the tree
    elif sid == 'wapas':
        if t >= T['l11']:
            st['mood'] = 'laugh' if t < T['l11'] + wt(11, 'आज') else 'calm'
            st['arm'] = 0.8 if t < T['l11'] + wt(11, 'आज') else 0.0
        else:
            st['mood'] = 'sly'
    elif sid == 'raat':
        st.update(mood='laugh', mouth=0.0)
    if m > 0.1 and st['mood'] == 'laugh':
        st['mood'] = 'happy'
    return st


def magar_state(t):
    sid = shot_at(t)['id']
    m = mouth('magar', t)
    st = dict(mood='happy', mouth=m, blink=toon.blink_at(t, 0.4), swim=0.2, gulp=0.0, raise_head=0.0, look=0.0)
    if sid in ('ped', 'ped2', 'safar', 'beech', 'beech2', 'wapas') and (m > 0.02 or any(speaking(n, t, 0.2) for n in (3, 8, 10))):
        st['look'] = -1.0                              # talking to the monkey above him or on his back: he looks back at him
    if sid in ('ped', 'ped2'):
        if T['throw'] - 0.2 <= t < T['catch'] + 0.05:
            st['mouth'] = max(m, 0.9)
        if T['catch'] <= t < T['l3']:
            st['mouth'] = 0.25 * (1 + math.sin(t * 16))   # munching
            st['mood'] = 'greedy'
        st['raise_head'] = 0.3
    elif sid in ('raasta', 'ghar', 'gulp', 'ghar2'):
        st['swim'] = 0.8 if t < T['l5'] else 0.15
        if t >= T['l5']:
            st['mood'] = 'nervous' if t >= T['l5'] + 0.6 * L(5)['dur'] else 'dumb'
            if speaking(6, t) and t < T['l6'] + wt(6, 'ठीक'):
                st['gulp'] = 0.6 + 0.4 * math.sin(t * 10)
    elif sid in ('safar', 'beech'):
        st['swim'] = 0.9
    elif sid == 'beech2':
        st['swim'] = 0.5
        st['mood'] = 'dumb' if t < T['l10'] else 'happy'
    elif sid == 'wapas':
        st['swim'] = 0.9 if t < T['leap'] else 0.3
        st['mood'] = 'happy' if t < T['leap'] else 'shock' if t < T['l11'] + 1.0 else 'dumb'
        st['raise_head'] = 0.0 if t < T['leap'] else 0.5
    else:
        st.update(mood='dumb', swim=0.6)
    return st


def patni_state(t):
    m = mouth('patni', t)
    mood = 'greedy' if t >= T['l5'] - 0.2 else 'happy'
    if speaking(5, t) and t > T['l5'] + wt(5, 'मुझे'):
        mood = 'shock' if m > 0.5 else 'greedy'
    return dict(mood=mood, mouth=m, blink=toon.blink_at(t, 1.3), raise_head=0.35 if speaking(5, t) else 0.15)


# ================================================================== camera
def blend(a, b, u):
    return tuple(a[i] + (b[i] - a[i]) * u for i in range(3))


def camera(s, t):
    lt, d = t - s['start'], s['end'] - s['start']
    u = ease(lt / d)
    sid = s['id']
    if sid == 'ped':
        return blend((1.0, 560, 1040), (1.04, 560, 1060), u)
    if sid == 'ped2':
        return blend((1.12, 640, 1200), (1.18, 660, 1220), u)
    if sid == 'raasta':
        return blend((1.0, 480, 980), (1.02, 600, 990), u)
    if sid == 'ghar':
        return blend((1.0, 500, 1000), (1.04, 520, 1010), u)
    if sid == 'ghar2':
        return blend((1.06, 600, 1130), (1.1, 620, 1140), u)
    if sid == 'safar':
        return blend((1.0, 520, 980), (1.02, 640, 990), u)
    if sid == 'beech':
        return blend((0.9, 560, 1000), (0.95, 560, 1020), u)
    if sid in ('jhatka', 'gulp'):
        return 1.0, 540, 960
    if sid == 'beech2':                                # nearer: the two of them fill the picture
        return blend((1.6, 640, 1300), (1.66, 650, 1310), u)
    if sid == 'wapas':
        return blend((1.0, 560, 1060), (1.06, 580, 1080), u)
    return blend((1.0, 560, 1000), (1.05, 560, 1020), u)


def scr(c, x, y):
    return ((x - c.cx) * c.z + c.w / 2, (y - c.cy) * c.z + c.h / 2)


# ================================================================== a frame
def leap_pos(t):
    """The monkey's leap from the crocodile's back up onto the branch."""
    u = max(0.0, min(1.0, (t - T['leap']) / (T['land'] - T['leap'])))
    cx = croc_tree_x(t)
    x0, y0 = cx - 20 * 0.85, WL + 60 - 190 * 0.85
    x1, y1 = BRANCH
    return x0 + (x1 - x0) * ease(u), y0 + (y1 - y0) * u - 280 * math.sin(math.pi * u), u


def scene(t):
    s = shot_at(t)
    sid = s['id']
    c = toon.Canvas(W, H, free=True)
    c.cam(*camera(s, t))
    night_k, glows = 0.0, []
    if sid in ('ped', 'ped2', 'wapas', 'raat'):
        nadi_kinara(c, t, night=sid == 'raat')
        cx = croc_tree_x(t)
        ms, cs = monkey_state(t), magar_state(t)
        ci = an.croc(c, cx, WL + 60, 0.85, t=t, mouth=cs['mouth'], mood=cs['mood'], blink=cs['blink'], swim=cs['swim'],
                     raise_head=cs['raise_head'], look=cs['look'])
        water_front(c, -600, 1700, WL - 6 + 0.0, t, color='#5fb2d8' if sid != 'raat' else '#2c4e78', a=0.5)
        if sid == 'wapas' and t < T['land']:
            mx, my, u = leap_pos(t)
            an.monkey(c, mx, my, 0.85, t=t, mood='happy' if t >= T['leap'] else 'sly', jump=math.sin(math.pi * u) if t >= T['leap'] else 0.0,
                      arm=0.9 if t >= T['leap'] else 0.0, wave=0.9 if t >= T['leap'] else 0.0, flip=False, mouth=ms['mouth'])
        else:
            mo = an.monkey(c, *BRANCH, 0.85, t=t, mood=ms['mood'], mouth=ms['mouth'], arm=ms['arm'], wave=ms['wave'], hold=ms['hold'],
                           look=ms['look'], blink=toon.blink_at(t, 0.9))
        ja = jamun_arc(t) if sid == 'ped' else None
        if ja:
            c.oval(ja[0], ja[1], 16, 19, '#3c1f4f', 3)
        if sid == 'raat':
            night_k = 1.0
            glows = [(*scr(c, 860, 560), 520, (0.35, 0.4, 0.55), 0.5)]
    elif sid == 'raasta':
        raasta(c, t)
        cs = magar_state(t)
        u = ease((t - T['ghar']) / (T['l5'] - 0.3 - T['ghar']))
        ci = an.croc(c, -100 + 900 * u, WL + 70, 0.78, t=t, mouth=0.0, mood='happy', blink=cs['blink'], swim=0.9)
        water_front(c, -600, 1700, WL - 6, t, color='#6aaed0', a=0.5)
        sx, sy = ci['snout']
        for k in range(3):
            c.oval(sx - 40 - k * 26, sy - 46 - (k % 2) * 14, 14, 17, '#3c1f4f', 2.5)
    elif sid in ('ghar', 'ghar2'):
        magar_ghar(c, t)
        cs, ps = magar_state(t), patni_state(t)
        u = ease((t - T['l5'] + 0.3) / 0.9)
        hx = -260 + 200 * u
        pi_ = an.croc(c, 1020, 1400, 0.7, t=t, flip=True, lady=True, legs=True, mouth=ps['mouth'], mood=ps['mood'], blink=ps['blink'],
                      raise_head=ps['raise_head'])
        ci = an.croc(c, hx, WL + 70, 0.78, t=t, mouth=cs['mouth'], mood=cs['mood'], blink=cs['blink'], swim=cs['swim'], gulp=cs['gulp'])
        water_front(c, -600, 600, WL - 6, t, a=0.5)
        if t < T['l5'] + 0.6:                          # the jamuns he carries home on his snout
            sx, sy = ci['snout']
            for k in range(3):
                c.oval(sx - 40 - k * 26, sy - 46 - (k % 2) * 14, 14, 17, '#3c1f4f', 2.5)
    elif sid == 'gulp':                                # "Dil?!": the crocodile gulps, on a blue burst
        c.vgrad(0, 1920, '#7fd3f7', '#3a8fd1')
        cx_, cy_ = 560, 900
        for k in range(18):
            a0 = k * 2 * math.pi / 18 - 0.25 * (t - s['start'])
            c.poly([(cx_, cy_), (cx_ + 1600 * math.cos(a0), cy_ + 1600 * math.sin(a0)),
                    (cx_ + 1600 * math.cos(a0 + 0.17), cy_ + 1600 * math.sin(a0 + 0.17))], '#a8e2fb' if k % 2 else '#5fb8ea', 0)
        life.motes(c, t, n=10, box=(100, 300, 980, 1500), seed=4, color='#e6f7ff')
        life.leaves(c, t, n=4, box=(0, 200, 1080, 1600), seed=8, wind=80)
        cs = magar_state(t)
        u = ease_out(min(1.0, (t - s['start']) / 0.25))
        an.croc(c, 100, 1300, 1.25 + 0.1 * u, t=t, mood='nervous', mouth=cs['mouth'], gulp=0.6 + 0.4 * math.sin(t * 10), raise_head=0.4,
                blink=toon.blink_at(t, 0.2), look=0.0)
    elif sid == 'jhatka':                              # the shock: his face on a yellow burst
        c.vgrad(0, 1920, '#ffd23f', '#ff9f1c')
        cx_, cy_ = 540, 980
        for k in range(18):
            a0 = k * 2 * math.pi / 18 + 0.25 * (t - s['start'])
            c.poly([(cx_, cy_), (cx_ + 1600 * math.cos(a0), cy_ + 1600 * math.sin(a0)),
                    (cx_ + 1600 * math.cos(a0 + 0.17), cy_ + 1600 * math.sin(a0 + 0.17))], '#ffe680' if k % 2 else '#ffc233', 0)
        life.motes(c, t, n=10, box=(100, 300, 980, 1500), seed=9, color='#fff7cc')
        life.leaves(c, t, n=4, box=(0, 200, 1080, 1600), seed=5, wind=80)
        u = ease_out(min(1.0, (t - s['start']) / 0.25))
        an.monkey(c, 560, 1420, 1.3 + 0.2 * u, t=t, mood='shock', mouth=max(0.6, mouth('bandar', t)), flip=True, wave=0.0, arm=0.0,
                  lean=4 * math.sin(t * 30) * (1 - u))
    else:                                              # safar, beech, beech2: the monkey rides on his back
        (safar if sid == 'safar' else beech_nadi)(c, t)
        cs, ms = magar_state(t), monkey_state(t)
        if sid == 'safar':
            u = ease((t - T['safar']) / (T['beech'] - T['safar']))
            cx = 260 + 520 * u
        else:
            cx = 520 + 18 * math.sin(t * 0.7)
        cy = WL + 70
        ci = an.croc(c, cx, cy, 0.8, t=t, mouth=cs['mouth'], mood=cs['mood'], blink=cs['blink'], swim=cs['swim'], look=cs['look'])
        bx, by = ci['back']
        water_front(c, -600, 1700, WL - 4, t, color='#55a9d2', a=0.5)
        an.monkey(c, bx - 30, by + 18, 0.72, t=t, mood=ms['mood'], mouth=ms['mouth'], arm=ms['arm'], wave=ms['wave'], look=ms['look'],
                  blink=toon.blink_at(t, 0.9), flip=sid == 'beech2' and False, lean=-6 if sid == 'beech2' and t < T['calm'] else 0)
        if sid == 'beech2' and t < T['calm'] and False:
            for k in range(3):                         # shock lines around his head
                a = -1.2 + k * 0.5
                hx_, hy_ = bx - 30, by - 330 * 0.72
                c.stroke([(hx_ + 120 * math.cos(a), hy_ + 120 * math.sin(a)), (hx_ + 160 * math.cos(a), hy_ + 160 * math.sin(a))], 5)
    img = c.out()
    if night_k > 0:
        img = toon.night(img, night_k, tint=(0.5, 0.58, 0.9), vignette=0.5, glows=glows)
        o = life.over(img)
        life.fireflies(o, t, n=12, box=(0, 900, 1080, 1500), seed=6)
        img = o.out()
    return img, s


# ================================================================== text and the final frame
class Composer:
    def __init__(self):
        self.badge = pill('BEDTIME KAHANI  ·  PANCHATANTRA', font(POP_B, 34), fill=(36, 112, 84, 235))
        self.hook1 = plain('MAGARMACHH NE BANDAR KA', font(ANTON, 84), fg=(255, 255, 255, 255), stroke=8)
        self.hook2 = plain('DIL KYUN MAANGA?', font(ANTON, 128), fg=YELLOW + (255,), stroke=10)
        self.seekh = plain('SEEKH', font(ANTON, 150), fg=YELLOW + (255,), stroke=10)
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
        a = min(1.0, max(0.0, (T['near'] - 0.2 - t) / 0.35))          # the hook, from the very first frame
        if a > 0:
            pop = 1 + 0.10 * math.exp(-t / 0.15) * math.cos(t * 20)
            h2 = cv2.resize(self.hook2, None, fx=pop, fy=pop, interpolation=cv2.INTER_LINEAR)
            blit(out, self.hook1, W // 2 - self.hook1.shape[1] // 2, 220 - self.hook1.shape[0] // 2, a)
            blit(out, h2, W // 2 - h2.shape[1] // 2, 345 - h2.shape[0] // 2, a)
        if t >= T['l12'] - 0.2:
            u = t - (T['l12'] - 0.2)
            sc = 0.5 + 0.5 * ease_out(min(1.0, u / 0.25))
            im = cv2.resize(self.seekh, None, fx=sc, fy=sc, interpolation=cv2.INTER_LINEAR)
            blit(out, im, W // 2 - im.shape[1] // 2, 330 - im.shape[0] // 2, min(1.0, u / 0.15))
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
    for s in SHOTS[1:]:
        put(sfx.whoosh(0.3), s['start'] - 0.08, 0.18)
    put(sfx.whoosh(0.5), T['throw'], 0.3)             # the throw, the catch
    put(sfx.plop(), T['catch'], 0.6)
    for k in range(5):                                # munching
        put(sfx.click(), T['catch'] + 0.15 + k * 0.18, 0.25)
    put(sfx.sting(), T['l9'] - 0.05, 0.16)            # the secret is out
    put(sfx.whoosh(0.6), T['leap'], 0.45)             # the leap
    put(sfx.plop(), T['land'], 0.5)
    put(sfx.crickets(TOTAL - T['raat']), T['raat'], 0.2)
    # the tune: soft and warm all through
    tn = sfx.tune(TOTAL + 1, 'lofi', seed=415)
    m = min(n, tn.shape[1])
    ts = np.arange(m) / SR
    fade = np.clip(ts / 0.6, 0, 1) * np.clip((TOTAL - ts) / 0.8, 0, 1)
    duck = (1 - 0.4 * np.clip(env[:m], 0, 1))
    out[:, :m] += tn[:, :m] * 0.16 * duck * fade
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
        final = out / 'Bandar_aur_Magarmachh.mp4'
        tmp = out / 'final.part.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(vid), '-i', str(HERE / 'mix.wav'), '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                        '-shortest', '-movflags', '+faststart', str(tmp)], check=True)
        os.replace(tmp, final)
        print('done', final, round(TOTAL, 2))


if __name__ == '__main__':
    main(sys.argv[1:])
