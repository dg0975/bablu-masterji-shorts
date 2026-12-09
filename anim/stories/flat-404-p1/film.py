"""'Flat 404 ki mehmaan', Part 1/3 ("Raat ki Kahani", horror, flat cartoon look, anim/gn/toon.py).

    python3 film.py plan            # print the timeline
    python3 film.py stills 3.2,9.5  # check frames
    python3 film.py video           # draw, mix, mux -> out/

Story (plan: topics/horror_series/flat-404.md): Shanti Vihar society has only three floors, yet every night someone
goes to flat 404. Bhola, the new night watchman, is alone at the gate at 2 AM. The tube light flickers: a woman in a
grey shawl is far out in the fog, then at the gate, then at his desk. "404, I have to go up." She writes only
"Flat 404" in the register and drifts into the dark stairwell. On the phone old Kaka says there is no fourth floor.
Bhola looks up: above the third floor a fourth row of windows, one lit, her in it. The tube light dies; a whisper
at his ear: "Bhola, you come up too." Her face. Cliffhanger.

Places (new for this story): the society gate seen from inside (guard booth, tube light, desk and register, iron
gate, fog and a street lamp outside, a neem tree), and the building front (stilt parking, three floors, stairwell
with a bulb, water tank; the impossible fourth floor in the reveal).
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
WHO = ['narrator', 'narrator', 'narrator', 'bhola', 'ghost', 'bhola', 'narrator', 'bhola', 'kaka', 'narrator', 'ghost']
# Bhola: the new night watchman. Thin, long face, khaki uniform with full sleeves and a dark collar, blue guard cap,
# small eyes, clean-shaven.
BHOLA = toon.Villager(skin='#b07a4e', kurta='#b39a63', lower='#8f7a4c', lower_kind='pants', hair='#1a1412', sleeves='full',
                      face='long', eye=0.72, collar='#6f5d36', cap='#2f4f8a')
DARK = (0.18, 0.23, 0.46)
TUBE = (0.78, 0.95, 1.0)           # the cold light of the tube light
LAMP = (1.0, 0.82, 0.5)            # the street lamp outside, sodium orange
PALE = (0.75, 0.85, 1.0)


def L(n):
    return LINES[n - 1]


def read_wav(path):
    o = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'],
                       capture_output=True, check=True).stdout
    return np.frombuffer(o, np.int16).astype(np.float64) / 32768


# ================================================================== timeline
def plan():
    T = dict(l1=0.7)
    T['l2'] = T['l1'] + L(1)['dur'] + 0.25
    T['gate'] = T['l2'] + L(2)['dur'] + 0.25           # the gate at night, Bhola walks to his desk
    T['l3'] = T['gate'] + 0.3
    T['bhola'] = T['l3'] + L(3)['dur'] + 0.2           # closer: he yawns and stretches
    T['l4'] = T['bhola'] + 0.9
    T['flick'] = T['l4'] + L(4)['dur'] + 0.15          # the tube light starts to flicker, he looks at the gate
    T['pov'] = T['flick'] + 0.6                       # the gate: she is far out in the fog, then at the bars
    T['p1'] = T['pov'] + 0.3
    T['p2'] = T['pov'] + 1.05
    T['two'] = T['pov'] + 2.0                          # she is at his desk
    T['take'] = T['two'] + 0.25
    T['l5'] = T['two'] + 0.65
    T['l6'] = T['l5'] + L(5)['dur'] + 0.2
    T['reg'] = T['l6'] + L(6)['dur'] + 0.15             # her hand writes in the register
    T['l7'] = T['reg'] + 0.3
    T['drift'] = T['l7'] + L(7)['dur'] + 0.2          # she drifts into the dark stairwell
    T['phone'] = T['drift'] + 1.8                      # Bhola phones Kaka
    T['l8'] = T['phone'] + 0.3
    T['l9'] = T['l8'] + L(8)['dur'] + 0.25
    T['l10'] = T['l9'] + L(9)['dur'] + 0.3
    T['look'] = T['l10'] + L(10)['dur'] + 0.05         # the building from below: a fourth floor, her in a window
    T['four'] = T['look'] + 1.15
    T['wave'] = T['look'] + 1.75
    T['dark'] = T['look'] + 2.7                        # close on Bhola; the tube light dies
    T['dies'] = T['dark'] + 0.55
    T['l11'] = T['dark'] + 1.5
    T['jump'] = T['l11'] + L(11)['dur'] + 0.35          # her face
    T['card'] = T['jump'] + 1.0
    T['end'] = T['card'] + EndText.LEN
    cuts = [('building', 0.0), ('gate', T['gate']), ('bhola', T['bhola']), ('pov', T['pov']), ('two', T['two']), ('reg', T['reg']),
            ('drift', T['drift']), ('phone', T['phone']), ('look', T['look']), ('dark', T['dark']), ('jump', T['jump'])]
    shots = [dict(id=a, start=s, end=(cuts[i + 1][1] if i + 1 < len(cuts) else T['end'])) for i, (a, s) in enumerate(cuts)]
    lines = [dict(n=n, who=WHO[n - 1], start=T[f'l{n}'], **L(n)) for n in range(1, 12)]
    return shots, lines, T


SHOTS, VLINES, T = plan()
TOTAL = T['end']
PLACE = dict(building='building', drift='building', look='building', gate='gate', pov='gate', two='gate', bhola='booth', phone='booth',
             dark='booth', reg='register', jump='her face')
for _s in SHOTS:                                      # the background each shot is drawn on (build.variety counts them)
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
    """World point -> screen pixel (for the light glows)."""
    return ((x - c.cx) * c.z + c.w / 2, (y - c.cy) * c.z + c.h / 2)


def text(c, s, x, y, size, color, thick=2.0, face=cv2.FONT_HERSHEY_DUPLEX):
    """Latin text drawn on the canvas at world point (x, y) (its left baseline), scaled with the camera."""
    sc = size * c.z * SS / 30.0
    px = int(((x - c.cx) * c.z + c.w / 2) * SS)
    py = int(((y - c.cy) * c.z + c.h / 2) * SS)
    cv2.putText(c.im, s, (px, py), face, sc, toon.rgb(color), max(1, int(thick * c.z * SS)), cv2.LINE_AA)


def tube_power(t):
    """The tube light: steady, flickering from T['flick'] (dark beats while she comes nearer), dead from T['dies']."""
    if t >= T['dies']:
        return 0.0
    if T['dies'] - 0.5 <= t:
        return 1.0 if math.sin(t * 53.0) > 0.1 else 0.08
    if T['flick'] <= t < T['two']:
        for a, b in ((T['flick'] + 0.15, T['flick'] + 0.25), (T['p1'] - 0.2, T['p1'] - 0.02), (T['p1'] + 0.5, T['p2'] - 0.05),
                     (T['two'] - 0.5, T['two'])):
            if a <= t < b:
                return 0.06
        return 0.85 + 0.15 * (math.sin(t * 61.0) > 0)
    if T['two'] <= t < T['reg'] + 3:
        return 0.92 + 0.08 * math.sin(t * 37.0)
    return 1.0 if (math.sin(t * 2.3) + math.sin(t * 7.1)) < 1.7 else 0.35


# ================================================================== the gate (seen from inside the society)
GROUND = 1200


def gate_set(c, t, open_=0.0, power=1.0, fog_k=1.0, lamp_on=1.0, things=()):
    """Sky with a clouded moon, houses and a street lamp outside in the fog, the boundary wall with the board, the
    iron gate (open_ 0..1: the right leaf swings in), the guard booth with its tube light, the desk with the
    register, a neem tree. things = draw functions called between the gate and the desk (people at the gate)."""
    c.vgrad(0, 1000, '#0d1530', '#2b3a68')
    c.oval(860, 260, 120, 120, '#3c5088', 0)
    c.oval(860, 260, 62, 62, '#e6ebf6', 0)
    for k, (cx, cy, r) in enumerate(((700, 300, 180), (980, 200, 150), (280, 170, 220), (80, 360, 160), (560, 80, 190))):
        c.oval(cx + (7 * t + 37 * k) % 60 - 30, cy, r * 1.3, r * 0.34, '#1a2650', 0)
    # houses across the street, one window lit
    for x0, x1, top in ((-40, 260, 760), (240, 470, 820), (460, 720, 740), (700, 980, 800), (960, 1120, 770)):
        c.poly([(x0, 1010), (x1, 1010), (x1, top), (x0, top)], '#141c30', 0)
        c.poly([(x0 - 10, top), (x1 + 10, top), (x1 + 10, top + 16), (x0 - 10, top + 16)], '#101626', 0)
    c.poly([(560, 800), (610, 800), (610, 850), (560, 850)], '#e9c46e', 0)
    c.poly([(0, 1010), (1080, 1010), (1080, GROUND), (0, GROUND)], '#2c2f3a', 0)          # the street
    for k in range(6):
        c.poly([(80 + k * 190, 1100), (180 + k * 190, 1100), (178 + k * 190, 1108), (82 + k * 190, 1108)], '#6c6c66', 0)
    # street lamp outside, right of the gate
    c.tube([(760, 1120), (760, 600), (730, 560), (680, 556)], 14, '#3a3d46', 3)
    c.oval(668, 566, 34, 15, mixc('#4a4a44', '#ffd88a', lamp_on), 3)
    # fog drifting along the street
    for k in range(5):
        fx = (40 * t * (0.6 + 0.15 * k) + 300 * k) % 1600 - 300
        c.oval(fx, 1040 + 22 * k, 320, 40, mixc('#2c3450', '#5d6a8c', 0.5 * fog_k), 0)
    # boundary wall and pillars
    WALL, WALL_SH, CAPC = '#cdb990', '#a8946c', '#e2d3b0'
    for x0, x1 in ((-20, 360), (880, 1100)):
        c.poly([(x0, 900), (x1, 900), (x1, GROUND), (x0, GROUND)], WALL, 3)
        c.poly([(x0, 886), (x1, 886), (x1, 906), (x0, 906)], CAPC, 3)
        c.poly([(x0, 1150), (x1, 1150), (x1, GROUND), (x0, GROUND)], WALL_SH, 0)
    c.poly([(900, 950), (1072, 950), (1072, 1030), (900, 1030)], '#1f4d7a', 3)                 # the society board
    text(c, 'SHANTI', 918, 984, 24, '#f2ead2', 2)
    text(c, 'VIHAR', 930, 1018, 24, '#f2ead2', 2)
    for x0 in (340, 860):
        c.poly([(x0, 760), (x0 + 56, 760), (x0 + 56, GROUND + 10), (x0, GROUND + 10)], WALL, 3)
        c.poly([(x0 - 10, 744), (x0 + 66, 744), (x0 + 66, 764), (x0 - 10, 764)], CAPC, 3)
        c.oval(x0 + 28, 724, 22, 22, '#9aa2a8', 3)
        c.stroke([(x0 + 10, 800), (x0 + 10, GROUND)], 3, WALL_SH)
    # the iron gate: two leaves of bars; the right leaf swings inward (narrower as it opens)
    IRON = '#2f3a38'
    lw_ = 250.0
    for side in (0, 1):
        hinge = 396 if side == 0 else 860
        k = 1.0 if side == 0 else 1.0 - 0.75 * ease(open_)
        x0, x1 = (hinge, hinge + lw_ * k) if side == 0 else (hinge - lw_ * k, hinge)
        drop = 0 if side == 0 else 60 * ease(open_)            # the free end comes towards us: lower on screen
        top = lambda x: 880 + (drop * (1 - (x - x0) / (x1 - x0 + 1e-6)) if side == 1 else 0)
        bot = lambda x: GROUND - 6 + (drop * 1.2 * (1 - (x - x0) / (x1 - x0 + 1e-6)) if side == 1 else 0)
        for q in range(11):
            x = x0 + (x1 - x0) * q / 10
            c.stroke([(x, top(x)), (x, bot(x))], 7, IRON)
            c.oval(x, top(x) - 10, 6, 14, IRON, 0)
        for yy in (0.12, 0.55, 0.92):
            c.stroke([(x0, top(x0) + (bot(x0) - top(x0)) * yy), (x1, top(x1) + (bot(x1) - top(x1)) * yy)], 9, IRON)
    for fn in things:
        fn(c)
    # the compound floor: big square tiles
    c.poly([(0, GROUND), (1080, GROUND), (1080, 1920), (0, 1920)], '#7a7064', 0)
    for k in range(-6, 13):
        c.stroke([(540 + (k * 120 - 540) * 0.55, GROUND), (k * 210 - 600, 1920)], 2.5, '#665d52')
    for y in (1260, 1350, 1480, 1660, 1900):
        c.stroke([(0, y), (1080, y)], 2.5, '#665d52')
    # neem tree on the right, inside the wall
    c.poly([(968, 1260), (1010, 1260), (1000, 700), (980, 700)], '#4a3626', 3)
    for k, (cx, cy, r) in enumerate(((990, 560, 160), (880, 640, 110), (1070, 660, 120), (950, 450, 120))):
        sw = 8 * math.sin(t * 1.3 + k)
        c.oval(cx + sw, cy, r, r * 0.8, ('#24452a', '#2b5230', '#2b5230', '#33603a')[k], 3)
    # the guard booth on the left: a small blue-grey cabin with a window and the tube light under its roof
    c.poly([(-30, 700), (300, 700), (300, 1330), (-30, 1330)], '#5b7486', 3)
    c.poly([(220, 700), (300, 700), (300, 1330), (220, 1330)], '#4a6070', 0)
    c.poly([(-30, 700), (300, 700), (300, 1330), (-30, 1330)], None, 3)
    c.poly([(-50, 660), (330, 660), (330, 708), (-50, 708)], '#3c4b58', 3)
    c.poly([(30, 820), (200, 820), (200, 980), (30, 980)], '#18202c', 3)
    c.stroke([(115, 820), (115, 980)], 3)
    c.poly([(20, 740), (200, 740), (200, 790), (20, 790)], '#d8cfb4', 3)
    text(c, 'SECURITY', 32, 777, 22, '#7a2318', 2)
    c.poly([(80, 714), (290, 714), (290, 732), (80, 732)], mixc('#59606a', '#f4fbff', power), 2.5)          # the tube light
    # the desk with the thick register and a pen
    c.poly([(250, 1340), (640, 1340), (640, 1372), (250, 1372)], '#7a5236', 3)
    for x in (272, 610):
        c.tube([(x, 1372), (x, 1520)], 18, '#5e3e28', 3)
    c.poly([(330, 1318), (520, 1312), (524, 1340), (326, 1342)], '#6b1f1f', 3)
    c.poly([(338, 1306), (512, 1300), (516, 1316), (334, 1320)], '#efe6cf', 2)
    c.stroke([(540, 1332), (600, 1322)], 4, '#1e3a8a')


def tube_glow(c, power, extra=1.0):
    gx, gy = scr(c, 185, 724)
    return [(gx, gy + 40, 980 * c.z, TUBE, 0.85 * power * extra), (gx, gy, 260 * c.z, (0.9, 1.0, 1.0), 0.6 * power * extra)]


def lamp_glow(c, on=1.0):
    gx, gy = scr(c, 668, 566)
    return [(gx, gy, 230 * c.z, LAMP, 0.95 * on), (gx, gy + 420 * c.z, 330 * c.z, LAMP, 0.25 * on)]


# ================================================================== the building (seen from the courtyard)
BX0, BX1 = 120.0, 960.0
FLOORS = [1450, 1150, 850, 550]     # top of parking, 1st, 2nd, 3rd floor (each 300 tall); the fourth would be 250


def building(c, t, fourth=False, bulb=1.0, lit4=0.0, her=None):
    """The three-storey block: stilt parking with a scooter, three floors of flats (101-304) with windows and
    balcony rails, the stairwell in the middle with a weak bulb on each landing, the roof with its water tank.
    fourth=True: a fourth floor stands above the third that is not there (old, black windows, one lit: lit4)."""
    c.vgrad(0, 1300, '#0b1228', '#25335e')
    for k, (cx, cy, r) in enumerate(((240, 140, 200), (760, 90, 230), (980, 260, 150))):
        c.oval(cx + (6 * t + 41 * k) % 60 - 30, cy, r * 1.3, r * 0.34, '#182348', 0)
    c.oval(180, 220, 58, 58, '#dfe5f2', 0)
    top = 250 if fourth else 550
    WALLB, SIDE, LINE = '#d9c9a8', '#b8a684', '#8d7d60'
    c.poly([(BX0, top), (BX1, top), (BX1, 1750), (BX0, 1750)], WALLB, 3)
    c.poly([(BX1 - 60, top), (BX1, top), (BX1, 1750), (BX1 - 60, 1750)], SIDE, 0)
    if fourth:                                       # the floor that is not there: darker, cracked, stained
        c.poly([(BX0, 250), (BX1, 250), (BX1, 550), (BX0, 550)], '#6f695e', 3)
        c.blob([(BX0, 250), (400, 300), (300, 450), (BX0, 520)], '#4d483f', 0, n=4)
        c.blob([(BX1, 260), (760, 330), (900, 500)], '#4d483f', 0, n=3)
        for pts in ([(200, 260), (240, 330), (226, 400)], [(880, 300), (850, 380), (870, 470)], [(500, 520), (540, 470), (530, 420)]):
            c.stroke(pts, 3, '#4e483e')
        for x in (180, 330, 700, 860):
            c.stroke([(x, 552), (x + 4, 610)], 5, '#6f6a5e')         # streaks running down into the third floor
    # the roof parapet and the water tank
    c.poly([(BX0 - 14, top - 30), (BX1 + 14, top - 30), (BX1 + 14, top), (BX0 - 14, top)], '#c9b994', 3)
    c.poly([(700, top - 190), (860, top - 190), (860, top - 30), (700, top - 30)], '#2a2c30', 3)
    c.oval(780, top - 190, 80, 18, '#3a3d44', 3)
    c.stroke([(740, top - 30), (740, top - 190)], 2, '#3e4148')
    # floors
    floors = [(1150, '1'), (850, '2'), (550, '3')] + ([(250, '4')] if fourth else [])
    for fy, name in floors:
        c.stroke([(BX0, fy), (BX1, fy)], 6, LINE)
        for k, wx in enumerate((190, 330, 650, 790)):
            on = (name == '2' and k == 3) or (name == '1' and k == 0)
            col = '#1a2234'
            if name == '4':
                col = mixc('#06070b', '#e8f1ff', lit4) if k == 2 else '#06070b'
            elif on:
                col = '#c9a858'
            c.poly([(wx - 50, fy + 70), (wx + 50, fy + 70), (wx + 50, fy + 210), (wx - 50, fy + 210)], col, 3)
            if name == '4' and k == 2 and her:
                her(c, wx, fy + 210)
            c.stroke([(wx, fy + 70), (wx, fy + 210)], 3)
            if name != '4':
                c.poly([(wx - 70, fy + 222), (wx + 70, fy + 222), (wx + 70, fy + 290), (wx - 70, fy + 290)], None, 3, LINE)
                for q in range(8):
                    c.stroke([(wx - 70 + q * 20, fy + 222), (wx - 70 + q * 20, fy + 290)], 2, LINE)
            else:
                for q in range(3):                    # broken rails
                    c.stroke([(wx - 70 + q * 50, fy + 230), (wx - 64 + q * 50, fy + 286)], 2.5, '#3a3a36')
        if name != '4':
            text(c, f'{name}01', BX0 + 14, fy + 40, 20, '#6d5f48', 1.6)
    # a dupatta on the 2nd floor balcony line, swaying
    sw = 14 * math.sin(t * 1.6)
    c.blob([(740, 1072), (840, 1072), (836 + sw, 1130), (790 + sw * 1.2, 1150), (744 + sw, 1126)], '#a33c4c', 2.5, n=4)
    # the stairwell: a column of small vent windows, a weak bulb at each landing
    c.poly([(500, top), (580, top), (580, 1450), (500, 1450)], '#c7b691', 3)
    for fy, _ in floors:
        on = bulb * (0.6 + 0.4 * math.sin(t * 5 + fy)) if fy != 250 else 0.0
        c.poly([(515, fy + 90), (565, fy + 90), (565, fy + 200), (515, fy + 200)], mixc('#141a26', '#d9c27a', on), 3)
        num = {1150: '1', 850: '2', 550: '3', 250: '4'}[fy]
        c.oval(540, fy + 246, 34, 34, '#efe6cf' if fy != 250 else '#9a9486', 3)
        text(c, num, 527, fy + 262, 36, '#7a2318' if fy != 250 else '#1a1014', 3)
    # stilt parking: pillars, a dark stair entrance, a scooter
    c.poly([(BX0, 1450), (BX1, 1450), (BX1, 1750), (BX0, 1750)], '#262a33', 3)
    for x in (BX0, 360, 720, BX1 - 40):
        c.poly([(x, 1450), (x + 40, 1450), (x + 40, 1750), (x, 1750)], '#bfae8a', 3)
    c.poly([(470, 1510), (610, 1510), (610, 1750), (470, 1750)], '#07080c', 3)
    for k in range(5):
        c.stroke([(476 + k * 6, 1730 - k * 44), (604 - k * 6, 1730 - k * 44)], 2.5, '#1a1d26')
    c.blob([(200, 1700), (230, 1640), (300, 1630), (330, 1700)], '#7d2b2b', 3, n=4)
    for x in (212, 318):
        c.oval(x, 1712, 26, 26, '#15161a', 3)
    # courtyard
    c.poly([(0, 1750), (1080, 1750), (1080, 1920), (0, 1920)], '#5b5449', 0)
    c.stroke([(0, 1750), (1080, 1750)], 4, '#3e3a34')
    for x in (60, 1020):
        c.poly([(x - 40, 1760), (x + 40, 1760), (x + 30, 1830), (x - 30, 1830)], '#9a4f2c', 3)
        for k in range(5):
            c.oval(x - 40 + k * 20, 1730 - 12 * (k % 2) + 4 * math.sin(t * 1.4 + k), 22, 34, '#2f5a32', 2.5)


# ================================================================== her: a tall woman wrapped in a grey shawl
SHAWL, SHAWL_SH, BORDER, SKIN_G = '#77726a', '#56524c', '#5a2b30', '#c3c9d2'


def shawl_woman(c, x, y, h, t, lift=0.0, hand=0.0, tilt=0.0, alpha_dark=1.0):
    """(x, y) = the ground under her, h = her height in pixels. Her face is a black hollow under the shawl with only
    a pale chin; she has no feet, the hem hangs just off the ground and stirs. hand 0..1: a thin pale hand comes out
    of the shawl and rises (1 = held up at shoulder height). Returns the hand point."""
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
    hx, hy = None, None
    if hand > 0.02:                                   # the thin pale hand
        e = ease(min(1.0, hand))
        sx, sy = 70, -560
        wx, wy = 60 + 50 * e, -420 - 360 * e
        c.tube(M(P, [(sx, sy), ((sx + wx) / 2 + 30, (sy + wy) / 2 + 40 * (1 - e)), (wx, wy)]), 22 * u, SKIN_G, 2.5)
        for k in range(4):
            ang = -1.9 + k * 0.28 + 0.15 * math.sin(t * 3 + k)
            c.stroke(M(P, [(wx, wy), (wx + 58 * math.cos(ang), wy + 58 * math.sin(ang))]), max(1.5, 7 * u), SKIN_G)
        c.tube(M(P, [(sx - 20, sy), (sx + 40, sy + 10)]), 40 * u, SHAWL, 2.5)
        hx, hy = P(wx, wy)
    # the hood
    c.blob(M(Hd, [(-104, -820), (-110, -930), (-70, -1000), (0, -1018), (70, -1000), (110, -930), (104, -820), (60, -800), (-60, -800)]),
           SHAWL, 3, n=5)
    c.blob(M(Hd, [(-62, -830), (-68, -920), (-36, -966), (0, -972), (36, -966), (68, -920), (62, -830), (0, -812)]), '#08080c', 0, n=5)
    c.blob(M(Hd, [(-30, -836), (0, -822), (30, -836), (18, -812), (-18, -812)]), SKIN_G, 0, n=4)            # the pale chin
    c.stroke(M(Hd, [(-104, -820), (-110, -930), (-70, -1000), (0, -1018), (70, -1000), (110, -930), (104, -820)]), 8 * u + 2, BORDER)
    for px in (-30, 20):                              # two strands of hair over the dark
        c.stroke(M(Hd, [(px, -960), (px + 6, -900), (px - 4, -840)]), max(1.5, 4 * u), '#2a2a30')
    return (hx, hy) if hx is not None else None


def shawl_face(c, cx, cy, s, t, open_=0.0, tilt=0.0, reveal=1.0):
    """Her face, close, under the hood: long and grey, the eyes all white with no pupils and dark sunken rims, the
    cheeks hollow, a thin mouth that opens downwards (open_ 0..1). reveal 0..1 brings it out of the black."""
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
        c.blob(M([(sg * 70, 100), (sg * 170, 60), (sg * 160, 250), (sg * 100, 300)]), sh, 0, n=4)          # hollow cheeks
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


# ================================================================== Bhola's acting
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


# Gate shot: he walks from the booth door to his desk, then stops and faces us. toon.Walker turns him the way he
# goes (three-quarter view), bends the knees, swings the arms and steps with the ground he covers (no sliding feet).
GATE_WALK = toon.Walker([(T['gate'] + 0.1, 140, 1560, 0.78), (T['gate'] + 2.4, 440, 1560, 0.78)])


def bhola_gate_pose(t):
    P = dict(B0, look=track(t, [(T['gate'] + 2.4, 0.0), (T['gate'] + 2.9, -0.6), (T['bhola'], -0.6)]))
    return alive(P, t)


def bhola_close_pose(t):
    """Close at the booth: a big yawn and stretch, talks to himself, the tube light flickers, he turns to the gate."""
    yawn = dict(B0, la1=160, la2=30, ra1=160, ra2=30, lean=-3, head=-6, mouth=0.9, blink=1.0, brow=-0.2, bob=10)
    P = track(t, [(T['bhola'], B0), (T['bhola'] + 0.15, dict(B0, la1=4, ra1=4, bob=-6)), (T['bhola'] + 0.55, yawn),
                  (T['bhola'] + 0.9, dict(yawn, mouth=0.6)), (T['l4'] + 0.15, dict(B0, la1=30, la2=-90, ra1=30, ra2=-90, smile=0.3)),
                  (T['flick'], dict(B0, la1=30, la2=-90, ra1=30, ra2=-90, smile=0.3)),
                  (T['flick'] + 0.3, dict(B0, la1=14, la2=10, ra1=14, ra2=10, brow=0.8, smile=-0.3, look=0.95, head=6, lean=2)),
                  (T['pov'], dict(B0, la1=14, la2=10, ra1=14, ra2=10, brow=0.8, smile=-0.3, look=1.0, head=5, lean=2))])
    P = alive(P, t)
    if T['l4'] < t < T['l4'] + L(4)['dur']:           # "do baj gaye": waves a lazy hand at the empty road
        k = math.sin(math.pi * (t - T['l4']) / L(4)['dur'])
        P['ra1'] += 70 * k
        P['ra2'] += 60 * k
    return P


def bhola_two_pose(t):
    """At the desk with her: the jump (a take), then frozen fear; he points at the register; trembles."""
    take = T['take']
    rest = dict(B0, la1=14, la2=10, ra1=14, ra2=10, brow=0.9, smile=-0.5, look=1.0, head=4)
    P = track(t, [(T['two'], dict(B0, look=0.0)), (take - 0.08, dict(B0, look=0.6, bob=-8)),
                  (take + 0.12, dict(rest, la1=120, la2=40, ra1=120, ra2=40, bob=60, lean=-6, mouth=0.8, brow=1.0)),
                  (take + 0.35, dict(rest, la1=60, la2=-60, ra1=60, ra2=-60, bob=-14, lean=-4, mouth=0.5)),
                  (take + 0.6, dict(rest, la1=40, la2=-80, ra1=40, ra2=-80, bob=0)),
                  (T['l6'] - 0.1, dict(rest, la1=40, la2=-80, ra1=40, ra2=-80)),
                  (T['l6'] + 0.3, dict(rest, la1=20, la2=10, ra1=70, ra2=-10, look=0.4, head=-3, smile=0.0)),
                  (T['reg'], dict(rest, la1=20, la2=10, ra1=70, ra2=-10, look=0.4, head=-3, smile=0.0))])
    P = alive(P, t)
    P['bob'] += 2.5 * math.sin(2 * math.pi * 9 * t) * (t > take + 0.6)
    return P


def bhola_phone_pose(t):
    """Phone at his ear; Kaka's answer hits him: brows up, a step back, then he slowly raises his head."""
    ph = dict(B0, ra1=120, ra2=125, la1=14, la2=10, brow=0.5, smile=-0.1, look=-0.3, head=-4)
    shock = dict(ph, brow=1.0, smile=-0.7, look=0.0, head=2, lean=-5, mouth=0.35)
    up = dict(shock, head=-14, look=0.0, lean=-8, mouth=0.25, la1=24, la2=-20)
    P = track(t, [(T['phone'], ph), (T['l9'] + 0.6, ph), (T['l9'] + 0.9, dict(shock, bob=16)), (T['l9'] + 1.2, dict(shock, bob=-6)),
                  (T['l10'], shock), (T['l10'] + 1.2, up), (T['look'], up)])
    P = alive(P, t)
    if t > T['l9'] + 0.9:
        P['bob'] += 2.2 * math.sin(2 * math.pi * 9 * t)
    return P


