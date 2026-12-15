"""'Bandar aur Magarmachh' (Panchatantra, Book 4): the first "Bedtime Kahani" (MORAL_RUN.md). Long version, about
2 minutes (owner, 15 Dec 2026: "ye video long honi chahiye thi", "atleast 1.5 min or 2 min"; Mon-Fri stories 2-3 min
from now on). New engine, animals from anim/cast/animals.py, Naani narrates off screen.
A clever monkey on a jamun tree by the river feeds a hungry crocodile; they become friends; the crocodile's greedy
wife wants the monkey's "sweet heart" and sulks until he agrees; he invites the monkey home on his back and blurts it
out mid-river; the monkey keeps calm ("my heart? I left it on the tree!"), they swim back, he leaps up the tree and ends
the friendship. Seekh: musibat mein ghabrao mat, thande dimaag se kaam lo; aur dost soch-samajh kar chuno.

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
from gn.rigs import ease, ease_out  # noqa: E402
from cast import animals as an  # noqa: E402

LINES = json.loads((HERE / 'voice' / 'lines.json').read_text())
WHO = ['narrator', 'bandar', 'narrator', 'magar', 'bandar', 'magar', 'narrator', 'bandar', 'magar', 'narrator', 'patni', 'magar',
       'patni', 'magar', 'patni', 'magar', 'narrator', 'magar', 'bandar', 'narrator', 'bandar', 'magar', 'bandar', 'magar', 'bandar',
       'magar', 'narrator']
END_BIG, END_SUB = os.environ.get('END_BIG', 'NAYI KAHANI'), os.environ.get('END_SUB', 'KAL SHAAM 6 BAJE')
YELLOW = (255, 214, 10)
WL = 1430.0                       # the waterline in the river scenes
BRANCH = (520.0, 1010.0)          # where the monkey sits on the jamun branch
CROC_TREE = (470.0, WL + 60)      # the crocodile under the tree
PURPLE = ('#8a5bb8', '#6a3f96', '#d9c2ef')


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
    T = {}
    cuts = []
    t = 0.0

    def shot(sid, place, at=None):
        cuts.append((sid, t if at is None else at, place))

    def line(n, before=0.3):
        nonlocal t
        t += before
        T[f'l{n}'] = t
        t += L(n)['dur']

    shot('ped', 'nadi-kinara')
    line(1, 0.35)
    t += 0.15
    shot('ped2', 'nadi-kinara')
    line(2, 0.2)
    t += 0.3
    shot('aagman', 'nadi-dhaara')                    # a tired crocodile swims up
    T['aagman'] = t
    line(3, 0.5)
    t += 0.15
    shot('aagman2', 'nadi-dhaara')
    line(4, 0.2)
    t += 0.3
    shot('dosti', 'nadi-kinara')                     # the first jamuns
    T['dosti'] = t
    line(5, 0.35)
    T['throw'] = T['l5'] + wt(5, 'लो') - 0.1
    T['catch'] = T['throw'] + 0.9
    t = max(t, T['catch'] + 0.25)
    line(6, 0.3)
    t += 0.35
    shot('shaam', 'kinara-shaam')                    # friends: days go by, evenings of laughter
    T['shaam'] = t
    line(7, 0.4)
    t += 0.15
    shot('shaam2', 'kinara-shaam')
    line(8, 0.2)
    t += 0.25
    shot('jamuni', 'jamuni')                         # "the first purple crocodile in the world!"
    T['jamuni'] = t
    line(9, 0.15)
    t += 0.45
    shot('raasta', 'nadi-raasta')
    T['raasta'] = t
    line(10, 0.35)
    t += 0.3
    shot('ghar', 'magar-ghar')
    T['ghar'] = t
    line(11, 0.4)
    line(12, 0.3)
    t += 0.15
    shot('lalach', 'lalach')                         # the greedy wife dreams of a "sweet heart"
    T['lalach'] = t
    line(13, 0.15)
    t += 0.2
    shot('gulp', 'ghabrahat')                        # "Dil?!"
    T['gulp'] = t
    line(14, 0.15)
    t += 0.25
    shot('naraz', 'naraz')                           # the wife sulks
    T['naraz'] = t
    line(15, 0.15)
    t += 0.25
    shot('ghar3', 'magar-ghar')
    T['ghar3'] = t
    line(16, 0.2)
    t += 0.4
    shot('agla', 'kinara-subah')                     # next morning under the tree
    T['agla'] = t
    line(17, 0.35)
    t += 0.15
    shot('agla2', 'kinara-subah')
    line(18, 0.2)
    T['hop'] = t + 0.15                              # the monkey jumps down onto his back
    line(19, 0.2)
    T['land_back'] = T['hop'] + 0.7
    t = max(t, T['land_back'] + 0.2)
    shot('safar', 'safar')
    T['safar'] = t
    line(20, 0.35)
    t += 0.15
    shot('safar2', 'safar')
    line(21, 0.2)
    t += 0.2
    shot('beech', 'beech-nadi')
    T['beech'] = t
    line(22, 0.35)
    t += 0.35
    shot('jhatka', 'jhatka')
    T['jhatka'] = t
    line(23, 0.15)
    T['calm'] = T['l23'] + wt(23, 'मेरा') - 0.15
    shot('beech2', 'beech-nadi', at=T['l23'] + 1.3)
    line(24, 0.3)
    t += 0.25
    shot('wapas', 'nadi-kinara')
    T['wapas'] = t
    T['leap'] = t + 0.9
    T['land'] = T['leap'] + 0.75
    t = T['land']
    line(25, 0.3)
    t += 0.2
    shot('wapas2', 'nadi-kinara')
    line(26, 0.2)
    t += 0.45
    shot('raat', 'raat-kinara')
    T['raat'] = t
    line(27, 0.5)
    shot('chand', 'chand', at=T['l27'] + 4.4)        # a big moon over the sleeping jamun tree
    T['card'] = t + 0.9
    T['end'] = T['card'] + EndText.LEN
    cuts.sort(key=lambda c: c[1])
    shots = [dict(id=a, start=s, end=(cuts[i + 1][1] if i + 1 < len(cuts) else T['end']), place=p,
                  base=a[:-1] if a.endswith('2') and a != 'beech2' else a) for i, (a, s, p) in enumerate(cuts)]
    lines = [dict(n=n, who=WHO[n - 1], start=T[f'l{n}'], **L(n)) for n in range(1, len(LINES) + 1)]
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


def croc_tree_x(t):
    """Under the tree: he drifts a little; at 'dosti' he is already there; on the way back (wapas) he swims in."""
    sid = shot_at(t)['base']
    if sid == 'wapas':
        u = ease((t - T['wapas']) / 0.9)
        return -150 + (CROC_TREE[0] + 40 + 150) * u
    if sid == 'agla':
        u = ease((t - T['agla']) / 1.6)
        return -200 + (CROC_TREE[0] + 200) * u + 14 * math.sin(t * 0.8) * u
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


def nadi_kinara(c, t, night=False, warm=0.0):
    """The riverbank with the jamun tree: sky, the far bank, the near bank under the tree, the river.
    warm 0..1 turns it to a golden evening (the friendship montage)."""
    if night:
        with c.far(0.3):
            c.vgrad(0, 1300, '#13204a', '#2c3e70')
            life.stars(c, t, n=40, box=(0, 0, 1080, 900), seed=5)
            life.moon(c, 860, 560, r=80, t=t)
    else:
        sky_day(c, t, warm=warm)
    with c.far(0.6):
        c.poly([(-400, 1150), (1500, 1150), (1500, 1330), (-400, 1330)], '#8cc05a' if not night else '#30503a', 3)
        for k in range(5):
            life.tree(c, -200 + k * 320, 1200, h=300, t=t, kind='round' if k % 2 else 'bush', seed=20 + k, wind=0.6,
                      leaf='#5a9a48' if not night else '#244a30')
    bank(c, t, 560, 1500, 1310, h=120, color='#9ccf62' if not night else '#3a5e3a')
    river(c, t, color=mixc('#5fb2d8', '#e0a070', 0.35 * warm) if not night else '#2c4e78')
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
    sky_day(c, t, warm=1.0)
    with c.far(0.55):
        c.poly([(-500, 1150), (1600, 1150), (1600, 1300), (-500, 1300)], '#b8a85a', 3)
        for k in range(5):
            life.tree(c, -150 + k * 300, 1230, h=420 if k % 2 else 340, t=t, kind='palm', seed=60 + k, wind=1.0)
    river(c, t, y0=1290, color='#d9976a')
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
    """The middle of the deep river: only water to the far, low banks under a grey, heavy sky (the moment of danger);
    a fish jumps, lotus pads drift."""
    with c.far(0.3):
        c.vgrad(0, 1300, '#6f8fa8', '#c3cfd8')
        life.clouds(c, t, y=300, n=4, speed=22, seed=6, scale=1.1)
        life.birds(c, t, n=3, y=700, speed=90, seed=8, size=0.7)
    with c.far(0.4):
        c.poly([(-600, 1080), (1700, 1080), (1700, 1130), (-600, 1130)], '#7aa85a', 2)
        for k in range(6):
            life.tree(c, -300 + k * 330, 1100, h=140, t=t, kind='bush', seed=50 + k, wind=0.5, leaf='#5a8a48')
    river(c, t, y0=1120, color='#2f7fa8')
    u = (t * 0.45) % 1.0                               # a fish jumping now and then
    if u < 0.35:
        v = u / 0.35
        fx, fy = 180 + 240 * v, 1330 - 220 * math.sin(math.pi * v)
        a = math.cos(math.pi * v) * 0.8
        c.blob([(fx - 40 * math.cos(a), fy + 40 * math.sin(a)), (fx, fy - 18), (fx + 40 * math.cos(a), fy - 40 * math.sin(a)), (fx, fy + 18)],
               '#f2a33a', 3, n=4)
    lotus(c, 900, 1500, t, 1.0)
    lotus(c, 140, 1700, t, 1.2)




def nadi_dhaara(c, t):
    """Down on the water: the river close, the far bank, the jamun tree's trunk and low branches at the right edge."""
    sky_day(c, t, warm=0.05)
    with c.far(0.5):
        c.poly([(-500, 1100), (1600, 1100), (1600, 1220), (-500, 1220)], '#86b85a', 3)
        for k in range(6):
            life.tree(c, -300 + k * 300, 1160, h=240 if k % 2 else 320, t=t, kind='round' if k % 2 else 'bush', seed=70 + k,
                      wind=0.6, leaf='#5a9a48')
    river(c, t, y0=1210, color='#5fb2d8')
    c.poly([(930, 0), (1130, 0), (1130, 1300), (930, 1300)], '#6b4a2e', 3.5)          # the jamun trunk, close
    for k, (lx, ly) in enumerate(((900, 260), (1010, 120), (860, 420))):
        c.oval(lx + 6 * math.sin(t * 1.2 + k), ly, 170, 110, '#3f8a3c' if k % 2 else '#4c9a45', 3)
    for k in range(8):
        c.oval(860 + (k * 47) % 200, 200 + (k * 83) % 300, 13, 16, '#3c1f4f', 2.5)
    reeds(c, 30, 1260, t, n=5, seed=14)
    lotus(c, 300, 1500, t, 1.0)
    lotus(c, 760, 1700, t, 0.9)
    life.butterflies(c, t, n=2, box=(100, 900, 900, 1200), seed=4)


