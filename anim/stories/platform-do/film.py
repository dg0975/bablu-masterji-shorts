"""'Platform number do': a one-off ~60 s horror story ("Raat ki Kahani", flat cartoon look, anim/gn/toon.py), made
on 10 Dec 2026 as the owner's demo of the newest engine (toon.Walker, many places, the eerie tune, film_check).
Standalone: no series plan, no log row, not posted unless the owner says so.

    python3 film.py plan            # print the timeline and the places report
    python3 film.py stills 3.2,9.5  # check frames
    python3 film.py video           # draw, mix, mux -> out/

Story: 2 AM at the small Sunpur station; Vikram waits alone on platform 1. An old porter in a red kurta comes up:
"your train comes on platform 2 today, come". They cross the iron footbridge. On platform 2 grass grows and there
is no track at all. "The train comes every night, babuji. It just never goes back." The station master shouts from
across: that platform has been closed for thirty years. Vikram turns: the porter is gone. A whistle in the dark, a
light coming. At his ear: "Your train is here, babuji." The porter's face. After that night two porters are seen
at Sunpur station.

Places (all new): the station front (arches, yellow name board, clock in the gable, lamp post, a sleeping dog),
the platform clock (insert), platform 1 (canopy, green pillars, bench, the station master's lit window), the iron
footbridge (stairs going up under the stars), platform 2 (broken canopy, rusty pillars with creepers, weeds, a
crooked flickering lamp), the empty trackbed (insert), the station master's window seen across the tracks.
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
                   KALAM, POP_B, POP_M, RED, W, H, FPS, SR)
from gn import toon  # noqa: E402
from gn.toon import mixc, SS  # noqa: E402
from gn.rigs import track, ease, ease_out  # noqa: E402

LINES = json.loads((HERE / 'voice' / 'lines.json').read_text())
USE = [1, 3, 4, 5, 6, 7, 8, 9, 10, 11]                 # line 2 is voiced but not used (the film was too long)
WHO = ['narrator', 'narrator', 'coolie', 'vikram', 'narrator', 'vikram', 'coolie', 'sm', 'narrator', 'coolie', 'narrator']

# Vikram: a young traveller. Round face, big eyes, green hoodie-kurta with a dark collar, jeans, a backpack (brown
# straps; the bag itself is drawn on his back when we see him from behind).
VIK = toon.Villager(skin='#c08a5e', kurta='#2f6b5c', lower='#3a4256', lower_kind='pants', hair='#1b1512', sleeves='full',
                    face='round', eye=0.9, straps='#6b3a22', collar='#24574a')
# The porter (kuli): old, long thin face, small eyes, white moustache and stubble, red turban, red kurta, white dhoti.
KULI = toon.Villager(skin='#8e5a38', kurta='#b3262a', lower='#e9e2d0', lower_kind='dhoti', hair='#d8d2c8', sleeves='half',
                     face='long', eye=0.62, old=True, moustache='#ece6dc', turban='#c4342c', stubble=True)
# Vikram after that night: in a porter's red kurta and turban, still with his backpack straps.
VIK_KULI = toon.Villager(skin='#c08a5e', kurta='#b3262a', lower='#e9e2d0', lower_kind='dhoti', hair='#1b1512', sleeves='half',
                         face='round', eye=0.9, straps='#6b3a22', turban='#c4342c')
# The station master: stout, glasses, black moustache, navy coat with a white collar.
SM = toon.Villager(skin='#c49066', kurta='#1f2d55', lower='#1f2d55', lower_kind='pants', hair='#2a211c', sleeves='full',
                   face='round', eye=0.8, glasses=True, moustache='#241a16', belly=0.8, collar='#e8e4da')
DARK = (0.18, 0.23, 0.46)
LAMP = (1.0, 0.84, 0.52)          # sodium / bulb light
PALE = (0.75, 0.85, 1.0)          # moonlight
HEAD = (1.0, 0.97, 0.86)          # the train's headlight


def L(n):
    return LINES[n - 1]


def wt(n, part):
    """When the word containing `part` starts inside line n (s from the line start)."""
    for w in L(n)['words']:
        if part in w['w']:
            return w['t']
    return 0.5 * L(n)['dur']


def read_wav(path):
    o = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'],
                       capture_output=True, check=True).stdout
    return np.frombuffer(o, np.int16).astype(np.float64) / 32768


# ================================================================== timeline
def plan():
    d = {n: L(n)['dur'] for n in range(1, 12)}
    T = dict(l1=0.5)
    T['clock'] = T['l1'] + min(2.9, 0.5 * d[1])          # the platform clock: two o'clock
    T['plat1'] = T['clock'] + 1.7                         # platform 1: Vikram alone, waiting
    T['come'] = max(T['plat1'] + 2.6, T['l1'] + d[1] - 0.9)   # an old porter in red walks up out of nowhere
    T['arrive'] = T['come'] + 2.6                          # (the narrator's line 2 was cut for length: the picture says it)
    T['talk'] = T['arrive'] + 0.05
    T['l3'] = T['talk'] + 0.3
    T['l4'] = T['l3'] + d[3] + 0.25
    T['bridge'] = T['l4'] + d[4] + 0.3                    # up the iron footbridge
    T['l5'] = T['bridge'] + 1.2
    T['plat2'] = max(T['bridge'] + 3.6, T['l5'] + wt(5, 'प्लेटफ़ॉर्म') - 0.25)   # platform 2: they walk in
    T['bed'] = max(T['plat2'] + 2.4, T['l5'] + wt(5, 'पटरी') - 0.35)            # the trackbed: grass, no rails
    T['plat2b'] = max(T['bed'] + 1.5, T['l5'] + d[5] + 0.25)
    T['l6'] = T['plat2b'] + 0.45
    T['kuli'] = T['l6'] + d[6] + 0.3                      # the porter, close: his answer
    T['l7'] = T['kuli'] + 0.4
    T['office'] = T['l7'] + d[7] + 0.55                   # the station master shouts from his window across
    T['l8'] = T['office'] + 0.3
    T['turn'] = T['l8'] + d[8] + 0.25                     # Vikram turns: nobody
    T['gone'] = T['turn'] + 0.9
    T['l9'] = T['turn'] + 1.35
    T['whistle'] = T['l9'] + wt(9, 'सीटी') + 0.25
    T['light'] = T['l9'] + wt(9, 'अँधेरे')
    T['vik'] = T['l9'] + d[9] + 0.6                       # close on Vikram, the light on his face
    T['hush'] = T['vik'] + 0.55                           # the rumble stops dead
    T['l10'] = T['vik'] + 1.3
    T['jump'] = T['l10'] + d[10] + 0.45                   # the porter's face
    T['black'] = T['jump'] + 1.0
    T['final'] = T['black'] + 0.7                         # the station front: two porters in the arch
    T['l11'] = T['final'] + 0.5
    T['end'] = T['l11'] + d[11] + 1.4
    cuts = [('station', 0.0), ('clock', T['clock']), ('plat1', T['plat1']), ('talk', T['talk']), ('bridge', T['bridge']),
            ('plat2', T['plat2']), ('bed', T['bed']), ('plat2b', T['plat2b']), ('kuli', T['kuli']), ('office', T['office']),
            ('turn', T['turn']), ('vik', T['vik']), ('jump', T['jump']), ('black', T['black']), ('final', T['final'])]
    shots = [dict(id=a, start=s, end=(cuts[i + 1][1] if i + 1 < len(cuts) else T['end'])) for i, (a, s) in enumerate(cuts)]
    lines = [dict(n=n, who=WHO[n - 1], start=T[f'l{n}'], **L(n)) for n in USE]
    return shots, lines, T


SHOTS, VLINES, T = plan()
TOTAL = T['end']
PLACE = dict(station='station front', final='station front', clock='platform clock', plat1='platform 1', talk='platform 1',
             bridge='footbridge', plat2='platform 2', plat2b='platform 2', kuli='platform 2', turn='platform 2', vik='platform 2',
             bed='trackbed', office='office window', jump='porter face', black='dark')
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


def ctext(c, s, x, y, size, color, thick=2.0, face=cv2.FONT_HERSHEY_DUPLEX):
    """Like text(), centred on x."""
    (tw, _), _b = cv2.getTextSize(s, face, size / 30.0, max(1, int(thick)))
    text(c, s, x - tw / 2, y, size, color, thick, face)


def lamp_power(t, bad=1.0):
    """Platform 2's crooked bulb: it stutters, worse near the end."""
    v = math.sin(t * 19.0) + math.sin(t * 6.1 + 1.3) + bad * 0.6 * math.sin(t * 43.0)
    return 0.12 if v > 1.55 - 0.25 * bad else 1.0


def light_k(t):
    """The train's light coming out of the dark (0 .. 1)."""
    return ease(min(1.0, max(0.0, (t - T['light']) / 2.4))) if t < T['hush'] else 0.0


def gravel(c, x0, x1, y0, y1, n, seed, cols=('#3a3631', '#4a453e', '#2d2a26')):
    r = np.random.default_rng(seed)
    for _ in range(n):
        x, y = r.uniform(x0, x1), r.uniform(y0, y1)
        c.oval(x, y, r.uniform(5, 12), r.uniform(3, 7), cols[int(r.integers(0, len(cols)))], 0)


