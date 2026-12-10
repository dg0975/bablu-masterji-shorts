"""'Flat 404 ki mehmaan', Part 2/3 ("Raat ki Kahani", horror, flat cartoon look, anim/gn/toon.py).

    python3 film.py plan            # print the timeline
    python3 film.py stills 3.2,9.5  # check frames
    python3 film.py video           # draw, mix, mux -> out/

Story (plan: topics/horror_series/flat-404.md): recap, the lit window on the fourth floor. Morning: the building has
three floors again. At the gate Bhola shows old Kaka the register: "Flat 404" every night. Kaka: for twenty years every
watchman has written it. Before Bhola there was Shankar; one night he followed her up and never came back (a sepia
memory on the stairs). Shankar's last entry: "Flat 404". Next night Bhola climbs the stairs with his torch: floor 3,
then the stairs keep going. A door, 404, opens by itself: Shankar's empty chair, his cap, the register, and a pen
writing by itself: "Bhola". Her whisper: "Ab tumhari baari, Bhola." Her face. Cliffhanger.

Places: the building at night (Part 1) and in the morning (new), the gate in daylight (new) and its booth close, the
register (pages of twenty years, Shankar's yellowed page), the stairwell (new; also as a sepia memory), the stairs that
go on above the third floor (new), the door of 404 in a dead corridor (new), the room behind it (new), her face.
Rules from 10 Dec: everyone walks with toon.Walker, talkers are turned to each other, many places, a tune under it.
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
from build import variety  # noqa: E402
from build import (font, layout_words, render_text_block, blit, pill, plain, write_wav, smooth,  # noqa: E402
                   KALAM, POP_B, POP_M, RED, W, H, FPS, SR, EndText)
from gn import toon  # noqa: E402
from gn.toon import mixc, SS  # noqa: E402
from gn.rigs import track, ease, ease_out  # noqa: E402

LINES = json.loads((HERE / 'voice' / 'lines.json').read_text())
WHO = ['narrator', 'narrator', 'bhola', 'kaka', 'bhola', 'kaka', 'narrator', 'narrator', 'bhola', 'bhola', 'narrator', 'ghost']
# Bhola (same as Part 1): thin, long face, khaki uniform, blue guard cap, small eyes, clean-shaven.
BHOLA = toon.Villager(skin='#b07a4e', kurta='#b39a63', lower='#8f7a4c', lower_kind='pants', hair='#1a1412', sleeves='full',
                      face='long', eye=0.72, collar='#6f5d36', cap='#2f4f8a')
# Ramesh Kaka, the old day watchman, seen for the first time: stout, round face, white hair and stubble, a white
# moustache, glasses, a brown shawl over a grey sweater, dark trousers.
KAKA = toon.Villager(skin='#9a6844', kurta='#7d7f86', lower='#3b3a40', lower_kind='pants', hair='#e4e0d8', sleeves='full',
                     face='round', eye=0.85, old=True, glasses=True, stubble=True, moustache='#ece8e0', scarf='#7a4b2a',
                     belly=0.8)
# Shankar, the watchman before them, only in Kaka's memory: a broad man with a thick black moustache, an older grey
# uniform and a black cap.
SHANKAR = toon.Villager(skin='#8e5c3a', kurta='#8c8a7a', lower='#5a584c', lower_kind='pants', hair='#141010', sleeves='full',
                        face='round', eye=0.9, moustache='#141010', cap='#262626')
DARK = (0.18, 0.23, 0.46)
TUBE = (0.78, 0.95, 1.0)
LAMP = (1.0, 0.82, 0.5)
PALE = (0.75, 0.85, 1.0)
TORCH = (1.0, 0.9, 0.62)


def L(n):
    return LINES[n - 1]


def wt(n, k):
    """When word k (0-based) of line n starts, from the start of the line."""
    ws = L(n)['words']
    return ws[min(k, len(ws) - 1)]['t']


def read_wav(path):
    o = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'],
                       capture_output=True, check=True).stdout
    return np.frombuffer(o, np.int16).astype(np.float64) / 32768


# ================================================================== timeline
def plan():
    T = dict(l1=0.5)
    T['morn'] = T['l1'] + L(1)['dur'] + 0.3            # the building in the morning: three floors
    T['l2'] = T['morn'] + 0.2
    T['desk'] = T['l2'] + L(2)['dur'] + 0.25           # the gate by day: Kaka walks in, Bhola at the register
    T['l3'] = T['desk'] + 0.35
    T['pages'] = T['l3'] + L(3)['dur'] + 0.1           # the register: "404" every night, in every hand
    T['l4'] = T['pages'] + 0.3
    T['kaka'] = T['l4'] + min(1.8, L(4)['dur'] * 0.45)   # Kaka, close
    T['bhola'] = T['l4'] + L(4)['dur'] + 0.15          # Bhola, close
    T['l5'] = T['bhola'] + 0.2
    T['kaka2'] = T['l5'] + L(5)['dur'] + 0.15          # Kaka: "Shankar,"
    T['l6'] = T['kaka2'] + 0.2
    T['flash'] = T['l6'] + max(0.8, wt(6, 1) - 0.05)    # the memory: Shankar follows her up the stairs
    T['old'] = T['l6'] + L(6)['dur'] + 0.2             # Shankar's last entry
    T['l7'] = T['old'] + 0.2
    T['night'] = T['l7'] + L(7)['dur'] + 0.2           # next night: Bhola walks into the stairs with his torch
    T['l8'] = T['night'] + 0.3
    T['stairs'] = T['l8'] + L(8)['dur'] + 0.15         # climbing; the plate "3"
    T['l9'] = T['stairs'] + 0.5
    T['up'] = T['l9'] + L(9)['dur'] + 0.2              # the stairs go on above the third floor
    T['l10'] = T['up'] + 0.3
    T['panic'] = T['l10'] + min(1.4, L(10)['dur'] * 0.45)   # his face in the torch light
    T['door'] = T['l10'] + L(10)['dur'] + 0.2          # a door: 404
    T['l11'] = T['door'] + 0.3
    T['open'] = T['l11'] + max(0.8, L(11)['dur'] - 1.6)   # it opens by itself
    T['room'] = T['l11'] + L(11)['dur'] + 0.3          # inside: Shankar's empty chair, his cap, the register
    T['write'] = T['room'] + 1.6                       # the pen writes by itself
    T['l12'] = T['write'] + 0.7
    T['jump'] = T['l12'] + L(12)['dur'] + 0.35         # her face
    T['card'] = T['jump'] + 1.0
    T['end'] = T['card'] + EndText.LEN
    cuts = [('recap', 0.0), ('morn', T['morn']), ('desk', T['desk']), ('pages', T['pages']), ('kaka', T['kaka']),
            ('bhola', T['bhola']), ('kaka2', T['kaka2']), ('flash', T['flash']), ('old', T['old']), ('night', T['night']),
            ('stairs', T['stairs']), ('up', T['up']), ('panic', T['panic']), ('door', T['door']), ('room', T['room']),
            ('write', T['write']), ('jump', T['jump'])]
    shots = [dict(id=a, start=s, end=(cuts[i + 1][1] if i + 1 < len(cuts) else T['end'])) for i, (a, s) in enumerate(cuts)]
    lines = [dict(n=n, who=WHO[n - 1], start=T[f'l{n}'], **L(n)) for n in range(1, 13)]
    return shots, lines, T


SHOTS, VLINES, T = plan()
TOTAL = T['end']
PLACE = dict(recap='building at night', morn='building by day', desk='gate by day', pages='register', kaka='booth by day',
             bhola='booth by day', kaka2='booth by day', flash='stairwell (memory)', old='register', night='building at night',
             stairs='stairwell', up='stairs above 3', panic='stairwell', door='door 404', room='room 404', write='register',
             jump='her face')
for _s in SHOTS:
    _s['place'] = PLACE[_s['id']]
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
    return ((x - c.cx) * c.z + c.w / 2, (y - c.cy) * c.z + c.h / 2)


def text(c, s, x, y, size, color, thick=2.0, face=cv2.FONT_HERSHEY_DUPLEX):
    sc = size * c.z * SS / 30.0
    px = int(((x - c.cx) * c.z + c.w / 2) * SS)
    py = int(((y - c.cy) * c.z + c.h / 2) * SS)
    cv2.putText(c.im, s, (px, py), face, sc, toon.rgb(color), max(1, int(thick * c.z * SS)), cv2.LINE_AA)


def day_grade(img):
    return toon.night(img, 0.12, tint=(1.0, 0.96, 0.86), vignette=0.5)


def sepia(img, t):
    """Kaka's memory: brown, soft, a flicker like an old film."""
    x = img.astype(np.float32).mean(axis=2, keepdims=True)
    x = x * np.array((1.08, 0.9, 0.66), np.float32) * (0.92 + 0.05 * math.sin(t * 37) + 0.03 * math.sin(t * 91))
    h, w = img.shape[:2]
    X, Y = np.meshgrid(np.linspace(-1, 1, w, dtype=np.float32), np.linspace(-1, 1, h, dtype=np.float32))
    v = 1 - 0.55 * np.clip(np.sqrt(X * X + Y * Y * 0.7) - 0.35, 0, 1)
    return np.clip(x * v[..., None] + 14, 0, 255).astype(np.uint8)


# ================================================================== the gate (Part 1), now also by day
GROUND = 1200