def burst(c, t, t0, c1, c2, k1, k2, spin=0.25):
    """A spinning colour burst for the short reaction inserts."""
    c.vgrad(0, 1920, c1, c2)
    cx_, cy_ = 540, 960
    for k in range(18):
        a0 = k * 2 * math.pi / 18 + spin * (t - t0)
        c.poly([(cx_, cy_), (cx_ + 1600 * math.cos(a0), cy_ + 1600 * math.sin(a0)),
                (cx_ + 1600 * math.cos(a0 + 0.17), cy_ + 1600 * math.sin(a0 + 0.17))], k1 if k % 2 else k2, 0)
    life.motes(c, t, n=10, box=(100, 300, 980, 1500), seed=9, color='#ffffff')
    life.leaves(c, t, n=4, box=(0, 200, 1080, 1600), seed=5, wind=80)


# ================================================================== poses
def monkey_state(t):
    sid = shot_at(t)['base']
    m = mouth('bandar', t)
    st = dict(mood='happy', mouth=m, arm=0.0, wave=0.0, hold=None, look=0.6, lean=0.0, jump=0.0)
    if sid == 'ped':                                   # eating jamuns on his own
        k = (t % 2.2) / 2.2
        st.update(hold='jamun', arm=0.25 + 0.35 * math.sin(math.pi * min(1.0, k * 2.5)), look=0.2)
        if m < 0.05 and k > 0.5:
            st['mood'] = 'laugh'
    elif sid == 'dosti':
        if t < T['throw']:
            st.update(hold='jamun', arm=0.15 + 0.5 * ease((t - T['l5']) / 0.4) if t > T['l5'] else 0.15)
        elif t < T['throw'] + 0.4:
            st.update(arm=1.0)
        st['look'] = 0.8
        if T['catch'] < t < T['catch'] + 1.0:
            st['mood'] = 'laugh'
    elif sid == 'shaam':
        st['look'] = 0.8
        if speaking(8, t):
            st['arm'] = 0.6                            # pointing at his friend, teasing
        elif m < 0.05:
            st['mood'] = 'laugh' if (t * 0.7) % 1 < 0.5 else 'happy'
    elif sid == 'agla':
        if speaking(19, t, 0.1) or t >= T['l19']:
            st.update(mood='happy', wave=0.8)
        if t >= T['hop']:
            st['jump'] = math.sin(math.pi * min(1.0, (t - T['hop']) / (T['land_back'] - T['hop'])))
    elif sid == 'safar':
        if t >= T['l21'] - 0.1:
            st.update(mood='calm', look=-0.6 + 0.8 * math.sin(t * 2))          # looking around at all the water
    elif sid == 'beech':
        st.update(mood='calm', look=0.8)
    elif sid == 'beech2':
        st['mood'] = 'shock' if t < T['calm'] else 'sly'
        if t >= T['calm']:
            st['arm'] = 0.55                           # pointing back at the tree
    elif sid == 'wapas':
        if t >= T['l25']:
            past = t >= T['l25'] + wt(25, 'आज')
            st['mood'] = 'calm' if past else 'laugh'
            st['arm'] = 0.0 if past else 0.8
            if t >= T['l26']:
                st['mood'] = 'sly'
        else:
            st['mood'] = 'sly'
    elif sid == 'raat':
        st.update(mood='laugh', mouth=0.0)
    if m > 0.1 and st['mood'] == 'laugh':
        st['mood'] = 'happy'
    return st