def grass(c, x, y, h, t, k=0, col='#3d5a2e', col2='#2c4422'):
    """A tuft of tall grass blades swaying in the night wind."""
    for q in range(5):
        a = -0.5 + q * 0.25
        sw = 10 * math.sin(t * 1.5 + k * 0.7 + q)
        tip = (x + a * h * 0.6 + sw, y - h * (0.75 + 0.25 * math.cos(a * 2)))
        c.stroke([(x + a * 10, y), (x + a * h * 0.3 + sw * 0.4, y - h * 0.45), tip], 7 if q % 2 else 6, col if q % 2 else col2)


# ================================================================== the night sky
def sky(c, t, y1=1100, moon=(820, 230)):
    c.vgrad(0, y1, '#0b1330', '#2a3868')
    r = np.random.default_rng(7)
    for _ in range(60):
        x, y = r.uniform(0, 1080), r.uniform(0, y1 * 0.7)
        tw = 0.5 + 0.5 * math.sin(t * r.uniform(1, 3) + r.uniform(0, 6))
        c.oval(x, y, 2.2, 2.2, mixc('#5a6a9a', '#e6ecff', tw), 0)
    if moon:
        c.oval(moon[0], moon[1], 110, 110, '#34467c', 0)
        c.oval(moon[0], moon[1], 58, 58, '#e8ecf6', 0)
    for k, (cx, cy, rr) in enumerate(((240, 160, 210), (700, 330, 170), (1000, 120, 160), (480, 70, 200))):
        c.oval(cx + (8 * t + 47 * k) % 80 - 40, cy, rr * 1.35, rr * 0.3, '#18234a', 0)


# ================================================================== the station front (from the forecourt)
SX = (300, 540, 780)               # the three arches
ARCH_TOP, DOOR_Y = 1050, 1380


def station_front(c, t, lamp_on=1.0, people=None, inside=0.25):
    """The small station building: tiled roof with a gable and clock, the yellow name board, three arched
    doorways (the middle one faintly lit inside), a lamp post, a peepal tree, a sleeping dog, fog on the forecourt.
    people(c) is called inside the middle arch, before its frame is drawn."""
    sky(c, t, 1150, moon=(870, 230))
    c.blob([(-40, 980), (60, 900), (200, 930), (330, 870), (520, 910), (700, 860), (880, 900), (1000, 850), (1120, 900), (1120, 1000),
            (-40, 1000)], '#111a2e', 0)
    WALL, BRICK, ROOF = '#d9c497', '#8a3b2a', '#6d2f25'
    c.poly([(60, 760), (1020, 760), (1020, DOOR_Y), (60, DOOR_Y)], WALL, 3)
    c.poly([(60, 1270), (1020, 1270), (1020, DOOR_Y), (60, DOOR_Y)], BRICK, 3)
    c.poly([(30, 700), (1050, 700), (1020, 770), (60, 770)], ROOF, 3)
    for k in range(18):
        x = 60 + k * 56
        c.stroke([(x, 704), (x - 8, 768)], 2.5, '#4f201a')
    c.poly([(380, 705), (540, 520), (700, 705)], ROOF, 3)                      # the gable with the clock
    c.poly([(420, 700), (540, 565), (660, 700)], WALL, 3)
    c.oval(540, 640, 44, 44, '#efe9d8', 3)
    for a in range(12):
        ang = a * math.pi / 6
        c.stroke([(540 + 36 * math.sin(ang), 640 - 36 * math.cos(ang)), (540 + 41 * math.sin(ang), 640 - 41 * math.cos(ang))], 2)
    c.stroke([(540, 640), (540 + 20 * math.sin(math.pi / 3), 640 - 20 * math.cos(math.pi / 3))], 4)     # two o'clock
    c.stroke([(540, 640), (540, 606)], 3)
    c.poly([(200, 800), (880, 800), (880, 900), (200, 900)], '#f0c02e', 4)     # the name board
    ctext(c, 'SUNPUR JN.', 540, 872, 52, '#141014', 4)
    for x in SX:                                                                 # arches
        lit = inside if x == 540 else 0.0
        col = mixc('#0b0c12', '#4a3a24', lit)
        c.poly([(x - 80, ARCH_TOP), (x + 80, ARCH_TOP), (x + 80, DOOR_Y), (x - 80, DOOR_Y)], col, 0)
        c.oval(x, ARCH_TOP, 80, 72, col, 0)
        if x == 540 and people:
            people(c)
        c.stroke([(x - 80, DOOR_Y), (x - 80, ARCH_TOP)] + [(x - 80 * math.cos(a), ARCH_TOP - 72 * math.sin(a)) for a in np.linspace(0, math.pi, 12)]
                 + [(x + 80, DOOR_Y)], 10, '#b7a274', n=1)
    for x in (180, 420, 660, 900):                                              # small barred windows between
        c.poly([(x - 26, 1000), (x + 26, 1000), (x + 26, 1120), (x - 26, 1120)], '#151a26', 3)
        for q in range(3):
            c.stroke([(x - 13 + q * 13, 1000), (x - 13 + q * 13, 1120)], 2.5, '#5a5a50')
    # the forecourt
    c.poly([(0, DOOR_Y), (1080, DOOR_Y), (1080, 1920), (0, 1920)], '#46423c', 0)
    c.stroke([(0, DOOR_Y), (1080, DOOR_Y)], 4)
    for k in range(7):
        c.stroke([(540 + (k - 3) * 150, DOOR_Y), (540 + (k - 3) * 420, 1920)], 2.5, '#3a3732')
    # a stray dog asleep by the left arch, breathing
    br = 1 + 0.04 * math.sin(t * 2.2)
    c.blob([(150, 1440), (200, 1412 - 6 * br), (270, 1416 - 8 * br), (300, 1440), (270, 1462), (180, 1464)], '#8a6a44', 3, n=5)
    c.oval(150, 1442, 26, 20, '#8a6a44', 3)
    c.stroke([(138, 1430), (128, 1418)], 3)
    c.stroke([(300, 1450), (330, 1462), (318, 1470)], 6, '#8a6a44')
    # the lamp post on the left and the peepal tree on the right
    c.tube([(70, 1700), (70, 1020)], 16, '#2d3038', 3)
    c.poly([(40, 1000), (100, 1000), (90, 1040), (50, 1040)], '#2d3038', 3)
    c.oval(70, 1052, 20, 14, mixc('#4a4a44', '#ffe2a0', lamp_on), 2.5)
    c.poly([(990, 1500), (1030, 1500), (1022, 900), (998, 900)], '#4a3626', 3)
    for k, (cx, cy, rr) in enumerate(((1010, 760, 150), (930, 860, 100), (1080, 880, 110), (980, 640, 110))):
        sw = 9 * math.sin(t * 1.2 + k)
        c.oval(cx + sw, cy, rr, rr * 0.78, ('#1f3d26', '#26492d', '#26492d', '#2e5634')[k], 3)
    for k in range(5):                                                           # fog drifting over the forecourt
        fx = (36 * t * (0.6 + 0.12 * k) + 290 * k) % 1700 - 320
        c.oval(fx, 1440 + 36 * k, 360, 46, '#5a6788', 0)


def station_glows(c, lamp_on=1.0, inside=0.25):
    return [(*scr(c, 70, 1052), 300 * c.z, LAMP, 0.95 * lamp_on), (*scr(c, 70, 1500), 380 * c.z, LAMP, 0.35 * lamp_on),
            (*scr(c, 540, 1200), 170 * c.z, LAMP, 0.6 * inside), (*scr(c, 870, 230), 220 * c.z, PALE, 0.35)]