def gate_set(c, t, open_=0.0, power=1.0, day=False):
    if day:
        c.vgrad(0, 1000, '#7fb4de', '#e9eef0')
        c.oval(860, 240, 70, 70, '#fff3c4', 0)
        for k, (cx, cy, r) in enumerate(((700, 300, 180), (280, 170, 220), (560, 80, 190))):
            c.oval(cx + (7 * t + 37 * k) % 60 - 30, cy, r * 1.3, r * 0.34, '#f6f8fa', 0)
        houses, roofc, road = ('#c9a98a', '#d8c7a4', '#b79a86', '#cdb28c', '#bfa486'), '#8a6f58', '#8c8a84'
    else:
        c.vgrad(0, 1000, '#0d1530', '#2b3a68')
        c.oval(860, 260, 62, 62, '#e6ebf6', 0)
        houses, roofc, road = ('#141c30',) * 5, '#101626', '#2c2f3a'
    for k, (x0, x1, top) in enumerate(((-40, 260, 760), (240, 470, 820), (460, 720, 740), (700, 980, 800), (960, 1120, 770))):
        c.poly([(x0, 1010), (x1, 1010), (x1, top), (x0, top)], houses[k], 0)
        c.poly([(x0 - 10, top), (x1 + 10, top), (x1 + 10, top + 16), (x0 - 10, top + 16)], roofc, 0)
        if day:
            for wx in range(x0 + 40, x1 - 40, 90):
                c.poly([(wx, top + 60), (wx + 44, top + 60), (wx + 44, top + 120), (wx, top + 120)], '#5d7088', 2)
    c.poly([(0, 1010), (1080, 1010), (1080, GROUND), (0, GROUND)], road, 0)
    c.tube([(760, 1120), (760, 600), (730, 560), (680, 556)], 14, '#3a3d46', 3)
    c.oval(668, 566, 34, 15, '#9a9a90' if day else '#ffd88a', 3)
    if not day:
        for k in range(5):
            fx = (40 * t * (0.6 + 0.15 * k) + 300 * k) % 1600 - 300
            c.oval(fx, 1040 + 22 * k, 320, 40, '#44506e', 0)
    else:                                              # a scooter goes by on the street, a crow on the wall
        sx = (260 * t) % 1700 - 300
        c.blob([(sx, 1150), (sx + 30, 1100), (sx + 110, 1095), (sx + 140, 1150)], '#c43c3c', 3, n=4)
        for xx in (sx + 20, sx + 125):
            c.oval(xx, 1158, 18, 18, '#202024', 3)
    WALL, WALL_SH, CAPC = '#cdb990', '#a8946c', '#e2d3b0'
    for x0, x1 in ((-20, 360), (880, 1100)):
        c.poly([(x0, 900), (x1, 900), (x1, GROUND), (x0, GROUND)], WALL, 3)
        c.poly([(x0, 886), (x1, 886), (x1, 906), (x0, 906)], CAPC, 3)
        c.poly([(x0, 1150), (x1, 1150), (x1, GROUND), (x0, GROUND)], WALL_SH, 0)
    if day:
        hop = abs(math.sin(t * 2.2)) * 10
        c.blob([(300, 884 - hop), (330, 860 - hop), (350, 872 - hop), (340, 886 - hop)], '#1e1e22', 2, n=4)
    c.poly([(900, 950), (1072, 950), (1072, 1030), (900, 1030)], '#1f4d7a', 3)
    text(c, 'SHANTI', 918, 984, 24, '#f2ead2', 2)
    text(c, 'VIHAR', 930, 1018, 24, '#f2ead2', 2)
    for x0 in (340, 860):
        c.poly([(x0, 760), (x0 + 56, 760), (x0 + 56, GROUND + 10), (x0, GROUND + 10)], WALL, 3)
        c.poly([(x0 - 10, 744), (x0 + 66, 744), (x0 + 66, 764), (x0 - 10, 764)], CAPC, 3)
        c.oval(x0 + 28, 724, 22, 22, '#9aa2a8', 3)
    IRON = '#2f3a38'
    lw_ = 250.0
    for side in (0, 1):
        hinge = 396 if side == 0 else 860
        k = 1.0 if side == 0 else 1.0 - 0.75 * ease(open_)
        x0, x1 = (hinge, hinge + lw_ * k) if side == 0 else (hinge - lw_ * k, hinge)
        drop = 0 if side == 0 else 60 * ease(open_)
        top = lambda x: 880 + (drop * (1 - (x - x0) / (x1 - x0 + 1e-6)) if side == 1 else 0)
        bot = lambda x: GROUND - 6 + (drop * 1.2 * (1 - (x - x0) / (x1 - x0 + 1e-6)) if side == 1 else 0)
        for q in range(11):
            x = x0 + (x1 - x0) * q / 10
            c.stroke([(x, top(x)), (x, bot(x))], 7, IRON)
            c.oval(x, top(x) - 10, 6, 14, IRON, 0)
        for yy in (0.12, 0.55, 0.92):
            c.stroke([(x0, top(x0) + (bot(x0) - top(x0)) * yy), (x1, top(x1) + (bot(x1) - top(x1)) * yy)], 9, IRON)
    c.poly([(0, GROUND), (1080, GROUND), (1080, 1920), (0, 1920)], '#8a8072' if day else '#7a7064', 0)
    for k in range(-6, 13):
        c.stroke([(540 + (k * 120 - 540) * 0.55, GROUND), (k * 210 - 600, 1920)], 2.5, '#6e6558')
    for y in (1260, 1350, 1480, 1660, 1900):
        c.stroke([(0, y), (1080, y)], 2.5, '#6e6558')
    c.poly([(968, 1260), (1010, 1260), (1000, 700), (980, 700)], '#4a3626', 3)
    for k, (cx, cy, r) in enumerate(((990, 560, 160), (880, 640, 110), (1070, 660, 120), (950, 450, 120))):
        sw = 8 * math.sin(t * 1.3 + k)
        cols = ('#3d7a3a', '#47883f', '#47883f', '#529a48') if day else ('#24452a', '#2b5230', '#2b5230', '#33603a')
        c.oval(cx + sw, cy, r, r * 0.8, cols[k], 3)
    c.poly([(-30, 700), (300, 700), (300, 1330), (-30, 1330)], '#6d8aa0' if day else '#5b7486', 3)
    c.poly([(220, 700), (300, 700), (300, 1330), (220, 1330)], '#5a7488' if day else '#4a6070', 0)
    c.poly([(-30, 700), (300, 700), (300, 1330), (-30, 1330)], None, 3)
    c.poly([(-50, 660), (330, 660), (330, 708), (-50, 708)], '#3c4b58', 3)
    c.poly([(30, 820), (200, 820), (200, 980), (30, 980)], '#3a4a5c' if day else '#18202c', 3)
    c.stroke([(115, 820), (115, 980)], 3)
    c.poly([(20, 740), (200, 740), (200, 790), (20, 790)], '#d8cfb4', 3)
    text(c, 'SECURITY', 32, 777, 22, '#7a2318', 2)
    c.poly([(80, 714), (290, 714), (290, 732), (80, 732)], mixc('#59606a', '#f4fbff', power), 2.5)
    c.poly([(250, 1340), (640, 1340), (640, 1372), (250, 1372)], '#7a5236', 3)
    for x in (272, 610):
        c.tube([(x, 1372), (x, 1520)], 18, '#5e3e28', 3)
    c.poly([(330, 1318), (520, 1312), (524, 1340), (326, 1342)], '#6b1f1f', 3)
    c.poly([(338, 1306), (512, 1300), (516, 1316), (334, 1320)], '#efe6cf', 2)
    c.stroke([(540, 1332), (600, 1322)], 4, '#1e3a8a')


# ================================================================== the building (Part 1), also by day
BX0, BX1 = 120.0, 960.0