def magar_state(t):
    sid = shot_at(t)['base']
    m = mouth('magar', t)
    st = dict(mood='happy', mouth=m, blink=toon.blink_at(t, 0.4), swim=0.2, gulp=0.0, raise_head=0.0, look=0.0)
    if sid in ('dosti', 'shaam', 'agla', 'safar', 'beech', 'beech2', 'wapas') and m > 0.02:
        st['look'] = -1.0                              # talking to the monkey above him or on his back
    if sid == 'aagman':
        st.update(mood='nervous' if t < T['l4'] else 'happy', swim=0.6, raise_head=0.15 + 0.45 * (t >= T['l4']))
    elif sid == 'dosti':
        if T['throw'] - 0.2 <= t < T['catch'] + 0.05:
            st['mouth'] = max(m, 0.9)
        if T['catch'] <= t < T['l6']:
            st['mouth'] = 0.25 * (1 + math.sin(t * 16))   # munching
            st['mood'] = 'greedy'
        st['raise_head'] = 0.3
    elif sid == 'shaam':
        st['raise_head'] = 0.3
        if m < 0.05 and not speaking(8, t):
            st['mouth'] = 0.35 + 0.3 * math.sin(t * 14)  # laughing together
    elif sid == 'raasta':
        st.update(swim=0.9, mouth=0.0)
    elif sid in ('ghar', 'ghar3'):
        st['swim'] = 0.15
        if speaking(13, t, 0.2):
            st['mood'] = 'dumb'
        if sid == 'ghar3':
            st['mood'] = 'nervous'
    elif sid == 'agla':
        st['swim'] = 0.8 if t < T['agla'] + 1.6 else 0.2
        st['raise_head'] = 0.3
        if t >= T['hop']:
            st['mood'] = 'nervous'
    elif sid in ('safar', 'beech'):
        st['swim'] = 0.9
    elif sid == 'beech2':
        st['swim'] = 0.5
        st['mood'] = 'dumb' if t < T['l24'] else 'happy'
    elif sid == 'wapas':
        st['swim'] = 0.9 if t < T['leap'] else 0.3
        st['mood'] = 'happy' if t < T['leap'] else 'shock' if t < T['l25'] + 1.0 else 'dumb'
        st['raise_head'] = 0.0 if t < T['leap'] else 0.5
        if t >= T['l26'] - 0.1:
            st.update(mood='nervous', raise_head=0.2)
    else:
        st.update(mood='dumb', swim=0.6)
    return st