# ================================================================== the platform clock (insert)
def clock_insert(c, t):
    c.vgrad(0, 1920, '#1d2436', '#11151f')
    for k in range(5):                                                           # the canopy's iron trusses
        c.stroke([(-60 + k * 300, 0), (140 + k * 300, 520)], 14, '#273042')
    c.tube([(540, 0), (540, 470)], 26, '#2b2f38', 3)
    c.poly([(380, 470), (700, 470), (700, 520), (380, 520)], '#2b2f38', 3)
    cx, cy, R = 540, 900, 330
    c.oval(cx, cy, R + 26, R + 26, '#1c1f26', 4)
    c.oval(cx, cy, R, R, '#efe9d8', 4)
    for a in range(60):
        ang = a * math.pi / 30
        r0 = R - (40 if a % 5 == 0 else 20)
        c.stroke([(cx + r0 * math.sin(ang), cy - r0 * math.cos(ang)), (cx + (R - 8) * math.sin(ang), cy - (R - 8) * math.cos(ang))],
                 7 if a % 5 == 0 else 3)
    for num, a in (('12', 0), ('3', 3), ('6', 6), ('9', 9)):
        ang = a * math.pi / 6
        ctext(c, num, cx + (R - 92) * math.sin(ang), cy - (R - 92) * math.cos(ang) + 24, 64, '#1b1a20', 4)
    lt = t - T['clock']
    mins = 0.2 + lt / 60.0
    ha = (2 + mins / 60) * math.pi / 6
    ma = mins * math.pi / 30
    c.tube([(cx, cy), (cx + 170 * math.sin(ha), cy - 170 * math.cos(ha))], 22, '#1b1a20', 0)
    c.tube([(cx, cy), (cx + 260 * math.sin(ma), cy - 260 * math.cos(ma))], 13, '#1b1a20', 0)
    sa = (math.floor(lt + 12) + ease_out(min(1.0, ((lt + 12) % 1.0) / 0.12))) * math.pi / 30   # the second hand ticks
    c.stroke([(cx - 60 * math.sin(sa), cy + 60 * math.cos(sa)), (cx + 290 * math.sin(sa), cy - 290 * math.cos(sa))], 4, '#b8282a')
    c.oval(cx, cy, 18, 18, '#b8282a', 3)
    c.stroke([(cx + R * 0.55, cy - R * 0.86), (cx + R * 0.9, cy - R * 0.4), (cx + R * 1.1, cy - R * 0.75)], 2, '#8a8a8a')   # a cobweb
    for q in range(3):
        c.stroke([(cx + R * 0.72, cy - R * 0.68), (cx + R * (0.95 + 0.06 * q), cy - R * (0.5 + 0.12 * q))], 1.5, '#8a8a8a')
    mx, my = cx + 420 * math.cos(t * 2.3), cy - 380 + 120 * math.sin(t * 3.1)   # a moth circling the light
    fl = 10 * abs(math.sin(t * 40))
    c.blob([(mx, my), (mx - 14, my - fl), (mx - 20, my + 4)], '#c9bfa8', 1.5, n=3)
    c.blob([(mx, my), (mx + 14, my - fl), (mx + 20, my + 4)], '#c9bfa8', 1.5, n=3)


# ================================================================== platform 1 (seen from the track side)
FLOOR, EDGE = 1360, 1700


def canopy(c, t, broken=False):
    c.poly([(-40, 0), (1120, 0), (1120, 420), (-40, 420)], '#232835', 0)
    for k in range(9):
        c.stroke([(-60 + k * 140, 0), (-60 + k * 140, 420)], 8, '#1a1e28')
    c.stroke([(-40, 210), (1120, 210)], 10, '#1a1e28')
    if broken:                                        # missing roof sheets: the sky shows through
        for x0, x1 in ((100, 260), (520, 640), (840, 1000)):
            c.poly([(x0, 0), (x1, 0), (x1 - 20, 300), (x0 + 10, 330)], '#1c2850', 2.5)
            c.oval((x0 + x1) / 2, 120, 3, 3, '#dfe6ff', 0)
        sw = 0.05 * math.sin(t * 1.1)                 # one sheet hangs down at an angle, creaking
        p0 = (650, 300)
        c.poly([p0, (650 + 200 * math.cos(0.5 + sw), 300 + 200 * math.sin(0.5 + sw)),
                (630 + 200 * math.cos(0.5 + sw), 330 + 200 * math.sin(0.5 + sw)), (630, 330)], '#5a5f66', 3)
    for k in range(26):                               # the wooden valance with a zigzag edge
        x = -40 + k * 45
        c.poly([(x, 400), (x + 45, 400), (x + 22, 460)], '#5c2a22' if not broken else '#4a3428', 2.5)
    c.poly([(-40, 390), (1120, 390), (1120, 410), (-40, 410)], '#6d2f25' if not broken else '#4a3428', 2.5)


def pillar(c, x, rust=False, t=0.0):
    col = '#3a5a4a' if not rust else '#5a4636'
    c.poly([(x - 18, 440), (x + 18, 440), (x + 18, EDGE - 20), (x - 18, EDGE - 20)], col, 3)
    c.poly([(x - 34, 420), (x + 34, 420), (x + 22, 460), (x - 22, 460)], col, 3)
    c.poly([(x - 30, EDGE - 40), (x + 30, EDGE - 40), (x + 30, EDGE - 10), (x - 30, EDGE - 10)], col, 3)
    if rust:                                          # a creeper climbs it
        pts = [(x + 14 * math.sin(y / 60.0 + 0.4 * math.sin(t * 0.8)), y) for y in range(EDGE - 40, 600, -40)]
        c.stroke(pts, 6, '#2f5a2a')
        for k, (px, py) in enumerate(pts[::2]):
            c.oval(px + (16 if k % 2 else -16), py, 16, 9, '#3c6e34', 2, rot=0.5 if k % 2 else -0.5)


def trackbed(c, t, rails=True, y0=EDGE + 18, seed=3):
    c.poly([(-20, y0), (1100, y0), (1100, 1940), (-20, 1940)], '#2e2b28', 0)
    gravel(c, -20, 1100, y0 + 10, 1930, 260, seed)
    for k in range(9):                                # sleepers
        x = -40 + k * 140
        c.poly([(x, y0 + 40), (x + 60, y0 + 40), (x + 78, 1930), (x + 6, 1930)], '#4a3a2c' if rails else '#3a3026', 2.5)
    if rails:
        for y, wd in ((y0 + 70, 12), (y0 + 170, 16)):
            c.poly([(-20, y), (1100, y), (1100, y + wd), (-20, y + wd)], '#8c8f96', 2.5)
            c.stroke([(-20, y + 2), (1100, y + 2)], 3, '#c9ced6')


def platform1(c, t):
    canopy(c, t)
    c.poly([(-40, 420), (1120, 420), (1120, FLOOR), (-40, FLOOR)], '#d6c59f', 0)
    c.poly([(-40, 1180), (1120, 1180), (1120, FLOOR), (-40, FLOOR)], '#7c3a2a', 0)
    c.stroke([(-40, 1180), (1120, 1180)], 4)
    c.poly([(90, 560), (520, 560), (520, 650), (90, 650)], '#f0c02e', 3.5)      # the name board
    ctext(c, 'SUNPUR', 305, 628, 50, '#141014', 4)
    c.oval(600, 605, 44, 44, '#f4f0e4', 3)
    ctext(c, '1', 600, 627, 50, '#141014', 4)
    c.poly([(680, 740), (860, 740), (860, 1000), (680, 1000)], '#e8c46a', 3.5)  # the station master's window, lit
    for q in range(5):
        c.stroke([(700 + q * 36, 740), (700 + q * 36, 1000)], 3.5, '#4a3a28')
    c.poly([(670, 690), (870, 690), (870, 725), (670, 725)], '#efe6cf', 2.5)
    ctext(c, 'STATION MASTER', 770, 716, 20, '#7a2318', 2)
    c.poly([(150, 760), (330, 760), (330, 980), (150, 980)], '#a8a088', 2.5)   # a faded timetable
    for q in range(7):
        c.stroke([(166, 790 + q * 26), (314 - (q % 3) * 30, 790 + q * 26)], 3, '#6a6458')
    c.poly([(-40, FLOOR), (1120, FLOOR), (1120, EDGE), (-40, EDGE)], '#6f6a62', 0)
    for y in (1420, 1500, 1600):
        c.stroke([(-40, y), (1120, y)], 2.5, '#5f5a53')
    for k in range(12):
        c.stroke([(k * 100 - 20, FLOOR), (k * 120 - 80, EDGE)], 2.5, '#5f5a53')
    c.poly([(-40, EDGE - 10), (1120, EDGE - 10), (1120, EDGE + 18), (-40, EDGE + 18)], '#d9b23a', 3)
    # a bench by the wall
    c.poly([(200, 1300), (560, 1300), (560, 1330), (200, 1330)], '#7a5236', 3)
    c.poly([(200, 1210), (560, 1210), (560, 1270), (200, 1270)], '#7a5236', 3)
    for x in (220, 540):
        c.tube([(x, 1330), (x, 1420)], 12, '#2b2f38', 2.5)
    pillar(c, 120)
    pillar(c, 960)
    # the hanging lamp
    c.stroke([(400, 420), (400, 520)], 4, '#2b2f38')
    c.poly([(360, 520), (440, 520), (460, 556), (340, 556)], '#2b2f38', 3)
    c.oval(400, 566, 22, 14, '#fff0c0', 2.5)
    trackbed(c, t, rails=True)


def platform1_glows(c):
    return [(*scr(c, 400, 600), 760 * c.z, LAMP, 0.9), (*scr(c, 400, 566), 200 * c.z, (1.0, 0.95, 0.8), 0.6),
            (*scr(c, 770, 870), 300 * c.z, LAMP, 0.55)]