def building(c, t, fourth=False, lit4=0.0, her=None, day=False):
    if day:
        c.vgrad(0, 1300, '#6fa8d8', '#e6eef2')
        c.oval(880, 180, 70, 70, '#fff3c4', 0)
        for k, (cx, cy, r) in enumerate(((240, 140, 200), (760, 90, 230))):
            c.oval(cx + (6 * t + 41 * k) % 60 - 30, cy, r * 1.3, r * 0.34, '#f6f8fa', 0)
        for k in range(3):                             # birds crossing the morning sky
            bx = (120 * t + 260 * k) % 1400 - 200
            by = 330 + 40 * k + 10 * math.sin(t * 3 + k)
            fl = 14 * math.sin(t * 11 + k)
            c.stroke([(bx - 22, by - fl), (bx, by), (bx + 22, by - fl)], 4, '#2a2a30')
    else:
        c.vgrad(0, 1300, '#0b1228', '#25335e')
        for k, (cx, cy, r) in enumerate(((240, 140, 200), (760, 90, 230), (980, 260, 150))):
            c.oval(cx + (6 * t + 41 * k) % 60 - 30, cy, r * 1.3, r * 0.34, '#182348', 0)
        c.oval(180, 220, 58, 58, '#dfe5f2', 0)
    top = 250 if fourth else 550
    WALLB, SIDE, LINE = '#d9c9a8', '#b8a684', '#8d7d60'
    c.poly([(BX0, top), (BX1, top), (BX1, 1750), (BX0, 1750)], WALLB, 3)
    c.poly([(BX1 - 60, top), (BX1, top), (BX1, 1750), (BX1 - 60, 1750)], SIDE, 0)
    if fourth:
        c.poly([(BX0, 250), (BX1, 250), (BX1, 550), (BX0, 550)], '#6f695e', 3)
        c.blob([(BX0, 250), (400, 300), (300, 450), (BX0, 520)], '#4d483f', 0, n=4)
        c.blob([(BX1, 260), (760, 330), (900, 500)], '#4d483f', 0, n=3)
        for pts in ([(200, 260), (240, 330), (226, 400)], [(880, 300), (850, 380), (870, 470)]):
            c.stroke(pts, 3, '#4e483e')
    c.poly([(BX0 - 14, top - 30), (BX1 + 14, top - 30), (BX1 + 14, top), (BX0 - 14, top)], '#c9b994', 3)
    c.poly([(700, top - 190), (860, top - 190), (860, top - 30), (700, top - 30)], '#2a2c30', 3)
    c.oval(780, top - 190, 80, 18, '#3a3d44', 3)
    floors = [(1150, '1'), (850, '2'), (550, '3')] + ([(250, '4')] if fourth else [])
    for fy, name in floors:
        c.stroke([(BX0, fy), (BX1, fy)], 6, LINE)
        for k, wx in enumerate((190, 330, 650, 790)):
            on = (name == '2' and k == 3) or (name == '1' and k == 0)
            col = '#5f7c98' if day else ('#c9a858' if on else '#1a2234')
            if name == '4':
                col = mixc('#06070b', '#e8f1ff', lit4) if k == 2 else '#06070b'
            c.poly([(wx - 50, fy + 70), (wx + 50, fy + 70), (wx + 50, fy + 210), (wx - 50, fy + 210)], col, 3)
            if name == '4' and k == 2 and her:
                her(c, wx, fy + 210)
            c.stroke([(wx, fy + 70), (wx, fy + 210)], 3)
            if name != '4':
                c.poly([(wx - 70, fy + 222), (wx + 70, fy + 222), (wx + 70, fy + 290), (wx - 70, fy + 290)], None, 3, LINE)
                for q in range(8):
                    c.stroke([(wx - 70 + q * 20, fy + 222), (wx - 70 + q * 20, fy + 290)], 2, LINE)
        if name != '4':
            text(c, f'{name}01', BX0 + 14, fy + 40, 20, '#6d5f48', 1.6)
    sw = 14 * math.sin(t * 1.6)
    c.blob([(740, 1072), (840, 1072), (836 + sw, 1130), (790 + sw * 1.2, 1150), (744 + sw, 1126)], '#a33c4c', 2.5, n=4)
    if day:                                            # washing on the first floor, swaying
        for k, col in enumerate(('#e8d24a', '#4a8ad8', '#ffffff')):
            s2 = 10 * math.sin(t * 1.9 + k)
            c.poly([(260 + k * 60, 1372), (300 + k * 60, 1372), (302 + k * 60 + s2, 1430), (258 + k * 60 + s2, 1430)], col, 2.5)
    c.poly([(500, top), (580, top), (580, 1450), (500, 1450)], '#c7b691', 3)
    for fy, _ in floors:
        on = 0.0 if day else (0.6 + 0.4 * math.sin(t * 5 + fy)) if fy != 250 else 0.0
        c.poly([(515, fy + 90), (565, fy + 90), (565, fy + 200), (515, fy + 200)], mixc('#141a26' if not day else '#4a5a6a', '#d9c27a', on), 3)
        num = {1150: '1', 850: '2', 550: '3', 250: '4'}[fy]
        c.oval(540, fy + 246, 34, 34, '#efe6cf' if fy != 250 else '#9a9486', 3)
        text(c, num, 527, fy + 262, 36, '#7a2318' if fy != 250 else '#1a1014', 3)
    c.poly([(BX0, 1450), (BX1, 1450), (BX1, 1750), (BX0, 1750)], '#4a4e58' if day else '#262a33', 3)
    for x in (BX0, 360, 720, BX1 - 40):
        c.poly([(x, 1450), (x + 40, 1450), (x + 40, 1750), (x, 1750)], '#bfae8a', 3)
    c.poly([(470, 1510), (610, 1510), (610, 1750), (470, 1750)], '#1c1e26' if day else '#07080c', 3)
    for k in range(5):
        c.stroke([(476 + k * 6, 1730 - k * 44), (604 - k * 6, 1730 - k * 44)], 2.5, '#2a2d36')
    c.blob([(200, 1700), (230, 1640), (300, 1630), (330, 1700)], '#7d2b2b', 3, n=4)
    for x in (212, 318):
        c.oval(x, 1712, 26, 26, '#15161a', 3)
    c.poly([(0, 1750), (1080, 1750), (1080, 1920), (0, 1920)], '#7a7264' if day else '#5b5449', 0)
    c.stroke([(0, 1750), (1080, 1750)], 4, '#3e3a34')
    for x in (60, 1020):
        c.poly([(x - 40, 1760), (x + 40, 1760), (x + 30, 1830), (x - 30, 1830)], '#9a4f2c', 3)
        for k in range(5):
            c.oval(x - 40 + k * 20, 1730 - 12 * (k % 2) + 4 * math.sin(t * 1.4 + k), 22, 34, '#2f5a32', 2.5)


# ================================================================== her (Part 1)
SHAWL, SHAWL_SH, BORDER, SKIN_G = '#77726a', '#56524c', '#5a2b30', '#c3c9d2'


def shawl_woman(c, x, y, h, t, lift=0.0, hand=0.0, tilt=0.0):
    u = h / 1000.0
    a = math.radians(tilt)
    sway = 6 * math.sin(2 * math.pi * t / 3.7)

    def P(px, py):
        py2 = py - lift
        return (x + (px + sway * (-py / 1000.0)) * u, y + py2 * u)

    def Hd(px, py):
        dx, dy = px, py + 840
        return P(dx * math.cos(a) - dy * math.sin(a), dx * math.sin(a) + dy * math.cos(a) - 840)

    M = lambda F, pts: [F(px, py) for px, py in pts]
    hem = [(150 + 10 * math.sin(t * 2.1), -30), (90, -10 + 8 * math.sin(t * 2.7)), (20, -26), (-50, -8 + 8 * math.sin(t * 2.4 + 1)),
           (-120, -24), (-160 + 10 * math.sin(t * 1.9), -36)]
    body = [(-96, -840), (-120, -760), (-150, -500), (-170, -200)] + hem[::-1] + [(170, -200), (150, -500), (120, -760), (96, -840)]
    c.blob(M(P, body), SHAWL, 3, n=4)
    c.blob(M(P, [(30, -820), (120, -760), (150, -500), (170, -200), (150, -30), (80, -60), (60, -500)]), SHAWL_SH, 0, n=4)
    c.stroke(M(P, [(-150, -60), (-20, -40), (150, -50)]), 9 * u + 2, BORDER)
    for px in (-110, -40, 40, 110):
        c.stroke(M(P, [(px * 0.6, -760), (px * 0.85, -420), (px, -80)]), max(1.5, 3 * u), SHAWL_SH)
    if hand > 0.02:
        e = ease(min(1.0, hand))
        sx, sy = 70, -560
        wx, wy = 60 + 50 * e, -420 - 360 * e
        c.tube(M(P, [(sx, sy), ((sx + wx) / 2 + 30, (sy + wy) / 2 + 40 * (1 - e)), (wx, wy)]), 22 * u, SKIN_G, 2.5)
        for k in range(4):
            ang = -1.9 + k * 0.28 + 0.15 * math.sin(t * 3 + k)
            c.stroke(M(P, [(wx, wy), (wx + 58 * math.cos(ang), wy + 58 * math.sin(ang))]), max(1.5, 7 * u), SKIN_G)
        c.tube(M(P, [(sx - 20, sy), (sx + 40, sy + 10)]), 40 * u, SHAWL, 2.5)
    c.blob(M(Hd, [(-104, -820), (-110, -930), (-70, -1000), (0, -1018), (70, -1000), (110, -930), (104, -820), (60, -800), (-60, -800)]),
           SHAWL, 3, n=5)
    c.blob(M(Hd, [(-62, -830), (-68, -920), (-36, -966), (0, -972), (36, -966), (68, -920), (62, -830), (0, -812)]), '#08080c', 0, n=5)
    c.blob(M(Hd, [(-30, -836), (0, -822), (30, -836), (18, -812), (-18, -812)]), SKIN_G, 0, n=4)
    c.stroke(M(Hd, [(-104, -820), (-110, -930), (-70, -1000), (0, -1018), (70, -1000), (110, -930), (104, -820)]), 8 * u + 2, BORDER)