def patni_state(t):
    m = mouth('patni', t)
    mood = 'greedy' if speaking(13, t, 0.3) or speaking(11, t) else 'happy'
    if speaking(13, t) and t > T['l13'] + wt(13, 'मुझे'):
        mood = 'shock' if m > 0.5 else 'greedy'
    if shot_at(t)['base'] in ('ghar3', 'lalach'):
        mood = 'greedy'
    return dict(mood=mood, mouth=m, blink=toon.blink_at(t, 1.3), raise_head=0.35 if m > 0.02 else 0.15)


# ================================================================== camera
def blend(a, b, u):
    return tuple(a[i] + (b[i] - a[i]) * u for i in range(3))


CAMS = {
    'ped': ((1.0, 560, 1040), (1.05, 560, 1060)),
    'ped2': ((1.35, 520, 820), (1.4, 520, 830)),
    'aagman2': ((1.3, 420, 1300), (1.35, 440, 1300)),
    'shaam2': ((1.15, 600, 1180), (1.2, 610, 1190)),
    'agla2': ((1.15, 600, 1180), (1.2, 610, 1190)),
    'safar2': ((1.35, 700, 1300), (1.4, 710, 1300)),
    'wapas2': ((1.25, 560, 1300), (1.3, 560, 1300)),
    'aagman': ((1.0, 540, 980), (1.04, 560, 1000)),
    'dosti': ((1.12, 640, 1200), (1.18, 660, 1220)),
    'shaam': ((1.0, 560, 1060), (1.06, 580, 1080)),
    'raasta': ((1.0, 480, 980), (1.02, 600, 990)),
    'ghar': ((1.0, 500, 1000), (1.06, 520, 1020)),
    'ghar3': ((1.08, 560, 1120), (1.12, 580, 1130)),
    'agla': ((1.0, 560, 1060), (1.04, 560, 1080)),
    'safar': ((1.0, 520, 980), (1.02, 640, 990)),
    'beech': ((0.9, 560, 1000), (0.96, 560, 1020)),
    'beech2': ((1.6, 640, 1300), (1.66, 650, 1310)),
    'wapas': ((1.0, 560, 1060), (1.06, 580, 1080)),
    'raat': ((1.0, 560, 1000), (1.05, 560, 1020)),
}