# ================================================================== the iron footbridge
def bridge_set(c, t, front=False):
    """Stairs climbing from the bottom right to the bridge deck at the top left. front=False: everything behind
    the people; front=True: the near railing, drawn over them."""
    if not front:
        sky(c, t, 1300, moon=(250, 300))
        c.poly([(560, 1140), (1120, 1140), (1120, 1300), (560, 1300)], '#151b2c', 0)       # the station roofs below
        c.poly([(600, 1100), (1060, 1100), (1100, 1150), (560, 1150)], '#1d2436', 0)
        c.tube([(960, 1300), (960, 840)], 10, '#20242c', 2.5)                              # a signal post, red
        c.poly([(936, 800), (984, 800), (984, 870), (936, 870)], '#20242c', 2.5)
        c.oval(960, 820, 13, 13, '#ff3a2a', 0)
        # the deck going off to the left, with its lattice
        c.poly([(-40, 1020), (560, 1020), (560, 1070), (-40, 1070)], '#3a4250', 3)
        for k in range(16):
            x = -40 + k * 40
            c.stroke([(x, 1020), (x + 40, 900)], 3, '#2a303c')
            c.stroke([(x + 40, 1020), (x, 900)], 3, '#2a303c')
        c.stroke([(-40, 900), (560, 900)], 6, '#2a303c')
    L0, L1, R0, R1 = (600, 1960), (330, 1060), (1100, 1960), (560, 1060)
    if not front:
        c.poly([L0, L1, R1, R0], '#6a7486', 3)
        n = 26
        for k in range(n + 1):                        # the steps, closer together near the top
            u = (k / n) ** 1.35
            a = (L0[0] + (L1[0] - L0[0]) * u, L0[1] + (L1[1] - L0[1]) * u)
            b = (R0[0] + (R1[0] - R0[0]) * u, R0[1] + (R1[1] - R0[1]) * u)
            c.stroke([a, b], 4.0 - 1.5 * u, '#3a4250')
        rail = (L0, L1)
    else:
        rail = (R0, R1)
    (x0, y0), (x1, y1) = rail
    hb, ht = 300, 140                                 # railing height at the bottom and at the top
    top = lambda u: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u - (hb + (ht - hb) * u))
    bot = lambda u: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u)
    c.stroke([top(0), top(1)], 9, '#262b34')
    c.stroke([bot(0), bot(1)], 7, '#262b34')
    for k in range(13):
        u0, u1 = k / 13, (k + 1) / 13
        c.stroke([bot(u0), top(u1)], 3, '#262b34')
        c.stroke([top(u0), bot(u1)], 3, '#262b34')
        c.stroke([bot(u0), top(u0)], 4, '#262b34')


# ================================================================== platform 2: closed for thirty years
def platform2(c, t, power=1.0, train=0.0):
    sky(c, t, 450, moon=None)
    canopy(c, t, broken=True)
    c.poly([(-40, 420), (1120, 420), (1120, FLOOR), (-40, FLOOR)], '#9c907a', 0)
    c.poly([(-40, 1180), (1120, 1180), (1120, FLOOR), (-40, FLOOR)], '#4e3026', 0)
    c.stroke([(-40, 1180), (1120, 1180)], 4)
    for pts in ([(140, 440), (190, 600), (160, 720), (230, 900)], [(820, 430), (780, 560), (840, 700)],
                [(470, 1180), (500, 1050), (470, 960)], [(980, 1180), (940, 1060)]):
        c.stroke(pts, 4, '#5e5444')                   # cracks
    c.blob([(300, 430), (420, 470), (380, 640), (300, 700), (250, 560)], '#857a66', 0, n=5)   # damp stains
    c.blob([(700, 1000), (840, 980), (880, 1120), (760, 1170)], '#857a66', 0, n=4)
    c.oval(600, 605, 44, 44, '#a49c88', 3)            # the platform number, peeling
    ctext(c, '2', 600, 627, 50, '#3a3430', 4)
    c.blob([(626, 580), (652, 588), (640, 610)], '#9c907a', 0, n=3)
    c.poly([(240, 740), (420, 740), (420, 1000), (240, 1000)], '#1a1a20', 3)   # a window boarded up
    for k, a in enumerate((-0.25, 0.2, -0.1)):
        y = 800 + k * 80
        c.poly([(220, y - 20 + 60 * a), (440, y - 20 - 60 * a), (440, y + 14 - 60 * a), (220, y + 14 + 60 * a)], '#5a4632', 2.5)
    c.poly([(-40, FLOOR), (1120, FLOOR), (1120, EDGE), (-40, EDGE)], '#5f5a52', 0)
    for pts in ([(80, 1420), (200, 1480), (260, 1600)], [(620, 1380), (700, 1500)], [(880, 1560), (1000, 1620)]):
        c.stroke(pts, 3, '#45413b')
    c.poly([(-40, EDGE - 10), (1120, EDGE - 10), (1120, EDGE + 18), (-40, EDGE + 18)], '#8a7a46', 3)
    # a broken bench on the right (one leg gone, slats missing)
    c.poly([(760, 1300), (1040, 1318), (1040, 1346), (760, 1328)], '#5a4030', 3)
    c.poly([(760, 1220), (880, 1226), (880, 1256), (760, 1250)], '#5a4030', 3)
    c.tube([(780, 1328), (780, 1420)], 12, '#3a3630', 2.5)
    pillar(c, 120, rust=True, t=t)
    pillar(c, 960, rust=True, t=t)
    for k, (x, y, h) in enumerate(((300, 1690, 120), (520, 1420, 80), (690, 1690, 140), (1010, 1500, 90), (40, 1560, 110))):
        grass(c, x, y, h, t, k)
    # the crooked lamp, hanging from one hook
    sw = 0.08 * math.sin(t * 1.3)
    hx, hy = 560 + 120 * math.sin(0.3 + sw), 420 + 120 * math.cos(0.3 + sw)
    c.stroke([(560, 420), (hx, hy)], 4, '#2b2f38')
    c.poly([(hx - 40, hy), (hx + 40, hy + 14), (hx + 52, hy + 50), (hx - 60, hy + 30)], '#2b2f38', 3)
    c.oval(hx, hy + 44, 20, 13, mixc('#4a4a44', '#fff0c0', power), 2.5)
    # the trackbed: no rails, only grass and a rotten sleeper
    c.poly([(-20, EDGE + 18), (1100, EDGE + 18), (1100, 1940), (-20, 1940)], '#2b2a24', 0)
    gravel(c, -20, 1100, EDGE + 30, 1930, 160, 11, cols=('#34322b', '#3f3c33', '#2a2823'))
    c.poly([(380, 1790), (460, 1784), (520, 1930), (430, 1934)], '#3a3026', 2.5)
    for k in range(9):
        grass(c, 40 + k * 125, 1930, 170 + 40 * (k % 3), t, k + 7, col='#38522a', col2='#2a3f20')
    if train > 0:                                     # its light comes from the dark on the left, along the empty bed
        c.poly([(-40, 1700), (-40, 1960), (300 + 900 * train, 1960), (120 + 500 * train, 1760)],
               mixc('#2b2a24', '#9a9680', 0.6 * train), 0)
    return hx, hy + 44


def platform2_glows(c, hx, hy, power, train=0.0):
    g = [(*scr(c, hx, hy), 680 * c.z, LAMP, 0.85 * power), (*scr(c, hx, hy), 160 * c.z, (1.0, 0.95, 0.8), 0.6 * power)]
    if train > 0:
        g += [(*scr(c, -40, 1650), 1300 * c.z * (0.5 + 0.7 * train), HEAD, 1.5 * train), (*scr(c, -40, 1800), 320 * c.z, HEAD, 1.4 * train)]
    return g


def trackbed_insert(c, t):
    """Close on the bed where the rails should be: gravel, a rotten sleeper, a broken rail lying in tall grass."""
    c.vgrad(0, 1920, '#2e2c26', '#22201b')
    gravel(c, -20, 1100, -20, 1940, 900, 21, cols=('#3a372f', '#47433a', '#2b2924', '#524c41'))
    c.poly([(80, 760), (980, 640), (1000, 820), (100, 950)], '#4a3a2c', 4)          # the rotten sleeper
    for pts in ([(160, 800), (420, 760)], [(500, 760), (880, 700)], [(260, 880), (700, 800)]):
        c.stroke(pts, 4, '#2e241a')
    c.oval(300, 800, 28, 20, '#5a2a1a', 3)                                           # a rusted bolt hole
    c.oval(760, 730, 28, 20, '#5a2a1a', 3)
    c.poly([(-40, 1180), (700, 1300), (700, 1336), (-40, 1220)], '#6a4a34', 3)       # a broken rail, red with rust
    c.poly([(-40, 1170), (700, 1290), (700, 1306), (-40, 1186)], '#8a5a3a', 2)
    for k in range(14):
        x = (k * 97) % 1100 - 20
        y = 1920 if k % 2 else 1500 + (k * 53) % 300
        grass(c, x, y, 260 + (k * 37) % 160, t, k, col='#3e5a2c', col2='#2b4120')