def shawl_face(c, cx, cy, s, t, open_=0.0, tilt=0.0, reveal=1.0):
    a = math.radians(tilt)

    def F(px, py):
        return (cx + (px * math.cos(a) - py * math.sin(a)) * s, cy + (px * math.sin(a) + py * math.cos(a)) * s)

    M = lambda pts: [F(px, py) for px, py in pts]
    c.blob(M([(0, -560), (300, -500), (470, -200), (520, 300), (480, 900), (-480, 900), (-520, 300), (-470, -200), (-300, -500)]), SHAWL, 5, n=6)
    c.stroke(M([(-470, 860), (-500, 300), (-450, -200), (-290, -480), (0, -540), (290, -480), (450, -200), (500, 300), (470, 860)]), 34 * s, BORDER)
    c.blob(M([(0, -430), (230, -380), (350, -120), (360, 300), (320, 900), (-320, 900), (-360, 300), (-350, -120), (-230, -380)]), '#050507', 0, n=6)
    if reveal <= 0.02:
        return
    sk = mixc('#050507', '#b4bcc8', reveal)
    sh = mixc('#050507', '#7f8898', reveal)
    face = [(0, -300), (140, -270), (200, -120), (196, 80), (150, 280), (70, 400), (0, 430), (-70, 400), (-150, 280), (-196, 80),
            (-200, -120), (-140, -270)]
    c.blob(M(face), sk, 4, n=6)
    for sg in (-1, 1):
        c.blob(M([(sg * 70, 100), (sg * 170, 60), (sg * 160, 250), (sg * 100, 300)]), sh, 0, n=4)
        c.blob(M([(sg * 20, -90), (sg * 90, -128), (sg * 168, -90), (sg * 160, -10), (sg * 90, 20), (sg * 30, -20)]), mixc('#050507', '#3a2a34', reveal), 0, n=5)
        jx = 2 * math.sin(t * 23 + sg)
        c.oval(*F(sg * 92 + jx, -56), 40 * s, 26 * s, mixc('#050507', '#f4f7fb', reveal), 0, rot=a - sg * 0.12)
        c.oval(*F(sg * 92 + jx, -56), 16 * s, 10 * s, mixc('#050507', '#ffffff', reveal), 0, rot=a - sg * 0.12)
        c.stroke(M([(sg * 30, -128), (sg * 90, -142), (sg * 150, -116)]), 8, mixc('#050507', '#2a2a30', reveal))
    c.stroke(M([(0, -10), (-18, 120), (8, 140)]), 4, sh)
    d = 220 * open_
    c.blob(M([(-90, 236), (0, 226), (90, 236), (70, 262 + d * 0.8), (20, 280 + d), (-30, 272 + d * 0.95), (-70, 258 + d * 0.8)]), '#020203', 4, n=5)
    c.stroke(M([(-84, 238), (0, 226), (84, 238)]), 5, mixc('#050507', '#5a4650', reveal))
    for pts, wd in (([(-120, -330), (-190, -60), (-160, 300), (-210, 700)], 34), ([(110, -320), (180, -40), (150, 320), (200, 700)], 30),
                    ([(-20, -330), (-40, -180), (-10, -60)], 12), ([(60, -320), (80, -150), (50, 20)], 10)):
        c.tube(M(pts), wd * s, '#0b0b10', 0)


# ================================================================== new places
SN, SR0, SD0, SQ = 22, 70.0, 42.0, 0.9          # stairs: steps, first riser, first tread, shrink per step


def stair_y(k):
    """Screen y of the front edge of step k's tread (k may be fractional), and the scale there."""
    f = (1 - SQ ** k) / (1 - SQ)
    return 1880 - (SR0 + SD0) * f, SQ ** k


def stairwell(c, t, upper=False, bulb=1.0, her_at=None):
    """A narrow concrete stairwell seen from the bottom of a flight, the steps going up and away. upper=False: the
    landing of the third floor at the top with its number plate "3" and a weak swinging bulb. upper=True: there is no
    landing: the steps go on into the dark, the walls get old and cracked, cobwebs, a dead bulb, a blank plate."""
    c.vgrad(0, 1920, '#6e6656' if not upper else '#4a4640', '#8b8170' if not upper else '#55504a')
    n = SN if not upper else 30
    edges = []
    for k in range(n + 1):
        y, s = stair_y(k)
        edges.append((y, 640 * s, s))
    ytop = edges[-1][0]
    # side walls: darker strips that close in towards the top
    c.poly([(-10, 1920), (540 - edges[0][1] - 10, 1920), (540 - edges[-1][1] - 30, ytop - 900), (-10, ytop - 900)], '#5d5648' if not upper else '#3c3934', 0)
    c.poly([(1090, 1920), (540 + edges[0][1] + 10, 1920), (540 + edges[-1][1] + 30, ytop - 900), (1090, ytop - 900)], '#544d40' if not upper else '#35322e', 0)
    for pts in ([(80, 700), (130, 900), (100, 1100)], [(980, 520), (940, 760), (990, 980)], [(200, 300), (260, 420)]):
        c.stroke(pts, 3, '#3c362c')
    if upper:
        for pts in ([(60, 420), (150, 560), (120, 720), (170, 860)], [(1000, 300), (930, 470), (960, 640)]):
            c.stroke(pts, 4, '#1c1a18')
        for (cx, cy, sg) in ((0, 120, 1), (1080, 160, -1)):            # cobwebs in the corners
            for r in (80, 150, 220):
                c.stroke([(cx, cy + r), (cx + sg * r * 0.7, cy + r * 0.7), (cx + sg * r, cy)], 2, '#a9a49a')
            for a in (0.2, 0.7, 1.2):
                c.stroke([(cx, cy), (cx + sg * 240 * math.cos(a), cy + 240 * math.sin(a))], 2, '#a9a49a')
    else:
        # the landing wall of the third floor, the plate and a vent
        c.poly([(540 - edges[-1][1] - 30, ytop - 900), (540 + edges[-1][1] + 30, ytop - 900), (540 + edges[-1][1] + 30, ytop),
                (540 - edges[-1][1] - 30, ytop)], '#a89c84', 3)
        c.oval(540, ytop - 300, 46, 46, '#efe6cf', 3)
        text(c, '3', 524, ytop - 282, 46, '#7a2318', 3)
        c.poly([(470, ytop - 560), (610, ytop - 560), (610, ytop - 470), (470, ytop - 470)], '#1c2030', 3)
        for q in range(4):
            c.stroke([(474, ytop - 548 + q * 22), (606, ytop - 548 + q * 22)], 3, '#6e6656')
        c.poly([(540 + edges[-1][1] + 30, ytop - 700), (1090, ytop - 760), (1090, ytop + 40), (540 + edges[-1][1] + 30, ytop)], '#2a2620', 0)
    # the steps from the top down (the nearer ones cover the farther ones)
    for k in range(n - 1, -1, -1):
        y0, w0, s0 = edges[k]
        y1, w1, s1 = edges[k + 1]
        rise = SR0 * s0
        shade = 1.0 if not upper else max(0.0, 1 - k / n * 1.2)
        tread = mixc('#120f0c', '#b0a690', shade * (0.75 + 0.25 * (1 - k / n)))
        riser = mixc('#0a0908', '#7f7564', shade)
        c.poly([(540 - w0, y0 - rise), (540 + w0, y0 - rise), (540 + w1, y1), (540 - w1, y1)], tread, 2)
        c.poly([(540 - w0, y0), (540 + w0, y0), (540 + w0, y0 - rise), (540 - w0, y0 - rise)], riser, 2)
        if not upper or k < n * 0.6:
            c.stroke([(540 - w0, y0 - rise), (540 + w0, y0 - rise)], 3 * s0 + 1, mixc('#120f0c', '#d4cab2', shade))
    # the railing on the right: a rail and a bar on every step
    for k in range(0, n, 1):
        y0, w0, s0 = edges[k]
        x = 540 + w0 - 30 * s0
        if upper and k > n * 0.7:
            break
        c.stroke([(x, y0 - SR0 * s0), (x, y0 - SR0 * s0 - 330 * s0)], 6 * s0 + 1.5, '#2a2c2e')
    rail = [(540 + w - 30 * s, y - SR0 * s - 330 * s) for (y, w, s) in edges[:int(n * (0.7 if upper else 1.0))]]
    c.stroke(rail, 14, '#3a2a1e')
    if her_at is not None:
        her_at(c, edges)
    # the bulb on its wire
    sw = 0.06 * math.sin(t * 1.7)
    bx, by = 540 + 330 * math.sin(sw), 250 + 330 * math.cos(sw) - 330 + 120
    c.stroke([(540, -10), (bx, by - 40)], 3, '#121212')
    c.oval(bx, by - 30, 16, 16, '#2a2a2a', 2)
    c.oval(bx, by, 26, 30, mixc('#3a3a36', '#fff2c0', bulb), 2.5)
    return (bx, by)


