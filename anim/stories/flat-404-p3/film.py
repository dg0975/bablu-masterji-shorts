"""'Flat 404 ki mehmaan', Part 3/3, the last part ("Raat ki Kahani", horror, flat cartoon look, anim/gn/toon.py).

    python3 film.py plan            # print the timeline
    python3 film.py stills 3.2,9.5  # check frames
    python3 film.py video           # draw, mix, mux -> out/

Story (plan: topics/horror_series/flat-404.md): recap, the door of 404 opened by itself. Bhola runs down the endless
stairs, and the stairs end at his own gate. At dawn Kaka wakes him at the booth. Bhola: who is she? Kaka: the builder
sold her flat 404, which was never built (a sepia memory of the building site); for years she waited at the gate for
her home (the gate in sepia, days and rains going by); now she takes a watchman to keep her gate (the caps on the
wall: Shankar's, and an empty hook with Bhola's name). Bhola laughs it off. A month later a new watchman, 2 AM: out
of the fog a man in a khaki uniform and a blue cap walks to the gate: "404, mujhe upar jaana hai." It is Bhola.

Places: the door of 404 (Part 2), the stairs above the third floor (Part 2), the gate at night (Part 1), the gate at
dawn (new) and the booth close at dawn (new), the building site in sepia (new), the gate in sepia (new), the caps on
the wall (new), the gate by day (Part 2), the calendar and the clock in the booth (new), the street in fog seen
through the bars (new), the booth at night (new), his face.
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
WHO = ['narrator', 'bhola', 'narrator', 'kaka', 'bhola', 'kaka', 'kaka', 'kaka', 'bhola', 'narrator', 'narrator', 'bholaghost']
# The new watchman, a month later: short and stout, round face, big eyes, a bushy moustache, a navy winter sweater
# over the khaki uniform, a red muffler, no cap.
NEWG = toon.Villager(skin='#c08a5c', kurta='#2e3b5c', lower='#8f7a4c', lower_kind='pants', hair='#2a1a10', sleeves='full',
                     face='round', eye=1.0, belly=0.6, moustache='#2a1a10', scarf='#a83232', collar='#b39a63')
# The man who comes out of the fog: Bhola's own shape (long face, uniform, the peaked cap), but seen only against the
# light, a dark shape with no colour.
SHADE = toon.Villager(skin='#15171c', kurta='#1c1f24', lower='#17191d', lower_kind='pants', hair='#08080a', sleeves='full',
                      face='long', eye=0.72, collar='#141619', cap='#141a26')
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
    T['run'] = T['l1'] + L(1)['dur'] + 0.2             # he runs down the endless stairs, towards us
    T['l2'] = T['run'] + 0.25
    T['gaten'] = T['l2'] + L(2)['dur'] + 0.15          # and bursts out at his own gate, at night
    T['l3'] = T['gaten'] + 0.2
    T['dawn'] = T['l3'] + L(3)['dur'] + 0.4            # dawn: asleep at the booth, Kaka walks in
    T['l4'] = T['dawn'] + 1.25
    T['bholac'] = T['l4'] + L(4)['dur'] + 0.2          # Bhola, close
    T['l5'] = T['bholac'] + 0.2
    T['kakac'] = T['l5'] + L(5)['dur'] + 0.15          # Kaka, close
    T['l6'] = T['kakac'] + 0.2
    T['site'] = T['l6'] + min(1.6, L(6)['dur'] * 0.35)  # memory: the building site, the board, her
    T['wait'] = T['l6'] + L(6)['dur'] + 0.15           # memory: she waits at the gate, days and rains go by
    T['l7'] = T['wait'] + 0.2
    T['kakac2'] = T['l7'] + L(7)['dur'] + 0.15         # Kaka, close, low
    T['l8'] = T['kakac2'] + 0.2
    T['hooks'] = T['l8'] + min(1.4, L(8)['dur'] * 0.4)  # the caps on the wall: Shankar's, and an empty hook "BHOLA"
    T['laugh'] = T['l8'] + L(8)['dur'] + 0.25          # by day: Bhola laughs it off, Kaka goes
    T['l9'] = T['laugh'] + 0.2
    T['month'] = T['l9'] + L(9)['dur'] + 0.35          # the calendar: a month later
    T['l10'] = T['month'] + 0.2
    T['newg'] = T['l10'] + max(1.1, wt(10, 3) - 0.1)   # the new watchman at the gate at night
    T['clock'] = T['l10'] + max(T['newg'] - T['l10'] + 1.4, wt(10, 6) - 0.1)   # 2:00
    T['fog'] = T['l10'] + L(10)['dur'] + 0.2           # out of the fog, someone walks to the gate
    T['l11'] = T['fog'] + 0.6
    T['guard'] = T['l11'] + L(11)['dur'] + 0.1         # the new watchman, frozen
    T['face'] = T['guard'] + 1.0                       # his face under the cap
    T['l12'] = T['face'] + 0.4
    T['dark'] = T['l12'] + L(12)['dur'] + 0.2          # the tube light dies
    T['jump'] = T['dark'] + 0.55
    T['card'] = T['jump'] + 1.0
    T['end'] = T['card'] + EndText.LEN
    order = ['run', 'gaten', 'dawn', 'bholac', 'kakac', 'site', 'wait', 'kakac2', 'hooks', 'laugh', 'month', 'newg', 'clock',
             'fog', 'guard', 'face', 'jump']
    cuts = [('recap', 0.0)] + [(k, T[k]) for k in order]
    shots = [dict(id=a, start=s, end=(cuts[i + 1][1] if i + 1 < len(cuts) else T['end'])) for i, (a, s) in enumerate(cuts)]
    lines = [dict(n=n, who=WHO[n - 1], start=T[f'l{n}'], **L(n)) for n in range(1, 13)]
    return shots, lines, T


SHOTS, VLINES, T = plan()
TOTAL = T['end']
PLACE = dict(recap='door 404', run='stairs above 3', gaten='gate at night', dawn='gate at dawn', bholac='booth at dawn',
             kakac='booth at dawn', site='building site (memory)', wait='gate (memory)', kakac2='booth at dawn',
             hooks='caps on the wall', laugh='gate by day', month='calendar', newg='gate at night', clock='clock',
             fog='street in fog', guard='booth at night', face='his face', jump='his face')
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

def dawn_grade(img):
    return toon.night(img, 0.3, tint=(1.0, 0.78, 0.62), vignette=0.6)


# ================================================================== new places (Part 3)
def site(c, t):
    """Kaka's memory, twenty years back: the block half built, three floors of bare concrete and only the columns of a
    fourth with rods sticking out, bamboo scaffolding, a bucket swinging on a rope, sand, bricks and the builder's board
    that sold flats up to 404."""
    c.vgrad(0, 1300, '#8fbce0', '#eef0ea')
    for k, (cx, cy, r) in enumerate(((240, 160, 200), (780, 110, 230))):
        c.oval(cx + (6 * t + 41 * k) % 60 - 30, cy, r * 1.3, r * 0.34, '#f6f8fa', 0)
    CON, CON_SH = '#b4afa4', '#958f84'
    c.poly([(BX0, 550), (BX1, 550), (BX1, 1450), (BX0, 1450)], CON, 3)
    c.poly([(BX1 - 60, 550), (BX1, 550), (BX1, 1450), (BX1 - 60, 1450)], CON_SH, 0)
    for fy in (550, 850, 1150):
        c.poly([(BX0 - 16, fy - 10), (BX1 + 16, fy - 10), (BX1 + 16, fy + 14), (BX0 - 16, fy + 14)], '#c8c3b6', 3)
        for wx in (190, 330, 650, 790):
            c.poly([(wx - 50, fy + 70), (wx + 50, fy + 70), (wx + 50, fy + 210), (wx - 50, fy + 210)], '#3a3a3e', 3)
    for x in (BX0, 420, 660, BX1 - 40):                  # the fourth floor: only columns and rods
        c.poly([(x, 300), (x + 40, 300), (x + 40, 550), (x, 550)], CON, 3)
        for q in range(3):
            c.stroke([(x + 8 + q * 12, 300), (x + 4 + q * 14, 230 + 10 * q)], 3, '#6a4a3a')
    for x in (900, 1000):                                # bamboo scaffolding
        c.stroke([(x, 1450), (x + 6, 260)], 9, '#9a7a44')
    for y in range(350, 1450, 160):
        c.stroke([(880, y), (1030, y + 20)], 7, '#9a7a44')
    sw = 40 * math.sin(t * 1.6)                          # a bucket on a rope, swinging
    c.stroke([(700, 230), (700 + sw, 700)], 3, '#2a2a2a')
    c.poly([(670 + sw, 700), (730 + sw, 700), (722 + sw, 760), (678 + sw, 760)], '#5a5a5e', 3)
    c.poly([(0, 1450), (1080, 1450), (1080, 1920), (0, 1920)], '#c9b48a', 0)
    c.stroke([(0, 1450), (1080, 1450)], 4, '#8a7a5a')
    c.blob([(600, 1560), (740, 1470), (880, 1560)], '#b39c70', 3, n=3)
    for r in range(3):
        for q in range(4 - r):
            x0, y0 = 840 + q * 60 + r * 30, 1640 - r * 34
            c.poly([(x0, y0), (x0 + 56, y0), (x0 + 56, y0 + 32), (x0, y0 + 32)], '#a4503a', 2.5)
    for x in (110, 470):                                 # the builder's board
        c.stroke([(x, 1660), (x, 1100)], 14, '#5a3c26')
    c.poly([(60, 1100), (520, 1100), (520, 1400), (60, 1400)], '#f2ead2', 4)
    c.poly([(60, 1100), (520, 1100), (520, 1170), (60, 1170)], '#1f4d7a', 0)
    text(c, 'SHANTI VIHAR', 92, 1150, 30, '#f2ead2', 2.4)
    text(c, '4 MANZIL', 150, 1230, 36, '#2a2a2a', 2.4)
    text(c, 'FLAT 101 - 404', 90, 1295, 32, '#2a2a2a', 2.2)
    text(c, 'BOOKING OPEN', 100, 1365, 34, '#a32020', 2.6)


def cap_shape(c, cx, cy, s, col, a=0.0):
    """A peaked watchman's cap seen from the front, hanging (rotated by a about its band)."""
    def R(px, py):
        return (cx + (px * math.cos(a) - py * math.sin(a)) * s, cy + (px * math.sin(a) + py * math.cos(a)) * s)
    M = lambda pts: [R(px, py) for px, py in pts]
    c.blob(M([(-110, -10), (-130, -90), (-60, -140), (60, -140), (130, -90), (110, -10)]), col, 3, n=5)
    c.poly(M([(-112, -24), (112, -24), (112, 10), (-112, 10)]), '#111114', 2.5)
    c.blob(M([(-100, 10), (100, 10), (124, 52), (-124, 52)]), '#0c0c0e', 3, n=4)
    c.oval(*R(0, -70), 18 * s, 22 * s, '#c9a23a', 2)