# ================================================================== the station master's window, seen across the tracks
def office_set(c, t, sm_draw):
    c.vgrad(0, 1920, '#2a2620', '#1a1814')
    c.poly([(240, 560), (840, 560), (840, 1100), (240, 1100)], '#e2b868', 0)        # the lit room inside
    c.poly([(240, 560), (840, 560), (840, 640), (240, 640)], '#c99c52', 0)
    c.poly([(640, 600), (740, 600), (740, 720), (640, 720)], '#f4ecd8', 2.5)        # a calendar on the wall
    for q in range(4):
        c.stroke([(650, 640 + q * 20), (730, 640 + q * 20)], 2, '#a09070')
    c.oval(320, 650, 36, 30, '#b88a2a', 3)                                           # the brass bell
    c.stroke([(320, 560), (320, 620)], 3)
    sm_draw(c)
    # the sill and the desk with a lantern and the big ledger
    c.poly([(240, 1060), (840, 1060), (840, 1100), (240, 1100)], '#6a4a30', 3)
    c.poly([(640, 980), (700, 980), (706, 1060), (634, 1060)], '#2b2f38', 3)
    c.oval(670, 1010, 18, 24, '#fff0c0', 2.5)
    # the wall around the window, then the bars' frame
    WALL = '#9a8a6a'
    for poly in ([(-40, 0), (1120, 0), (1120, 560), (-40, 560)], [(-40, 1100), (1120, 1100), (1120, 1300), (-40, 1300)],
                 [(-40, 560), (240, 560), (240, 1100), (-40, 1100)], [(840, 560), (1120, 560), (1120, 1100), (840, 1100)]):
        c.poly(poly, WALL, 0)
    c.poly([(-40, 1100), (1120, 1100), (1120, 1300), (-40, 1300)], '#6a3226', 0)
    c.poly([(240, 560), (840, 560), (840, 1100), (240, 1100)], None, 6)
    c.poly([(220, 520), (860, 520), (860, 560), (220, 560)], '#efe6cf', 3)
    ctext(c, 'STATION MASTER', 540, 550, 30, '#7a2318', 3)
    c.poly([(-40, 0), (1120, 0), (1120, 300), (-40, 300)], '#232835', 0)            # platform 1 canopy above
    for k in range(26):
        x = -40 + k * 45
        c.poly([(x, 290), (x + 45, 290), (x + 22, 346)], '#5c2a22', 2.5)
    # platform 1's edge and its tracks in front (we stand on platform 2)
    c.poly([(-40, 1300), (1120, 1300), (1120, 1400), (-40, 1400)], '#6f6a62', 0)
    c.poly([(-40, 1390), (1120, 1390), (1120, 1418), (-40, 1418)], '#d9b23a', 3)
    trackbed(c, t, rails=True, y0=1418, seed=5)


# ================================================================== the porter's face, close (the scare)
def kuli_face(c, cx, cy, s, t, open_=0.0, tilt=0.0, reveal=1.0):
    """The old porter's face, close: the red turban, a long grey-brown face with sunken cheeks, black hollow eyes
    with a pinpoint of light, bushy white brows and moustache, a mouth that opens too wide under it."""
    a = math.radians(tilt)

    def F(px, py):
        return (cx + (px * math.cos(a) - py * math.sin(a)) * s, cy + (px * math.sin(a) + py * math.cos(a)) * s)

    M = lambda pts: [F(px, py) for px, py in pts]
    sk = mixc('#08070a', '#7a6250', reveal)
    sh = mixc('#08070a', '#4e3c32', reveal)
    c.blob(M([(-250, 300), (-300, 700), (-500, 1000), (500, 1000), (300, 700), (250, 300)]), mixc('#08070a', '#8a1c20', reveal), 5, n=5)
    face = [(0, -330), (170, -300), (240, -120), (236, 120), (190, 330), (90, 460), (0, 490), (-90, 460), (-190, 330), (-236, 120),
            (-240, -120), (-170, -300)]
    c.blob(M(face), sk, 5, n=6)
    for sg in (-1, 1):
        c.blob(M([(sg * 90, 120), (sg * 210, 80), (sg * 200, 300), (sg * 120, 340)]), sh, 0, n=4)      # hollow cheeks
        c.oval(*F(sg * 250, -10), 40 * s, 70 * s, sk, 4)                                                # ears
        c.blob(M([(sg * 30, -110), (sg * 100, -150), (sg * 185, -110), (sg * 178, -10), (sg * 100, 20), (sg * 36, -20)]), '#020203', 0, n=5)
        jx = 3 * math.sin(t * 21 + sg)
        c.oval(*F(sg * 104 + jx, -64), 9 * s, 9 * s, mixc('#020203', '#f4f7ff', reveal), 0)             # a pinpoint of light
        c.blob(M([(sg * 30, -170), (sg * 110, -210), (sg * 200, -170), (sg * 170, -150), (sg * 100, -180), (sg * 40, -150)]),
               mixc('#08070a', '#ece6dc', reveal), 3, n=5)                                               # bushy white brows
    for pts in ([(-120, -250), (0, -262), (120, -250)], [(-100, -228), (0, -238), (100, -228)]):
        c.stroke(M(pts), 4, sh)                                                                          # forehead lines
    c.stroke(M([(0, -60), (-26, 120), (12, 150)]), 5, sh)
    for k in range(18):                                                                                  # stubble
        px, py = -150 + (k * 53) % 300, 330 + (k * 37) % 120
        c.oval(*F(px, py), 4 * s, 4 * s, mixc('#08070a', '#cfc8bc', reveal), 0)
    d = 170 * open_
    c.blob(M([(-110, 250), (0, 236), (110, 250), (86, 286 + d * 0.8), (20, 306 + d), (-30, 298 + d * 0.95), (-86, 282 + d * 0.8)]),
           '#020203', 4, n=5)
    mo = mixc('#08070a', '#ece6dc', reveal)                                                              # the white moustache
    c.blob(M([(0, 170), (90, 160), (190, 196), (250, 290), (200, 300), (130, 262), (50, 250), (0, 246), (-50, 250), (-130, 262),
              (-200, 300), (-250, 290), (-190, 196), (-90, 160)]), mo, 4, n=5)
    c.blob(M([(-280, -150), (-300, -330), (-180, -470), (0, -510), (180, -470), (300, -330), (280, -150), (150, -240), (0, -260),
              (-150, -240)]), mixc('#08070a', '#c4342c', reveal), 5, n=6)                                # the turban
    for pts in ([(-260, -250), (-60, -440), (160, -460)], [(-220, -180), (40, -380), (260, -300)], [(-120, -230), (120, -420)]):
        c.stroke(M(pts), 5, mixc('#08070a', '#8a2018', reveal))
    c.blob(M([(240, -420), (330, -500), (360, -400), (290, -350)]), mixc('#08070a', '#c4342c', reveal), 5, n=4)


# ================================================================== acting
V0 = dict(la1=10, la2=8, ra1=10, ra2=8, lean=0, head=0, brow=0.1, smile=0.1, look=0.0, headturn=0.0)


def alive(P, t, ph=0.3, who='vikram'):
    m = mouth(who, t)
    P = dict(P)
    P['bob'] = P.get('bob', 0) + 4 * math.sin(2 * math.pi * t / 3.1 + ph) + 6 * m
    P['lean'] = P.get('lean', 0) + 0.8 * math.sin(2 * math.pi * t / 4.3 + ph)
    P['head'] = P.get('head', 0) + 1.5 * math.sin(2 * math.pi * t / 3.7 + ph) + 2.5 * m * math.sin(2 * math.pi * 2.2 * t)
    P['blink'] = max(P.get('blink', 0), toon.blink_at(t, ph))
    P['mouth'] = max(P.get('mouth', 0), m)
    return P


# Where people walk: toon.Walker turns them the way they go and steps with the ground they cover (no sliding).
# Platform 1: Vikram paces to the bench and stops; the porter walks in from the right and stops turned to him.
VIK_P1 = toon.Walker([(T['plat1'] - 0.2, 170, 1640, 0.88), (T['plat1'] + 1.7, 330, 1640, 0.88, 0.0), (T['come'] + 1.0, 330, 1640, 0.88, 0.0),
                      (T['arrive'] - 0.1, 330, 1640, 0.88, 0.3)], rest=0.3)
KULI_P1 = toon.Walker([(T['come'] - 0.3, 1260, 1640, 0.9), (T['arrive'], 790, 1640, 0.9, -0.3)], rest=-0.3)
# The footbridge: up the stairs, away from us (their backs), the porter leading.
KULI_BR = toon.Walker([(T['bridge'] + 0.1, 900, 1990, 1.0), (T['plat2'] + 0.2, 430, 1080, 0.48)])
VIK_BR = toon.Walker([(T['bridge'] + 0.7, 1010, 2080, 1.08), (T['plat2'] + 0.6, 480, 1150, 0.55)])
# Platform 2: they come in from the left (down the far stairs) and stop; Vikram looks round, then at the porter.
KULI_P2 = toon.Walker([(T['plat2'] - 0.4, -140, 1650, 0.9), (T['plat2'] + 2.2, 700, 1650, 0.9, -0.3)], rest=-0.3)
VIK_P2 = toon.Walker([(T['plat2'] + 0.1, -200, 1660, 0.92), (T['plat2'] + 2.5, 360, 1660, 0.92, 0.0)], rest=0.0)


def vik_p1_pose(t):
    watch = dict(V0, la1=34, la2=-115, head=-7, brow=0.4, smile=-0.1)
    P = track(t, [(T['plat1'], V0), (T['plat1'] + 1.9, V0), (T['plat1'] + 2.3, watch), (T['come'] + 0.3, watch),
                  (T['come'] + 0.7, dict(V0, headturn=0.5, brow=0.5, look=0.5)), (T['arrive'] - 0.3, dict(V0, headturn=0.2, brow=0.4, look=0.3)),
                  (T['arrive'] + 0.3, dict(V0, brow=0.2, smile=0.2))])
    return alive(P, t)


def kuli_p1_pose(t):
    P = dict(V0, smile=0.35, brow=-0.1, la1=14, ra1=14)
    return alive(P, t, 1.1, 'coolie')