def door404(c, t, open_=0.0):
    """A dead corridor that should not exist: cracked damp walls, dust on the floor, an old wooden door with a brass
    plate "404". open_ 0..1: the door swings inwards on its left hinge; behind it, the cold light of a tube."""
    c.vgrad(0, 1920, '#5a5446', '#4a4438')
    for pts in ([(80, 200), (140, 500), (110, 800)], [(950, 300), (900, 620)], [(860, 1300), (930, 1420)]):
        c.stroke(pts, 4, '#2e2a22')
    c.blob([(0, 900), (200, 980), (160, 1300), (0, 1360)], '#3e3a2e', 0, n=4)
    c.blob([(1080, 400), (900, 520), (980, 800), (1080, 760)], '#3e3a2e', 0, n=4)
    c.poly([(0, 1500), (1080, 1500), (1080, 1920), (0, 1920)], '#2e2a24', 0)
    for k in range(6):
        c.stroke([(540 + (k - 2.5) * 140, 1500), (540 + (k - 2.5) * 420, 1920)], 2.5, '#24201b')
    for k in range(9):                                 # dust specks drifting
        dx = (17 * t * (1 + k % 3) + 137 * k) % 1080
        dy = 300 + (97 * k + 23 * t) % 1100
        c.oval(dx, dy, 3, 3, '#cfc6b0', 0)
    X0, X1, Y0, Y1 = 330, 750, 520, 1500
    c.poly([(X0 - 40, Y0 - 40), (X1 + 40, Y0 - 40), (X1 + 40, Y1), (X0 - 40, Y1)], '#3a2616', 3)
    c.poly([(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)], '#050507', 3)
    e = ease(open_)
    if e > 0.01:                                       # the cold light inside, the empty chair far in
        g = e
        c.poly([(X0 + 60, Y0 + 80), (X1 - 40, Y0 + 80), (X1 - 40, Y1), (X0 + 60, Y1)], mixc('#050507', '#2e3d48', g), 0)
        c.poly([(560, 1080), (660, 1080), (660, 1110), (560, 1110)], mixc('#050507', '#b8bec2', g), 2)
        for x in (566, 652):
            c.stroke([(x, 1110), (x, 1220)], 5, mixc('#050507', '#9aa0a4', g))
        c.poly([(566, 960), (654, 960), (660, 1080), (560, 1080)], mixc('#050507', '#c8ccd0', g), 2)
        c.poly([(500, 1150), (720, 1150), (720, 1175), (500, 1175)], mixc('#050507', '#5a3c26', g), 2)
    w = (X1 - X0) * (1 - 0.82 * e)
    drop = 70 * e
    door = [(X0, Y0), (X0 + w, Y0 - drop), (X0 + w, Y1 + drop * 1.3), (X0, Y1)]
    c.poly(door, '#6a4426', 3)
    if w > 80:
        for (a, b) in ((0.12, 0.42), (0.55, 0.88)):
            c.poly([(X0 + w * 0.15, Y0 + (Y1 - Y0) * a - drop * 0.15 * a), (X0 + w * 0.85, Y0 + (Y1 - Y0) * a - drop * 0.85 * a),
                    (X0 + w * 0.85, Y0 + (Y1 - Y0) * b + drop * 0.6 * b), (X0 + w * 0.15, Y0 + (Y1 - Y0) * b + drop * 0.1 * b)],
                   '#5a381f', 2.5)
        px, py = X0 + w * 0.5, Y0 + 230 - drop * 0.5
        c.poly([(px - 90 * w / 420, py - 46), (px + 90 * w / 420, py - 46), (px + 90 * w / 420, py + 34), (px - 90 * w / 420, py + 34)], '#b8913a', 3)
        if w > 300:
            text(c, '404', px - 66, py + 18, 46, '#2a1a0c', 3)
        c.oval(X0 + w * 0.88, Y0 + 520, 16, 16, '#b8913a', 2.5)
    return (X0, X1, Y0, Y1)


def room404(c, t, rock=1.0, power=0.5):
    """Behind the door: a room like his gate booth, abandoned for years: a tube light buzzing weakly, an iron
    cupboard, a calendar from 2006, the desk with the open register and Shankar's black cap, and a plastic chair
    that is still rocking as if someone just got up from it."""
    c.vgrad(0, 1920, '#3a4a56', '#2c3842')
    c.poly([(0, 1380), (1080, 1380), (1080, 1920), (0, 1920)], '#2a2622', 0)
    c.stroke([(0, 1380), (1080, 1380)], 4, '#1a1816')
    c.poly([(140, 300), (940, 300), (940, 330), (140, 330)], '#1c2228', 0)
    c.poly([(300, 340), (780, 340), (780, 362), (300, 362)], mixc('#4a5058', '#f4fbff', power), 2.5)
    c.poly([(60, 620), (300, 620), (300, 1380), (60, 1380)], '#4e5a52', 3)              # iron cupboard
    c.stroke([(180, 620), (180, 1380)], 3)
    c.poly([(760, 560), (940, 560), (940, 800), (760, 800)], '#d9d0b8', 3)              # the old calendar
    c.poly([(760, 560), (940, 560), (940, 610), (760, 610)], '#7a2318', 0)
    text(c, '2006', 800, 600, 30, '#f2ead2', 2)
    for r in range(4):
        for q in range(5):
            c.oval(784 + q * 32, 650 + r * 38, 8, 8, '#5a5040', 0)
    c.stroke([(760, 560), (980, 420), (1080, 520)], 2, '#8f8a80')                    # cobweb from it
    c.stroke([(860, 560), (980, 420)], 2, '#8f8a80')
    # the chair, rocking on its back legs
    a = math.radians(4 * rock * math.sin(t * 3.1))
    cx, cy = 560, 1360

    def R(px, py):
        return (cx + px * math.cos(a) - py * math.sin(a), cy + px * math.sin(a) + py * math.cos(a))
    c.poly([R(-110, -420), R(110, -420), R(120, -230), R(-120, -230)], '#c8ccd0', 3)
    c.poly([R(-130, -230), R(130, -230), R(130, -200), R(-130, -200)], '#b8bcc0', 3)
    for px in (-120, 120):
        c.stroke([R(px, -200), R(px * 1.1, 20)], 8, '#9aa0a4')
    # the desk in front, the register open, the black cap
    c.poly([(220, 1300), (860, 1300), (860, 1350), (220, 1350)], '#5a3c26', 3)
    for x in (250, 830):
        c.tube([(x, 1350), (x, 1560)], 22, '#47301e', 3)
    c.poly([(330, 1270), (620, 1262), (626, 1300), (326, 1304)], '#6b1f1f', 3)
    c.poly([(340, 1254), (612, 1246), (618, 1270), (336, 1276)], '#e6d9b4', 2)
    c.blob([(680, 1296), (690, 1250), (750, 1238), (800, 1252), (806, 1296)], '#262626', 3, n=5)
    c.poly([(660, 1290), (720, 1286), (720, 1300), (660, 1304)], '#141414', 2)


def register_page(c, t, rows, old=False, live=None, prog=0.0):
    """The visitor register, close. rows = [(date, name, flat, time, font, colour)]. old=True: a yellowed, stained
    page. live = (date, name, flat, time): a row being written by a pen that moves by itself (prog 0..1)."""
    c.vgrad(0, 1920, '#5e3e28', '#4a301f')
    for k in range(9):
        c.stroke([(0, 200 + k * 220), (1080, 230 + k * 220)], 3, '#43291a')
    page = [(70, 380), (1010, 360), (1030, 1600), (60, 1620)]
    c.poly(page, '#e2cf9c' if old else '#efe6cf', 4)
    if old:
        c.blob([(800, 1200), (980, 1180), (1000, 1500), (760, 1560)], '#cbb37a', 0, n=4)
        c.blob([(90, 400), (260, 420), (200, 600), (80, 640)], '#d1ba82', 0, n=4)
    c.poly([(70, 380), (1010, 360), (1012, 460), (72, 480)], '#d0bd8c' if old else '#d9cfb4', 0)
    for s_, x in (('DATE', 100), ('NAAM', 330), ('FLAT', 640), ('TIME', 850)):
        text(c, s_, x, 438, 30, '#5a4a3a', 2)
    for k in range(10):
        y0 = 480 + k * 112
        c.stroke([(70, y0), (1012, y0 - 20)], 2.5, '#9fb4c8' if not old else '#a89a74')
    for x in (300, 610, 820):
        c.stroke([(x, 370), (x + 4, 1610)], 3, '#c96a6a' if not old else '#b08a6a')
    for k, (dt, nm, fl, tm, fc, col) in enumerate(rows):
        y0 = 560 + k * 112
        for xx, s_, sz in ((90, dt, 30), (330, nm, 40), (650, fl, 40), (850, tm, 34)):
            text(c, s_, xx, y0, sz, col, 2, fc)
    if live:
        k = len(rows)
        y0 = 560 + k * 112
        dt, nm, fl, tm = live
        text(c, dt, 90, y0, 30, '#141018', 2, cv2.FONT_HERSHEY_SCRIPT_SIMPLEX)
        nch = int(round(prog * len(nm)))
        text(c, nm[:nch], 330, y0, 56, '#141018', 3, cv2.FONT_HERSHEY_SCRIPT_SIMPLEX)
        (tw, _), _b = cv2.getTextSize(nm[:max(1, nch)], cv2.FONT_HERSHEY_SCRIPT_SIMPLEX, 56 / 30.0, 3)
        px = 330 + (tw if nch else 0) + 6
        py = y0 - 10 + 8 * math.sin(t * 19) + (0 if prog < 1 else -40 * min(1.0, (prog - 1) * 3))
        c.stroke([(px, py), (px + 90, py - 240)], 13, '#1e3a8a')          # the pen, held by nobody
        c.stroke([(px + 70, py - 186), (px + 120, py - 316)], 15, '#14285e')
        c.stroke([(px, py), (px + 8, py - 22)], 5, '#d8d8d8')


# ================================================================== acting
B0 = dict(la1=10, la2=8, ra1=10, ra2=8, lean=0, head=0, brow=0.1, smile=0.1, look=0.0)


def alive(P, t, ph=0.3, who='bhola'):
    m = mouth(who, t)
    P = dict(P)
    P['bob'] = P.get('bob', 0) + 4 * math.sin(2 * math.pi * t / 3.1 + ph) + 6 * m
    P['lean'] = P.get('lean', 0) + 0.8 * math.sin(2 * math.pi * t / 4.3 + ph)
    P['head'] = P.get('head', 0) + 1.5 * math.sin(2 * math.pi * t / 3.7 + ph) + 2.5 * m * math.sin(2 * math.pi * 2.2 * t)
    P['blink'] = max(P.get('blink', 0), toon.blink_at(t, ph))
    P['mouth'] = max(P.get('mouth', 0), m)
    return P


