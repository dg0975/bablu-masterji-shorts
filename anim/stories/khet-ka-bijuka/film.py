"""'Khet ka bijuka': a 30 s one-off horror story in the flat cartoon look (anim/gn/toon.py), made as a demo of the
engine. Not a running series: no story plan, no log row, not posted unless the owner says so.

    python3 film.py plan            # print the timeline
    python3 film.py stills 3.2,9.5  # check frames
    python3 film.py video           # draw, mix, mux -> out/

Story: an old scarecrow (bijuka) with a painted clay-pot head stands in the far corner of a wheat field. One night
Mohan walks the field with a lantern. The scarecrow is suddenly standing beside the path. His lantern dies; the
pole is bare. A whisper behind him. Next morning the scarecrow is back in its corner, holding Mohan's lantern.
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
from build import (font, layout_words, render_text_block, blit, pill, plain, write_wav, smooth,  # noqa: E402
                   KALAM, POP_B, POP_M, RED, W, H, FPS, SR)
from gn import toon  # noqa: E402
from gn.toon import mixc  # noqa: E402
from gn.rigs import track, ease, ease_out  # noqa: E402

LINES = json.loads((HERE / 'voice' / 'lines.json').read_text())
WHO = ['narrator', 'narrator', 'mohan', 'bijuka', 'narrator']
# Mohan: a stocky young farmer: round face, orange pagdi, thick moustache, off-white kurta and dhoti, green gamchha
MOHAN = toon.Villager(skin='#a8704a', kurta='#e6dfcb', lower='#d8d0bb', lower_kind='dhoti', hair='#1c1512', turban='#d9822b',
                      moustache='#1c1512', scarf='#2e7d6e', sleeves='half', face='round', eye=0.82)
DARK = (0.19, 0.25, 0.48)
WARM = (1.0, 0.86, 0.55)
F, HOR, CAMH = 1150.0, 800.0, 1.55
CORNER = (-3.0, 9.5)               # where the scarecrow stands (x, z in metres)
BESIDE = (1.15, 4.6)               # where Mohan finds it: right beside the path


def L(n):
    return LINES[n - 1]


def read_wav(path):
    o = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'],
                       capture_output=True, check=True).stdout
    return np.frombuffer(o, np.int16).astype(np.float64) / 32768


def pt(x, y, z):
    return (540 + x * F / z, HOR + (CAMH - y) * F / z)


# ================================================================== timeline
def plan():
    T = dict(l1=1.0)
    T['enter'] = 1.6                                   # Mohan appears far down the path with his lantern
    T['walk'] = T['l1'] + L(1)['dur'] + 0.35           # closer on him, walking
    T['l2'] = T['walk'] + 0.3
    T['glance'] = T['l2'] + L(2)['dur'] - 0.2          # he glances to the side and stops
    T['pov'] = T['glance'] + 0.75                      # what he sees: the scarecrow right beside the path
    T['cu'] = T['pov'] + 1.7                           # close on Mohan, lantern raised
    T['l3'] = T['cu'] + 0.35
    T['dies'] = T['l3'] + L(3)['dur'] + 0.55           # the lantern goes out
    T['empty'] = T['dies'] + 0.45                      # the pole is bare
    T['step'] = T['empty'] + 0.95                      # a crunch of straw behind him
    T['back'] = T['empty'] + 1.45                       # close on Mohan in the moonlight
    T['l4'] = T['back'] + 0.7
    T['jump'] = T['l4'] + L(4)['dur'] + 0.5            # the face
    T['black'] = T['jump'] + 0.95
    T['dawn'] = T['black'] + 0.6                      # morning: back in its corner, with his lantern
    T['l5'] = T['dawn'] + 0.45
    T['end'] = T['l5'] + L(5)['dur'] + 1.1
    cuts = [('wide', 0.0), ('walk', T['walk']), ('pov', T['pov']), ('cu', T['cu']), ('empty', T['empty']), ('back', T['back']),
            ('jump', T['jump']), ('black', T['black']), ('dawn', T['dawn'])]
    shots = [dict(id=a, start=s, end=(cuts[i + 1][1] if i + 1 < len(cuts) else T['end'])) for i, (a, s) in enumerate(cuts)]
    lines = [dict(n=n, who=WHO[n - 1], start=T[f'l{n}'], **L(n)) for n in range(1, 6)]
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


def scr(c, x, y):
    """World point -> screen pixel (for the light glows)."""
    return ((x - c.cx) * c.z + c.w / 2, (y - c.cy) * c.z + c.h / 2)


# ================================================================== the place: a wheat field at night
_R = np.random.default_rng(7)
TUFTS = []
for _side in (-1, 1):
    for _j in range(9):
        _z = 1.45 + _R.uniform(0, 0.3)
        while _z < 42:
            TUFTS.append((_z, _side * (0.95 + 0.72 * _j + _R.uniform(-0.15, 0.15)), _R.uniform(0.85, 1.15), _R.uniform(0, 6.28)))
            _z *= 1.13 + _R.uniform(-0.02, 0.02)
TUFTS.sort(key=lambda v: -v[0])


def tuft(c, t, x, z, size, ph, dawn):
    bx, by = pt(x, 0, z)
    if bx < -80 or bx > 1160:
        return
    k = F / z
    h = 0.62 * size * k
    wv = math.sin(t * 1.4 + ph + x * 0.3) * 0.18 + math.sin(t * 2.3 + ph) * 0.05     # wind through the wheat
    lw = max(1.4, 0.022 * k)
    stem = mixc('#3e6b2c', '#5f8a3a', dawn)
    ear = mixc('#b8a24e', '#e2c463', dawn)
    for q, dx in enumerate((-0.12, 0.0, 0.13)):
        tip = (bx + (dx * 1.6 + wv) * h, by - h * (0.92 + 0.08 * q % 2))
        c.stroke([(bx + dx * 0.25 * h, by), (bx + (dx + wv * 0.4) * h, by - h * 0.5), tip], lw, stem)
        if k > 40:
            c.oval(tip[0], tip[1] - 0.05 * h, 0.035 * h, 0.1 * h, ear, max(1.0, lw * 0.6), mixc('#6b5a22', '#8a7430', dawn),
                   rot=(dx * 1.6 + wv) * 0.9)


def khet(c, t, dawn=0.0, things=()):
    """The field: sky with a moon (or dawn), far trees and a hut with a lit window, a mud path (medh) running to the
    horizon, an irrigation channel, rows of wheat swaying. things = [(z, draw_fn)] are drawn at their depth."""
    c.vgrad(0, HOR, mixc('#121c3a', '#e59a78', dawn), mixc('#33467a', '#f8dcae', dawn))
    for k, (cx, cy, r) in enumerate(((640, 260, 190), (980, 170, 150), (260, 150, 220), (60, 360, 170), (520, 80, 200))):
        c.oval(cx + (9 * t + 41 * k) % 80 - 40, cy, r * 1.3, r * 0.36, mixc('#1c2a50', '#f3c49c', dawn), 0)
    if dawn < 0.5:
        c.oval(800, 300, 150, 150, '#3f5590', 0)
        c.oval(800, 300, 82, 82, '#eef1f7', 0)
        c.oval(776, 284, 16, 12, '#d6dbe6', 0)
        c.oval(822, 318, 11, 9, '#d6dbe6', 0)
        c.oval(760 + (14 * t) % 120, 330, 150, 22, '#26365e', 0)          # a thin cloud sliding over the moon
    else:
        c.oval(250, HOR - 30, 260, 180, '#fbe3b0', 0)
        c.oval(250, HOR - 10, 120, 110, '#fff1c8', 0)
    far = mixc('#0f1a26', '#7c8a6a', dawn)
    c.blob([(-40, HOR + 6), (-40, HOR - 40), (100, HOR - 64), (230, HOR - 36), (420, HOR - 58), (600, HOR - 30), (760, HOR - 70),
            (930, HOR - 44), (1120, HOR - 60), (1120, HOR + 6)], far, 0)
    for cx, cy, r in ((120, HOR - 92, 54), (180, HOR - 74, 40), (690, HOR - 98, 60), (980, HOR - 86, 46)):
        c.oval(cx, cy, r, r * 0.85, far, 0)
    # a far hut with a lit window
    hx, hy = 890, HOR - 6
    c.poly([(hx - 46, hy), (hx + 46, hy), (hx + 46, hy - 40), (hx - 46, hy - 40)], mixc('#141c26', '#8f7a5c', dawn), 0)
    c.poly([(hx - 60, hy - 38), (hx, hy - 76), (hx + 60, hy - 38)], mixc('#10161e', '#7a6040', dawn), 0)
    c.poly([(hx + 12, hy - 30), (hx + 30, hy - 30), (hx + 30, hy - 14), (hx + 12, hy - 14)], mixc('#ffd27a', '#6b5a44', dawn), 0)
    # the ground
    c.poly([(0, HOR), (1080, HOR), (1080, 1920), (0, 1920)], mixc('#2c4a24', '#6d8a45', dawn), 0)
    c.poly([pt(-0.62, 0, 1.2), pt(0.62, 0, 1.2), pt(0.62, 0, 300), pt(-0.62, 0, 300)], mixc('#6d5236', '#b08a5e', dawn), 0)
    for sg in (-1, 1):
        c.stroke([pt(sg * 0.62, 0, 1.2), pt(sg * 0.62, 0, 300)], 3, mixc('#4f3a26', '#8a6a46', dawn))
    for k in range(9):                               # clods and footprints along the path
        z = 1.6 * 1.32 ** k
        px, py = pt(0.18 * (-1) ** k, 0, z)
        c.oval(px, py, 0.09 * F / z, 0.025 * F / z, mixc('#5a432c', '#9a7650', dawn), 0)
    # irrigation channel on the right, the moon wobbling in it
    c.poly([pt(2.05, 0, 1.2), pt(2.45, 0, 1.2), pt(2.45, 0, 300), pt(2.05, 0, 300)], mixc('#2d4b78', '#a9c6d8', dawn), 0)
    for k in range(5):
        z = 3.0 + 2.6 * k
        wx, wy = pt(2.25 + 0.06 * math.sin(t * 2.0 + k), 0, z)
        c.oval(wx, wy, 0.1 * F / z, 0.018 * F / z, mixc('#9fb4d8', '#f2f5f0', dawn), 0)
    order = [(z, 'tuft', (x, s, ph)) for z, x, s, ph in TUFTS] + [(z, 'thing', fn) for z, fn in things]
    order.sort(key=lambda v: -v[0])
    for z, kind, v in order:
        if kind == 'tuft':
            tuft(c, t, v[0], z, v[1], v[2], dawn)
        else:
            v(c)


# ================================================================== the scarecrow (bijuka)
POT, POT_SH, CLOTH, PATCH, STRAW, BAMBOO = '#b8693c', '#8f4c2a', '#8c3a30', '#c9a24a', '#d7b862', '#8a6a3e'


def bijuka(c, x, y, h, t, tilt=0.0, look=0.0, bare=False, lantern=False, wind=1.0, glow=0.0):
    """A field scarecrow: a bamboo cross, an old torn kurta, straw at the neck and sleeves, a clay pot for a head with a
    painted face. (x, y) = the foot of the pole on screen, h = its height in pixels. bare = only the cross is left.
    lantern = Mohan's lantern hangs from its right sleeve. Returns where the lantern flame is (if any)."""
    u = h / 1000.0
    a = math.radians(tilt)

    def P(px, py):
        return (x + px * u, y + py * u)

    def Hd(px, py):                                   # the pot head tilts about the top of the pole
        dx, dy = px, py + 800
        return P(dx * math.cos(a) - dy * math.sin(a), dx * math.sin(a) + dy * math.cos(a) - 800)

    M = lambda Fn, pts: [Fn(px, py) for px, py in pts]
    w = lambda v: v * u
    c.tube(M(P, [(0, 0), (4, -500), (0, -760)]), w(30), BAMBOO, 3)
    c.tube(M(P, [(-340, -628), (0, -640), (340, -632)]), w(24), BAMBOO, 3)
    for py in (-200, -430):
        c.stroke(M(P, [(-15, py), (15, py)]), max(1.5, 3 * u), '#5e4626')
    fl = lambda k, amp=14: wind * amp * math.sin(2 * math.pi * t / 1.9 + k)
    if bare:                                          # nothing left but a torn scrap on the bar
        c.blob(M(P, [(120, -640), (190, -642), (200 + fl(1, 8), -560), (160 + fl(2, 8), -585), (130 + fl(3, 8), -540)]), CLOTH, 2.5, n=4)
        return None
    # straw sticking out of the sleeves
    for sg in (-1, 1):
        for q in range(5):
            c.stroke(M(P, [(sg * 300, -640 + q * 8), (sg * (360 + 14 * q) + fl(q, 6), -660 + q * 26 + fl(q + 1, 5))]), max(1.4, 4 * u), STRAW)
    # sleeves along the bar, the kurta hanging below, its torn hem flapping
    for sg in (-1, 1):
        c.tube(M(P, [(sg * 120, -668), (sg * 220, -655), (sg * 305, -650 + fl(sg, 6))]), w(86), CLOTH, 3)
    body = [(-150, -700), (-60, -720), (60, -720), (150, -700), (168, -470), (176 + fl(0), -300), (120 + fl(1), -330), (70 + fl(2), -280),
            (10 + fl(3), -318), (-50 + fl(4), -276), (-110 + fl(5), -326), (-172 + fl(6), -296), (-166, -470)]
    c.blob(M(P, body), CLOTH, 3, n=3)
    c.blob(M(P, [(30, -700), (150, -700), (168, -470), (176 + fl(0), -300), (120 + fl(1), -330), (80, -460)]), mixc(CLOTH, '#1a0e10', 0.3), 0, n=3)
    c.poly(M(P, [(-110, -560), (-40, -566), (-36, -486), (-106, -480)]), PATCH, 2.5)
    for px in (-100, -70, -44):
        c.stroke(M(P, [(px, -566), (px + 4, -482)]), max(1.2, 2 * u), '#7a5a22')
    c.stroke(M(P, [(0, -716), (0, -560)]), max(1.5, 3 * u), mixc(CLOTH, '#1a0e10', 0.4))
    for q in range(7):                                # straw at the neck
        ang = -1.3 + q * 0.43
        c.stroke(M(P, [(0, -712), (math.sin(ang) * 90 + fl(q, 5), -712 - math.cos(ang) * 46)]), max(1.4, 4 * u), STRAW)
    # the pot head
    c.oval(*Hd(0, -812), w(100), w(92), POT, 3)
    c.blob(M(Hd, [(-100, -812), (-80, -760), (-30, -724), (30, -724), (80, -760), (100, -812), (70, -770), (0, -752), (-70, -770)]), POT_SH, 0, n=4)
    c.oval(*Hd(0, -896), w(56), w(17), POT_SH, 3)
    c.oval(*Hd(0, -898), w(38), w(9), '#3a1e12', 0)
    for q in range(6):
        c.stroke(M(Hd, [(-30 + q * 12, -900), (-46 + q * 20 + fl(q, 4), -948 - 10 * (q % 3))]), max(1.4, 4 * u), STRAW)
    for sg in (-1, 1):                                # painted face: two staring white eyes, brows, a moustache, a smile
        c.oval(*Hd(sg * 40, -826), w(27), w(27), '#f2ebdc', 2.5)
        if glow > 0:
            c.oval(*Hd(sg * 40 + look * 8, -824), w(12), w(12), mixc('#121014', '#ff8a2a', glow), 0)
        else:
            c.oval(*Hd(sg * 40 + look * 8, -824), w(11), w(11), '#121014', 0)
        c.stroke(M(Hd, [(sg * 18, -862), (sg * 42, -870), (sg * 66, -858)]), max(1.5, 6 * u), '#121014')
    c.stroke(M(Hd, [(-58, -784), (-30, -794), (0, -788), (30, -794), (58, -784)]), max(1.5, 7 * u), '#121014')
    c.stroke(M(Hd, [(-40, -764), (0, -750), (40, -764)]), max(1.5, 5 * u), '#c23a2c')
    if lantern:                                       # Mohan's lantern hanging from the right sleeve
        sx, sy = P(300, -640)
        return draw_lantern(c, sx, sy, 0.9 * u * 1.6, lit=False, swing=4 * math.sin(2 * math.pi * t / 2.4))
    return None