def camera(s, t):
    if s['id'] in ('jamuni', 'gulp', 'naraz', 'jhatka', 'lalach', 'chand'):
        return 1.0, 540, 960
    a, b = CAMS[s['id']]
    return blend(a, b, ease((t - s['start']) / (s['end'] - s['start'])))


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


def hop_pos(t, back):
    """The monkey's hop down from the branch onto the crocodile's back."""
    u = max(0.0, min(1.0, (t - T['hop']) / (T['land_back'] - T['hop'])))
    x0, y0 = BRANCH
    x1, y1 = back[0] - 30, back[1] + 18
    return x0 + (x1 - x0) * ease(u), y0 + (y1 - y0) * u - 220 * math.sin(math.pi * u), u


def tree_scene(c, t, sid):
    night = sid == 'raat'
    warm = {'shaam': 0.85, 'agla': 0.2}.get(sid, 0.0)
    nadi_kinara(c, t, night=night, warm=warm)
    cx = croc_tree_x(t)
    ms, cs = monkey_state(t), magar_state(t)
    ci = an.croc(c, cx, WL + 60, 0.85, t=t, mouth=cs['mouth'], mood=cs['mood'], blink=cs['blink'], swim=cs['swim'],
                 raise_head=cs['raise_head'], look=cs['look'])
    water = '#2c4e78' if night else mixc('#5fb2d8', '#e0a070', 0.35 * warm)
    water_front(c, -600, 1700, WL - 6, t, color=water, a=0.5)
    kw = dict(mood=ms['mood'], mouth=ms['mouth'], arm=ms['arm'], wave=ms['wave'], hold=ms['hold'], look=ms['look'],
              blink=toon.blink_at(t, 0.9))
    if sid == 'wapas' and t < T['land']:
        mx, my, u = leap_pos(t)
        an.monkey(c, mx, my, 0.85, t=t, mood='happy' if t >= T['leap'] else 'sly', jump=math.sin(math.pi * u) if t >= T['leap'] else 0.0,
                  arm=0.9 if t >= T['leap'] else 0.0, wave=0.9 if t >= T['leap'] else 0.0, mouth=ms['mouth'])
    elif sid == 'agla' and t >= T['hop']:
        mx, my, u = hop_pos(t, ci['back'])
        s_ = 0.85 + (0.72 - 0.85) * u
        an.monkey(c, mx, my, s_, t=t, mood='happy', mouth=ms['mouth'], wave=0.8, jump=math.sin(math.pi * u), look=0.6)
    else:
        an.monkey(c, *BRANCH, 0.85, t=t, **kw)
    ja = jamun_arc(t) if sid == 'dosti' else None
    if ja:
        c.oval(ja[0], ja[1], 16, 19, '#3c1f4f', 3)
    if sid == 'shaam':                                 # the days going by: jamuns raining down now and then
        for k in range(3):
            u = ((t - T['shaam']) * 0.6 + k / 3) % 1.0
            c.oval(BRANCH[0] + 60 + 260 * u, BRANCH[1] - 240 + 420 * u * u, 13, 16, '#3c1f4f', 2.5)
    return ci