# morning: Bhola comes out from under the stilts into the courtyard, stops and looks up, counting the floors
MORN_WALK = toon.Walker([(T['morn'] + 0.1, 980, 1890, 0.5), (T['morn'] + 2.4, 700, 1890, 0.5, 0.0)])
# the gate by day: Kaka comes in through the open gate and stops at the desk, turned to Bhola
KAKA_IN = toon.Walker([(T['desk'] + 0.05, 640, 1250, 0.56), (T['desk'] + 2.3, 760, 1600, 0.86, -0.3)], rest=-0.3)
# night: Bhola walks from the courtyard into the dark stair door, his back to us
NIGHT_WALK = toon.Walker([(T['night'] + 0.2, 860, 1900, 0.62), (T['night'] + 2.0, 560, 1820, 0.5),
                          (T['stairs'] - 0.1, 540, 1745, 0.36)])
# the stairs: Bhola climbs away from us up the flight (the memory: Shankar climbs the same way)
_ys = [stair_y(k) for k in (0.6, 4.5, 9.0, 13.0)]
CLIMB = toon.Walker([(T['stairs'] + 0.0, 540, _ys[0][0] + 60, 1.05), (T['stairs'] + 1.6, 520, _ys[1][0], 1.05 * _ys[1][1] + 0.05),
                     (T['up'] - 0.1, 545, _ys[2][0], 1.05 * _ys[2][1] + 0.05)])
_y2, _y11 = stair_y(2.5), stair_y(11.0)
SHANK = toon.Walker([(T['flash'] + 0.1, 470, _y2[0], 0.74), (T['old'] - 0.1, 500, _y11[0], 0.74 * _y11[1] / _y2[1] + 0.04)])


def bhola_desk_pose(t):
    """He waits at the register, calls to Kaka and points at the page with his whole arm, then looks back at him."""
    a = T['l3']
    P = track(t, [(T['desk'], dict(B0, brow=0.7, smile=-0.3, look=0.3)), (a - 0.1, dict(B0, brow=0.8, smile=-0.3, la1=20, look=0.4)),
                  (a + 0.4, dict(B0, rf=70, ra2=-10, la1=18, brow=0.9, smile=-0.4, lean=4, look=0.6)),
                  (a + 1.2, dict(B0, rf=40, ra2=-30, la1=18, brow=0.9, smile=-0.4, lean=6, head=6, look=0.2)),
                  (a + L(3)['dur'] - 0.4, dict(B0, rf=55, ra2=-20, la1=60, la2=-40, brow=1.0, smile=-0.5, lean=3, look=0.6)),
                  (T['pages'], dict(B0, rf=30, la1=40, la2=-30, brow=1.0, smile=-0.5, look=0.6))])
    return alive(P, t)


def kaka_desk_pose(t):
    P = track(t, [(T['desk'], dict(B0, smile=0.2, brow=0.0)), (T['l3'] + 1.0, dict(B0, smile=0.0, brow=0.3, head=-4)),
                  (T['pages'], dict(B0, smile=-0.2, brow=0.6, head=-8, lf=20, look=-0.3))])
    return alive(P, t, 1.1, 'kaka')


def kaka_close_pose(t):
    """Heavy, slow: he takes off his glasses look, shakes his head, one open hand; on "Shankar" his head drops."""
    rest = dict(B0, brow=0.6, smile=-0.3, look=-0.4, head=-3)
    keys = [(T['kaka'] - 0.2, rest), (T['kaka'] + 0.4, dict(rest, la1=40, la2=-70, head=-6)),
            (T['kaka'] + 1.2, dict(rest, la1=55, la2=-60, head=4)), (T['bhola'], dict(rest, la1=30, la2=-40)),
            (T['kaka2'], dict(rest, brow=0.8)), (T['l6'] + 0.4, dict(rest, brow=1.0, smile=-0.5, head=-10, look=-0.6)),
            (T['flash'], dict(rest, brow=1.0, smile=-0.6, head=-14, look=-0.7, la1=20))]
    P = track(t, keys)
    P = alive(P, t, 1.1, 'kaka')
    if T['kaka'] < t < T['bhola']:                        # a slow shake of the head
        P['head'] += 5 * math.sin(2 * math.pi * 0.9 * (t - T['kaka']))
    return P


def bhola_close_pose(t):
    """'Mujhse pehle yahan kaun tha?': he leans in, a small swallow, brows up, the hand at his chest."""
    a = T['l5']
    P = track(t, [(T['bhola'], dict(B0, brow=0.7, smile=-0.3, look=0.5)), (a + 0.1, dict(B0, brow=0.9, smile=-0.4, lean=4, look=0.6, la1=30, la2=-100)),
                  (a + L(5)['dur'], dict(B0, brow=1.0, smile=-0.5, lean=5, look=0.7, la1=34, la2=-110, head=5)),
                  (T['kaka2'], dict(B0, brow=1.0, smile=-0.5, lean=5, look=0.7, la1=30, la2=-100, head=5))])
    return alive(P, t)


def climb_pose(t, start, who='bhola'):
    """Climbing with the torch held forward: the body leans into the stairs, the head turns this way and that."""
    P = dict(B0, lean=6, rf=60, ra2=-10, head=4 * math.sin(t * 1.3), brow=0.8)
    return alive(P, t, 0.7, who)


def panic_pose(t):
    a = T['panic']
    up = dict(B0, rf=80, ra2=-20, la1=24, la2=-40, head=-14, brow=1.0, smile=-0.6, look=0.0, lean=-4, mouth=0.3)
    P = track(t, [(a, dict(up, head=-6)), (a + 0.5, up), (a + 1.1, dict(up, look=0.7, head=-10)), (a + 1.7, dict(up, look=-0.6, head=-12)),
                  (T['door'], dict(up, look=0.0, head=-16))])
    P = alive(P, t)
    P['bob'] += 2.4 * math.sin(2 * math.pi * 8.5 * t)            # he trembles
    return P


def torch(c, hand, s, ang=-1.2, power=1.0):
    """A torch in the hand, pointing at ang (radians, screen); returns the point where the beam starts."""
    hx, hy = hand
    dx, dy = math.cos(ang), math.sin(ang)
    tip = (hx + dx * 70 * s, hy + dy * 70 * s)
    c.tube([(hx - dx * 30 * s, hy - dy * 30 * s), tip], 26 * s, '#3a3a40', 2.5)
    c.oval(tip[0], tip[1], 16 * s, 16 * s, mixc('#5a5a50', '#fff6d0', power), 2)
    return tip


def day_backdrop(c, t, side='left'):
    """Behind a close-up at the gate by day: the booth wall, the gate bars, the bright street and the neem."""
    c.vgrad(0, 1920, '#9cc6e6', '#e8eef0')
    if side == 'left':                                  # behind Bhola: the booth and its window
        c.poly([(-40, 0), (440, 0), (440, 1920), (-40, 1920)], '#6d8aa0', 0)
        c.poly([(60, 380), (360, 380), (360, 700), (60, 700)], '#3a4a5c', 3)
        c.stroke([(210, 380), (210, 700)], 3)
        c.poly([(40, 250), (380, 250), (380, 280), (40, 280)], '#8a9098', 3)
    else:                                               # behind Kaka: the gate, the street, the neem
        for k in range(7):
            x = 40 + k * 110
            c.stroke([(x, 500), (x, 1500)], 10, '#2f3a38')
        c.stroke([(0, 760), (800, 760)], 12, '#2f3a38')
        for k, (cx, cy, r) in enumerate(((900, 300, 260), (1040, 520, 200))):
            c.oval(cx + 10 * math.sin(t * 1.2 + k), cy, r, r * 0.8, ('#3d7a3a', '#47883f')[k], 3)
        sx = (300 * t) % 1800 - 400
        c.blob([(sx, 1300), (sx + 40, 1230), (sx + 160, 1225), (sx + 200, 1300)], '#c43c3c', 3, n=4)