def bijuka_face(c, cx, cy, s, crack=0.0, t=0.0, tilt=0.0):
    """The pot head, very close: a cracked clay face, staring painted eyes that start to burn, the painted smile
    splitting open into a black crack. crack 0..1."""
    a = math.radians(tilt)

    def Fp(px, py):
        return (cx + (px * math.cos(a) - py * math.sin(a)) * s, cy + (px * math.sin(a) + py * math.cos(a)) * s)

    M = lambda pts: [Fp(px, py) for px, py in pts]
    for q in range(14):                               # straw bursting from the top
        ang = -1.5 + q * 0.23
        c.stroke(M([(0, -330), (math.sin(ang) * 420 + 20 * math.sin(t * 3 + q), -330 - math.cos(ang) * 240)]), 14 * s, STRAW)
    c.oval(*Fp(0, 0), 400 * s, 370 * s, POT, 5)
    c.blob(M([(-400, 0), (-330, 200), (-150, 330), (150, 330), (330, 200), (400, 0), (260, 170), (0, 250), (-260, 170)]), POT_SH, 0, n=5)
    c.oval(*Fp(0, -350), 230 * s, 62 * s, POT_SH, 5)
    c.oval(*Fp(0, -356), 160 * s, 36 * s, '#2a140c', 0)
    for pts in ([(-260, -200), (-200, -120), (-230, -40)], [(300, 40), (240, 120), (270, 210)], [(-120, 260), (-60, 220), (-20, 300)]):
        c.stroke(M(pts), 4, '#5e3018')
    for sg in (-1, 1):
        c.oval(*Fp(sg * 160, -60), 110 * s, 110 * s, '#f2ebdc', 5)
        jx, jy = 4 * math.sin(t * 29 + sg), 4 * math.cos(t * 23)
        if crack > 0:
            c.oval(*Fp(sg * 160 + jx, -56 + jy), (44 + 16 * crack) * s, (44 + 16 * crack) * s, mixc('#121014', '#ff6a12', crack), 0)
            c.oval(*Fp(sg * 160 + jx, -56 + jy), 16 * crack * s, 16 * crack * s, '#fff2b0', 0)
        else:
            c.oval(*Fp(sg * 160 + jx, -56 + jy), 44 * s, 44 * s, '#121014', 0)
        c.tube(M([(sg * 70, -210), (sg * 160, -240 + 20 * crack), (sg * 260, -200 + 40 * crack)]), 26 * s, '#121014', 0)
    c.tube(M([(-220, 120), (-110, 80), (0, 104), (110, 80), (220, 120)]), 30 * s, '#121014', 0)
    d = 200 * crack                                   # the painted smile splits into a black crack
    c.stroke(M([(-170, 200), (0, 250), (170, 200)]), 18 * s, '#c23a2c')
    if crack > 0.02:
        lip = [(-190, 196), (-120, 232 - 0.2 * d), (-60, 240 - 0.1 * d), (0, 252), (60, 240 - 0.1 * d), (120, 232 - 0.2 * d), (190, 196)]
        low = [(150, 216 + 0.5 * d), (90, 250 + 0.9 * d), (40, 236 + 0.8 * d), (0, 262 + d), (-40, 236 + 0.8 * d), (-90, 250 + 0.9 * d),
               (-150, 216 + 0.5 * d)]
        c.poly(M(lip + low), '#06050a', 4)
        for k in range(-3, 4):                        # jagged clay edges like teeth
            tx = k * 44
            c.poly(M([(tx - 18, 240), (tx + 18, 240), (tx, 240 + 34 + 10 * (k % 2))]), mixc(POT, '#e8d8b0', 0.4), 2)
        for pts in ([(170, 200), (260, 120), (300, -10)], [(-170, 200), (-280, 260), (-330, 160)], [(0, 262 + d), (30, 330), (0, 368)]):
            c.stroke(M(pts), 5 + 4 * crack, '#06050a')