def caps_wall(c, t):
    """In the booth, an old wooden rail with hooks: Shankar's black cap on one, a yellowed label under it; further on
    an empty hook, and under it a new white label: BHOLA."""
    c.vgrad(0, 1920, '#56636a', '#3c474e')
    for pts in ([(90, 300), (150, 520), (120, 760)], [(960, 1200), (900, 1420)], [(600, 1300), (660, 1500)]):
        c.stroke(pts, 4, '#2e363c')
    c.poly([(40, 640), (1040, 640), (1040, 700), (40, 700)], '#5a3c26', 3)
    for x in (140, 520, 950):
        c.oval(x, 670, 8, 8, '#2a2a2a', 0)
    for x in (300, 760):
        c.stroke([(x, 700), (x, 770), (x + 24, 800), (x + 42, 778)], 9, '#8a8a84')
    cap_shape(c, 318, 850, 1.25, '#262626', 0.05 * math.sin(t * 1.3))
    c.poly([(200, 1000), (420, 996), (424, 1056), (202, 1060)], '#d8c690', 3)
    text(c, 'SHANKAR', 216, 1042, 28, '#3a2a1a', 2.2)
    sw = 0.02 * math.sin(t * 2.1)
    c.poly([(650 + 300 * sw, 1000), (880, 998 + 300 * sw), (882, 1058), (652, 1060)], '#f6f4ee', 3)
    text(c, 'BHOLA', 684, 1046, 34, '#1e3a8a', 2.6)