# ================================================================== frames
def scene(t):
    s = next((x for x in SHOTS if x['start'] <= t < x['end']), SHOTS[-1])
    sid, lt = s['id'], t - s['start']
    d = s['end'] - s['start']
    u = ease(min(1.0, lt / d))
    c = toon.Canvas(W, H)
    flash = 0.0
    if sid == 'recap':                                  # Part 1's last sight: the fourth floor, her in the lit window
        c.cam(1.2 + 0.12 * u, 560, 700 + 120 * u)

        def her(c_, wx, wy):
            shawl_woman(c_, wx, wy + 40, 210, t, hand=0.6 + 0.4 * math.sin(t * 1.4))
        building(c, t, fourth=True, lit4=1.0, her=her)
        img = toon.night(c.out(), 1.0, tint=(0.15, 0.2, 0.42), glows=[(*scr(c, 650, 390), 230 * c.z, (0.85, 0.95, 1.0), 0.9)])
    elif sid == 'morn':                                 # morning: three floors and the roof, nothing above
        c.cam(1.0, 540, 1000 - 60 * u)
        building(c, t, day=True)
        P = dict(B0, look=0.0, head=track(t, [(T['morn'] + 2.4, 0.0), (T['morn'] + 2.9, -14.0), (T['desk'], -16.0)]), brow=0.7, smile=-0.2)
        BHOLA.draw(c, t=t, **MORN_WALK.at(t), **alive(P, t))
        img = day_grade(c.out())
    elif sid == 'desk':                                 # the gate by day; Kaka walks in to the desk
        c.cam(1.06 + 0.04 * u, 540, 1080)
        gate_set(c, t, open_=1.0, power=0.0, day=True)
        KAKA.draw(c, t=t, **KAKA_IN.at(t), **kaka_desk_pose(t))
        BHOLA.draw(c, 330, 1610, 0.84, turn=0.3, t=t, **bhola_desk_pose(t))
        img = day_grade(c.out())
    elif sid in ('pages', 'old', 'write'):
        if sid == 'pages':                              # twenty years of nights: "404" in every hand
            c.cam(1.05 + 0.05 * u, 540, 700 + 560 * u)
            F = (cv2.FONT_HERSHEY_SCRIPT_SIMPLEX, cv2.FONT_HERSHEY_SCRIPT_COMPLEX, cv2.FONT_HERSHEY_SIMPLEX, cv2.FONT_HERSHEY_TRIPLEX)
            C = ('#2a3a6a', '#141018', '#7a1f1f', '#1f4a2a')
            years = ['14/11/06', '02/03/09', '19/07/11', '08/01/14', '25/09/16', '11/04/19', '30/12/21', '17/06/24', '09/12/26']
            rows = [(y, '', '404', '2:00', F[k % 4], C[(k * 3) % 4]) for k, y in enumerate(years)]
            register_page(c, t, rows)
            img = day_grade(c.out())
        elif sid == 'old':                              # Shankar's page, yellowed: his name and 404, nothing after
            c.cam(1.0 + 0.22 * u, 520, 860 - 120 * u)
            rows = [('12/11/06', 'Sharma ji', '102', '9:10', cv2.FONT_HERSHEY_SCRIPT_SIMPLEX, '#3a4a6a'),
                    ('13/11/06', 'Courier', '301', '4:40', cv2.FONT_HERSHEY_SCRIPT_SIMPLEX, '#3a4a6a'),
                    ('14/11/06', 'Shankar', '404', '2:00', cv2.FONT_HERSHEY_SCRIPT_COMPLEX, '#1a1010')]
            register_page(c, t, rows, old=True)
            img = toon.night(c.out(), 0.35, tint=(0.9, 0.8, 0.6), vignette=0.8)
        else:                                           # in room 404: under Shankar's line a new one writes itself
            c.cam(1.08 + 0.1 * u, 560, 880)
            rows = [('14/11/06', 'Shankar', '404', '2:00', cv2.FONT_HERSHEY_SCRIPT_COMPLEX, '#1a1010')]
            prog = min(1.25, max(0.0, (t - T['write'] - 0.3) / max(0.8, T['jump'] - T['write'] - 0.9)))
            register_page(c, t, rows, old=True, live=('10/12/26', 'Bhola', '', ''), prog=prog)
            img = toon.night(c.out(), 0.9, tint=(0.4, 0.5, 0.62), vignette=0.85,
                             glows=[(540, 300, 1100, TUBE, 0.55 + 0.1 * math.sin(t * 40))])
    elif sid in ('kaka', 'kaka2', 'bhola'):             # close-ups at the booth by day, turned to each other
        c.cam(1.0 + 0.05 * u, 540, 960)
        if sid == 'bhola':
            day_backdrop(c, t, 'left')
            BHOLA.draw(c, 400, 2620, 1.85, turn=0.3, t=t, **bhola_close_pose(t))
        else:
            day_backdrop(c, t, 'right')
            KAKA.draw(c, 660, 2640, 1.85, turn=-0.3, t=t, **kaka_close_pose(t))
        img = day_grade(c.out())
    elif sid == 'flash':                                # the memory, in sepia: Shankar follows her up the stairs
        c.cam(1.0 + 0.06 * u, 540, 1000)

        def her_at(c_, edges):
            k = 16 + 4 * ease(lt / d)
            y, s_ = stair_y(k)
            shawl_woman(c_, 640 - 60 * ease(lt / d), y, 1000 * s_ * 1.15, t, lift=8)
        stairwell(c, t, bulb=0.8, her_at=her_at)
        SHANKAR.draw(c, t=t, **SHANK.at(t), **climb_pose(t, T['flash'], 'shankar'))
        img = sepia(toon.night(c.out(), 0.5, tint=(0.7, 0.7, 0.7), glows=[(540, 560, 500, (1.0, 0.9, 0.6), 0.5)]), t)
    elif sid == 'night':                                # next night: Bhola goes in at the stair door with his torch
        c.cam(1.25 + 0.06 * u, 600, 1500)
        building(c, t)
        w = NIGHT_WALK.at(t)
        info = BHOLA.draw(c, t=t, **w, **alive(dict(B0, rf=50, ra2=-10, brow=0.7), t))
        tp = torch(c, info['hand_r'], w['s'], -1.7)
        sx, sy = scr(c, *tp)
        img = toon.night(c.out(), 1.0, tint=DARK, glows=[(*scr(c, 540, 1530), 260 * c.z, (1.0, 0.85, 0.55), 0.3),
                                                          (sx, sy - 80 * c.z, 260 * c.z, TORCH, 0.8)])
    elif sid in ('stairs', 'up'):
        upper = sid == 'up'
        if upper:                                       # what he sees: the steps go on into the dark
            c.cam(1.1 + 0.25 * u, 540, 1100 - 260 * u)
            stairwell(c, t, upper=True, bulb=0.0)
            tx = 540 + 120 * math.sin(t * 1.7)
            ty = 1250 - 260 * u + 60 * math.sin(t * 1.1)
            gx, gy = scr(c, tx, ty)
            img = toon.night(c.out(), 1.0, tint=(0.1, 0.12, 0.24), vignette=0.9, glows=[(gx, gy, 300, TORCH, 1.0)])
        else:
            c.cam(1.0 + 0.08 * u, 540, 1020 - 80 * u)
            bul = 0.75 + 0.25 * math.sin(t * 9) * (math.sin(t * 2.7) > 0.6)
            bx, by = stairwell(c, t, bulb=bul)
            w = CLIMB.at(t)
            info = BHOLA.draw(c, t=t, **w, **climb_pose(t, T['stairs']))
            hx, hy = info['hand_r']
            img = toon.night(c.out(), 1.0, tint=DARK, glows=[(*scr(c, bx, by), 420 * c.z, (1.0, 0.86, 0.55), 0.7 * bul),
                                                              (*scr(c, hx, hy - 300 * w['s']), 330 * c.z * w['s'] + 80, TORCH, 0.7)])
    elif sid == 'panic':                                # his face, lit from below by the torch, looking up
        c.cam(1.0 + 0.06 * u, 540, 960)
        stairwell(c, t, upper=True, bulb=0.0)
        P = panic_pose(t)
        info = BHOLA.draw(c, 460, 2640, 1.85, turn=0.15, t=t, **P)
        tp = torch(c, info['hand_r'], 1.85, -1.3)
        img = toon.night(c.out(), 1.0, tint=(0.12, 0.14, 0.28), vignette=0.85,
                         glows=[(tp[0], tp[1] - 120, 520, TORCH, 0.85), (520, 900, 380, TORCH, 0.45)])
    elif sid == 'door':                                 # the door of 404, his torch on it; it opens by itself
        c.cam(1.05 + 0.12 * u, 540, 1000)
        op = ease(min(1.0, max(0.0, (t - T['open']) / 1.4)))
        door404(c, t, op)
        tx, ty = 540 + 40 * math.sin(t * 2.3), 760 + 30 * math.sin(t * 1.7)
        gx, gy = scr(c, tx, ty)
        img = toon.night(c.out(), 1.0, tint=(0.12, 0.14, 0.28), vignette=0.85,
                         glows=[(gx, gy, 340, TORCH, 0.95), (*scr(c, 600, 1050), 300 * c.z, TUBE, 0.5 * op)])
    elif sid == 'room':                                 # inside: the empty chair still rocking, his cap, the register
        c.cam(1.0 + 0.2 * u, 540, 1000 + 140 * u)
        pw = 0.45 + 0.4 * (math.sin(t * 31) > 0.3)
        room404(c, t, rock=1.0 - 0.6 * u, power=pw)
        img = toon.night(c.out(), 1.0, tint=(0.2, 0.26, 0.4), vignette=0.8,
                         glows=[(540, 380, 900, TUBE, 0.6 * pw), (*scr(c, 470, 1262), 260 * c.z, TORCH, 0.6)])
    else:                                               # jump: her face, close and sudden
        c.vgrad(0, 1920, '#0a0c14', '#05060a')
        uu = ease_out(min(1.0, lt / 0.16))
        sc = 0.75 + 0.55 * uu + 0.05 * min(lt, 1.2)
        shake = math.exp(-lt * 3)
        shawl_face(c, 540 + 10 * math.sin(lt * 70) * shake, 900 + 60 * (1 - uu), sc, t, open_=0.2 + 0.8 * uu,
                   tilt=-6 + 5 * math.sin(lt * 37) * shake, reveal=0.4 + 0.6 * uu)
        img = toon.night(c.out(), 0.45, tint=(0.62, 0.7, 0.95), vignette=0.9)
        flash = 0.8 * math.exp(-lt / 0.07)
    return img, s, flash


SUB_Y = {'recap': 1700, 'morn': 520, 'desk': 1760, 'pages': 1720, 'kaka': 1640, 'kaka2': 1640, 'bhola': 1640, 'flash': 300,
         'old': 1720, 'night': 520, 'stairs': 300, 'up': 1700, 'panic': 1660, 'door': 1700, 'room': 1700, 'write': 1720}