# ================================================================== the lantern
def draw_lantern(c, hx, hy, s, lit=True, swing=0.0, t=0.0, power=1.0):
    """A hurricane lantern hanging from (hx, hy): wire handle, cap, glass with the flame, oil tank. s = its scale
    (1 = about 230 px tall). Returns the flame's screen-world point."""
    a = math.radians(swing)

    def P(px, py):
        return (hx + (px * math.cos(a) - py * math.sin(a)) * s, hy + (px * math.sin(a) + py * math.cos(a)) * s)

    M = lambda pts: [P(px, py) for px, py in pts]
    c.stroke(M([(-44, 70), (-30, 10), (0, 0), (30, 10), (44, 70)]), 4 * s + 1, '#2a2622')
    c.poly(M([(-52, 64), (52, 64), (36, 92), (-36, 92)]), '#3d3a34', 3)
    c.oval(*P(0, 62), 18 * s, 9 * s, '#3d3a34', 3)
    on = lit and power > 0.2
    c.blob(M([(-34, 92), (34, 92), (50, 140), (40, 186), (-40, 186), (-50, 140)]), '#ffe7a0' if on else '#5f6470', 3)
    for px in (-46, 46):
        c.stroke(M([(px * 0.8, 92), (px, 140), (px * 0.86, 186)]), 3 * s + 1, '#3d3a34')
    fx, fy = P(0, 150)
    if on:
        fl = 1 + 0.12 * math.sin(t * 19) + 0.06 * math.sin(t * 7)
        c.blob(M([(-9, 172), (0, 172 - 44 * fl), (9, 172)]), '#f28a24', 0, n=4)
        c.blob(M([(-4, 172), (0, 172 - 24 * fl), (4, 172)]), '#fff6c8', 0, n=4)
    c.poly(M([(-56, 186), (56, 186), (60, 222), (-60, 222)]), '#a3382c', 3)
    c.stroke(M([(-58, 204), (58, 204)]), 2, '#6a2018')
    return fx, fy