def booth_wall(c, t):
    c.vgrad(0, 1920, '#4e5e72', '#3a4656')
    for pts in ([(90, 300), (150, 520), (120, 760)], [(960, 1200), (900, 1420)]):
        c.stroke(pts, 4, '#2e3644')


def calendar(c, t, flip=0.0):
    """The booth calendar: the page of December 2026 lifts and flies off, January 2027 underneath."""
    booth_wall(c, t)
    c.oval(540, 400, 12, 12, '#2a2a2a', 0)
    c.poly([(240, 430), (840, 430), (840, 1320), (240, 1320)], '#efe6cf', 4)
    c.poly([(240, 430), (840, 430), (840, 560), (240, 560)], '#1f4d7a', 0)
    text(c, 'JANUARY 2027', 300, 520, 44, '#f2ead2', 3)
    for r in range(5):
        for q in range(7):
            n = r * 7 + q - 3
            if 1 <= n <= 31:
                text(c, str(n), 270 + q * 80, 650 + r * 130, 30, '#7a2318' if q == 0 else '#2a2a2a', 2)
    e = ease(min(1.0, max(0.0, flip)))
    if e < 0.98:                                         # December lifts from the bottom and goes
        by = 1320 - 980 * e
        sk = 160 * e
        c.poly([(240, 430), (840, 430), (840 + sk, by), (240 + sk * 0.4, by + 40 * e)], '#e8dcc0', 4)
        if e < 0.45:
            c.poly([(240, 430), (840, 430), (840, 560 - 100 * e), (240, 560 - 100 * e)], '#7a2318', 0)
            text(c, 'DECEMBER 2026', 280, 520 - 60 * e, 42, '#f2ead2', 3)


def clock(c, t):
    """The booth clock at two at night; the second hand ticks on the whole seconds."""
    booth_wall(c, t)
    c.oval(540, 860, 300, 300, '#3a2a1e', 4)
    c.oval(540, 860, 262, 262, '#efe6cf', 3)
    for k in range(12):
        a = k * math.pi / 6
        r0 = 220 if k % 3 else 200
        c.stroke([(540 + r0 * math.sin(a), 860 - r0 * math.cos(a)), (540 + 245 * math.sin(a), 860 - 245 * math.cos(a))],
                 8 if k % 3 == 0 else 4, '#2a2a2a')
    ah = math.radians(60 + 0.5 * (t % 60) / 60)
    c.stroke([(540, 860), (540 + 140 * math.sin(ah), 860 - 140 * math.cos(ah))], 16, '#1a1a1a')
    am = math.radians(6 * (t / 60.0))
    c.stroke([(540, 860), (540 + 210 * math.sin(am), 860 - 210 * math.cos(am))], 10, '#1a1a1a')
    sec = math.floor(t) + ease_out(min(1.0, (t % 1.0) / 0.12))
    asx = math.radians(6 * sec)
    c.stroke([(540 - 40 * math.sin(asx), 860 + 40 * math.cos(asx)), (540 + 230 * math.sin(asx), 860 - 230 * math.cos(asx))], 4, '#a32020')
    c.oval(540, 860, 16, 16, '#1a1a1a', 0)


def booth_night(c, t, pw=1.0):
    """Behind the new watchman's close-up at night: the booth wall, its dark window with the gate bars beyond, the tube."""
    c.vgrad(0, 1920, '#2a3448', '#1a2030')
    c.poly([(560, 360), (1060, 360), (1060, 960), (560, 960)], '#0a0e16', 3)
    for x in range(600, 1060, 80):
        c.stroke([(x, 380), (x, 950)], 9, '#222a2c')
    c.stroke([(810, 360), (810, 960)], 4)
    c.poly([(60, 220), (520, 220), (520, 246), (60, 246)], mixc('#4a5058', '#f4fbff', pw), 2.5)
    c.poly([(-20, 400), (220, 400), (220, 1920), (-20, 1920)], '#3a4a5c', 3)


def street_fog(c, t, lamp=1.0, who=None):
    """Seen from inside the booth through the closed gate: the street at night in fog, a street lamp, the road going
    away; who(c) draws whoever is on the road, between the far fog and the near fog; the bars come last."""
    c.vgrad(0, 1100, '#0b1228', '#2a3862')
    for k, (cx, cy, r) in enumerate(((260, 200, 200), (760, 140, 240))):
        c.oval(cx + (8 * t + 51 * k) % 70 - 35, cy, r * 1.3, r * 0.34, '#1a2448', 0)
    c.oval(330, 300, 52, 52, '#d8deec', 0)
    for k, (x0, x1, top) in enumerate(((-40, 250, 860), (240, 460, 900), (620, 860, 880), (850, 1120, 840))):
        c.poly([(x0, 1070), (x1, 1070), (x1, top), (x0, top)], '#121a2e', 0)
    c.poly([(0, 1060), (1080, 1060), (1080, 1920), (0, 1920)], '#1e2230', 0)
    c.poly([(470, 1060), (610, 1060), (1220, 1920), (-140, 1920)], '#2a2d36', 0)
    for k in range(6):
        z0 = (k + (t * 0.0)) / 6.0
        y0, y1 = 1060 + 860 * z0 ** 1.6, 1060 + 860 * (z0 + 0.07) ** 1.6
        c.poly([(538, y0), (542, y0), (544 + 8 * z0, y1), (536 - 8 * z0, y1)], '#8a8a80', 0)
    c.stroke([(840, 1640), (840, 690)], 14, '#2a2d34')
    c.stroke([(840, 700), (770, 690)], 8, '#2a2d34')
    c.oval(762, 700, 34, 15, mixc('#3a3a36', '#f2f0dc', lamp), 3)
    for k in range(5):
        fx = (50 * t * (0.5 + 0.12 * k) + 290 * k) % 1700 - 400
        c.oval(fx, 1030 + 26 * k, 360, 46, '#3c4864', 0)
    if who:
        who(c)
    for k in range(4):
        fx = (70 * t * (0.6 + 0.15 * k) + 410 * k) % 1800 - 400
        c.oval(fx, 1560 + 40 * k, 420, 40, '#4a5674', 0)
    for x in range(-20, 1100, 140):
        c.stroke([(x, 300), (x, 1920)], 20, '#101412')
        c.oval(x, 286, 10, 26, '#101412', 0)
    for y in (520, 1250):
        c.stroke([(-20, y), (1100, y)], 22, '#101412')