def phone_in(c, info, s, glow=1.0):
    hx, hy = info['hand_r']
    c.blob([(hx + 4 * s, hy - 78 * s), (hx + 34 * s, hy - 80 * s), (hx + 40 * s, hy + 34 * s), (hx + 12 * s, hy + 38 * s)], '#15161c', 3, n=4)
    c.oval(hx - 2 * s, hy, 26 * s, 30 * s, BHOLA.skin, 3)


# ================================================================== frames
def scene(t):
    s = next((x for x in SHOTS if x['start'] <= t < x['end']), SHOTS[-1])
    sid, lt = s['id'], t - s['start']
    d = s['end'] - s['start']
    c = toon.Canvas(W, H)
    flash = 0.0
    pw = tube_power(t)
    if sid == 'building':                             # three floors, the stairwell, the roof (tilting up)
        u = ease(lt / d)
        c.cam(1.3, 540, 1180 - 440 * u)
        building(c, t)
        img = toon.night(c.out(), 1.0, tint=DARK, glows=[(*scr(c, 540, 1300), 700 * c.z, (1.0, 0.85, 0.55), 0.35),
                                                         (*scr(c, 180, 220), 200 * c.z, PALE, 0.4)])
    elif sid in ('gate', 'pov', 'two'):
        things = []
        open_ = 0.0
        if sid == 'gate':
            c.cam(1.0 + 0.06 * ease(lt / d), 520, 980)
        elif sid == 'pov':                            # from his desk towards the gate: she comes nearer in the dark beats
            c.cam(1.12 + 0.1 * ease(lt / d), 620, 900)
            open_ = ease(min(1.0, max(0.0, (t - T['p2'] - 0.35) / 0.7)))
            if T['p1'] - 0.02 <= t < T['p1'] + 0.5:
                things.append(lambda c_: shawl_woman(c_, 640, 1110, 300, t))
            elif T['p2'] - 0.05 <= t < T['two'] - 0.5:
                things.append(lambda c_: shawl_woman(c_, 610, 1236, 640, t))
        else:
            c.cam(1.08 + 0.05 * ease(lt / d), 560, 1000)
            open_ = 1.0
        holder = {}

        def bhola_and_her(c_):
            if sid == 'gate':
                BHOLA.draw(c_, t=t, **GATE_WALK.at(t), **bhola_gate_pose(t))
            elif sid == 'two':
                P = bhola_two_pose(t)
                BHOLA.draw(c_, 330, 1610, 0.84, turn=0.3, t=t, **P)        # turned to her, on his right
                hand = 0.0
                if T['l6'] < t:
                    hand = 0.0
                shawl_woman(c_, 800, 1560, 1040, t, lift=10 + 6 * math.sin(t * 1.7), tilt=-4 + 2 * math.sin(t * 0.9), hand=hand)

        gate_set(c, t, open_=open_, power=pw, things=things)
        if sid in ('gate', 'two'):                    # people stand in front of the desk line (drawn last)
            bhola_and_her(c)
        glows = tube_glow(c, pw) + lamp_glow(c)
        k = 1.0 if sid != 'pov' else 1.0
        img = toon.night(c.out(), k, tint=DARK, glows=glows)
    elif sid in ('bhola', 'phone', 'dark'):
        u = ease(lt / d)
        c.cam(1.0 + 0.06 * u, 520, 940)
        if sid == 'bhola':
            P = bhola_close_pose(t)
        elif sid == 'phone':
            P = bhola_phone_pose(t)
        else:
            look = track(t, [(T['dark'], 0.0), (T['l11'] - 0.3, 0.0), (T['l11'] + 0.8, 0.95), (T['jump'], 1.0)])
            P = dict(B0, ra1=120, ra2=125, la1=14, la2=10, brow=1.0, smile=-0.7, look=look, blink=0.0, lean=-3 + 1.3 * math.sin(2 * math.pi * 9.0 * t),
                     mouth=0.25 + 0.08 * math.sin(2 * math.pi * 2.6 * t),
                     head=track(t, [(T['dark'], -6.0), (T['dark'] + 0.6, -2.0), (T['jump'] - 0.5, 0.0), (T['jump'], 8.0)]) + 1.2 * math.sin(2 * math.pi * 8.5 * t),
                     bob=5 * math.sin(2 * math.pi * 2.6 * t))

        def draw(her_a):
            c.vgrad(0, 1920, '#17223e', '#0d1322')
            # behind him: the booth wall on the left with the tube light, the gate bars and the fog on the right
            c.poly([(-40, 0), (420, 0), (420, 1920), (-40, 1920)], '#4f6676', 0)
            c.poly([(40, 300), (380, 300), (380, 330), (40, 330)], mixc('#59606a', '#f4fbff', pw), 3)
            for k in range(7):
                x = 560 + k * 90
                c.stroke([(x, 500), (x, 1500)], 10, '#1b2322')
            c.stroke([(480, 760), (1100, 760)], 12, '#1b2322')
            c.oval(820 + (30 * t) % 200 - 100, 1250, 420, 60, '#26304a', 0)
            if her_a > 0:
                shawl_face(c, 800 - 30 * her_a, 820 + 30 * (1 - her_a), 0.42, t, open_=0.05, tilt=10, reveal=0.25 * her_a)
            info = BHOLA.draw(c, 330, 2620, 1.85, t=t, **P)
            if sid != 'bhola' and P['ra1'] > 100:
                phone_in(c, info, 1.85)
            return c.out()

        if sid == 'dark':
            a = ease((t - T['l11'] + 0.6) / 1.6)
            img = draw(0.0).astype(np.float32)
            if a > 0:
                img = img * (1 - a) + draw(a).astype(np.float32) * a
            pb = 1.0 if t < T['dies'] + 0.5 else 0.0          # the phone screen stays lit a moment, then goes too
            glows = [(185, 315, 1000, TUBE, 0.9 * pw), (470, 820, 420, (0.7, 0.85, 1.0), 0.25 + 0.2 * pb), (830, 760, 360, PALE, 0.25 * a)]
            img = toon.night(img.astype(np.uint8), 1.0, tint=(0.14, 0.18, 0.38) if pw < 0.2 else DARK, glows=glows)
        else:
            glows = [(185, 315, 1000, TUBE, 0.9 * pw), (185, 315, 260, (0.9, 1.0, 1.0), 0.6 * pw)]
            if sid == 'phone':
                glows.append((520, 760, 360, (0.7, 0.85, 1.0), 0.3))
            img = toon.night(draw(0.0), 1.0, tint=DARK, glows=glows)
    elif sid == 'reg':                                # the register, close: her pale hand writes "Flat 404"
        u = ease(lt / d)
        c.cam(1.0 + 0.08 * u, 540, 960)
        c.vgrad(0, 1920, '#5e3e28', '#4a301f')
        for k in range(9):
            c.stroke([(0, 200 + k * 220), (1080, 230 + k * 220)], 3, '#43291a')
        page = [(70, 420), (1010, 400), (1030, 1560), (60, 1580)]
        c.poly(page, '#efe6cf', 4)
        c.poly([(70, 420), (1010, 400), (1012, 500), (72, 520)], '#d9cfb4', 0)
        text(c, 'DATE', 100, 478, 30, '#5a4a3a', 2)
        text(c, 'NAAM', 330, 474, 30, '#5a4a3a', 2)
        text(c, 'FLAT', 640, 468, 30, '#5a4a3a', 2)
        text(c, 'TIME', 850, 464, 30, '#5a4a3a', 2)
        for k in range(9):
            y0 = 520 + k * 115
            c.stroke([(70, y0 + k * -0.4), (1012, y0 - 20)], 2.5, '#9fb4c8')
        for x in (300, 610, 820):
            c.stroke([(x, 410), (x + 4, 1570)], 3, '#c96a6a')
        rows = [('8/12', 'R. Sharma', '102', '9:40'), ('8/12', 'Gupta ji', '301', '11:15'), ('9/12', 'Courier', '203', '6:30')]
        for k, (dt, nm, fl, tm) in enumerate(rows):
            y0 = 600 + k * 115
            for xx, s_ in ((100, dt), (330, nm), (650, fl), (850, tm)):
                text(c, s_, xx, y0, 36, '#2a3a6a', 2, cv2.FONT_HERSHEY_SCRIPT_SIMPLEX)
        y0 = 600 + 3 * 115
        text(c, '10/12', 100, y0, 36, '#2a3a6a', 2, cv2.FONT_HERSHEY_SCRIPT_SIMPLEX)
        text(c, '2:00', 850, y0, 36, '#2a3a6a', 2, cv2.FONT_HERSHEY_SCRIPT_SIMPLEX)
        word = 'Flat 404'
        prog = min(1.0, max(0.0, (t - T['reg'] - 0.3) / max(0.8, T['drift'] - T['reg'] - 0.9)))
        nch = int(round(prog * len(word)))
        text(c, word[:nch], 330, y0, 52, '#121012', 3, cv2.FONT_HERSHEY_SCRIPT_SIMPLEX)
        (tw, _), _b = cv2.getTextSize(word[:max(1, nch)], cv2.FONT_HERSHEY_SCRIPT_SIMPLEX, 52 / 30.0, 3)
        px = 330 + tw + 6
        py = y0 - 8 + 6 * math.sin(t * 17)
        # the pen and her thin grey hand (with the shawl's edge) coming in from the top right
        c.stroke([(px, py), (px + 120, py - 230)], 12, '#1e3a8a')
        wx, wy = px + 200, py - 300
        c.tube([(1240, -80), (1060, wy - 220), (wx + 40, wy - 40)], 150, SHAWL, 4)
        c.tube([(wx + 70, wy - 70), (wx + 20, wy - 10)], 64, SKIN_G, 3)
        c.blob([(wx + 20, wy - 40), (wx - 30, wy - 30), (wx - 70, wy + 30), (wx - 40, wy + 70), (wx + 10, wy + 40)], SKIN_G, 3, n=5)
        for k in range(3):
            c.tube([(wx - 40 + k * 18, wy + 20 + k * 14), (wx - 82 + k * 14, wy + 70 + k * 12), (px + 60 + k * 16, py - 100 + k * 18)], 15, SKIN_G, 2.5)
        c.stroke([(wx + 60, wy - 80), (wx + 110, wy - 20)], 16, BORDER)
        img = toon.night(c.out(), 0.9, tint=DARK, vignette=0.75, glows=[(380, 300, 1200, TUBE, 0.95 * pw)])
    elif sid == 'drift':                              # she drifts into the stairwell; nobody else
        u = ease(lt / d)
        c.cam(1.25 + 0.08 * u, 540, 1450)

        def her(c_):
            pass
        building(c, t)
        hx = 900 - 360 * ease(min(1.0, lt / (d - 0.4)))
        k = max(0.0, 1 - max(0.0, (lt - (d - 1.0)) / 0.8))
        if k > 0:
            alpha_img = c.im.copy()
            shawl_woman(c, hx, 1760, 330, t, lift=10 + 5 * math.sin(t * 2))
            c.im = (alpha_img * (1 - k) + c.im * k).astype(np.uint8)
        img = toon.night(c.out(), 1.0, tint=DARK, glows=[(*scr(c, 540, 1530), 260 * c.z, (1.0, 0.85, 0.55), 0.3)])
    elif sid == 'look':                               # from below: four floors; one window lit on the fourth, her in it
        u = ease(lt / d)
        c.cam(1.25 + 0.15 * u, 540, 1150 - 560 * ease(min(1.0, lt / 1.6)))
        lit = ease(min(1.0, max(0.0, (t - T['four']) / 0.5)))
        wave = ease(min(1.0, max(0.0, (t - T['wave']) / 0.8)))

        def her(c_, wx, wy):
            if lit > 0.05:
                shawl_woman(c_, wx, wy + 40, 210, t, hand=wave)
        building(c, t, fourth=True, lit4=lit, her=her)
        glows = [(*scr(c, 650, 390), 230 * c.z, (0.85, 0.95, 1.0), 0.9 * lit)]
        img = toon.night(c.out(), 1.0, tint=(0.15, 0.2, 0.42), glows=glows)
        if T['four'] <= t < T['four'] + 0.3:
            flash = 0.25 * (1 - (t - T['four']) / 0.3)
    else:                                             # jump: her face, close and sudden, then held under the end card
        c.vgrad(0, 1920, '#0a0c14', '#05060a')
        uu = ease_out(min(1.0, lt / 0.16))
        sc = 0.75 + 0.55 * uu + 0.05 * min(lt, 1.2)
        shake = math.exp(-lt * 3)
        shawl_face(c, 540 + 10 * math.sin(lt * 70) * shake, 900 + 60 * (1 - uu), sc, t, open_=0.2 + 0.8 * uu, tilt=-6 + 5 * math.sin(lt * 37) * shake,
                   reveal=0.4 + 0.6 * uu)
        img = toon.night(c.out(), 0.45, tint=(0.62, 0.7, 0.95), vignette=0.9)
        flash = 0.8 * math.exp(-lt / 0.07)
    return img, s, flash