class Composer:
    def __init__(self):
        self.badge = pill('रात की कहानी · PART 2', font(POP_B, 34))
        self.title = plain('फ़्लैट 404 की मेहमान', font(POP_B, 96), fg=(245, 242, 235, 255), stroke=9)
        self.handle = plain('@bablu.masterji', font(POP_M, 30), fg=(255, 255, 255, 150), stroke=2)
        self.card = EndText('PART 3', 'KAL SHAAM 6 BAJE')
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
        elif lt < 0.1 and s['id'] != 'jump':
            x *= 0.4 + 6 * lt
        if flash > 0:
            x = x * (1 - flash) + np.array((232, 240, 255), np.float32) * flash
        out = np.ascontiguousarray(np.clip(x, 0, 255).astype(np.uint8))
        if s['id'] == 'jump':
            dx, dy = int(16 * math.sin(lt * 83) * math.exp(-lt * 2.2)), int(12 * math.sin(lt * 67 + 1) * math.exp(-lt * 2.2))
            out = np.roll(np.roll(out, dx, axis=1), dy, axis=0)
        if t >= T['card']:
            out = self.card.draw(out, t - T['card'])
        if s['id'] != 'jump':
            blit(out, self.badge, W // 2 - self.badge.shape[1] // 2, 60, 1.0)
        a = min(1.0, max(0.0, (t - 0.4) / 0.3), max(0.0, (T['l1'] + 3.0 - t) / 0.4))
        if a > 0:
            blit(out, self.title, W // 2 - self.title.shape[1] // 2, 250 - self.title.shape[0] // 2, a)
        if t < T['card']:
            for it in self.subs:
                if it['start'] - 0.05 <= t < it['end']:
                    k = sum(1 for v in it['times'] if v <= t) - 1
                    im = it['states'][k + 1]
                    fade = min(1.0, (t - it['start'] + 0.05) / 0.12, (it['end'] - t) / 0.12)
                    sy = min(SUB_Y.get(s['id'], 1600), 1790)
                    blit(out, im, W // 2 - im.shape[1] // 2, sy - im.shape[0] // 2, fade)
        blit(out, self.handle, W // 2 - self.handle.shape[1] // 2, 1860, 1.0)
        return out


# ================================================================== sound
def ghost_voice(a):
    x = a + sfx.lp(a, 200) * 0.5
    x = x / (np.abs(x).max() + 1e-6) * 0.85
    return sfx.reverb(x, 0.42, sfx.IR_HALL)


def creak(d=1.3, f0=190.0):
    """A door swinging on a rusty hinge."""
    tt = np.arange(int(d * SR)) / SR
    f = f0 * (1 + 0.25 * np.sin(2 * np.pi * 1.3 * tt) + 0.06 * np.sin(2 * np.pi * 17 * tt))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sign(np.sin(ph)) * 0.4 + np.sin(ph * 2.01) * 0.3
    x = sfx.bp(x, 300, 3500)
    env = np.clip(tt / 0.1, 0, 1) * np.clip((d - tt) / 0.3, 0, 1) * (0.6 + 0.4 * np.sin(2 * np.pi * 2.1 * tt) ** 2)
    return sfx.reverb(x * env * 0.5, 0.3, sfx.IR_HALL)


def bangles(g=1.0, seed=1):
    """Her glass bangles clinking (the sound that comes back nearer each time, from Part 1)."""
    r = np.random.default_rng(seed)
    tt = np.arange(int(0.8 * SR)) / SR
    x = np.zeros(len(tt))
    for t0 in (0.0, 0.07, 0.32, 0.36):
        for f in (2350.0, 3120.0, 4410.0):
            u = np.clip(tt - t0 - r.uniform(0, 0.01), 0, None)
            x += np.sin(2 * np.pi * f * (1 + r.uniform(-0.02, 0.02)) * u) * np.exp(-u / 0.09) * (u > 0) * 0.15
    return sfx.reverb(x * g, 0.35, sfx.IR_HALL)


def scratch(d=1.5, seed=3):
    """A pen scratching on paper."""
    r = np.random.default_rng(seed)
    tt = np.arange(int(d * SR)) / SR
    x = sfx.bp(r.normal(0, 1, len(tt)), 2500, 7000)
    env = (0.5 + 0.5 * np.sin(2 * np.pi * 5.5 * tt + 2 * np.sin(2 * np.pi * 1.3 * tt))) ** 2
    return x * env * 0.12


def echo(x, wet=0.3):
    """A sound in the hollow stairwell (mono or stereo in, stereo out)."""
    if x.ndim == 2:
        x = x.mean(axis=0)
    return sfx.reverb(x, wet, sfx.IR_HALL)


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
        if Lr['who'] == 'ghost':
            wsp, lead = sfx.ghost_whisper(a)
            put(wsp, Lr['start'] - lead, 1.4, pan=0.55)
        elif Lr['n'] in (9, 10):                        # in the stairwell: his whisper echoes
            put(echo(a, 0.3), Lr['start'], 1.0)
        else:
            put(sfx.voice(a), Lr['start'], 1.0)
        vo[int(Lr['start'] * SR):int((Lr['start'] + Lr['dur']) * SR)] = 1
    env = smooth(smooth(vo, int(SR * 0.12)), int(SR * 0.12))
    duck = 1 - 0.5 * np.clip(env, 0, 1)
    quiet = np.ones(n)                                 # silence when the pen starts to write, and under the card
    for a, b in ((T['write'] + 0.1, T['jump']), (T['jump'] + 1.0, TOTAL + 1)):
        quiet[int(a * SR):int(min(n, b * SR))] = 0.0
    quiet = smooth(quiet, int(SR * 0.25))
    nightm = np.ones(n)                                # crickets only at night (not in the morning scenes)
    nightm[int(T['morn'] * SR):int(T['flash'] * SR)] = 0.0
    nightm = smooth(nightm, int(SR * 0.3))
    cr = sfx.crickets(TOTAL)
    wd = sfx.wind(TOTAL, 0.5)
    dr = sfx.drone(TOTAL, [(T['write'] + 0.1, T['jump'] + 0.05)])
    m = min(n, cr.shape[1], wd.shape[1], dr.shape[1])
    fade = np.clip(np.arange(m) / (SR * 1.0), 0, 1)
    bed = (cr[:, :m] * 0.9 * nightm[:m] + wd[:, :m] * 0.3) * quiet[:m] + dr[:, :m] * 0.3 * nightm[:m]
    out[:, :m] += bed * duck[:m] * fade
    tn = sfx.tune(TOTAL + 1, 'eerie', seed=404)       # the same soft music-box tune as Part 1 (one seed per story)
    m2 = min(m, tn.shape[1])
    out[:, :m2] += tn[:, :m2] * 0.15 * quiet[:m2] * (1 - 0.35 * np.clip(env[:m2], 0, 1)) * fade[:m2]
    # footsteps: Bhola in the courtyard, Kaka at the gate, Shankar on the stairs (memory), Bhola on the stairs (echo)
    for k in range(4):
        put(sfx.footstep(0.6), T['morn'] + 0.3 + k * 0.55, 0.35)
        put(sfx.footstep(0.6), T['desk'] + 0.3 + k * 0.5, 0.35, pan=0.3)
        put(sfx.footstep(0.7), T['night'] + 0.4 + k * 0.5, 0.4)
    for k in range(int((T['up'] - T['stairs']) / 0.5)):
        put(echo(sfx.footstep(0.8), 0.35), T['stairs'] + 0.2 + k * 0.5, 0.5)
    for k in range(int((T['old'] - T['flash']) / 0.55)):
        put(echo(sfx.footstep(0.6), 0.35), T['flash'] + 0.2 + k * 0.55, 0.3)
    put(sfx.whoosh(0.6), T['pages'], 0.35)
    put(sfx.choir(2.4), T['flash'] + 0.2, 0.22)
    put(bangles(1.0, 2), T['flash'] + 0.9, 0.3, pan=0.3)
    put(sfx.sting(), T['old'] + 0.4, 0.35)
    put(sfx.heartbeat(5, 96), T['stairs'] + 1.0, 0.4)
    put(bangles(1.0, 3), T['up'] + 0.6, 0.5, pan=-0.4)        # above him on the stairs
    put(sfx.strings(), T['up'] + 0.1, 0.35)
    put(sfx.heartbeat(6, 118), T['panic'], 0.55)
    put(sfx.riser(1.6), T['open'] - 1.4, 0.3)
    put(creak(1.6, 160.0), T['open'], 0.7, pan=-0.1)
    put(sfx.sting(), T['open'] + 0.3, 0.45)
    put(bangles(1.0, 4), T['room'] + 0.8, 0.7, pan=0.5)
    put(scratch(T['jump'] - T['write'] - 0.3), T['write'] + 0.3, 0.9)
    put(sfx.riser(1.4), T['jump'] - 1.4, 0.35)
    put(sfx.hit(), T['jump'], 1.0)
    put(sfx.strings(), T['jump'], 1.0)
    put(sfx.sting(), T['jump'], 0.6)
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
        print('TOTAL', round(TOTAL, 2))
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
    if cmd in ('video', 'mux'):
        out = HERE / 'out'
        out.mkdir(exist_ok=True)
        vid = HERE / 'video_noaudio.mp4'
        write_wav(HERE / 'mix.wav', mix())
        final = out / 'Raat_ki_Kahani_Flat_404_Part2.mp4'
        tmp = out / 'final.part.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(vid), '-i', str(HERE / 'mix.wav'), '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                        '-shortest', '-movflags', '+faststart', str(tmp)], check=True)
        os.replace(tmp, final)
        print('done', final, round(TOTAL, 2))


if __name__ == '__main__':
    main(sys.argv[1:])