def bhola_ghost(c, cx, cy, s, t, reveal=1.0, open_=0.0, tilt=0.0):
    """Bhola, after: his long face under the blue cap, grey and cold, the eyes two black hollows with a pin of light.
    Drawn as a figure of its own (not the Villager)."""
    a = math.radians(tilt)

    def F(px, py):
        return (cx + (px * math.cos(a) - py * math.sin(a)) * s, cy + (px * math.sin(a) + py * math.cos(a)) * s)

    M = lambda pts: [F(px, py) for px, py in pts]
    D = '#050507'
    k = lambda col: mixc(D, col, reveal)
    c.blob(M([(-470, 980), (-430, 640), (-250, 540), (250, 540), (430, 640), (470, 980)]), k('#7d6c46'), 4, n=6)
    c.blob(M([(-100, 380), (100, 380), (110, 580), (-110, 580)]), k('#8a949e'), 3, n=4)
    c.poly(M([(-170, 540), (0, 720), (170, 540), (100, 520), (0, 620), (-100, 520)]), k('#5e5034'), 3)
    c.poly(M([(-380, 640), (-250, 600), (-240, 650), (-370, 690)]), k('#5e5034'), 2.5)
    c.poly(M([(380, 640), (250, 600), (240, 650), (370, 690)]), k('#5e5034'), 2.5)
    face = [(0, -330), (150, -300), (205, -120), (200, 100), (160, 300), (80, 430), (0, 460), (-80, 430), (-160, 300),
            (-200, 100), (-205, -120), (-150, -300)]
    for sg in (-1, 1):
        c.blob(M([(sg * 196, -40), (sg * 246, -70), (sg * 252, 40), (sg * 204, 80)]), k('#9aa4ae'), 3, n=4)
    c.blob(M(face), k('#a7b1bb'), 4, n=6)
    for sg in (-1, 1):
        c.blob(M([(sg * 70, 140), (sg * 180, 90), (sg * 170, 300), (sg * 100, 340)]), k('#7d8792'), 0, n=4)
    c.blob(M([(-200, -190), (200, -190), (196, -90), (-196, -90)]), mixc(D, '#59626c', reveal), 0, n=4)
    for sg in (-1, 1):
        c.blob(M([(sg * 20, -120), (sg * 80, -170), (sg * 160, -130), (sg * 150, -40), (sg * 80, -10), (sg * 30, -50)]), D, 0, n=5)
        jx = 2 * math.sin(t * 19 + sg)
        c.oval(*F(sg * 88 + jx, -86), 9 * s, 9 * s, k('#e8f4ff'), 0)
    c.stroke(M([(0, -30), (-22, 140), (10, 162)]), 5, k('#6a737e'))
    d = 200 * open_
    c.blob(M([(-80, 270), (0, 262), (80, 270), (60, 290 + d * 0.8), (0, 300 + d), (-60, 290 + d * 0.8)]), D, 3, n=5)
    c.blob(M([(-232, -250), (-252, -400), (-150, -520), (150, -520), (252, -400), (232, -250)]), k('#2f4f8a'), 4, n=6)
    c.poly(M([(-234, -284), (234, -284), (234, -244), (-234, -244)]), k('#1a2a4c'), 3)
    c.blob(M([(-244, -248), (244, -248), (276, -176), (-276, -176)]), k('#121a30'), 4, n=4)
    c.oval(*F(0, -390), 30 * s, 36 * s, k('#c9a23a'), 3)


# ================================================================== the gate (Part 1), now also by day
GROUND = 1200


def gate_set(c, t, open_=0.0, power=1.0, day=False, dawn=False):
    if day:
        if dawn:                                       # dawn (Part 3): a low orange sun, pink clouds
            c.vgrad(0, 1000, '#5d6aa2', '#f4b98c')
            c.oval(860, 700, 80, 80, '#ffd49a', 0)
        else:
            c.vgrad(0, 1000, '#7fb4de', '#e9eef0')
            c.oval(860, 240, 70, 70, '#fff3c4', 0)
        for k, (cx, cy, r) in enumerate(((700, 300, 180), (280, 170, 220), (560, 80, 190))):
            c.oval(cx + (7 * t + 37 * k) % 60 - 30, cy, r * 1.3, r * 0.34, '#f2c6b4' if dawn else '#f6f8fa', 0)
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


# ================================================================== walks
_yr = stair_y(13.0)
# down the endless stairs, running towards us (coming down the picture he faces us)
RUN = toon.Walker([(T['run'] + 0.05, 545, _yr[0], 1.05 * _yr[1] + 0.05), (T['gaten'] - 0.05, 520, 2250, 1.5)])
# out at his own gate: in from the right, he stops at the booth
GATE_RUN = toon.Walker([(T['gaten'] + 0.0, 1180, 1680, 0.88), (T['gaten'] + 1.7, 420, 1610, 0.84, -0.2)], rest=-0.2)
# dawn: Kaka comes in through the open gate and stops beside the sleeping Bhola, turned to him
KAKA_DAWN = toon.Walker([(T['dawn'] + 0.15, 660, 1250, 0.56), (T['l4'] - 0.15, 560, 1610, 0.86, -0.3)], rest=-0.3)
# by day: after Bhola's laugh, Kaka walks out through the gate
KAKA_OUT = toon.Walker([(T['l9'] + L(9)['dur'] * 0.55, 760, 1600, 0.86, -0.3), (T['month'] - 0.05, 640, 1260, 0.56)], rest=-0.3)
# a month later: the new watchman steps out of the booth to the desk
NEWG_WALK = toon.Walker([(T['newg'] + 0.0, 160, 1570, 0.8), (T['newg'] + 0.9, 360, 1610, 0.84, 0.15)], rest=0.15)
# out of the fog, someone walks up the road to the gate, towards us
FOG_WALK = toon.Walker([(T['fog'] + 0.2, 560, 1090, 0.2), (T['guard'] - 0.05, 520, 1560, 0.66)])