# ================================================================== Mohan's acting
M0 = dict(la1=10, la2=8, ra1=26, ra2=52, lean=0, head=0, brow=0.2, smile=0.0, look=0.0)


def alive(P, t, ph=0.3):
    m = mouth('mohan', t)
    P = dict(P)
    P['bob'] = P.get('bob', 0) + 4 * math.sin(2 * math.pi * t / 3.1 + ph) + 6 * m
    P['lean'] = P.get('lean', 0) + 0.8 * math.sin(2 * math.pi * t / 4.3 + ph)
    P['head'] = P.get('head', 0) + 1.5 * math.sin(2 * math.pi * t / 3.7 + ph) + 2.5 * m * math.sin(2 * math.pi * 2.2 * t)
    P['blink'] = max(P.get('blink', 0), toon.blink_at(t, ph))
    P['mouth'] = m
    return P


def walking(t, stop=None):
    """Step phase and how much he is still walking (1) or stopped (0)."""
    mv = 1.0 if stop is None else max(0.0, min(1.0, (stop - t) / 0.45))
    st = math.sin(2 * math.pi * 0.95 * t) * mv
    return st, mv


def mohan_walk_pose(t, stop=None):
    st, mv = walking(t, stop)
    look = track(t, [(T['glance'] - 0.3, 0.0), (T['glance'], -0.2), (T['glance'] + 0.35, 1.0), (T['pov'], 1.0)])
    P = dict(M0, la1=12 + 18 * st, la2=14, ra1=26 - 6 * st, ra2=50, lean=2 * mv, brow=0.3 + 0.6 * (look > 0.5),
             smile=0.0 - 0.4 * (look > 0.5), look=look, head=4 * look, bob=9 * abs(st))
    return alive(P, t), st