class Composer:
    def __init__(self):
        self.badge = pill('रात की कहानी · PART 1', font(POP_B, 34))
        self.title = plain('फ़्लैट 404 की मेहमान', font(POP_B, 96), fg=(245, 242, 235, 255), stroke=9)
        self.handle = plain('@bablu.masterji', font(POP_M, 30), fg=(255, 255, 255, 150), stroke=2)
        self.card = EndText('PART 2', 'KAL SHAAM 6 BAJE')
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
        if s['id'] == 'jump':                         # the whole picture shakes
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
                    sy = {'bhola': 1660, 'phone': 1660, 'dark': 1660, 'reg': 1700, 'two': 1720, 'gate': 1700, 'pov': 1640,
                          'building': 1820, 'drift': 1200, 'look': 1700}.get(s['id'], 1600)
                    sy = min(sy, 1790)
                    blit(out, im, W // 2 - im.shape[1] // 2, sy - im.shape[0] // 2, fade)
        blit(out, self.handle, W // 2 - self.handle.shape[1] // 2, 1860, 1.0)
        return out


# ================================================================== sound
def ghost_voice(a):
    x = a + sfx.lp(a, 200) * 0.5
    x = x / (np.abs(x).max() + 1e-6) * 0.85
    return sfx.reverb(x, 0.42, sfx.IR_HALL)


def hum(d):
    """The tube light's 50 Hz hum with its buzz."""
    tt = np.arange(int(d * SR)) / SR
    x = np.sin(2 * np.pi * 100 * tt) * 0.5 + np.sin(2 * np.pi * 200 * tt) * 0.25 + np.sin(2 * np.pi * 300 * tt) * 0.12
    return x * 0.08


def creak(d=1.3, f0=190.0):
    """An iron gate swinging on a rusty hinge."""
    tt = np.arange(int(d * SR)) / SR
    f = f0 * (1 + 0.25 * np.sin(2 * np.pi * 1.3 * tt) + 0.06 * np.sin(2 * np.pi * 17 * tt))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sign(np.sin(ph)) * 0.4 + np.sin(ph * 2.01) * 0.3
    x = sfx.bp(x, 300, 3500)
    env = np.clip(tt / 0.1, 0, 1) * np.clip((d - tt) / 0.3, 0, 1) * (0.6 + 0.4 * np.sin(2 * np.pi * 2.1 * tt) ** 2)
    return sfx.reverb(x * env * 0.5, 0.3, sfx.IR_HALL)


def bangles(g=1.0, seed=1):
    """Glass bangles (chudiyan) clinking twice."""
    r = np.random.default_rng(seed)
    tt = np.arange(int(0.8 * SR)) / SR
    x = np.zeros(len(tt))
    for t0 in (0.0, 0.07, 0.32, 0.36):
        for f in (2350.0, 3120.0, 4410.0):
            u = np.clip(tt - t0 - r.uniform(0, 0.01), 0, None)
            x += np.sin(2 * np.pi * f * (1 + r.uniform(-0.02, 0.02)) * u) * np.exp(-u / 0.09) * (u > 0) * 0.15
    return sfx.reverb(x * g, 0.35, sfx.IR_HALL)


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
        if Lr['n'] == 11:
            wsp, lead = sfx.ghost_whisper(a)
            put(wsp, Lr['start'] - lead, 1.4, pan=0.55)
        elif Lr['who'] == 'ghost':
            put(ghost_voice(a), Lr['start'], 1.5, pan=0.3)
        elif Lr['who'] == 'kaka':
            put(sfx.phone_voice(a), Lr['start'], 1.05, pan=-0.2)
        else:
            put(sfx.voice(a), Lr['start'], 1.0)
        vo[int(Lr['start'] * SR):int((Lr['start'] + Lr['dur']) * SR)] = 1
    env = smooth(smooth(vo, int(SR * 0.12)), int(SR * 0.12))
    duck = 1 - 0.5 * np.clip(env, 0, 1)
    quiet = np.ones(n)                                 # the night goes silent when the light dies, and under the card
    for a, b in ((T['dies'] + 0.1, T['jump']), (T['jump'] + 1.0, TOTAL + 1)):
        quiet[int(a * SR):int(min(n, b * SR))] = 0.0
    quiet = smooth(quiet, int(SR * 0.25))
    cr = sfx.crickets(TOTAL)
    wd = sfx.wind(TOTAL, 0.5)
    dr = sfx.drone(TOTAL, [(T['dies'] + 0.1, T['jump'] + 0.05)])
    hm = hum(TOTAL)
    m = min(n, cr.shape[1], wd.shape[1], dr.shape[1], len(hm))
    tube_on = np.array([tube_power(i / SR) for i in range(0, m, 160)])
    tube_on = np.repeat(tube_on, 160)[:m]
    near = np.zeros(m)                                 # the hum is heard where we are at the booth
    for sid in ('gate', 'bhola', 'pov', 'two', 'reg', 'phone', 'dark'):
        sh = next(x for x in SHOTS if x['id'] == sid)
        near[int(sh['start'] * SR):int(min(m, sh['end'] * SR))] = 1.0
    near = smooth(near, int(SR * 0.1))[:m]
    fade = np.clip(np.arange(m) / (SR * 1.0), 0, 1)
    bed = (cr[:, :m] * 0.9 * quiet[:m] + wd[:, :m] * 0.35 * quiet[:m] + dr[:, :m] * 0.32) * duck[:m] * fade
    out[:, :m] += bed + np.stack([hm[:m], hm[:m]]) * tube_on * near * quiet[:m]
    tn = sfx.tune(TOTAL + 1, 'eerie', seed=404)       # a soft, sad music-box tune under the whole part (the same seed in every part
    m2 = min(m, tn.shape[1])                          # of this story); it goes silent with the night before the scare
    out[:, :m2] += tn[:, :m2] * 0.15 * quiet[:m2] * (1 - 0.35 * np.clip(env[:m2], 0, 1)) * fade[:m2]
    # Bhola's steps to the desk, the creaking gate, the bangles that come back louder and nearer
    for k in range(4):
        put(sfx.footstep(0.7), T['gate'] + 0.35 + k * 0.52, 0.45)
    put(sfx.click(), T['flick'] + 0.15, 0.35)
    put(bangles(1.0, 1), T['flick'] + 0.35, 0.25, pan=0.4)
    put(sfx.sting(), T['p1'], 0.35)
    put(bangles(1.0, 2), T['p1'] + 0.6, 0.45, pan=0.2)
    put(sfx.strings(), T['p2'], 0.4)
    put(creak(1.3), T['p2'] + 0.35, 0.55, pan=0.1)
    put(sfx.heartbeat(4, 100), T['p2'] + 0.2, 0.45)
    put(sfx.hit(), T['two'] + 0.02, 0.6)
    put(sfx.whoosh(0.5), T['take'], 0.5)
    put(bangles(1.0, 3), T['l6'] + L(6)['dur'] + 0.1, 0.6, pan=0.3)
    put(sfx.choir(2.6), T['drift'] + 0.1, 0.3)
    put(sfx.heartbeat(6, 110), T['l9'] + 0.8, 0.55)
    put(sfx.riser(1.6), T['four'] - 1.5, 0.35)
    put(sfx.strings(), T['four'], 0.6)
    put(sfx.sting(), T['four'] + 0.02, 0.45)
    put(sfx.click(), T['dies'], 0.8)
    put(bangles(1.0, 4), T['dies'] + 0.75, 0.75, pan=0.6)
    put(sfx.heartbeat(5, 126), T['dies'] + 0.5, 0.55)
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
            print(f"{s['id']:8s} {s['start']:6.2f} {s['end']:6.2f}")
        for Lr in VLINES:
            print(f"  L{Lr['n']} {Lr['who']:8s} {Lr['start']:6.2f}-{Lr['start'] + Lr['dur']:6.2f}  {Lr['text']}")
        line, bad = variety(SHOTS, TOTAL)             # many different backgrounds and scenes: fix every FIX line before drawing
        print(line)
        for b in bad:
            print('  FIX:', b)
        print({k: round(v, 2) for k, v in T.items()})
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
        write_wav(HERE / 'mix.wav', mix())
        final = out / 'Raat_ki_Kahani_Flat_404_Part1.mp4'
        tmp = out / 'final.part.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(vid), '-i', str(HERE / 'mix.wav'), '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                        '-shortest', '-movflags', '+faststart', str(tmp)], check=True)
        os.replace(tmp, final)
        print('done', final, round(TOTAL, 2))


if __name__ == '__main__':
    main(sys.argv[1:])