# ================================================================== acting
def bhola_run_pose(t):
    P = dict(B0, brow=1.0, smile=-0.7, lean=6, head=3 * math.sin(t * 7))
    return alive(P, t)


def bhola_gate_pose(t):
    """He bursts in, stops at the booth, bends over panting, then looks back over his shoulder."""
    a = T['gaten'] + 1.7
    run = dict(B0, brow=1.0, smile=-0.6, lean=4, headturn=0.0)
    bent = dict(B0, brow=1.0, smile=-0.6, lean=14, head=8, la1=22, ra1=22, la2=-10, ra2=-10, mouth=0.4, headturn=0.0)
    P = track(t, [(T['gaten'], run), (a, run), (a + 0.35, bent), (a + 1.2, dict(bent, lean=9)),
                  (a + 1.6, dict(bent, lean=4, head=-4, headturn=0.8, brow=1.0)), (T['dawn'], dict(bent, lean=4, head=-4, headturn=0.8))])
    P = alive(P, t)
    if t > a:
        P['bob'] += 7 * math.sin(2 * math.pi * 2.2 * t)            # panting
    return P


def bhola_sleep_pose(t):
    """Asleep standing against the booth, arms folded; on Kaka's "utho" he jolts awake."""
    sl = dict(B0, lean=-6, head=16, blink=1.0, smile=0.0, brow=0.0, la1=28, la2=-115, ra1=28, ra2=-115, mouth=0.2)
    a = T['l4'] + 0.45
    up = dict(B0, bob=-60, head=-6, blink=0.0, brow=1.0, smile=-0.4, la1=70, ra1=70, la2=20, ra2=20, mouth=0.5)
    P = track(t, [(T['dawn'], sl), (a, sl), (a + 0.12, up), (a + 0.4, dict(up, bob=10, head=-2, la1=40, ra1=40, mouth=0.2)),
                  (a + 0.8, dict(B0, brow=0.8, smile=-0.3, look=0.5, la1=20, ra1=20)),
                  (T['bholac'], dict(B0, brow=0.8, smile=-0.3, look=0.5, la1=20, ra1=20))])
    P = alive(P, t)
    if t < a:
        P['bob'] += 5 * math.sin(2 * math.pi * 0.4 * t)            # slow sleeping breath
        P['blink'] = 1.0
    return P


def kaka_dawn_pose(t):
    a = T['l4']
    P = track(t, [(T['dawn'], dict(B0, smile=0.1)), (a - 0.2, dict(B0, smile=0.0, brow=0.3)),
                  (a + 0.2, dict(B0, lf=50, lean=5, brow=0.4)), (a + 0.6, dict(B0, lf=45, lean=5, brow=0.4, head=4)),
                  (T['bholac'], dict(B0, lf=10, brow=0.5, smile=-0.1))])
    return alive(P, t, 1.1, 'kaka')


def bhola_close_pose(t):
    """"Kaka, woh aurat kaun hai? Sach batao.": he leans in, one hand open, then firm."""
    a = T['l5']
    P = track(t, [(T['bholac'], dict(B0, brow=0.9, smile=-0.4, look=0.5)),
                  (a + 0.3, dict(B0, brow=1.0, smile=-0.5, lean=4, look=0.6, la1=35, la2=-90)),
                  (a + L(5)['dur'] * 0.6, dict(B0, brow=0.7, smile=-0.6, lean=6, look=0.7, la1=60, la2=-40, head=4)),
                  (T['kakac'], dict(B0, brow=0.8, smile=-0.6, lean=6, look=0.7, la1=40, la2=-60))])
    return alive(P, t)


def kaka_close_pose(t):
    """Heavy and slow; in the second close-up he leans in and his face goes hard."""
    rest = dict(B0, brow=0.6, smile=-0.4, look=-0.4, head=-6)
    hard = dict(rest, brow=-0.4, smile=-0.6, look=0.0, head=-8, lean=9, la1=30, la2=-80)
    P = track(t, [(T['kakac'] - 0.2, rest), (T['l6'] + 0.5, dict(rest, la1=40, la2=-70, head=-10, look=-0.6)),
                  (T['site'], dict(rest, la1=30, la2=-50, head=-12)), (T['kakac2'], dict(rest, brow=0.2, lean=4)),
                  (T['l8'] + 0.6, hard), (T['hooks'], hard)])
    P = alive(P, t, 1.1, 'kaka')
    if T['kakac'] < t < T['site']:
        P['head'] += 4 * math.sin(2 * math.pi * 0.8 * (t - T['kakac']))
    return P


def laugh_pose_b(t):
    a = T['l9']
    P = track(t, [(T['laugh'], dict(B0, smile=0.4, brow=0.2)),
                  (a + 0.2, dict(B0, smile=1.0, brow=-0.1, head=-10, lean=-6, ra1=90, ra2=40)),
                  (a + 0.8, dict(B0, smile=1.0, head=-4, lean=-2, ra1=70, ra2=60, la1=30, la2=-90)),
                  (a + L(9)['dur'], dict(B0, smile=0.8, head=-2, la1=40, la2=-110, ra1=60, ra2=30)),
                  (T['month'], dict(B0, smile=0.5, la1=20, ra1=20))])
    P = alive(P, t)
    if a < t < a + 1.3:
        P['bob'] += 6 * math.sin(2 * math.pi * 5 * t)
    return P


def laugh_pose_k(t):
    P = alive(dict(B0, smile=-0.3, brow=0.7, look=-0.4, head=-4), t, 1.1, 'kaka')
    if T['l9'] < t < T['l9'] + L(9)['dur']:
        P['head'] += 5 * math.sin(2 * math.pi * 0.9 * (t - T['l9']))
    return P


def newg_pose(t):
    a = T['newg'] + 0.7
    yawn = dict(B0, la1=150, la2=40, ra1=150, ra2=40, head=-10, mouth=1.0, blink=1.0, lean=-4)
    P = track(t, [(T['newg'], dict(B0, smile=0.1)), (a, dict(B0)), (a + 0.4, yawn), (a + 1.1, dict(yawn, head=-12)),
                  (a + 1.5, dict(B0, la1=20, ra1=20, smile=0.2)), (T['fog'], dict(B0, la1=20, ra1=20, smile=0.2))])
    return alive(P, t, 0.5, 'newg')