# ================================================================== frames
def scene(t):
    s = next((x for x in SHOTS if x['start'] <= t < x['end']), SHOTS[-1])
    sid, lt = s['id'], t - s['start']
    d = s['end'] - s['start']
    c = toon.Canvas(W, H)
    flash = 0.0
    if sid == 'black':
        return np.zeros((H, W, 3), np.uint8), s, 0.0
    if sid in ('wide', 'walk'):
        if sid == 'wide':
            c.cam(1.0 + 0.06 * ease(lt / d), 520, 900)
            z = 22.0 - 1.05 * max(0.0, t - T['enter'])           # walks toward us along the path
        else:
            c.cam(1.0 + 0.05 * ease(lt / d), 540, 960)
            z = 3.95 + 0.85 * max(0.0, T['glance'] + 0.4 - t) / (T['glance'] + 0.4 - T['walk'])
        stop = T['glance'] + 0.4 if sid == 'walk' else None
        P, st = mohan_walk_pose(t, stop)
        holder = {}

        def man(c_):
            mx, my = pt(-0.05, 0, z)
            sc = 1.72 * F / z / 1000
            info = MOHAN.draw(c_, mx, my, sc, step=st, t=t, **P)
            holder['flame'] = draw_lantern(c_, info['hand_r'][0], info['hand_r'][1], sc * 1.25, swing=10 * math.sin(2 * math.pi * 0.95 * t + 0.6), t=t)
            holder['sc'] = sc

        def crow(c_):
            bx, by = pt(CORNER[0], 0, CORNER[1])
            bijuka(c_, bx, by, 2.25 * F / CORNER[1], t, look=0.6 if sid == 'walk' else 0.0, tilt=3)

        things = [(CORNER[1], crow)]
        if sid == 'walk' or t >= T['enter']:
            things.append((z, man))
        khet(c, t, things=things)
        glows = [(800, 300, 260, (0.55, 0.65, 1.0), 0.35)]
        if 'flame' in holder:
            fx, fy = scr(c, *holder['flame'])
            r = 2600 * holder['sc'] * c.z
            glows += [(fx, fy, r, WARM, 1.0), (fx, fy, r * 0.25, (1.0, 0.95, 0.8), 0.8)]
        img = toon.night(c.out(), 1.0, tint=DARK, glows=glows)
    elif sid in ('pov', 'empty'):
        u = lt / d
        c.cam(1.0 + (0.12 if sid == 'pov' else 0.07) * ease(u), 600, 820)
        bare = sid == 'empty'
        bx, by = pt(*(BESIDE[0], 0, BESIDE[1]))
        hh = 2.25 * F / BESIDE[1]
        look = track(t, [(T['pov'], 0.0), (T['pov'] + 0.9, 0.0), (T['pov'] + 1.2, -0.8), (T['cu'], -0.8)])
        tilt = track(t, [(T['pov'], 0.0), (T['pov'] + 0.8, 0.0), (T['pov'] + 1.3, -12.0), (T['cu'], -14.0)])
        khet(c, t, things=[(BESIDE[1], lambda c_: bijuka(c_, bx, by, hh, t, tilt=tilt, look=look, bare=bare))])
        if bare:
            img = toon.night(c.out(), 1.0, tint=(0.16, 0.2, 0.42), vignette=0.8, glows=[(800, 300, 260, (0.55, 0.65, 1.0), 0.3)])
        else:                                       # his lantern, just below the frame, lights it from below
            sx, sy = scr(c, bx, by)
            sw = 30 * math.sin(t * 2.2)
            img = toon.night(c.out(), 1.0, tint=DARK, glows=[(560 + sw, 1980, 1150, WARM, 1.05), (sx, sy - 250, 420, WARM, 0.35),
                                                              (800, 300, 260, (0.55, 0.65, 1.0), 0.3)])
            if lt < 0.12:
                flash = 0.0
    elif sid in ('cu', 'back'):
        two = sid == 'back'
        c.cam(1.0 + 0.06 * ease(lt / d), 520, 940)
        if two:
            look = track(t, [(T['back'], 0.0), (T['l4'] + 0.3, 0.0), (T['l4'] + 1.3, 0.95), (T['jump'], 1.0)])
            P = dict(M0, ra1=24, ra2=40, la1=14, la2=10, brow=1.0, smile=-0.7, look=look, blink=0.0,
                     mouth=0.25 + 0.1 * math.sin(2 * math.pi * 2.6 * t),
                     head=track(t, [(T['back'], 0.0), (T['jump'] - 0.55, 0.0), (T['jump'], 8.0)]) + 1.2 * math.sin(2 * math.pi * 8.5 * t),
                     lean=1.3 * math.sin(2 * math.pi * 9.0 * t), bob=5 * math.sin(2 * math.pi * 2.6 * t))
            power = 0.0
        else:
            raise_ = dict(M0, ra1=112, ra2=36, la1=16, la2=-60, lean=-2, brow=0.9, smile=-0.4, look=0.85, head=4)
            P = track(t, [(T['cu'], dict(M0, ra1=40, ra2=40, brow=0.8, look=0.8, head=3)), (T['cu'] + 0.18, dict(M0, ra1=30, ra2=30, brow=0.8, look=0.8)),
                          (T['cu'] + 0.6, raise_), (T['dies'] - 0.2, raise_),
                          (T['dies'] + 0.15, dict(raise_, brow=1.0, smile=-0.7, look=0.0, head=-3, lean=-4))])
            P = alive(P, t)
            if T['l3'] < t < T['l3'] + L(3)['dur']:             # "arey, tu to ...": the free hand points at it
                k = math.sin(math.pi * (t - T['l3']) / L(3)['dur'])
                P['la1'] += 50 * k
                P['la2'] += 60 * k
            if t >= T['dies']:
                P['bob'] = P.get('bob', 0) + 3 * math.sin(2 * math.pi * 9 * t)
            power = 1.0
            if t >= T['dies'] - 0.6:                            # the flame stutters, then goes out
                power = 0.0 if t >= T['dies'] else (1.0 if math.sin(t * 47.0) > -0.25 else 0.1)
        holder = {}

        def draw(with_it):
            c.vgrad(0, 1920, '#1b2748', '#0f1626')
            c.oval(860, 380, 90, 90, '#cfd8ea', 0)
            c.blob([(-40, 1200), (-40, 1020), (220, 980), (520, 1030), (780, 970), (1120, 1010), (1120, 1200)], '#122016', 0)
            for k in range(18):                                 # wheat tops behind him, swaying
                x0 = -20 + k * 64
                sw = 10 * math.sin(t * 1.4 + k)
                c.stroke([(x0, 1200), (x0 + sw, 1050 + 20 * (k % 3))], 6, '#1c3320')
                c.oval(x0 + sw, 1040 + 20 * (k % 3), 9, 24, '#3d4a2a', 2, '#0e160e')
            if with_it:
                bijuka_face(c, 830 - 30 * with_it, 900 + 40 * (1 - with_it), 0.4, crack=0.08 * with_it, t=t, tilt=12)
            info = MOHAN.draw(c, 330, 2620, 1.85, t=t, **P)
            holder['flame'] = draw_lantern(c, info['hand_r'][0], info['hand_r'][1], 1.55, lit=power > 0.2, power=power,
                                           swing=3 * math.sin(t * 2.2) + (8 * math.sin(t * 30) if t > T['dies'] else 0), t=t)
            return c.out()

        if two:
            a = 0.85 * ease((t - T['l4'] - 0.2) / 2.2)
            img = draw(0.0).astype(np.float32)
            if a > 0:
                img = img * (1 - a) + draw(a).astype(np.float32) * a
            img = toon.night(img.astype(np.uint8), 1.0, tint=(0.2, 0.26, 0.5), glows=[(820, 420, 900, (0.55, 0.65, 1.0), 0.4),
                                                                                       (820, 880, 300, (1.0, 0.55, 0.25), 0.2 * a)])
        else:
            img = draw(0.0)
            fx, fy = scr(c, *holder['flame'])
            img = toon.night(img, 1.0, tint=DARK, glows=[(fx, fy, 1000 * power, WARM, 1.0 * power), (fx, fy, 200 * power, (1.0, 0.95, 0.8), 0.9 * power),
                                                          (820, 420, 900, (0.55, 0.65, 1.0), 0.3)])
    elif sid == 'jump':
        c.vgrad(0, 1920, '#0a0c14', '#05060a')
        u = ease_out(min(1.0, lt / 0.16))
        sc = 0.75 + 0.5 * u + 0.08 * lt
        bijuka_face(c, 540 + 10 * math.sin(lt * 70), 900 + 60 * (1 - u), sc, crack=0.2 + 0.8 * u, t=t, tilt=-8 + 5 * math.sin(lt * 37) * math.exp(-lt * 3))
        img = toon.night(c.out(), 0.5, tint=(0.7, 0.62, 0.6), vignette=0.9, glows=[(540, 860, 700, (1.0, 0.5, 0.2), 0.35)])
        flash = 0.8 * math.exp(-lt / 0.07)
    else:                                             # dawn: back in its corner, the lantern hanging from its sleeve
        u = ease(lt / d)
        DZ = 6.0
        bx, by = pt(-1.9, 0, DZ)
        hh = 2.25 * F / DZ
        c.cam(1.0 + 0.32 * u, 540 + (bx + 160 - 540) * u, 960 + (by - 0.62 * hh - 960) * u)
        holder = {}

        def crow(c_):
            holder['f'] = bijuka(c_, bx, by, hh, t, tilt=3, lantern=True, wind=0.6)

        khet(c, t, dawn=1.0, things=[(DZ, crow)])
        img = toon.night(c.out(), 0.25, tint=(0.95, 0.85, 0.8), vignette=0.5)
    return img, s, flash