def vik_talk_pose(t):
    nod = 6 * math.sin(math.pi * min(1.0, max(0.0, (t - T['l4']) / 0.5)))
    P = track(t, [(T['talk'], dict(V0, brow=0.3, smile=0.1)), (T['l4'] - 0.2, dict(V0, brow=0.3, smile=0.1)),
                  (T['l4'] + 0.3, dict(V0, ra1=26, ra2=-70, smile=0.4, brow=0.0)), (T['bridge'], dict(V0, ra1=26, ra2=-70, smile=0.4))])
    P = dict(P, head=P['head'] - nod)
    return alive(P, t)


def kuli_talk_pose(t):
    k0 = dict(V0, smile=0.35, brow=-0.1)
    point = dict(k0, rf=70, smile=0.45)              # an arm forward, to where he faces: the way to the bridge
    beck = dict(k0, rf=40, smile=0.5, head=4)
    P = track(t, [(T['talk'], k0), (T['l3'] + wt(3, 'दो') - 0.3, k0), (T['l3'] + wt(3, 'दो'), point),
                  (T['l3'] + wt(3, 'चलिए') - 0.1, point), (T['l3'] + wt(3, 'चलिए') + 0.25, beck), (T['l4'] + 0.6, k0)])
    return alive(P, t, 1.1, 'coolie')


def vik_p2_pose(t):
    look_round = track(t, [(T['plat2'] + 2.4, 0.0), (T['plat2'] + 2.9, -0.4), (T['bed'], -0.4), (T['plat2b'], 0.3), (T['plat2b'] + 0.3, 0.0)])
    P = track(t, [(T['plat2'], V0), (T['plat2'] + 2.5, dict(V0, brow=0.6, smile=-0.2)),
                  (T['l6'] - 0.1, dict(V0, brow=0.8, smile=-0.3)),
                  (T['l6'] + 0.25, dict(V0, brow=1.0, smile=-0.2, la1=60, la2=-25, ra1=60, ra2=-25, lean=-2)),
                  (T['l6'] + L(6)['dur'], dict(V0, brow=1.0, smile=-0.4, la1=40, la2=-25, ra1=40, ra2=-25)),
                  (T['kuli'], dict(V0, brow=1.0, smile=-0.5, la1=20, ra1=20))])
    P['headturn'] = P['headturn'] + look_round
    return alive(P, t)


def vik_turn_p2(t):
    """Vikram's facing on platform 2 after the walk: to the porter for his line, towards us when the shout comes
    across the tracks, back to the porter (nobody there), then left, to the light."""
    return track(t, [(T['plat2'] + 2.6, 0.0), (T['l6'] - 0.2, 0.0), (T['l6'] + 0.15, 0.35), (T['turn'] - 0.1, 0.35),
                     (T['turn'] + 0.15, 0.0), (T['gone'] - 0.3, 0.0), (T['gone'], 0.45), (T['whistle'] - 0.25, 0.45),
                     (T['whistle'] + 0.15, -0.5), (T['vik'], -0.5)])


def vik_turn_pose(t):
    fear = dict(V0, brow=1.0, smile=-0.6)
    P = track(t, [(T['turn'], dict(fear, look=0.0)), (T['gone'] - 0.2, dict(fear, look=0.0)),
                  (T['gone'] + 0.2, dict(fear, la1=50, la2=40, ra1=50, ra2=40, bob=26, lean=-4, mouth=0.6)),
                  (T['gone'] + 0.55, dict(fear, la1=24, la2=-60, ra1=24, ra2=-60, bob=-8)),
                  (T['whistle'] - 0.2, dict(fear, la1=24, la2=-60, ra1=24, ra2=-60)),
                  (T['whistle'] + 0.3, dict(fear, la1=30, la2=-90, ra1=30, ra2=-90, lean=3, mouth=0.4)), (T['vik'], dict(fear, la1=30, la2=-90, ra1=30, ra2=-90, lean=3))])
    P = alive(P, t)
    P['bob'] += 2.5 * math.sin(2 * math.pi * 9 * t) * (t > T['gone'] + 0.5)
    return P


def sm_pose(t):
    shout = dict(V0, la1=150, la2=110, ra1=40, ra2=-40, brow=0.9, smile=-0.4, lean=-6, head=-5)
    P = track(t, [(T['office'], dict(V0, brow=0.5, look=0.5)), (T['l8'] - 0.15, dict(V0, brow=0.6, la1=30, lean=-3)),
                  (T['l8'] + 0.2, shout), (T['turn'], shout)])
    return alive(P, t, 0.7, 'sm')


# ================================================================== frames
def draw_vik(c, P, **kw):
    """Vikram, with his backpack drawn on his back whenever we see him from behind."""
    info = VIK.draw(c, **kw, **P)
    if kw.get('back'):
        hx, hy = info['head']
        s = kw['s']
        c.blob([(hx - 150 * s, hy + 170 * s), (hx + 150 * s, hy + 170 * s), (hx + 160 * s, hy + 520 * s), (hx - 160 * s, hy + 520 * s)],
               '#7a4a2c', 3, n=4)
        c.blob([(hx - 110 * s, hy + 330 * s), (hx + 110 * s, hy + 330 * s), (hx + 110 * s, hy + 470 * s), (hx - 110 * s, hy + 470 * s)],
               '#6b3a22', 2.5, n=4)
    return info