def guard_pose(t):
    a = T['guard']
    fr = dict(B0, brow=1.0, smile=-0.6, look=-0.6, lean=-6, la1=30, la2=-100, mouth=0.5, head=-4)
    P = track(t, [(a, dict(B0, brow=0.6, look=-0.5, smile=0.0)), (a + 0.3, fr), (T['face'], dict(fr, look=-0.7))])
    P = alive(P, t, 0.5, 'newg')
    P['bob'] += 2.4 * math.sin(2 * math.pi * 8.5 * t)
    return P


def tube_glow(c, pw):
    return [(*scr(c, 185, 723), 520 * c.z, TUBE, 0.55 * pw), (*scr(c, 668, 566), 220 * c.z, LAMP, 0.6)]


# ================================================================== frames
def scene(t):
    s = next((x for x in SHOTS if x['start'] <= t < x['end']), SHOTS[-1])
    sid, lt = s['id'], t - s['start']
    d = s['end'] - s['start']
    u = ease(min(1.0, lt / d))
    c = toon.Canvas(W, H)
    flash = 0.0
    if sid == 'recap':                                  # Part 2's last sight: door 404 open, someone inside
        c.cam(1.05 + 0.15 * u, 540, 1000)
        door404(c, t, 1.0)
        shawl_woman(c, 600, 1250, 560, t, hand=0.3 + 0.3 * math.sin(t * 1.4))
        tx, ty = 540 + 40 * math.sin(t * 2.3), 860 + 40 * math.sin(t * 1.7)
        img = toon.night(c.out(), 1.0, tint=(0.12, 0.14, 0.28), vignette=0.85,
                         glows=[(*scr(c, tx, ty), 360 * c.z, TORCH, 0.9), (*scr(c, 600, 1000), 300 * c.z, TUBE, 0.45)])
    elif sid == 'run':                                  # running down the stairs that do not end
        c.cam(1.0 + 0.05 * u, 540, 1000)
        stairwell(c, t, upper=True, bulb=0.0)
        w = RUN.at(t)
        info = BHOLA.draw(c, t=t, **w, **bhola_run_pose(t))
        tp = torch(c, info['hand_r'], w['s'], 0.9 + 0.5 * math.sin(t * 9))
        img = toon.night(c.out(), 1.0, tint=(0.1, 0.12, 0.24), vignette=0.9,
                         glows=[(*scr(c, *tp), 360 * c.z * w['s'] + 140, TORCH, 0.95),
                                (*scr(c, w['x'], w['y'] - 640 * w['s']), 420 * c.z * w['s'] + 60, TORCH, 0.4)])
    elif sid == 'gaten':                                # and out at his own gate
        c.cam(1.04 + 0.04 * u, 560, 1080)
        pw = 0.5 + 0.5 * (math.sin(t * 23) > -0.3)
        gate_set(c, t, open_=0.0, power=pw)
        w = GATE_RUN.at(t)
        info = BHOLA.draw(c, t=t, **w, **bhola_gate_pose(t))
        tp = torch(c, info['hand_r'], w['s'], 1.3)
        img = toon.night(c.out(), 1.0, tint=DARK, glows=tube_glow(c, pw) + [(*scr(c, *tp), 200 * c.z, TORCH, 0.6)])
    elif sid == 'dawn':                                 # dawn: asleep at the booth; Kaka walks in and wakes him
        c.cam(1.06 + 0.04 * u, 520, 1080)
        gate_set(c, t, open_=1.0, power=0.0, day=True, dawn=True)
        KAKA.draw(c, t=t, **KAKA_DAWN.at(t), **kaka_dawn_pose(t))
        BHOLA.draw(c, 250, 1610, 0.84, turn=0.3, t=t, **bhola_sleep_pose(t))
        img = dawn_grade(c.out())
    elif sid in ('bholac', 'kakac', 'kakac2'):          # close-ups at the booth at dawn, turned to each other
        c.cam(1.0 + 0.05 * u, 540, 960)
        if sid == 'bholac':
            day_backdrop(c, t, 'left')
            BHOLA.draw(c, 400, 2620, 1.85, turn=0.3, t=t, **bhola_close_pose(t))
            img = dawn_grade(c.out())
        else:
            day_backdrop(c, t, 'right')
            KAKA.draw(c, 660, 2640, 1.85 + (0.08 * u if sid == 'kakac2' else 0.0), turn=-0.3, t=t, **kaka_close_pose(t))
            img = dawn_grade(c.out())
            if sid == 'kakac2':
                img = toon.night(img, 0.45, tint=(0.75, 0.68, 0.66), vignette=0.95)
    elif sid == 'site':                                 # memory: the half-built block and the board; she, waiting
        c.cam(1.0 + 0.06 * u, 540, 1000 - 40 * u)
        site(c, t)
        shawl_woman(c, 650, 1720, 560, t, hand=0.5 + 0.2 * math.sin(t))
        img = sepia(day_grade(c.out()), t)
    elif sid == 'wait':                                 # memory: she waits at the gate; days, nights and rains go by
        c.cam(1.04, 540, 1100 - 40 * u)
        gate_set(c, t, open_=0.0, power=0.0, day=True)
        shawl_woman(c, 700, 1590, 620, t)
        if 0.3 < lt / d < 0.65:
            toon.rain(c, t, n=160)
        for k in range(7):                              # neem leaves falling
            lx = (130 * k + 40 * math.sin(t * 1.3 + k)) % 1080
            ly = (180 * t * (0.7 + 0.1 * k) + 260 * k) % 1500 + 300
            c.oval(lx, ly, 14, 7, '#5a7a3a', 1.5, rot=t * 2 + k)
        x = c.out().astype(np.float32) * (0.62 + 0.38 * math.cos(lt * 5.2))
        img = sepia(np.clip(x, 0, 255).astype(np.uint8), t)
    elif sid == 'hooks':                                # the caps on the wall: Shankar's, and the empty hook "BHOLA"
        c.cam(1.0 + 0.3 * u, 540 + 200 * u, 900 + 40 * u)
        caps_wall(c, t)
        img = toon.night(c.out(), 0.6, tint=(0.6, 0.7, 0.85), vignette=0.85, glows=[(*scr(c, 766, 1030), 260 * c.z, TUBE, 0.35)])
    elif sid == 'laugh':                                # by day: Bhola laughs it off; Kaka shakes his head and goes
        c.cam(1.06 + 0.04 * u, 540, 1080)
        gate_set(c, t, open_=1.0, power=0.0, day=True)
        KAKA.draw(c, t=t, **KAKA_OUT.at(t), **laugh_pose_k(t))
        BHOLA.draw(c, 330, 1610, 0.84, turn=0.3, t=t, **laugh_pose_b(t))
        img = day_grade(c.out())
    elif sid in ('month', 'clock'):                     # the booth: a month later; two at night
        c.cam(1.0 + 0.08 * u, 540, 860)
        if sid == 'month':
            calendar(c, t, (lt - 0.3) / 0.9)
        else:
            clock(c, t)
        img = toon.night(c.out(), 0.8, tint=(0.4, 0.5, 0.7), vignette=0.8, glows=[(540, 300, 900, TUBE, 0.5)])
    elif sid == 'newg':                                 # the new watchman at the gate at night, yawning
        c.cam(1.04 + 0.04 * u, 520, 1080)
        pw = 0.85 + 0.15 * math.sin(t * 31)
        gate_set(c, t, open_=0.0, power=pw)
        NEWG.draw(c, t=t, **NEWG_WALK.at(t), **newg_pose(t))
        img = toon.night(c.out(), 1.0, tint=DARK, glows=tube_glow(c, pw))
    elif sid == 'fog':                                  # through the bars: someone walks out of the fog to the gate
        c.cam(1.0 + 0.08 * u, 540, 1100)
        lamp = 1.0 - 0.7 * (math.sin(t * 13) > 0.85)

        def who(c_):
            SHADE.draw(c_, t=t, **FOG_WALK.at(t), **dict(B0, head=6, smile=0.0, brow=0.0, la1=6, ra1=6))
        street_fog(c, t, lamp, who)
        fw = FOG_WALK.at(t)
        img = toon.night(c.out(), 1.0, tint=DARK, vignette=0.85,
                         glows=[(*scr(c, 762, 720), 420 * c.z, (0.9, 0.93, 1.0), 0.75 * lamp),
                                (*scr(c, 560, 1150), 520 * c.z, (0.7, 0.78, 0.95), 0.35),
                                (*scr(c, fw['x'] + 60 * fw['s'], fw['y'] - 760 * fw['s']), 520 * c.z * fw['s'] + 40, (0.78, 0.84, 1.0), 0.7)])
    elif sid == 'guard':                                # the new watchman, frozen
        c.cam(1.0 + 0.06 * u, 540, 960)
        pw = 0.5 + 0.5 * (math.sin(t * 29) > -0.2)
        booth_night(c, t, pw)
        NEWG.draw(c, 520, 2620, 1.85, turn=-0.2, t=t, **guard_pose(t))
        img = toon.night(c.out(), 1.0, tint=(0.22, 0.27, 0.46), vignette=0.8, glows=[(290, 233, 800, TUBE, 0.65 * pw), (520, 900, 420, TUBE, 0.4 * pw)])
    elif sid == 'face':                                 # his face under the cap: "404, mujhe upar jaana hai"
        c.vgrad(0, 1920, '#0a0e18', '#05070c')
        for x in range(-20, 1100, 140):
            c.stroke([(x, 0), (x, 1920)], 18, '#0e1214')
        pw = 0.8 + 0.2 * (math.sin(t * 27) > 0.0)
        k = min(1.0, max(0.0, 1 - (t - T['dark']) / 0.25))
        rev = max(0.06, min(1.0, lt / 0.8) * k * pw)
        bhola_ghost(c, 540, 980 - 30 * u, 1.0 + 0.12 * u, t, reveal=rev, open_=0.6 * mouth('bholaghost', t),
                    tilt=-4 + 3 * math.sin(t * 0.9))
        img = toon.night(c.out(), 0.5, tint=(0.6, 0.7, 0.9), vignette=0.9, glows=[(540, 1750, 800, TUBE, 0.35 * k)])
    else:                                               # jump: his face, close and sudden
        c.vgrad(0, 1920, '#0a0c14', '#05060a')
        uu = ease_out(min(1.0, lt / 0.16))
        sc = 1.0 + 0.7 * uu + 0.05 * min(lt, 1.2)
        shake = math.exp(-lt * 3)
        bhola_ghost(c, 540 + 10 * math.sin(lt * 70) * shake, 900 + 80 * (1 - uu), sc, t, reveal=0.4 + 0.6 * uu,
                    open_=0.2 + 0.8 * uu, tilt=-6 + 5 * math.sin(lt * 37) * shake)
        img = toon.night(c.out(), 0.45, tint=(0.62, 0.7, 0.95), vignette=0.9)
        flash = 0.8 * math.exp(-lt / 0.07)
    return img, s, flash