class Composer:
    def __init__(self):
        self.badge = pill('रात की कहानी', font(POP_B, 34))
        self.title = plain('खेत का बिजूका', font(POP_B, 112), fg=(245, 242, 235, 255), stroke=9)
        self.handle = plain('@bablu.masterji', font(POP_M, 30), fg=(255, 255, 255, 150), stroke=2)
        f = font(KALAM, 70)
        self.subs = []
        for Lr in VLINES:
            ws = [w['w'] for w in Lr['words']]
            rows, space = layout_words(ws, f)
            for mw in range(900, 300, -30):
                r2, sp2 = layout_words(ws, f, mw)
                if len(r2) != len(rows):
                    break
                rows, space = r2, sp2
            states = [render_text_block(rows, space, f, (lambda i, k=k: RED + (255,) if i == k else (245, 242, 235, 255)), lh=92)
                      for k in range(-1, len(ws))]
            self.subs.append(dict(start=Lr['start'], end=Lr['start'] + Lr['dur'] + 0.15, times=[Lr['start'] + w['t'] for w in Lr['words']],
                                  states=states))

    def frame(self, t):
        img, s, flash = scene(t)
        x = img.astype(np.float32)
        lt = t - s['start']
        if t < 0.5:
            x *= t / 0.5
        elif lt < 0.1 and s['id'] not in ('jump', 'black'):
            x *= 0.4 + 6 * lt
        if flash > 0:
            x = x * (1 - flash) + np.array((255, 236, 210), np.float32) * flash
        if t > TOTAL - 0.6:
            x *= max(0.0, (TOTAL - t) / 0.6)
        out = np.ascontiguousarray(np.clip(x, 0, 255).astype(np.uint8))
        if s['id'] == 'jump':                         # the whole picture shakes
            dx, dy = int(16 * math.sin(lt * 83) * math.exp(-lt * 2.2)), int(12 * math.sin(lt * 67 + 1) * math.exp(-lt * 2.2))
            out = np.roll(np.roll(out, dx, axis=1), dy, axis=0)
        if s['id'] != 'jump':
            blit(out, self.badge, W // 2 - self.badge.shape[1] // 2, 60, 1.0 if s['id'] != 'black' else 0.4)
        a = min(1.0, max(0.0, (t - 0.4) / 0.3), max(0.0, (T['l1'] + 2.6 - t) / 0.4))
        if a > 0:
            blit(out, self.title, W // 2 - self.title.shape[1] // 2, 250 - self.title.shape[0] // 2, a)
        for it in self.subs:
            if it['start'] - 0.05 <= t < it['end']:
                k = sum(1 for v in it['times'] if v <= t) - 1
                im = it['states'][k + 1]
                fade = min(1.0, (t - it['start'] + 0.05) / 0.12, (it['end'] - t) / 0.12)
                sy = 1660 if s['id'] in ('cu', 'back') else 1500
                blit(out, im, W // 2 - im.shape[1] // 2, sy - im.shape[0] // 2, fade)
        blit(out, self.handle, W // 2 - self.handle.shape[1] // 2, 1838, 1.0)
        return out


# ================================================================== sound
def ghost_voice(a):
    x = a + sfx.lp(a, 200) * 0.5
    x = x / (np.abs(x).max() + 1e-6) * 0.85
    return sfx.reverb(x, 0.4, sfx.IR_HALL)


def straw(g=1.0):
    """A dry rustle of straw and cloth."""
    x = sfx.whoosh(0.45)
    n = x.shape[1]
    tt = np.arange(n) / SR
    crackle = sfx.bp(np.random.default_rng(3).normal(0, 1, n), 2500, 7000) * (np.random.default_rng(4).random(n) > 0.985) * 0.6
    crackle *= np.exp(-tt / 0.25)
    return (x + np.stack([crackle, crackle])) * g


def mix():
    n = int(TOTAL * SR) + SR
    out = np.zeros((2, n))
    vo = np.zeros(n)

    def put(x, t, g=1.0, pan=0.0):
        s = int(max(0.0, t) * SR)
        if x.ndim == 1:
            x = np.stack([x, x])
        e = min(n, s + x.shape[1])
        out[0, s:e] += x[0, :e - s] * g * (1 - max(0.0, pan))
        out[1, s:e] += x[1, :e - s] * g * (1 + min(0.0, pan))

    for Lr in VLINES:
        a = read_wav(HERE / 'voice' / f"{Lr['key']}.wav")
        if Lr['who'] == 'bijuka':
            put(ghost_voice(a), Lr['start'], 1.6, pan=0.5)
        else:
            put(sfx.voice(a), Lr['start'], 1.0)
        vo[int(Lr['start'] * SR):int((Lr['start'] + Lr['dur']) * SR)] = 1
    env = smooth(smooth(vo, int(SR * 0.12)), int(SR * 0.12))
    duck = 1 - 0.5 * np.clip(env, 0, 1)
    quiet = np.ones(n)                                 # the night goes silent when the lantern dies, and after the face
    for a, b in ((T['dies'] + 0.2, T['jump']), (T['black'], T['dawn'] + 0.1)):
        quiet[int(a * SR):int(b * SR)] = 0.0
    quiet = smooth(quiet, int(SR * 0.25))
    cr = sfx.crickets(TOTAL)
    wd = sfx.wind(TOTAL, 0.8)
    dr = sfx.drone(TOTAL, [(T['dies'] + 0.2, T['jump'] + 0.05), (T['black'], T['dawn'])])
    m = min(n, cr.shape[1], wd.shape[1], dr.shape[1])
    night = np.ones(m)
    night[int(T['dawn'] * SR):] = 0.25                 # morning: the crickets fade
    night = smooth(night, int(SR * 0.3))
    fade = np.clip(np.arange(m) / (SR * 1.0), 0, 1) * np.clip((TOTAL - np.arange(m) / SR) / 1.2, 0, 1)
    out[:, :m] += (cr[:, :m] * 1.0 * quiet[:m] * night + wd[:, :m] * 0.4 * quiet[:m] + dr[:, :m] * 0.3) * duck[:m] * fade
    t0 = T['enter'] + 0.3                              # footsteps on the dirt path, softer far away
    k = 0
    while t0 + k * 0.526 < T['glance'] + 0.35:
        tt = t0 + k * 0.526
        put(sfx.footstep(0.8), tt, 0.25 if tt < T['walk'] else 0.5)
        k += 1
    put(straw(), T['pov'] + 0.05, 0.7, pan=0.3)
    put(sfx.sting(), T['pov'] + 0.05, 0.45)
    put(sfx.strings(), T['pov'] + 1.0, 0.35)
    put(straw(0.6), T['pov'] + 1.0, 0.5, pan=0.3)
    put(sfx.heartbeat(6, 100), T['cu'] + 0.3, 0.4)
    put(sfx.whoosh(0.4), T['dies'] - 0.05, 0.5)
    put(sfx.click(), T['dies'], 0.6)
    put(sfx.heartbeat(6, 118), T['empty'] + 0.2, 0.6)
    put(straw(1.2), T['step'], 0.9, pan=0.6)            # something steps in the straw behind him
    put(sfx.footstep(1.0), T['step'] + 0.12, 0.8, pan=0.6)
    put(sfx.riser(1.6), T['jump'] - 1.6, 0.4)
    put(sfx.hit(), T['jump'], 1.0)
    put(sfx.strings(), T['jump'], 1.0)
    put(sfx.sting(), T['jump'], 0.6)
    put(straw(0.8), T['l5'] + L(5)['dur'] + 0.2, 0.5, pan=-0.3)
    out = np.tanh(out * 1.1) * 0.9
    return out[:, :int(TOTAL * SR)]


# ================================================================== main
def main(argv):
    cmd = argv[0] if argv else 'plan'
    if cmd == 'plan':
        for s in SHOTS:
            print(f"{s['id']:6s} {s['start']:6.2f} {s['end']:6.2f}")
        for Lr in VLINES:
            print(f"  L{Lr['n']} {Lr['who']:8s} {Lr['start']:6.2f}-{Lr['start'] + Lr['dur']:6.2f}  {Lr['text']}")
        print({k: round(v, 2) for k, v in T.items()})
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
        final = out / 'Raat_ki_Kahani_Khet_ka_Bijuka_30s.mp4'
        tmp = out / 'final.part.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(vid), '-i', str(HERE / 'mix.wav'), '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                        '-shortest', '-movflags', '+faststart', str(tmp)], check=True)
        os.replace(tmp, final)
        print('done', final, round(TOTAL, 2))


if __name__ == '__main__':
    main(sys.argv[1:])