def scene(t):
    s = next((x for x in SHOTS if x['start'] <= t < x['end']), SHOTS[-1])
    sid, lt = s['id'], t - s['start']
    d = s['end'] - s['start']
    u = ease(lt / d)
    c = toon.Canvas(W, H)
    flash = 0.0
    if sid == 'black':
        return np.zeros((H, W, 3), np.uint8), s, 0.0
    if sid in ('station', 'final'):
        fin = sid == 'final'
        lamp_on = 1.0 if not fin else (1.0 if math.sin(t * 13) + math.sin(t * 5.3) < 1.6 else 0.2)
        inside = 0.25 if not fin else 0.55
        if not fin:
            c.cam(1.0 + 0.07 * u, 540, 1000)
            people = None
        else:
            c.cam(1.2 + 0.55 * u, 540, 1180 + 30 * u)
            beck = ease(min(1.0, max(0.0, (t - T['l11'] - L(11)['dur'] + 0.4) / 1.2)))

            def people(c_):                           # the two porters in the arch, still, watching us
                KULI.draw(c_, 505, 1372, 0.3, turn=0.15, hollow=1.0, t=t, smile=0.4, brow=-0.3, la1=10 + 90 * beck, la2=30 * beck,
                          blink=0.0, bob=2 * math.sin(t * 1.3))
                VIK_KULI.draw(c_, 585, 1374, 0.31, turn=-0.15, hollow=1.0, t=t, smile=0.1, brow=-0.2, blink=0.0, bob=2 * math.sin(t * 1.3 + 1))
        station_front(c, t, lamp_on, people, inside)
        img = toon.night(c.out(), 1.0, tint=DARK, glows=station_glows(c, lamp_on, inside))
    elif sid == 'clock':
        c.cam(1.0 + 0.1 * u, 540, 900)
        clock_insert(c, t)
        img = toon.night(c.out(), 0.9, tint=DARK, vignette=0.8, glows=[(540, 380, 900, LAMP, 0.9), (540, 900, 420, (1.0, 0.95, 0.85), 0.35)])
    elif sid in ('plat1', 'talk'):
        if sid == 'plat1':
            c.cam(1.0 + 0.04 * u, 540, 1000)
        else:
            c.cam(1.32 + 0.05 * u, 560 + 20 * math.sin(t * 0.4), 1250)
        platform1(c, t)
        if sid == 'plat1':
            draw_vik(c, vik_p1_pose(t), t=t, **VIK_P1.at(t))
            if t > T['come'] - 0.4:
                KULI.draw(c, t=t, **KULI_P1.at(t), **kuli_p1_pose(t))
        else:
            draw_vik(c, vik_talk_pose(t), t=t, **VIK_P1.at(t))
            KULI.draw(c, t=t, **KULI_P1.at(t), **kuli_talk_pose(t))
        img = toon.night(c.out(), 0.95, tint=DARK, glows=platform1_glows(c))
    elif sid == 'bridge':
        c.cam(1.0 + 0.05 * u, 600, 1250 - 150 * u)
        bridge_set(c, t)
        draw_vik(c, alive(dict(V0), t), t=t, **VIK_BR.at(t))
        wk = KULI_BR.at(t)
        info = KULI.draw(c, t=t, **wk, **alive(dict(V0), t, 1.1, 'coolie'))
        if wk['back']:                                # from behind, his turban covers the back of his head
            hx, hy = info['head']
            sk = wk['s']
            c.blob([(hx - 92 * sk, hy + 60 * sk), (hx - 100 * sk, hy - 90 * sk), (hx, hy - 160 * sk), (hx + 100 * sk, hy - 90 * sk),
                    (hx + 92 * sk, hy + 60 * sk), (hx, hy + 100 * sk)], '#c4342c', 3, n=6)
            c.stroke([(hx - 80 * sk, hy - 40 * sk), (hx + 60 * sk, hy - 120 * sk)], 4, '#8a2018')
            c.stroke([(hx - 70 * sk, hy + 20 * sk), (hx + 80 * sk, hy - 60 * sk)], 4, '#8a2018')
        bridge_set(c, t, front=True)
        img = toon.night(c.out(), 0.85, tint=DARK, glows=[(*scr(c, 250, 300), 420 * c.z, PALE, 0.55), (*scr(c, 700, 1500), 900 * c.z, PALE, 0.4),
                                                          (*scr(c, 960, 820), 70 * c.z, (1.0, 0.3, 0.2), 0.9)])
    elif sid in ('plat2', 'plat2b', 'turn'):
        pw = lamp_power(t, 0.6 if sid != 'turn' else 1.2)
        tr = light_k(t)
        c.cam(1.0 + 0.04 * u if sid != 'turn' else 1.08 + 0.12 * u, 540 - 60 * (sid == 'turn') * u, 1000)
        hx, hy = platform2(c, t, pw, tr)
        if sid != 'turn':
            KULI.draw(c, t=t, **KULI_P2.at(t), **alive(dict(V0, smile=0.4, brow=-0.2), t, 1.1, 'coolie'))
            wk = VIK_P2.at(t)
            if t > T['plat2'] + 2.6:
                wk['turn'] = vik_turn_p2(t)
            draw_vik(c, vik_p2_pose(t), t=t, **wk)
        else:
            wk = VIK_P2.at(t)
            wk['turn'] = vik_turn_p2(t)
            draw_vik(c, vik_turn_pose(t), t=t, **wk)
            if t < T['gone'] - 0.25:                  # one glimpse of him, then the spot is empty
                pass
        img = toon.night(c.out(), 1.0, tint=DARK, glows=platform2_glows(c, hx, hy, pw, tr))
        if sid == 'turn' and T['gone'] <= t < T['gone'] + 0.25:
            flash = 0.12 * (1 - (t - T['gone']) / 0.25)
    elif sid == 'bed':
        c.cam(1.0 + 0.12 * u, 540, 1000 - 60 * u)
        trackbed_insert(c, t)
        img = toon.night(c.out(), 0.8, tint=DARK, vignette=0.7, glows=[(620, 900, 1000, PALE, 0.6), (540, 1250, 520, PALE, 0.35)])
    elif sid == 'kuli':                               # the porter, close: his answer; his eyes go black when the bulb dies
        pw = lamp_power(t, 1.0)
        c.cam(1.0 + 0.09 * u, 540, 960)
        c.vgrad(0, 1920, '#2a2a2a', '#151515')
        c.poly([(-40, 0), (1120, 0), (1120, 1920), (-40, 1920)], '#6a6052', 0)
        c.poly([(-40, 1250), (1120, 1250), (1120, 1920), (-40, 1920)], '#3a2620', 0)
        c.poly([(860, 0), (940, 0), (940, 1920), (860, 1920)], '#5a4636', 3)
        c.stroke([(900 + 20 * math.sin(y / 60.0), y) for y in range(1900, 0, -60)], 7, '#2f5a2a')
        c.blob([(100, 200), (300, 260), (260, 600), (90, 700)], '#5e5446', 0, n=4)
        smile = track(t, [(T['kuli'], 0.25), (T['l7'] + wt(7, 'लौट') - 0.3, 0.3), (T['l7'] + wt(7, 'लौट') + 0.3, 0.9)])
        look = track(t, [(T['kuli'], -0.6), (T['l7'] + wt(7, 'बस') - 0.2, -0.6), (T['l7'] + wt(7, 'बस') + 0.2, 0.0)])
        P = alive(dict(V0, smile=smile, brow=-0.5, look=look, head=-3 + 4 * u, lean=-2 * u), t, 1.1, 'coolie')
        KULI.draw(c, 560, 2720, 1.95, t=t, turn=-0.2 * (1 - u), hollow=1.0 if pw < 0.5 else 0.0, **P)
        img = toon.night(c.out(), 1.0, tint=DARK, glows=[(300, 120, 900, LAMP, 0.95 * pw), (560, 900, 650, LAMP, 0.55 * pw),
                                                        (560, 900, 500, PALE, 0.2)])
    elif sid == 'office':
        c.cam(1.0 + 0.08 * u, 540, 960)
        office_set(c, t, lambda c_: SM.draw(c_, 520, 1640, 1.0, t=t, turn=0.1, **sm_pose(t)))
        img = toon.night(c.out(), 1.0, tint=DARK, glows=[(*scr(c, 540, 830), 640 * c.z, LAMP, 0.9), (*scr(c, 670, 1010), 160 * c.z, LAMP, 0.7)])
    elif sid == 'vik':                                # close on Vikram: the light grows, stops; the porter at his ear
        tr = light_k(t)
        c.cam(1.0 + 0.07 * u, 520, 940)
        look = track(t, [(T['vik'], -0.8), (T['hush'], -0.8), (T['l10'] - 0.2, -0.2), (T['l10'] + 0.8, 0.95), (T['jump'], 1.0)])
        P = dict(V0, brow=1.0, smile=-0.7, look=look, mouth=0.28 + 0.1 * math.sin(2 * math.pi * 2.6 * t), blink=0.0,
                 head=track(t, [(T['vik'], 0.0), (T['jump'] - 0.5, 0.0), (T['jump'], 7.0)]) + 1.2 * math.sin(2 * math.pi * 8.5 * t),
                 lean=1.3 * math.sin(2 * math.pi * 9.0 * t), bob=5 * math.sin(2 * math.pi * 2.6 * t), headturn=0.0)

        def draw(her_a):
            c.vgrad(0, 1920, '#1d2034', '#0e101a')
            c.poly([(-40, 0), (1120, 0), (1120, 1920), (-40, 1920)], '#3a3630', 0)
            c.poly([(820, 0), (900, 0), (900, 1920), (820, 1920)], '#3a2e24', 3)
            c.stroke([(860 + 18 * math.sin(y / 60.0), y) for y in range(1900, 0, -60)], 7, '#22401f')
            if her_a > 0:
                kuli_face(c, 830 - 30 * her_a, 760 + 30 * (1 - her_a), 0.42, t, open_=0.05, tilt=10, reveal=0.3 * her_a)
            VIK.draw(c, 360, 2650, 1.9, t=t, **P)
            return c.out()

        a = ease((t - T['l10'] + 0.6) / 1.6)
        img = draw(0.0).astype(np.float32)
        if a > 0:
            img = img * (1 - a) + draw(a).astype(np.float32) * a
        glows = [(-80, 900, 1100, HEAD, 1.2 * tr), (360, 800, 500, HEAD, 0.5 * tr), (830, 760, 360, PALE, 0.25 * a), (360, 900, 700, PALE, 0.25)]
        img = toon.night(img.astype(np.uint8), 1.0, tint=(0.14, 0.18, 0.38), glows=glows)
    else:                                             # jump: the porter's face, close and sudden
        c.vgrad(0, 1920, '#0a0c14', '#05060a')
        uu = ease_out(min(1.0, lt / 0.16))
        sc = 0.8 + 0.6 * uu + 0.05 * lt
        shake = math.exp(-lt * 3)
        kuli_face(c, 540 + 10 * math.sin(lt * 70) * shake, 860 + 60 * (1 - uu), sc, t, open_=0.2 + 0.8 * uu,
                  tilt=-6 + 5 * math.sin(lt * 37) * shake, reveal=0.45 + 0.55 * uu)
        img = toon.night(c.out(), 0.5, tint=(0.62, 0.7, 0.95), vignette=0.9)
        flash = 0.8 * math.exp(-lt / 0.07)
    return img, s, flash