SUB_Y = {'recap': 1700, 'run': 330, 'gaten': 1780, 'dawn': 1780, 'bholac': 1640, 'kakac': 1640, 'kakac2': 1640, 'site': 1780,
         'wait': 1780, 'hooks': 1650, 'laugh': 1780, 'month': 1650, 'newg': 1780, 'clock': 1650, 'fog': 1770, 'guard': 1640,
         'face': 1760}


class Composer:
    def __init__(self):
        self.badge = pill('रात की कहानी · PART 3', font(POP_B, 34))
        self.title = plain('फ़्लैट 404 की मेहमान', font(POP_B, 96), fg=(245, 242, 235, 255), stroke=9)
        self.handle = plain('@bablu.masterji', font(POP_M, 30), fg=(255, 255, 255, 150), stroke=2)
        self.card = EndText('NAYI KAHANI', 'SOMVAAR SHAAM 6 BAJE')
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


def birds(d=1.6, seed=5):
    """Morning birds: a few short chirps."""
    r = np.random.default_rng(seed)
    tt = np.arange(int(d * SR)) / SR
    x = np.zeros(len(tt))
    for t0 in r.uniform(0, max(0.1, d - 0.3), 6):
        u = np.clip(tt - t0, 0, None)
        f = 3000 + 1300 * np.sin(2 * np.pi * 14 * u) + r.uniform(-300, 300)
        ph = 2 * np.pi * np.cumsum(f) / SR
        x += np.sin(ph) * np.exp(-u / 0.06) * (u > 0) * 0.12
    return sfx.reverb(x, 0.2, sfx.IR_HALL)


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
        if Lr['who'] == 'bholaghost':                   # his voice, gone hollow
            put(ghost_voice(a), Lr['start'], 1.0)
        elif Lr['n'] == 2:                              # shouting in the stairwell
            put(echo(a, 0.3), Lr['start'], 1.0)
        else:
            put(sfx.voice(a), Lr['start'], 1.0)
        vo[int(Lr['start'] * SR):int((Lr['start'] + Lr['dur']) * SR)] = 1
    env = smooth(smooth(vo, int(SR * 0.12)), int(SR * 0.12))
    duck = 1 - 0.5 * np.clip(env, 0, 1)
    quiet = np.ones(n)                                 # silence when the light dies, and under the card
    for a, b in ((T['dark'], T['jump']), (T['jump'] + 1.0, TOTAL + 1)):
        quiet[int(a * SR):int(min(n, b * SR))] = 0.0
    quiet = smooth(quiet, int(SR * 0.25))
    nightm = np.ones(n)                                # crickets only at night (not at dawn, by day or in the memories)
    nightm[int(T['dawn'] * SR):int(T['month'] * SR)] = 0.0
    nightm = smooth(nightm, int(SR * 0.3))
    cr = sfx.crickets(TOTAL)
    wd = sfx.wind(TOTAL, 0.5)
    dr = sfx.drone(TOTAL, [(T['dark'], T['jump'] + 0.05)])
    m = min(n, cr.shape[1], wd.shape[1], dr.shape[1])
    fade = np.clip(np.arange(m) / (SR * 1.0), 0, 1)
    bed = (cr[:, :m] * 0.9 * nightm[:m] + wd[:, :m] * 0.3) * quiet[:m] + dr[:, :m] * 0.3 * nightm[:m] * quiet[:m]
    out[:, :m] += bed * duck[:m] * fade
    tn = sfx.tune(TOTAL + 1, 'eerie', seed=404)       # the same soft music-box tune as Parts 1 and 2 (one seed per story)
    m2 = min(m, tn.shape[1])
    out[:, :m2] += tn[:, :m2] * 0.15 * quiet[:m2] * (1 - 0.35 * np.clip(env[:m2], 0, 1)) * fade[:m2]
    # recap: the door, her bangles
    put(creak(1.2, 160.0), 0.6, 0.4, pan=-0.1)
    put(bangles(1.0, 2), 1.6, 0.35, pan=0.3)
    # the run down the stairs: fast echoing steps, heartbeat, her bangles behind him
    for k in range(int((T['gaten'] - T['run']) / 0.28)):
        put(echo(sfx.footstep(0.8), 0.35), T['run'] + 0.1 + k * 0.28, 0.5)
    put(sfx.strings(), T['run'] + 0.05, 0.3)
    put(sfx.heartbeat(6, 132), T['run'] + 0.4, 0.45)
    put(bangles(1.0, 3), T['run'] + 0.9, 0.55, pan=-0.4)
    for k in range(6):
        put(sfx.footstep(0.7), T['gaten'] + 0.1 + k * 0.28, 0.45, pan=0.2)
    put(sfx.whoosh(0.6), T['gaten'], 0.3)
    # dawn and day: birds, Kaka's steps
    put(birds(2.0, 5), T['dawn'] + 0.2, 0.5)
    put(birds(1.6, 6), T['bholac'] + 0.4, 0.3)
    for k in range(4):
        put(sfx.footstep(0.6), T['dawn'] + 0.4 + k * 0.5, 0.35, pan=0.2)
    # the memories
    put(sfx.whoosh(0.6), T['site'], 0.35)
    put(sfx.choir(2.4), T['site'] + 0.2, 0.2)
    dw = T['kakac2'] - T['wait']
    put(sfx.rain(dw * 0.4), T['wait'] + dw * 0.3, 0.3)
    put(bangles(0.8, 5), T['wait'] + 0.6, 0.25, pan=0.3)
    put(sfx.sting(), T['hooks'] + 0.5, 0.35)
    put(birds(1.6, 7), T['laugh'] + 0.3, 0.35)
    for k in range(4):
        put(sfx.footstep(0.6), T['l9'] + L(9)['dur'] * 0.55 + 0.3 + k * 0.5, 0.3, pan=0.2)
    # a month later: the page, the new watchman's steps, the clock
    put(sfx.whoosh(0.4), T['month'] + 0.4, 0.3)
    for k in range(2):
        put(sfx.footstep(0.6), T['newg'] + 0.2 + k * 0.45, 0.35)
    for ts in np.arange(math.ceil(T['clock']), T['fog']):
        put(sfx.click(), float(ts), 0.5)
    # the fog: slow steps coming nearer and louder, a heartbeat, a riser into the guard's face
    nst = int((T['guard'] - T['fog'] - 0.3) / 0.62)
    for k in range(nst):
        put(echo(sfx.footstep(0.8), 0.4), T['fog'] + 0.3 + k * 0.62, 0.15 + 0.55 * k / max(1, nst - 1))
    put(sfx.heartbeat(5, 100), T['fog'] + 0.5, 0.45)
    put(sfx.riser(1.6), T['guard'] - 1.4, 0.3)
    put(sfx.strings(), T['guard'] + 0.05, 0.35)
    put(sfx.choir(2.0), T['face'] + 0.1, 0.18)
    put(bangles(1.0, 6), T['face'] + 0.6, 0.5, pan=0.5)
    put(sfx.click(), T['dark'], 0.6)                   # the tube light dies
    put(sfx.riser(1.2), T['jump'] - 1.2, 0.3)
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
        final = out / 'Raat_ki_Kahani_Flat_404_Part3.mp4'
        tmp = out / 'final.part.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(vid), '-i', str(HERE / 'mix.wav'), '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                        '-shortest', '-movflags', '+faststart', str(tmp)], check=True)
        os.replace(tmp, final)
        print('done', final, round(TOTAL, 2))


if __name__ == '__main__':
    main(sys.argv[1:])