def scene(t):
    s = shot_at(t)
    sid = s['base']
    c = toon.Canvas(W, H, free=True)
    c.cam(*camera(s, t))
    night_k, glows = 0.0, []
    if sid in ('ped', 'dosti', 'shaam', 'agla', 'wapas', 'raat'):
        tree_scene(c, t, sid)
        if sid == 'raat':
            night_k = 1.0
            glows = [(*scr(c, 860, 560), 520, (0.35, 0.4, 0.55), 0.5)]
    elif sid == 'chand':                               # the big moon, the jamun branch and the monkey asleep on it
        c.vgrad(0, 1920, '#0f1838', '#26386a')
        life.stars(c, t, n=50, box=(0, 0, 1080, 1700), seed=9)
        life.moon(c, 560, 760, r=330, t=t)
        sw = 8 * math.sin(t * 0.8)
        c.tube([(1300, 1250 + sw), (900, 1190 + sw), (520, 1260 + sw), (200, 1330 + sw)], 70, '#2b2030', 3.5)
        for k, (lx, ly) in enumerate(((1000, 1120), (760, 1140), (320, 1250), (1120, 1290))):
            c.oval(lx, ly + sw, 160, 100, '#1d3a2a' if k % 2 else '#24472f', 3)
        for k in range(10):
            c.oval(280 + (k * 97) % 800, 1100 + (k * 61) % 200 + sw, 14, 17, '#3c1f4f', 2.5)
        an.monkey(c, 600, 1225 + sw, 0.9, t=t, mood='laugh', blink=1.0, mouth=0.0, tail=0.4, bob=2 * math.sin(t * 1.6))
        for k in range(3):                             # z z z
            v = ((t * 0.5) + k / 3) % 1.0
            c.oval(700 + 90 * v + 20 * k, 880 - 160 * v, 12 + 10 * v, 12 + 10 * v, '#e8ecff', 2)
        night_k = 0.6
        glows = [(*scr(c, 560, 760), 700, (0.45, 0.45, 0.55), 0.6)]
    elif sid == 'aagman':                              # the hungry crocodile swims up to the tree
        nadi_dhaara(c, t)
        cs = magar_state(t)
        u = ease((t - T['aagman']) / max(0.5, T['l4'] - T['aagman']))
        an.croc(c, -380 + 640 * u, WL + 90, 0.8, t=t, mouth=cs['mouth'], mood=cs['mood'], blink=cs['blink'], swim=cs['swim'],
                raise_head=cs['raise_head'])
        water_front(c, -600, 1700, WL + 24, t, a=0.5)
    elif sid == 'jamuni':                              # "the world's first purple crocodile!"
        burst(c, t, s['start'], '#e3c8ff', '#a07ad6', '#f1e2ff', '#c4a3ee')
        u = ease_out(min(1.0, (t - s['start']) / 0.3))
        cs = magar_state(t)
        an.croc(c, 180, 1250, 1.05 + 0.12 * u, t=t, mouth=max(cs['mouth'], 0.3 + 0.3 * math.sin(t * 12)), mood='happy', legs=True,
                raise_head=0.6, colors=PURPLE)
        for k in range(6):                             # sparkles around the purple hero
            a = k * 1.05 + t * 1.5
            c.oval(560 + 380 * math.cos(a), 900 + 300 * math.sin(a), 10, 10, '#fff7cc', 2)
    elif sid == 'raasta':
        raasta(c, t)
        u = ease((t - T['raasta']) / (T['ghar'] - T['raasta']))
        ci = an.croc(c, -100 + 900 * u, WL + 70, 0.78, t=t, mouth=0.0, mood='happy', blink=toon.blink_at(t, 0.4), swim=0.9)
        water_front(c, -600, 1700, WL - 6, t, color='#d9976a', a=0.5)
        sx, sy = ci['snout']
        for k in range(3):
            c.oval(sx - 40 - k * 26, sy - 46 - (k % 2) * 14, 14, 17, '#3c1f4f', 2.5)
        night_k = 0.55                                 # dusk: he heads home as the day ends
        glows = [(*scr(c, 880, 300), 600, (0.6, 0.35, 0.15), 0.6)]
    elif sid in ('ghar', 'ghar3'):
        magar_ghar(c, t)
        cs, ps = magar_state(t), patni_state(t)
        u = ease((t - T['ghar']) / 0.9) if sid == 'ghar' else 1.0
        hx = -260 + 200 * u
        an.croc(c, 1020, 1400, 0.7, t=t, flip=True, lady=True, legs=True, mouth=ps['mouth'], mood=ps['mood'], blink=ps['blink'],
                raise_head=ps['raise_head'])
        ci = an.croc(c, hx, WL + 70, 0.78, t=t, mouth=cs['mouth'], mood=cs['mood'], blink=cs['blink'], swim=cs['swim'], gulp=cs['gulp'])
        water_front(c, -600, 600, WL - 6, t, a=0.5)
        if sid == 'ghar' and t < T['l11'] + 0.8:      # the jamuns he brought home
            sx, sy = ci['snout']
            for k in range(3):
                c.oval(sx - 40 - k * 26, sy - 46 - (k % 2) * 14, 14, 17, '#3c1f4f', 2.5)
    elif sid == 'lalach':                              # the greedy wife and the "sweet heart" she dreams of
        burst(c, t, s['start'], '#ffc9a8', '#f07a5a', '#ffe0cc', '#f8a88a')
        ps = patni_state(t)
        u = ease_out(min(1.0, (t - s['start']) / 0.3))
        an.croc(c, 1000, 1450, 1.0 + 0.08 * u, t=t, flip=True, lady=True, legs=True, mouth=ps['mouth'], mood='greedy',
                blink=ps['blink'], raise_head=0.5)
        if t > T['l13'] + wt(13, 'उसका') - 0.2:       # a candy-pink heart with sparkles in a thought cloud
            v = ease_out(min(1.0, (t - T['l13'] - wt(13, 'उसका') + 0.2) / 0.3))
            for k, (bx_, by_, r_) in enumerate(((610, 1120, 26), (520, 1010, 38), (420, 880, 150))):
                c.oval(bx_, by_, r_ * v, r_ * 0.8 * v, '#ffffff', 3)
            hx_, hy_, hs = 420, 880, 1.0 * v * (1 + 0.06 * math.sin(t * 8))
            c.blob([(hx_, hy_ + 70 * hs), (hx_ - 90 * hs, hy_ - 10 * hs), (hx_ - 60 * hs, hy_ - 70 * hs), (hx_, hy_ - 40 * hs),
                    (hx_ + 60 * hs, hy_ - 70 * hs), (hx_ + 90 * hs, hy_ - 10 * hs)], '#ff6f9f', 3, n=6)
            c.oval(hx_ - 40 * hs, hy_ - 40 * hs, 14 * hs, 9 * hs, '#ffd1e3', 0)
            for k in range(4):
                a_ = k * 1.57 + t * 2
                c.oval(hx_ + 120 * math.cos(a_), hy_ + 100 * math.sin(a_), 8, 8, '#fff7cc', 2)
    elif sid == 'gulp':                                # "Dil?!": the crocodile gulps, on a blue burst
        burst(c, t, s['start'], '#7fd3f7', '#3a8fd1', '#a8e2fb', '#5fb8ea', spin=-0.25)
        cs = magar_state(t)
        u = ease_out(min(1.0, (t - s['start']) / 0.25))
        an.croc(c, 100, 1300, 1.25 + 0.1 * u, t=t, mood='nervous', mouth=cs['mouth'], gulp=0.6 + 0.4 * math.sin(t * 10), raise_head=0.4,
                blink=toon.blink_at(t, 0.2))
    elif sid == 'naraz':                               # the wife sulks: nose up, eyes shut, turned away
        burst(c, t, s['start'], '#ffd1e3', '#f08bb4', '#ffe3ef', '#f7a8c8')
        ps = patni_state(t)
        u = ease_out(min(1.0, (t - s['start']) / 0.3))
        shut = 1.0 if (t - s['start']) % 2.4 < 1.9 else 0.0
        an.croc(c, 1080, 1500, 1.25 + 0.1 * u, t=t, flip=True, lady=True, legs=True, mouth=ps['mouth'], mood='happy', blink=shut,
                raise_head=0.9)
        if t - s['start'] > 0.4:                       # a little "hmph" puff
            v = ((t - s['start']) * 1.2) % 1.0
            c.oval(300 - 120 * v, 760 - 80 * v, 30 + 30 * v, 22 + 20 * v, '#ffffff', 2)
    elif sid == 'jhatka':                              # the shock: his face on a yellow burst
        burst(c, t, s['start'], '#ffd23f', '#ff9f1c', '#ffe680', '#ffc233')
        u = ease_out(min(1.0, (t - s['start']) / 0.25))
        an.monkey(c, 560, 1420, 1.3 + 0.2 * u, t=t, mood='shock', mouth=max(0.6, mouth('bandar', t)), flip=True,
                  lean=4 * math.sin(t * 30) * (1 - u))
    else:                                              # safar, beech, beech2: the monkey rides on his back
        (safar if sid == 'safar' else beech_nadi)(c, t)
        cs, ms = magar_state(t), monkey_state(t)
        if sid == 'safar':
            u = ease((t - T['safar']) / (T['beech'] - T['safar']))
            cx = 260 + 520 * u
        else:
            cx = 520 + 18 * math.sin(t * 0.7)
        ci = an.croc(c, cx, WL + 70, 0.8, t=t, mouth=cs['mouth'], mood=cs['mood'], blink=cs['blink'], swim=cs['swim'], look=cs['look'])
        bx, by = ci['back']
        water_front(c, -600, 1700, WL - 4, t, color='#55a9d2' if sid == 'safar' else '#2f7fa8', a=0.5)
        an.monkey(c, bx - 30, by + 18, 0.72, t=t, mood=ms['mood'], mouth=ms['mouth'], arm=ms['arm'], wave=ms['wave'], look=ms['look'],
                  blink=toon.blink_at(t, 0.9))
    img = c.out()
    if night_k > 0 and sid == 'raasta':
        img = toon.night(img, night_k, tint=(0.95, 0.62, 0.55), vignette=0.45, glows=glows)
    elif night_k > 0:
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
        a = min(1.0, max(0.0, (T['aagman'] - 0.2 - t) / 0.35))        # the hook, from the very first frame
        if a > 0:
            pop = 1 + 0.10 * math.exp(-t / 0.15) * math.cos(t * 20)
            h2 = cv2.resize(self.hook2, None, fx=pop, fy=pop, interpolation=cv2.INTER_LINEAR)
            blit(out, self.hook1, W // 2 - self.hook1.shape[1] // 2, 220 - self.hook1.shape[0] // 2, a)
            blit(out, h2, W // 2 - h2.shape[1] // 2, 345 - h2.shape[0] // 2, a)
        if t >= T['l27'] - 0.2:
            u = t - (T['l27'] - 0.2)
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
    put(sfx.sting(), T['jamuni'] - 0.05, 0.12)        # the purple daydream
    put(sfx.sting(), T['gulp'] - 0.05, 0.12)          # "Dil?!"
    put(sfx.sting(), T['lalach'] - 0.05, 0.1)         # the greedy dream
    put(sfx.whoosh(0.5), T['hop'], 0.35)              # the hop onto his back
    put(sfx.plop(), T['land_back'], 0.45)
    put(sfx.sting(), T['jhatka'] - 0.05, 0.16)        # the secret is out
    put(sfx.whoosh(0.6), T['leap'], 0.45)             # the leap back up the tree
    put(sfx.plop(), T['land'], 0.5)
    put(sfx.crickets(TOTAL - T['raat']), T['raat'], 0.2)
    tn = sfx.tune(TOTAL + 1, 'lofi', seed=415)        # the tune: soft and warm all through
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
        final = out / 'Bandar_aur_Magarmachh.mp4'
        tmp = out / 'final.part.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(vid), '-i', str(HERE / 'mix.wav'), '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                        '-shortest', '-movflags', '+faststart', str(tmp)], check=True)
        os.replace(tmp, final)
        print('done', final, round(TOTAL, 2))


if __name__ == '__main__':
    main(sys.argv[1:])