class Composer:
    def __init__(self):
        self.badge = pill('रात की कहानी', font(POP_B, 34))
        self.title = plain('प्लेटफ़ॉर्म नंबर दो', font(POP_B, 100), fg=(245, 242, 235, 255), stroke=9)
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
            x = x * (1 - flash) + np.array((232, 240, 255), np.float32) * flash
        if t > TOTAL - 0.8:
            x *= max(0.0, (TOTAL - t) / 0.8)
        out = np.ascontiguousarray(np.clip(x, 0, 255).astype(np.uint8))
        if s['id'] == 'jump':                         # the whole picture shakes
            dx, dy = int(16 * math.sin(lt * 83) * math.exp(-lt * 2.2)), int(12 * math.sin(lt * 67 + 1) * math.exp(-lt * 2.2))
            out = np.roll(np.roll(out, dx, axis=1), dy, axis=0)
        if s['id'] not in ('jump', 'black'):
            blit(out, self.badge, W // 2 - self.badge.shape[1] // 2, 60, 1.0)
        a = min(1.0, max(0.0, (t - 0.4) / 0.3), max(0.0, (T['clock'] - 0.1 - t) / 0.4))
        if a > 0:
            blit(out, self.title, W // 2 - self.title.shape[1] // 2, 330 - self.title.shape[0] // 2, a)
        for it in self.subs:
            if it['start'] - 0.05 <= t < it['end']:
                k = sum(1 for v in it['times'] if v <= t) - 1
                im = it['states'][k + 1]
                fade = min(1.0, (t - it['start'] + 0.05) / 0.12, (it['end'] - t) / 0.12)
                sy = {'station': 1620, 'final': 1640, 'clock': 1600, 'plat1': 1790, 'talk': 1780, 'bridge': 1560, 'plat2': 1790,
                      'plat2b': 1790, 'turn': 1790, 'bed': 1600, 'kuli': 1660, 'office': 1640, 'vik': 1660}.get(s['id'], 1640)
                sy = min(sy, 1830 - im.shape[0] // 2)
                blit(out, im, W // 2 - im.shape[1] // 2, sy - im.shape[0] // 2, fade)
        blit(out, self.handle, W // 2 - self.handle.shape[1] // 2, 1866, 1.0)
        return out


# ================================================================== sound
def ghost_voice(a):
    x = a + sfx.lp(a, 200) * 0.5
    x = x / (np.abs(x).max() + 1e-6) * 0.85
    return sfx.reverb(x, 0.42, sfx.IR_HALL)


def chime(g=1.0, detune=0.0):
    """The station announcement chime: three soft bell notes going down."""
    out = np.zeros(int(2.4 * SR))
    for k, f in enumerate((784.0, 659.3, 523.3)):
        f = f * (1 - detune * k)
        tt = np.arange(int(1.6 * SR)) / SR
        x = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * 2 * f * tt) + 0.15 * np.sin(2 * np.pi * 3.01 * f * tt)) * np.exp(-tt / 0.55)
        s = int(k * 0.42 * SR)
        out[s:s + len(x)] += x[:len(out) - s] * 0.3
    return sfx.reverb(out * g, 0.4, sfx.IR_HALL)


def whistle(d=1.6, far=1.0):
    """A train's whistle from far away in the dark: a breathy two-note chord, low-passed by distance."""
    tt = np.arange(int(d * SR)) / SR
    bend = 1 - 0.03 * np.exp(-tt / 0.15)
    x = sum(np.sin(2 * np.pi * f * bend * tt) * a for f, a in ((415.0, 0.5), (523.0, 0.4), (622.0, 0.3)))
    x = x + sfx.bp(np.random.default_rng(3).normal(0, 1, len(tt)), 400, 2500) * 0.25
    env = np.clip(tt / 0.12, 0, 1) * np.clip((d - tt) / 0.35, 0, 1)
    x = sfx.lp(x * env, 2500 - 1500 * far)
    return sfx.reverb(x * 0.6, 0.6, sfx.IR_HALL)


def rumble(d, rise=1.0):
    """A train coming: a low roar that swells, with the clack of wheels on joints."""
    tt = np.arange(int(d * SR)) / SR
    n = np.random.default_rng(5).normal(0, 1, len(tt))
    x = sfx.lp(n, 140) * 3.0
    clack = np.zeros(len(tt))
    for k, t0 in enumerate(np.arange(0.2, d, 0.36)):
        s = int(t0 * SR)
        e = min(len(tt), s + int(0.05 * SR))
        clack[s:e] += np.random.default_rng(k).normal(0, 1, e - s) * np.exp(-np.arange(e - s) / (0.012 * SR)) * (1.0 if k % 2 else 0.7)
    x = x + sfx.bp(clack, 300, 3000) * 1.2
    env = (tt / d) ** 1.6 * rise
    return np.stack([x * env, x * env]) * 0.6


def mix():
    n = int(TOTAL * SR) + SR
    out = np.zeros((2, n))
    vo = np.zeros(n)

    def put(x, t, g=1.0, pan=0.0):
        s = int(max(0.0, t) * SR)
        if x.ndim == 1:
            x = np.stack([x, x])
        e = min(n, s + x.shape[1])
        if e <= s:
            return
        out[0, s:e] += x[0, :e - s] * g * (1 - max(0.0, pan))
        out[1, s:e] += x[1, :e - s] * g * (1 + min(0.0, pan))

    for Lr in VLINES:
        a = read_wav(HERE / 'voice' / f"{Lr['key']}.wav")
        if Lr['n'] == 10:                             # the whisper at his ear
            wsp, lead = sfx.ghost_whisper(a)
            put(wsp, Lr['start'] - lead, 1.4, pan=0.55)
        elif Lr['n'] == 7:                            # "it just never goes back": a little hollow already
            put(sfx.voice(a), Lr['start'], 0.85)
            put(ghost_voice(a), Lr['start'], 0.35)
        elif Lr['who'] == 'sm':                       # shouted from across the tracks
            put(sfx.reverb(a / (np.abs(a).max() + 1e-6) * 0.8, 0.35, sfx.IR_HALL), Lr['start'], 0.95, pan=-0.15)
        else:
            put(sfx.voice(a), Lr['start'], 1.0)
        vo[int(Lr['start'] * SR):int((Lr['start'] + Lr['dur']) * SR)] = 1
    env = smooth(smooth(vo, int(SR * 0.12)), int(SR * 0.12))
    duck = 1 - 0.5 * np.clip(env, 0, 1)
    quiet = np.ones(n)                                 # the night goes silent when the train's sound stops, and after the face
    for a, b in ((T['hush'], T['jump']), (T['jump'] + 1.0, T['final'] + 0.3)):
        quiet[int(a * SR):int(min(n, b * SR))] = 0.0
    quiet = smooth(quiet, int(SR * 0.2))
    cr = sfx.crickets(TOTAL)
    wd = sfx.wind(TOTAL, 0.55)
    dr = sfx.drone(TOTAL, [(T['hush'], T['jump'] + 0.05), (T['black'], T['final'])])
    m = min(n, cr.shape[1], wd.shape[1], dr.shape[1])
    fade = np.clip(np.arange(m) / (SR * 1.0), 0, 1) * np.clip((TOTAL - np.arange(m) / SR) / 1.2, 0, 1)
    out[:, :m] += (cr[:, :m] * 0.9 * quiet[:m] + wd[:, :m] * 0.35 * quiet[:m] + dr[:, :m] * 0.3) * duck[:m] * fade
    tn = sfx.tune(TOTAL + 1, 'eerie', seed=22)        # this story's own soft music-box tune; it goes silent with the night
    m2 = min(m, tn.shape[1])
    out[:, :m2] += tn[:, :m2] * 0.14 * quiet[:m2] * (1 - 0.35 * np.clip(env[:m2], 0, 1)) * fade[:m2]
    put(chime(1.0), 0.15, 0.5)
    for k in range(3):                                # Vikram's steps on platform 1, the porter's slippers
        put(sfx.footstep(0.6), T['plat1'] + 0.1 + k * 0.55, 0.35, pan=-0.2)
    for k in range(int((T['arrive'] - T['come']) / 0.55)):
        put(sfx.footstep(0.5), T['come'] - 0.1 + k * 0.55, 0.3, pan=0.3)
    put(sfx.sting(), T['come'] + 0.2, 0.3)
    for k in range(int((T['plat2'] - T['bridge']) / 0.45)):          # iron steps ring on the footbridge
        put(sfx.bp(sfx.footstep(1.0), 600, 4000) * 2.0, T['bridge'] + 0.25 + k * 0.45, 0.45)
    put(sfx.sting(), T['bed'] + 0.05, 0.3)
    put(sfx.strings(), T['l7'] + wt(7, 'लौट'), 0.45)
    put(sfx.hit(), T['office'] + 0.02, 0.35)
    put(sfx.whoosh(0.5), T['gone'] - 0.15, 0.6)
    put(sfx.sting(), T['gone'] + 0.05, 0.5)
    put(sfx.heartbeat(6, 104), T['gone'] + 0.4, 0.5)
    put(whistle(1.7, 1.0), T['whistle'], 0.7, pan=-0.6)
    put(rumble(T['hush'] - T['light'] + 0.05), T['light'], 0.9, pan=-0.4)
    put(sfx.heartbeat(5, 126), T['hush'] + 0.3, 0.55)
    put(sfx.riser(1.4), T['jump'] - 1.4, 0.35)
    put(sfx.hit(), T['jump'], 1.0)
    put(sfx.strings(), T['jump'], 1.0)
    put(sfx.sting(), T['jump'], 0.6)
    put(chime(1.0, 0.025), T['l11'] + L(11)['dur'] + 0.1, 0.4)      # the chime again, a little out of tune
    out = np.tanh(out * 1.1) * 0.9
    return out[:, :int(TOTAL * SR)]


# ================================================================== main
def main(argv):
    cmd = argv[0] if argv else 'plan'
    if cmd == 'plan':
        for s in SHOTS:
            print(f"{s['id']:8s} {s['start']:6.2f} {s['end']:6.2f}  {s['end'] - s['start']:5.2f}  {s['place']}")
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
    if cmd in ('video', 'mux'):                       # mux: only the sound again, on the frames already drawn
        out = HERE / 'out'
        out.mkdir(exist_ok=True)
        vid = HERE / 'video_noaudio.mp4'
        if cmd == 'video':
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
        final = out / 'Raat_ki_Kahani_Platform_Number_Do.mp4'
        tmp = out / 'final.part.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(vid), '-i', str(HERE / 'mix.wav'), '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                        '-shortest', '-movflags', '+faststart', str(tmp)], check=True)
        os.replace(tmp, final)
        print('done', final, round(TOTAL, 2))


if __name__ == '__main__':
    main(sys.argv[1:])
