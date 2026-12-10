"""'Bhookha Mahal', Part 1/3 ("Raat ki Kahani", flat cartoon look, anim/gn/toon.py), retold from Rabindranath Tagore's
'Kshudhita Pashan' (1895, public domain; topics/horror_sources.md, plan topics/horror_series/hungry-stones.md).
Made on 10 Dec 2026 as the owner's demo of a story from the new source queue (test run: not posted here).

    python3 film.py plan            # timeline and the places report
    python3 film.py stills 3.2,9.5  # check frames
    python3 film.py video           # draw, mix, mux -> out/      (python3 film.py mux: the sound again only)

Story: a 250-year-old empty marble palace by a river. Shekhar, the new officer, moves in. Old Karim Chacha: stay by
day, never at night. Shekhar laughs. At sunset on the river steps anklets ring, someone laughing runs down into the
water: wet footprints, ripples, nobody. Mad Meher Ali at the gate: "Tafaat! Tafaat! Sab jhooth hai!". Midnight:
perfume fills the empty hall, the lamps light themselves, a veiled lady on the stairs: "Aa gaye aap? Hum kab se raah
dekh rahe the." She turns and goes up; his foot is on the first step.

The look is warm on purpose (owner, 10 Dec: the horror stories had started to look alike): a sunny day, a gold and
violet dusk, a violet moonlit midnight with lamps; the fear is a pull, not a jump-scare.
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
WHO = ['narrator', 'narrator', 'karim', 'shekhar', 'narrator', 'narrator', 'meher', 'narrator', 'woh']
NL = len(WHO)

# Shekhar: the young new officer. Round face, cream kurta, white dhoti, a brown shawl over the shoulders.
SHEKHAR = toon.Villager(skin='#c58b5e', kurta='#efe2c4', lower='#f6f1e6', lower_kind='dhoti', hair='#17110e', sleeves='full',
                        face='round', eye=0.85, scarf='#7a4a2a')
# Karim Chacha: the old office clerk. Long face, glasses, white moustache, white kurta-pyjama with a dark waistcoat edge.
KARIM = toon.Villager(skin='#b07a52', kurta='#f2efe6', lower='#ebe6da', lower_kind='pants', hair='#cfc8bd', sleeves='full',
                      face='long', eye=0.7, glasses=True, moustache='#ece6dc', collar='#3d4a3a', belly=0.45, old=True)
# Meher Ali: a ragged mad old man; torn dull kurta, a loose grey turban, a long grey beard (drawn after him).
MEHER = toon.Villager(skin='#8a5a3a', kurta='#6d6450', lower='#7a705c', lower_kind='dhoti', hair='#9a9488', sleeves='half',
                      face='long', eye=0.75, old=True, moustache='#bdb6aa', turban='#5a4e3e', stubble=True)
VIOLET = (0.38, 0.33, 0.62)        # the moonlit midnight grade (not the blue of the earlier stories)
LAMP = (1.0, 0.78, 0.45)
MOON = (0.8, 0.82, 1.0)
MARBLE, MARBLE_SH, MARBLE_LN = '#f1e9dc', '#d9cfe2', '#b9aec4'


def L(n):
    return LINES[n - 1]


def wt(n, part):
    for w in L(n)['words']:
        if part in w['w']:
            return w['t']
    return 0.5 * L(n)['dur']


def read_wav(path):
    o = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'],
                       capture_output=True, check=True).stdout
    return np.frombuffer(o, np.int16).astype(np.float64) / 32768


# ================================================================== timeline
PAD = 1.0                           # silent acting added around the scenes (set from the voice lengths, see plan())


def plan():
    d = {n: L(n)['dur'] for n in range(1, NL + 1)}
    p = PAD
    T = dict(l1=0.5)
    T['gate'] = T['l1'] + d[1] + 0.3 + 0.4 * p                 # the palace gate in the sun
    T['l2'] = T['gate'] + 0.3
    T['arrive'] = T['gate'] + 2.6
    T['talk'] = max(T['arrive'] + 0.1, T['l2'] + d[2] + 0.15)   # closer: Karim Chacha's warning
    T['l3'] = T['talk'] + 0.3
    T['l4'] = T['l3'] + d[3] + 0.3
    T['laugh'] = T['l4'] + d[4]
    T['ghat'] = T['laugh'] + 0.6 + 0.3 * p                      # sunset on the river steps
    T['l5'] = T['ghat'] + 1.2 + 0.4 * p
    T['payal'] = T['l5'] + wt(5, 'पायल')
    T['steps'] = T['l5'] + wt(5, 'हँसता') - 0.15               # wet footprints appear, running down to the water
    T['ghat2'] = max(T['steps'] + 2.3, T['l5'] + d[5] + 0.25)  # nobody there
    T['l6'] = T['ghat2'] + 0.45
    T['meher'] = T['l6'] + d[6] + 0.7 + 0.3 * p                # night: Meher Ali at the gate
    T['l7'] = T['meher'] + 1.5
    T['hall'] = T['l7'] + d[7] + 0.5 + 0.2 * p                 # midnight in the marble hall: the lamps light themselves
    T['l8'] = T['hall'] + 1.4 + 0.3 * p
    T['stairs'] = T['l8'] + d[8] + 0.4 + 0.3 * p               # the stairs: the veiled lady
    T['l9'] = T['stairs'] + 1.0
    T['away'] = T['l9'] + d[9] + 0.25                          # she turns and goes up
    T['step'] = T['away'] + 0.5                                # his foot on the first step
    T['card'] = T['away'] + 2.4
    T['end'] = T['card'] + EndText.LEN
    cuts = [('river', 0.0), ('gate', T['gate']), ('talk', T['talk']), ('ghat', T['ghat']), ('steps', T['steps']),
            ('ghat2', T['ghat2']), ('meher', T['meher']), ('hall', T['hall']), ('stairs', T['stairs'])]
    shots = [dict(id=a, start=s, end=(cuts[i + 1][1] if i + 1 < len(cuts) else T['end'])) for i, (a, s) in enumerate(cuts)]
    lines = [dict(n=n, who=WHO[n - 1], start=T[f'l{n}'], **L(n)) for n in range(1, NL + 1)]
    return shots, lines, T


SHOTS, VLINES, T = plan()
if T['end'] < 57.0:                 # too short for a part: give the scenes more silent acting
    PAD = 1.0 + (57.0 - T['end']) / 2.5
    SHOTS, VLINES, T = plan()
TOTAL = T['end']
PLACE = dict(river='river at dusk', gate='palace gate (day)', talk='palace gate (day)', ghat='river steps', ghat2='river steps',
             steps='wet footprints', meher='palace gate (night)', hall='marble hall', stairs='marble stairs')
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


def ctext(c, s, x, y, size, color, thick=2.0, face=cv2.FONT_HERSHEY_DUPLEX):
    (tw, _), _b = cv2.getTextSize(s, face, size / 30.0, max(1, int(thick)))
    text(c, s, x - tw / 2, y, size, color, thick, face)


def arch_pts(x0, x1, y_top, y_bot, peak=None):
    """A pointed (Mughal) arch opening from y_bot up to its springing line, then to a point."""
    w = x1 - x0
    spring = y_top + (peak if peak is not None else 0.55 * w)
    cx = (x0 + x1) / 2
    pts = [(x0, y_bot), (x0, spring)]
    for k in range(1, 8):
        u = k / 8
        pts.append((x0 + 0.5 * w * u, spring - (spring - y_top) * math.sin(u * math.pi / 2) ** 0.8))
    pts.append((cx, y_top))
    for k in range(7, 0, -1):
        u = k / 8
        pts.append((x1 - 0.5 * w * u, spring - (spring - y_top) * math.sin(u * math.pi / 2) ** 0.8))
    pts += [(x1, spring), (x1, y_bot)]
    return pts


# ================================================================== skies
def sky_day(c, t, y1=1100):
    c.vgrad(0, y1, '#5fa8e0', '#cfe8f5')
    c.oval(880, 180, 90, 90, '#fff6c8', 0)
    c.oval(880, 180, 60, 60, '#fffbe6', 0)
    for k, (cx, cy, r) in enumerate(((200, 260, 120), (620, 160, 150), (1000, 420, 110))):
        x = cx + (12 * t + 61 * k) % 120 - 60
        for dx, dy, rr in ((-0.6, 0.1, 0.6), (0, 0, 0.8), (0.6, 0.12, 0.6)):
            c.oval(x + dx * r, cy + dy * r, rr * r, rr * r * 0.6, '#ffffff', 0)


def sky_dusk(c, t, y1=1050, sun=(820, 880)):
    c.vgrad(0, y1, '#3a2a5e', '#f3a35a')
    c.oval(sun[0], sun[1], 120, 120, '#ffc97a', 0)
    c.oval(sun[0], sun[1], 80, 80, '#fff0c0', 0)
    for k, (cx, cy, r) in enumerate(((180, 380, 190), (640, 260, 230), (980, 560, 160), (420, 640, 150))):
        x = cx + (8 * t + 53 * k) % 90 - 45
        c.oval(x, cy, r * 1.4, r * 0.22, ('#8a4e72', '#a3577a', '#d17a6e', '#b96374')[k], 0)
    for k in range(5):                                # birds flying home
        bx = (60 * t + 210 * k) % 1300 - 120
        by = 420 + 60 * math.sin(k * 1.7) + 6 * math.sin(t * 3 + k)
        fl = 10 * math.sin(t * 9 + k)
        c.stroke([(bx - 18, by - fl), (bx, by), (bx + 18, by - fl)], 3, '#2a1e30')


def sky_night(c, t, y1=1100, moon=(820, 240)):
    c.vgrad(0, y1, '#140f2c', '#3b2e66')
    r = np.random.default_rng(4)
    for _ in range(70):
        x, y = r.uniform(0, 1080), r.uniform(0, y1 * 0.7)
        tw = 0.5 + 0.5 * math.sin(t * r.uniform(1, 3) + r.uniform(0, 6))
        c.oval(x, y, 2.2, 2.2, mixc('#6a5a9a', '#f2eeff', tw), 0)
    if moon:
        c.oval(moon[0], moon[1], 120, 120, '#4a3f7a', 0)
        c.oval(moon[0], moon[1], 64, 64, '#f4f1ff', 0)
    for k, (cx, cy, rr) in enumerate(((240, 170, 200), (700, 360, 160), (1000, 120, 150))):
        c.oval(cx + (8 * t + 47 * k) % 80 - 40, cy, rr * 1.35, rr * 0.28, '#241c48', 0)


# ================================================================== the palace (facade, used far away and up close)
def palace(c, cx, base, s, t, lit=0.0, steps=True, col=MARBLE, sh=MARBLE_SH, win='#2a2238'):
    """The marble palace by the river, front view. (cx, base) = where its lowest river step meets the water;
    s = size (1 = about 1000 px wide). lit 0..1: warm light in the arches."""
    def P(px, py):
        return (cx + px * s, base + py * s)

    def R(x0, y0, x1, y1, fill, line=3.0):
        c.poly([P(x0, y0), P(x1, y0), P(x1, y1), P(x0, y1)], fill, line)

    if steps:
        for k in range(8):                            # the ghat: wide steps into the water
            y0 = -k * 20
            wd = 520 - k * 22
            R(-wd, y0 - 20, wd, y0, col if k % 2 else sh, 2)
    R(-400, -230, 400, -160, sh)                      # plinth
    R(-330, -640, 330, -230, col)                     # main block
    R(240, -640, 330, -230, sh, 0)
    c.poly([P(-330, -640), P(330, -640), P(330, -230), P(-330, -230)], None, 3)
    wcol = mixc(win, '#f2c26a', lit)
    for k in range(5):                                # ground floor arches
        x0 = -300 + k * 122
        c.poly([P(px, py) for px, py in arch_pts(x0 + 14, x0 + 96, -430, -240)], wcol, 3)
    for k in range(5):                                # upper floor windows with small balconies
        x0 = -300 + k * 122
        c.poly([P(px, py) for px, py in arch_pts(x0 + 30, x0 + 80, -590, -490, 26)], wcol, 2.5)
        R(x0 + 22, -490, x0 + 88, -470, col, 2.5)
    R(-345, -665, 345, -640, col)                     # parapet with small merlons
    for k in range(23):
        x = -340 + k * 30
        c.poly([P(x, -665), P(x + 18, -665), P(x + 9, -690)], col, 2)
    for sg in (-1, 1):                                # corner chhatris
        x = sg * 290
        for q in (-40, 40):
            c.stroke([P(x + q, -690), P(x + q, -760)], 4, MARBLE_LN)
        R(x - 56, -776, x + 56, -760, col, 2.5)
        c.blob([P(x - 52, -776), P(x - 40, -820), P(x, -846), P(x + 40, -820), P(x + 52, -776)], col, 3, n=5)
        c.stroke([P(x, -846), P(x, -872)], 3, '#c9a24a')
    R(-110, -720, 110, -665, col)                     # drum and the central dome
    c.blob([P(-104, -720), P(-150, -790), P(-120, -880), P(-40, -940), P(0, -985), P(40, -940), P(120, -880), P(150, -790), P(104, -720)],
           col, 3, n=7)
    c.blob([P(40, -730), P(120, -790), P(100, -880), P(30, -930), P(60, -840)], sh, 0, n=5)
    c.stroke([P(0, -985), P(0, -1040)], 4, '#c9a24a')
    c.oval(*P(0, -1000), 8 * s, 8 * s, '#d9b45a', 2)


# ================================================================== the river at dusk (the opening)
def river_set(c, t):
    sky_dusk(c, t, 1050, sun=(860, 900))
    c.blob([(-60, 1010), (80, 960), (240, 985), (380, 950), (520, 990), (700, 960), (860, 990), (1000, 955), (1140, 985), (1140, 1030),
            (-60, 1030)], '#3b2a3e', 0)
    palace(c, 430, 1030, 0.62, t, lit=0.25)
    for k, x in enumerate((60, 900, 1010)):           # trees on the far bank
        c.poly([(x - 8, 1030), (x + 8, 1030), (x + 6, 880), (x - 6, 880)], '#2a1e28', 0)
        c.oval(x + 4 * math.sin(t + k), 850, 70, 60, '#2e2a36', 0)
    c.vgrad_y = None
    # the river: the sky's colours, streaks of the sun, the palace's wobbling reflection
    c.poly([(-40, 1030), (1120, 1030), (1120, 1940), (-40, 1940)], '#c27a62', 0)
    for k in range(14):
        y = 1050 + k * k * 4.6
        c.poly([(-40, y), (1120, y), (1120, y + 6 + k), (-40, y + 6 + k)], mixc('#d68d68', '#5e3a5a', k / 13), 0)
    for k in range(9):                                # reflection of the palace: a few broken marble strokes
        y = 1060 + k * 30
        wob = 18 * math.sin(t * 1.8 + k)
        wd = 230 - k * 18
        c.stroke([(430 - wd + wob, y), (430 + wd + wob, y)], 9 - 0.6 * k, '#e6cfc0')
    for k in range(8):                                # the sun's glitter
        y = 1060 + k * 26
        wob = 14 * math.sin(t * 2.3 + k * 1.3)
        c.stroke([(860 - 60 + wob, y), (860 + 60 + wob, y)], 6, '#ffd79a')
    # a boat drifting across with a boatman
    bx = 1180 - 34 * t
    c.blob([(bx - 150, 1500), (bx + 150, 1500), (bx + 110, 1550), (bx - 110, 1550)], '#3a2418', 3, n=4)
    c.tube([(bx + 40, 1500), (bx + 40, 1380)], 10, '#2a1810', 2)
    c.oval(bx + 40, 1362, 16, 18, '#2a1810', 2)
    c.stroke([(bx + 40, 1420), (bx - 60, 1560)], 5, '#2a1810')
    for k in range(4):
        c.stroke([(bx - 170 - 40 * k, 1560 + 6 * k), (bx - 120 - 40 * k, 1560 + 6 * k)], 3, '#e8b08a')


# ================================================================== the palace gate (day / night)
GROUND = 1360


def gate_set(c, t, night=False, lantern=1.0):
    if night:
        sky_night(c, t, 1000, moon=(860, 220))
    else:
        sky_day(c, t, 1000)
    palace(c, 540, 1180, 0.3, t, lit=0.6 if night else 0.0, steps=False, win='#4a3a52' if not night else '#2a2238')
    WALL, WALL_SH = ('#d9b98a', '#bf9c6c')
    c.poly([(-40, 760), (1120, 760), (1120, GROUND), (-40, GROUND)], WALL, 3)
    for k in range(0, 1120, 60):                      # the wall's merlons
        c.poly([(k - 40, 760), (k - 4, 760), (k - 22, 720)], WALL, 2.5)
    c.poly([(-40, 1260), (1120, 1260), (1120, GROUND), (-40, GROUND)], WALL_SH, 0)
    # the gateway: a tall block with a pointed arch, open wooden doors studded with iron
    c.poly([(340, 520), (740, 520), (740, GROUND), (340, GROUND)], '#e8cfa0', 3)
    c.poly([(330, 500), (750, 500), (750, 530), (330, 530)], '#c9a878', 3)
    for k in range(7):
        x = 340 + k * 66
        c.poly([(x, 500), (x + 40, 500), (x + 20, 462)], '#e8cfa0', 2.5)
    open_pts = arch_pts(400, 680, 660, GROUND)
    inside = '#2a2032' if night else '#f0e3c6'
    c.poly(open_pts, inside, 0)
    palace(c, 540, 1240, 0.24, t, lit=0.7 if night else 0.0, steps=False, win='#4a3a52' if not night else '#20182c')
    c.poly([(400, 1240), (680, 1240), (680, GROUND), (400, GROUND)], '#c9b38c' if not night else '#3a3040', 0)
    c.poly(open_pts, None, 6, '#b08a5a')
    for sg, x0 in ((-1, 400), (1, 680)):              # the two door leaves, swung open against the inside
        xs = x0 + sg * -2
        c.poly([(xs, 820), (xs - sg * 70, 860), (xs - sg * 70, GROUND - 10), (xs, GROUND)], '#6a3e22', 3)
        for q in range(4):
            for r_ in range(3):
                c.oval(xs - sg * (18 + 22 * r_), 900 + q * 110 + 8 * r_, 4, 4, '#2a2020', 0)
    # bougainvillea over the wall (it sways)
    for k, (bx, by, r) in enumerate(((120, 740, 90), (230, 760, 70), (860, 740, 100), (980, 770, 80), (40, 800, 60))):
        sw = 6 * math.sin(t * 1.4 + k)
        c.oval(bx + sw, by, r, r * 0.7, '#c43c7a' if not night else '#5a2a4a', 2.5)
        c.oval(bx + sw - r * 0.3, by - r * 0.2, r * 0.5, r * 0.35, '#e0609a' if not night else '#6a3458', 0)
    # the little office on the left, with its board
    c.poly([(-40, 900), (260, 900), (260, GROUND), (-40, GROUND)], '#e9d8b4', 3)
    c.poly([(-60, 860), (290, 860), (270, 910), (-40, 910)], '#9a4a2a', 3)
    c.poly([(40, 950), (220, 950), (220, 1010), (40, 1010)], '#2a4a6a', 2.5)
    ctext(c, 'DAFTAR', 130, 993, 30, '#f4efe0', 2)
    c.poly([(120, 1080), (220, 1080), (220, GROUND), (120, GROUND)], '#3a2a20' if not night else '#120e14', 3)
    if night:                                         # a lantern by the gate
        c.stroke([(760, 820), (800, 820), (800, 840)], 4, '#3a3030')
        c.poly([(784, 840), (816, 840), (820, 890), (780, 890)], mixc('#3a3030', '#ffd98a', lantern), 2.5)
    # the dusty ground and the path into the gate
    c.poly([(-40, GROUND), (1120, GROUND), (1120, 1940), (-40, 1940)], '#d9c08e' if not night else '#4a3e50', 0)
    c.poly([(400, GROUND), (680, GROUND), (900, 1940), (180, 1940)], '#e6cfa2' if not night else '#564a5c', 0)
    for k in range(6):
        y = GROUND + 30 + k * k * 14
        c.stroke([(120 - k * 30, y), (220 - k * 30, y + 4)], 3, '#c4a876' if not night else '#3e3446')
    # a neem tree on the right, its leaves moving
    c.poly([(960, 1500), (1000, 1500), (992, 900), (968, 900)], '#5a3e2a', 3)
    for k, (cx, cy, r) in enumerate(((990, 760, 150), (900, 860, 100), (1070, 880, 110))):
        sw = 8 * math.sin(t * 1.2 + k)
        c.oval(cx + sw, cy, r, r * 0.78, ('#3e7a3a', '#4a8a44', '#4a8a44')[k] if not night else ('#1f3326', '#263c2c', '#263c2c')[k], 3)


# ================================================================== the river steps (ghat) at sunset
STEP_TOP, STEP_BOT, NSTEP = 1120, 1600, 9


def step_y(k):
    return STEP_TOP + (STEP_BOT - STEP_TOP) * k / NSTEP


def ghat_set(c, t, prints=0.0, ripples=()):
    sky_dusk(c, t, 900, sun=(900, 820))
    c.poly([(-40, 830), (1120, 830), (1120, 900), (-40, 900)], '#b0607a', 0)
    # the pavilion at the top of the steps: three pointed arches, the sky behind
    c.poly([(60, 560), (1020, 560), (1020, STEP_TOP), (60, STEP_TOP)], MARBLE, 3)
    for k in range(3):
        x0 = 120 + k * 300
        c.poly(arch_pts(x0, x0 + 240, 640, STEP_TOP - 20), mixc('#f3a35a', '#3a2a5e', 0.3), 3)
        c.poly([(x0 + 240, 640), (x0 + 300, 640), (x0 + 300, STEP_TOP), (x0 + 240, STEP_TOP)], MARBLE_SH, 0) if k < 2 else None
    c.poly([(40, 520), (1040, 520), (1040, 566), (40, 566)], MARBLE_SH, 3)
    for k in range(24):
        x = 44 + k * 42
        c.poly([(x, 520), (x + 26, 520), (x + 13, 492)], MARBLE, 2)
    for x in (60, 1020):                              # brass lamps on the corner posts (not lit yet)
        c.poly([(x - 16, 470), (x + 16, 470), (x + 10, 520), (x - 10, 520)], '#c9a24a', 2.5)
    # the steps going down into the river
    for k in range(NSTEP):
        y0, y1 = step_y(k), step_y(k + 1)
        c.poly([(-40, y0), (1120, y0), (1120, y0 + (y1 - y0) * 0.35), (-40, y0 + (y1 - y0) * 0.35)], MARBLE_SH, 0)
        c.poly([(-40, y0 + (y1 - y0) * 0.35), (1120, y0 + (y1 - y0) * 0.35), (1120, y1), (-40, y1)], MARBLE, 0)
        c.stroke([(-40, y0), (1120, y0)], 2.5, MARBLE_LN)
    # the water: the evening sky in it, gentle waves
    c.poly([(-40, STEP_BOT), (1120, STEP_BOT), (1120, 1940), (-40, 1940)], '#b8706a', 0)
    for k in range(10):
        y = STEP_BOT + 20 + k * 34
        wob = 16 * math.sin(t * 1.6 + k * 0.8)
        c.stroke([(-40, y + wob * 0.2), (300 + wob, y), (700 - wob, y + 4), (1120, y)], 3, mixc('#e8a07a', '#6a4060', k / 9))
    # wet footprints running down the steps, appearing one after another
    n = int(prints * 2 * (NSTEP - 1))
    for i in range(n):
        k = 1 + i // 2
        x = 560 + (34 if i % 2 else -34) + 40 * math.sin(k * 0.7)
        y = step_y(k) + (step_y(k + 1) - step_y(k)) * 0.62
        sz = 0.75 + 0.06 * k
        c.oval(x, y, 15 * sz, 8 * sz, '#a99cae', 0)
        c.oval(x + 2, y - 10 * sz, 6 * sz, 4 * sz, '#a99cae', 0)
    for (rt, rx) in ripples:                           # rings on the water where someone went in
        u = t - rt
        if 0 <= u < 4.0:
            for q in range(3):
                r = 40 + 160 * (u - 0.35 * q)
                if r > 40:
                    c.oval(rx, STEP_BOT + 70, r, r * 0.22, None, max(0.5, 4 - u), '#f4d0b0')


def footprints_insert(c, t, prog, splash_t):
    """Close, from above: the marble steps, wet footprints appearing down to the water, a fallen jasmine gajra."""
    c.vgrad(0, 1920, '#e9dccc', '#c9b8b8')
    for k in range(5):                                # three step edges running across at an angle
        y = 260 + k * 360
        c.poly([(-60, y), (1140, y - 160), (1140, y - 110), (-60, y + 50)], '#b9aec4', 0)
        c.stroke([(-60, y), (1140, y - 160)], 3, '#9a90a6')
    c.poly([(-60, 1700), (1140, 1540), (1140, 1940), (-60, 1940)], '#8a5a66', 0)     # the water's edge
    for k in range(6):
        y = 1760 + k * 30
        c.stroke([(-60, y + 10 * math.sin(t * 2 + k)), (1140, y - 160 + 10 * math.sin(t * 2.3 + k))], 3, '#c48a86')
    steps = [(300, 260), (480, 470), (360, 700), (560, 900), (420, 1130), (620, 1340), (500, 1560)]
    for i, (x, y) in enumerate(steps):
        a = min(1.0, max(0.0, prog * len(steps) - i))
        if a <= 0:
            continue
        col = mixc('#e9dccc', '#9c8f9e', a)
        foot = [(0, -70), (28, -60), (34, -10), (26, 50), (0, 66), (-24, 50), (-30, -10), (-26, -58)]
        rot = -0.25
        pts = [(x + px * math.cos(rot) - py * math.sin(rot), y + px * math.sin(rot) + py * math.cos(rot)) for px, py in foot]
        c.blob(pts, col, 0, n=5)
        for q in range(5):
            c.oval(x - 26 + q * 13 - 20, y - 86 + abs(q - 2) * 6, 8, 9, col, 0)
        if a > 0.5:                                   # the wet sheen
            c.oval(x + 6, y - 20, 6, 16, '#f6f2fa', 0, rot=0.3)
    # a jasmine gajra dropped on the step
    for q in range(9):
        ang = q * 0.5
        c.oval(820 + 70 * math.cos(ang), 560 + 30 * math.sin(ang), 14, 10, '#fbfaf2', 2, '#c9c2b0')
    if splash_t is not None and t >= splash_t:
        u = t - splash_t
        for q in range(3):
            r = 30 + 220 * max(0.0, u - 0.25 * q)
            c.oval(560, 1780, r, r * 0.3, None, max(0.5, 5 - 2 * u), '#fff0e8')
        for q in range(7):                            # drops thrown up
            h = 260 * u - 420 * u * u
            if h > 0:
                c.oval(560 + (q - 3) * 40 * u * 3, 1760 - h * (0.6 + 0.1 * q), 8, 11, '#fff8f0', 0)


# ================================================================== the marble hall at midnight, and the stairs
def hall_set(c, t, lamps=0.0, mist=0.0, curtain=1.0):
    sky_night(c, t, 1100, moon=(540, 380))
    # back wall: three tall arches open to the moonlit river
    c.poly([(-40, 0), (1120, 0), (1120, 1250), (-40, 1250)], '#d9d0e6', 0)
    c.poly([(-40, 0), (1120, 0), (1120, 160), (-40, 160)], '#c9bfd8', 0)
    for k in range(3):
        x0 = 60 + k * 340
        pts = arch_pts(x0, x0 + 280, 330, 1250)
        c.poly(pts, '#2a2350', 3)
        c.poly([(x0, 1000), (x0 + 280, 1000), (x0 + 280, 1250), (x0, 1250)], '#4a3a6a', 0)       # the river far away
        for q in range(4):
            c.stroke([(x0 + 20, 1030 + q * 50), (x0 + 260, 1030 + q * 50)], 2, '#8a7ab8')
        if k == 1:
            c.oval(x0 + 140, 640, 50, 50, '#f4f1ff', 0)
        sw = 30 * math.sin(t * 0.9 + k) * curtain     # silk curtains billowing in the arches
        c.blob([(x0 + 10, 420), (x0 + 90, 400), (x0 + 110 + sw, 800), (x0 + 70 + sw * 1.4, 1240), (x0 + 6, 1250)], '#e9c9d6', 2.5, n=5)
        c.blob([(x0 + 270, 420), (x0 + 190, 400), (x0 + 170 + sw * 0.8, 800), (x0 + 210 + sw * 1.2, 1240), (x0 + 274, 1250)], '#e2bfcf', 2.5, n=5)
        c.poly(pts, None, 5, '#b9aec4')
    for x in (30, 370, 710, 1050):                    # pillars between the arches, with niches and lamps
        c.poly([(x - 34, 300), (x + 34, 300), (x + 34, 1250), (x - 34, 1250)], MARBLE, 3)
        c.poly([(x - 20, 860), (x + 20, 860), (x + 20, 940), (x - 20, 940)], '#3a3050', 2)
    # the floor: inlaid marble in perspective, the dry fountain in the middle
    c.poly([(-40, 1250), (1120, 1250), (1120, 1940), (-40, 1940)], '#e6dcea', 0)
    for k in range(-8, 9):
        c.stroke([(540 + k * 70, 1250), (540 + k * 260, 1940)], 2.5, '#c4b8d0')
    for k in range(7):
        y = 1250 + 690 * (k / 6) ** 1.6
        c.stroke([(-40, y), (1120, y)], 2.5, '#c4b8d0')
    c.oval(540, 1560, 230, 70, '#cfc4dc', 3)
    c.oval(540, 1550, 200, 58, '#8a7aa0', 3)
    c.tube([(540, 1550), (540, 1440)], 26, MARBLE, 3)
    c.oval(540, 1436, 50, 16, MARBLE, 3)
    lamps_at = [(30, 920), (370, 920), (710, 920), (1050, 920), (200, 1300), (880, 1300)]
    lit = []
    for i, (lx, ly) in enumerate(lamps_at):           # little clay lamps that light themselves one by one
        a = min(1.0, max(0.0, lamps * len(lamps_at) - i))
        c.oval(lx, ly + 6, 18, 8, '#8a4a2a', 2)
        if a > 0:
            fl = 1 + 0.15 * math.sin(t * 17 + i)
            c.blob([(lx - 6, ly), (lx, ly - 26 * a * fl), (lx + 6, ly)], '#ffd27a', 0, n=3)
            lit.append((lx, ly - 10, a))
    if mist > 0:                                      # the perfume: slow pink and violet swirls (blended)
        base = c.im.copy()
        for k in range(7):
            mx = (90 * t * (0.4 + 0.1 * k) + 230 * k) % 1500 - 200
            my = 1150 + 160 * math.sin(t * 0.6 + k) + 40 * k
            c.blob([(mx - 260, my), (mx - 80, my - 70 - 20 * k % 40), (mx + 200, my - 30), (mx + 300, my + 40), (mx, my + 70)],
                   ('#f4b6d6', '#d8b4f0', '#f7c8e0')[k % 3], 0, n=5)
        c.im = (base * (1 - 0.55 * mist) + c.im * (0.55 * mist)).astype(np.uint8)
    return lit


def stairs_set(c, t, lamps=1.0):
    c.vgrad(0, 1920, '#2a2244', '#4a3e66')
    c.poly([(-40, 0), (1120, 0), (1120, 1940), (-40, 1940)], '#d3c8e0', 0)
    # the landing at the top: a dark arch she will go into
    c.poly(arch_pts(380, 700, 330, 820), '#0e0a1a', 4)
    c.poly([(320, 820), (760, 820), (760, 850), (320, 850)], MARBLE, 3)
    # the stairs coming down towards us, widening
    n = 13
    for k in range(n):
        u0, u1 = k / n, (k + 1) / n
        y0, y1 = 850 + 1090 * u0 ** 1.25, 850 + 1090 * u1 ** 1.25
        x0a, x1a = 320 - 360 * u0, 760 + 360 * u0
        x0b, x1b = 320 - 360 * u1, 760 + 360 * u1
        c.poly([(x0a, y0), (x1a, y0), (x1b, y1), (x0b, y1)], MARBLE if k % 2 == 0 else '#e8e0ee', 0)
        c.stroke([(x0b, y1), (x1b, y1)], 2.5, MARBLE_LN)
    for sg in (-1, 1):                                # jaali balustrades along both sides
        xa, xb = (320, -40) if sg < 0 else (760, 1120)
        c.poly([(xa, 850), (xa, 700), (xb, 1640), (xb, 1940)], '#e8dff0', 3)
        for q in range(12):
            u = q / 11
            x = xa + (xb - xa) * u
            ytop = 700 + (1640 - 700) * u
            ybot = 850 + (1940 - 850) * u
            c.oval(x, (ytop + ybot) / 2, 10 + 16 * u, 18 + 40 * u, '#9a8eb2', 2)
        c.poly([(xa - 10 * sg, 680), (xa + 10 * sg, 680), (xa + 10 * sg, 720), (xa - 10 * sg, 720)], '#c9a24a', 2)
    # lamps on the newel posts at the bottom
    for x in (60, 1020):
        c.poly([(x - 40, 1500), (x + 40, 1500), (x + 40, 1940), (x - 40, 1940)], MARBLE, 3)
        c.oval(x, 1490, 22, 10, '#8a4a2a', 2)
        fl = 1 + 0.15 * math.sin(t * 15 + x)
        c.blob([(x - 7, 1484), (x, 1484 - 30 * lamps * fl), (x + 7, 1484)], '#ffd27a', 0, n=3)


# ================================================================== her: the veiled lady (never a face)
SILK, SILK_SH, ZARI, VEIL = '#efe1c8', '#d8c3a6', '#c9a24a', '#f6ecf4'


def veiled_lady(c, x, y, h, t, away=0.0, hand=0.0, lift=0.0):
    """(x, y) = the floor under her, h = her height. A flared silk lehenga with a gold border, a long veil from the
    head to the knees with a soft light inside where a face should be; she drifts, her hem stirs. away 0..1: she
    turns her back (the light inside the veil goes out). hand 0..1: a hand with bangles and mehndi comes out and
    beckons. Returns the point of the glow (for the light)."""
    u = h / 1000.0
    sway = 8 * math.sin(2 * math.pi * t / 4.1)

    def P(px, py):
        return (x + (px + sway * (-py / 1000.0)) * u, y + (py - lift) * u)

    M = lambda pts: [P(px, py) for px, py in pts]
    hem = [(260 + 12 * math.sin(t * 2.1), -20), (130, -6 + 8 * math.sin(t * 2.6)), (0, -16), (-130, -4 + 8 * math.sin(t * 2.3 + 1)),
           (-260 + 12 * math.sin(t * 1.8), -22)]
    c.blob(M([(-70, -520), (-120, -400), (-200, -200)] + hem[::-1][::-1] + [(200, -200), (120, -400), (70, -520)]), SILK, 3, n=5)
    c.stroke(M([(-250, -40), (-120, -26), (0, -36), (130, -26), (250, -42)]), 18 * u + 2, ZARI)
    for px in (-150, -60, 40, 140):
        c.stroke(M([(px * 0.4, -500), (px * 0.8, -260), (px, -40)]), max(1.5, 3 * u), SILK_SH)
    # the veil: from the crown down to the knees, gauzy
    veil = [(0, -1010), (90, -980), (150, -880), (190, -640), (230, -380), (150, -330), (0, -350), (-150, -330), (-230, -380),
            (-190, -640), (-150, -880), (-90, -980)]
    c.blob(M(veil), VEIL, 3, n=6)
    c.stroke(M([(-230, -380), (-150, -330), (0, -350), (150, -330), (230, -380)]), 10 * u + 2, ZARI)
    glow = None
    if away < 0.98:                                   # the light where the face would be
        k = 1 - away
        c.oval(*P(0, -860), 62 * u, 80 * u, mixc(VEIL, '#fff4d8', k), 0)
        glow = P(0, -860)
    else:
        c.stroke(M([(-20, -980), (0, -700), (20, -420)]), 6 * u, '#e2d6e2')
    if hand > 0.02:                                   # the beckoning hand, bangles, mehndi
        e = ease(min(1.0, hand))
        sx, sy = 140, -620
        wx, wy = 220 + 70 * e, -540 - 40 * e
        c.tube(M([(sx, sy), ((sx + wx) / 2 + 20, (sy + wy) / 2 + 30), (wx, wy)]), 28 * u, '#e8c8a8', 2.5)
        for q in range(4):
            c.oval(*P(sx + (wx - sx) * (0.55 + 0.08 * q), sy + (wy - sy) * (0.55 + 0.08 * q)), 18 * u, 8 * u, ('#c9a24a', '#b0283a')[q % 2], 1.5)
        curl = math.sin(t * 5.0) * 0.5 + 0.5
        for q in range(4):
            ang = -1.7 + q * 0.22 + 0.8 * curl
            c.stroke(M([(wx, wy), (wx + 50 * math.cos(ang), wy + 50 * math.sin(ang))]), max(1.5, 9 * u), '#e8c8a8')
        c.oval(*P(wx, wy), 22 * u, 22 * u, '#e8c8a8', 2)
        c.oval(*P(wx, wy), 8 * u, 8 * u, '#a3402a', 0)
    return glow


# ================================================================== acting
V0 = dict(la1=10, la2=8, ra1=10, ra2=8, lean=0, head=0, brow=0.1, smile=0.1, look=0.0, headturn=0.0)


def alive(P, t, ph=0.3, who='shekhar'):
    m = mouth(who, t)
    P = dict(P)
    P['bob'] = P.get('bob', 0) + 4 * math.sin(2 * math.pi * t / 3.1 + ph) + 6 * m
    P['lean'] = P.get('lean', 0) + 0.8 * math.sin(2 * math.pi * t / 4.3 + ph)
    P['head'] = P.get('head', 0) + 1.5 * math.sin(2 * math.pi * t / 3.7 + ph) + 2.5 * m * math.sin(2 * math.pi * 2.2 * t)
    P['blink'] = max(P.get('blink', 0), toon.blink_at(t, ph))
    P['mouth'] = max(P.get('mouth', 0), m)
    return P


# Walks (toon.Walker: they face the way they go, the feet never slide).
SHEK_GATE = toon.Walker([(T['gate'] - 0.3, -160, 1690, 0.92), (T['arrive'], 340, 1690, 0.92, 0.3)], rest=0.3)
KARIM_GATE = toon.Walker([(T['gate'] + 0.3, 600, 1430, 0.66), (T['gate'] + 2.9, 770, 1690, 0.9, -0.3)], rest=-0.3)   # out of the gate
SHEK_GHAT = toon.Walker([(T['ghat'], 380, 1118, 0.42), (T['l5'] + 0.3, 380, 1118, 0.42, 0.0), (T['ghat2'] + 0.3, 380, 1118, 0.42, 0.0),
                         (T['ghat2'] + 1.6, 520, 1190, 0.45, 0.0)])
MEHER_GATE = toon.Walker([(T['meher'] - 0.2, 1240, 1700, 0.95), (T['l7'] - 0.1, 640, 1700, 0.95, -0.15)], rest=-0.15)
SHEK_HALL = toon.Walker([(T['hall'] + 0.2, -150, 1880, 1.05), (T['l8'] + 1.0, 300, 1700, 0.95, 0.2), (T['stairs'], 330, 1690, 0.95, 0.35)],
                        rest=0.2)
SHEK_STAIRS = toon.Walker([(T['stairs'] + 0.2, 540, 2150, 1.25, 0.0), (T['l9'] - 0.1, 540, 2150, 1.25, 0.0),
                           (T['step'] + 0.7, 540, 1980, 1.12)])


def beard(c, info, s, col='#bdb6aa'):
    mx, my = info['mouth']
    c.blob([(mx - 60 * s, my - 6 * s), (mx + 60 * s, my - 6 * s), (mx + 46 * s, my + 130 * s), (mx, my + 190 * s), (mx - 46 * s, my + 130 * s)],
           col, 3, n=5)
    for q in (-24, 0, 24):
        c.stroke([(mx + q * s, my + 30 * s), (mx + q * 0.8 * s, my + 150 * s)], max(1.5, 3 * s), '#8a847a')


def lantern(c, info, s, on=1.0):
    hx, hy = info['hand_r']
    c.stroke([(hx, hy), (hx, hy + 40 * s)], 3)
    c.poly([(hx - 26 * s, hy + 40 * s), (hx + 26 * s, hy + 40 * s), (hx + 30 * s, hy + 110 * s), (hx - 30 * s, hy + 110 * s)],
           mixc('#5a4030', '#ffd98a', on), 3)
    return (hx, hy + 75 * s)


# ================================================================== frames
def scene(t):
    s = next((x for x in SHOTS if x['start'] <= t < x['end']), SHOTS[-1])
    sid, lt = s['id'], t - s['start']
    d = s['end'] - s['start']
    u = ease(lt / d)
    c = toon.Canvas(W, H)
    flash = 0.0
    if sid == 'river':                                # the palace across the river at dusk, a slow push
        c.cam(1.0 + 0.1 * u, 470, 1080 - 60 * u)
        river_set(c, t)
        img = toon.night(c.out(), 0.25, tint=(1.0, 0.82, 0.8), vignette=0.6,
                         glows=[(*scr(c, 860, 900), 420 * c.z, (1.0, 0.85, 0.6), 0.45)])
    elif sid in ('gate', 'talk'):                     # the gate in the sun
        if sid == 'gate':
            c.cam(1.0 + 0.04 * u, 540, 1000)
        else:
            c.cam(1.3 + 0.04 * u, 560, 1260)
        gate_set(c, t)
        sk = dict(V0, smile=0.3)
        if sid == 'talk':
            laugh = ease(min(1.0, max(0.0, (t - T['l4'] - 0.2) / 0.4)))
            sk = track(t, [(T['talk'], dict(V0, smile=0.3, brow=0.0)), (T['l3'] + 0.5, dict(V0, smile=0.1, brow=0.4)),
                           (T['l4'] - 0.1, dict(V0, smile=0.2, brow=0.2)),
                           (T['l4'] + 0.3, dict(V0, smile=0.9, brow=-0.1, la1=30, la2=-80, ra1=20, ra2=10)),
                           (T['laugh'] + 0.4, dict(V0, smile=0.9, la1=30, la2=-80, ra1=20, ra2=10))])
            sk = dict(sk, head=sk['head'] - 6 * laugh * (0.6 + 0.4 * math.sin(t * 14)))
        SHEKHAR.draw(c, t=t, **SHEK_GATE.at(t), **alive(sk, t))
        kp = dict(V0, smile=0.2, brow=0.3)
        if sid == 'talk':
            kp = track(t, [(T['talk'], dict(V0, smile=0.1, brow=0.6)), (T['l3'] + 0.3, dict(V0, brow=0.8, smile=-0.2, rf=60, head=-3)),
                           (T['l3'] + L(3)['dur'], dict(V0, brow=0.9, smile=-0.3, rf=40)), (T['laugh'], dict(V0, brow=0.9, smile=-0.4))])
            if T['l3'] < t < T['l3'] + L(3)['dur']:   # wags a finger
                kp = dict(kp, rf=kp.get('rf', 0) + 12 * math.sin(t * 9))
        KARIM.draw(c, t=t, **KARIM_GATE.at(t), **alive(kp, t, 1.3, 'karim'))
        img = toon.night(c.out(), 0.12, tint=(1.0, 0.95, 0.85), vignette=0.5)
    elif sid in ('ghat', 'ghat2'):                    # the river steps at sunset
        c.cam(1.0 + 0.05 * u, 540, 1000)
        prints = 1.0 if sid == 'ghat2' else 0.0
        ghat_set(c, t, prints=prints, ripples=[(T['ghat2'] - 0.8, 560)])
        look = track(t, [(T['ghat'], 0.0), (T['payal'] - 0.1, 0.0), (T['payal'] + 0.3, 0.6)])
        P = dict(V0, smile=0.25, brow=0.1, headturn=look * 0.5)
        if sid == 'ghat2':
            P = track(t, [(T['ghat2'], dict(V0, smile=-0.2, brow=0.8, la1=20, ra1=20)),
                          (T['l6'] + 0.5, dict(V0, smile=-0.4, brow=1.0, la1=34, la2=-30, ra1=34, ra2=-30))])
        SHEKHAR.draw(c, t=t, **SHEK_GHAT.at(t), **alive(P, t))
        img = toon.night(c.out(), 0.3, tint=(1.0, 0.8, 0.82), vignette=0.55, glows=[(*scr(c, 900, 820), 520 * c.z, (1.0, 0.8, 0.55), 0.4)])
    elif sid == 'steps':
        c.cam(1.0 + 0.08 * u, 540, 960 + 80 * u)
        prog = min(1.0, lt / max(0.8, d - 0.6))
        footprints_insert(c, t, prog, T['ghat2'] - 0.55)
        img = toon.night(c.out(), 0.3, tint=(1.0, 0.82, 0.84), vignette=0.7)
    elif sid == 'meher':                              # night at the gate: Meher Ali shouts at the palace
        c.cam(1.0 + 0.06 * u, 560, 1050)
        ln = 1.0 if math.sin(t * 7) + math.sin(t * 2.9) < 1.7 else 0.5
        gate_set(c, t, night=True, lantern=ln)
        shout = dict(V0, la1=150, la2=30, ra1=150, ra2=30, brow=-0.8, smile=-0.6, lean=-6, head=-8)
        P = track(t, [(T['meher'], dict(V0, brow=0.4, smile=-0.2, la1=30, ra1=20)), (T['l7'] - 0.3, dict(V0, brow=0.2, la1=20, ra1=20)),
                      (T['l7'] + 0.1, shout), (T['l7'] + L(7)['dur'], shout), (T['hall'], dict(shout, la1=60, ra1=60))])
        P = alive(P, t, 0.9, 'meher')
        if T['l7'] < t < T['l7'] + L(7)['dur']:
            P['head'] += 5 * math.sin(t * 11)
            P['la1'] += 10 * math.sin(t * 8)
            P['ra1'] += 10 * math.sin(t * 8 + 1)
        wk = MEHER_GATE.at(t)
        info = MEHER.draw(c, t=t, **wk, **P)
        beard(c, info, wk['s'])
        img = toon.night(c.out(), 1.0, tint=VIOLET, glows=[(*scr(c, 800, 870), 380 * c.z, LAMP, 0.9 * ln), (*scr(c, 860, 220), 300 * c.z, MOON, 0.4),
                                                          (*scr(c, 540, 1000), 380 * c.z, LAMP, 0.35),
                                                          (*scr(c, wk['x'] + 60, wk['y'] - 600), 650 * c.z, LAMP, 0.55 * ln)])
    elif sid == 'hall':                               # midnight: the lamps light themselves, the perfume
        c.cam(1.0 + 0.07 * u, 540, 1000)
        lamps = ease(min(1.0, max(0.0, (t - T['hall'] - 0.6) / (T['l8'] + L(8)['dur'] - T['hall'] - 0.6))))
        mist = ease(min(1.0, max(0.0, (t - T['l8'] - wt(8, 'इत्र') + 0.3) / 1.5)))
        lit = hall_set(c, t, lamps, mist)
        wk = SHEK_HALL.at(t)
        look = track(t, [(T['hall'], 0.0), (T['l8'] + 1.0, -0.4), (T['l8'] + 2.4, 0.5), (T['stairs'], 0.3)])
        info = SHEKHAR.draw(c, t=t, **wk, **alive(dict(V0, ra1=40, ra2=60, brow=0.6, smile=0.0, headturn=look), t))
        lx, ly = lantern(c, info, wk['s'])
        glows = [(*scr(c, lx, ly), 420 * c.z, LAMP, 0.9), (*scr(c, 540, 640), 300 * c.z, MOON, 0.45)]
        glows += [(*scr(c, x, y), 230 * c.z, LAMP, 0.85 * a) for x, y, a in lit]
        img = toon.night(c.out(), 1.0, tint=VIOLET, glows=glows)
    else:                                             # the stairs: the veiled lady, then she goes up into the dark
        c.cam(1.0 + 0.1 * u, 540, 1000 - 60 * u)
        stairs_set(c, t)
        away = ease(min(1.0, max(0.0, (t - T['away']) / 0.6)))
        rise = ease(min(1.0, max(0.0, (t - T['away'] - 0.3) / 1.6)))
        hand = ease(min(1.0, max(0.0, (t - T['l9'] - 0.4) / 0.8))) * (1 - away)
        a_in = ease(min(1.0, lt / 0.9))
        base = c.im.copy()
        g = veiled_lady(c, 540, 836 - 40 * rise, 600 - 80 * rise, t, away=away, hand=hand, lift=10 + 6 * math.sin(t * 1.7))
        fade = a_in * (1 - 0.85 * rise)
        c.im = (base * (1 - fade) + c.im * fade).astype(np.uint8)
        wk = SHEK_STAIRS.at(t)
        wk['back'] = True
        info = SHEKHAR.draw(c, t=t, **wk, **alive(dict(V0, la1=14, ra1=40, ra2=60), t))
        lx, ly = lantern(c, info, wk['s'], on=1.0)
        glows = [(*scr(c, lx, ly), 520 * c.z, LAMP, 0.9), (*scr(c, 60, 1470), 260 * c.z, LAMP, 0.8), (*scr(c, 1020, 1470), 260 * c.z, LAMP, 0.8)]
        if g:
            glows.append((*scr(c, *g), 260 * c.z, (1.0, 0.94, 0.8), 0.9 * fade * (1 - away)))
        img = toon.night(c.out(), 1.0, tint=VIOLET, glows=glows)
    return img, s, flash


class Composer:
    def __init__(self):
        self.badge = pill('रात की कहानी · PART 1', font(POP_B, 34))
        self.title = plain('भूखा महल', font(POP_B, 130), fg=(250, 238, 214, 255), stroke=9)
        self.credit = plain('टैगोर की "क्षुधित पाषाण" पर आधारित', font(POP_M, 40), fg=(250, 238, 214, 235), stroke=4)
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
        elif lt < 0.1:
            x *= 0.4 + 6 * lt
        out = np.ascontiguousarray(np.clip(x, 0, 255).astype(np.uint8))
        if t >= T['card']:
            out = self.card.draw(out, t - T['card'])
        blit(out, self.badge, W // 2 - self.badge.shape[1] // 2, 60, 1.0)
        a = min(1.0, max(0.0, (t - 0.4) / 0.3), max(0.0, (T['gate'] - 0.2 - t) / 0.4))
        if a > 0:
            blit(out, self.title, W // 2 - self.title.shape[1] // 2, 250 - self.title.shape[0] // 2, a)
            blit(out, self.credit, W // 2 - self.credit.shape[1] // 2, 360 - self.credit.shape[0] // 2, a)
        if t < T['card']:
            for it in self.subs:
                if it['start'] - 0.05 <= t < it['end']:
                    k = sum(1 for v in it['times'] if v <= t) - 1
                    im = it['states'][k + 1]
                    fade = min(1.0, (t - it['start'] + 0.05) / 0.12, (it['end'] - t) / 0.12)
                    sy = {'river': 1700, 'gate': 1780, 'talk': 1780, 'ghat': 1760, 'ghat2': 1760, 'steps': 1500, 'meher': 1790, 'hall': 1790,
                          'stairs': 1460}.get(s['id'], 1700)
                    sy = min(sy, 1830 - im.shape[0] // 2)
                    blit(out, im, W // 2 - im.shape[1] // 2, sy - im.shape[0] // 2, fade)
        blit(out, self.handle, W // 2 - self.handle.shape[1] // 2, 1866, 1.0)
        return out


# ================================================================== sound
def ghost_voice(a):
    x = a + sfx.lp(a, 200) * 0.5
    x = x / (np.abs(x).max() + 1e-6) * 0.85
    return sfx.reverb(x, 0.42, sfx.IR_HALL)


def water(d):
    """The river lapping at the steps."""
    tt = np.arange(int(d * SR)) / SR
    n = np.random.default_rng(9).normal(0, 1, len(tt))
    x = sfx.lp(n, 500) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.35 * tt) ** 2) * 2.0
    return np.stack([x, np.roll(x, 400)]) * 0.5


def birds(d):
    """Day birds: a few short chirps."""
    tt = np.arange(int(d * SR)) / SR
    x = np.zeros(len(tt))
    r = np.random.default_rng(2)
    for t0 in np.arange(0.3, d, 0.9):
        t1 = t0 + r.uniform(0, 0.5)
        for q in range(r.integers(2, 4)):
            s = int((t1 + q * 0.11) * SR)
            n = int(0.07 * SR)
            if s + n >= len(x):
                break
            u = np.arange(n) / SR
            f = r.uniform(2800, 4200) * (1 + 0.4 * u / 0.07)
            x[s:s + n] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * u / 0.07) * 0.2
    return np.stack([x, np.roll(x, 300)])


def splash():
    tt = np.arange(int(0.9 * SR)) / SR
    n = np.random.default_rng(4).normal(0, 1, len(tt))
    x = sfx.bp(n, 400, 5000) * np.exp(-tt / 0.18) * 0.8 + sfx.lp(n, 300) * np.exp(-tt / 0.3) * 0.8
    return sfx.reverb(x, 0.25, sfx.IR_HALL)


def lamp_on():
    """A small flame catching: a soft puff and a tiny bell-like ring."""
    tt = np.arange(int(0.6 * SR)) / SR
    n = np.random.default_rng(6).normal(0, 1, len(tt))
    x = sfx.bp(n, 800, 3000) * np.exp(-tt / 0.06) * 0.4 + np.sin(2 * np.pi * 1760 * tt) * np.exp(-tt / 0.25) * 0.12
    return sfx.reverb(x, 0.5, sfx.IR_HALL)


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
        if Lr['who'] == 'woh':
            wsp, lead = sfx.ghost_whisper(a)
            put(wsp, Lr['start'] - lead, 1.2, pan=0.0)
            put(ghost_voice(a), Lr['start'], 0.5)
        elif Lr['who'] == 'meher':
            put(sfx.reverb(a / (np.abs(a).max() + 1e-6) * 0.85, 0.4, sfx.IR_HALL), Lr['start'], 1.0, pan=0.15)
        else:
            put(sfx.voice(a), Lr['start'], 1.0)
        vo[int(Lr['start'] * SR):int((Lr['start'] + Lr['dur']) * SR)] = 1
    env = smooth(smooth(vo, int(SR * 0.12)), int(SR * 0.12))
    duck = 1 - 0.5 * np.clip(env, 0, 1)
    m = n
    fade = np.clip(np.arange(m) / (SR * 1.0), 0, 1)
    quiet = np.ones(m)                                 # everything holds its breath before she speaks, and under the card
    for a_, b_ in ((T['l9'] - 0.6, T['l9']), (T['card'] + 0.3, TOTAL + 1)):
        quiet[int(a_ * SR):int(min(m, b_ * SR))] = 0.25
    quiet = smooth(quiet, int(SR * 0.3))

    def bed(x, a_, b_, g, f=0.6):
        k = np.zeros(m)
        k[int(a_ * SR):int(min(m, b_ * SR))] = 1.0
        k = smooth(k, int(SR * f))
        mm = min(m, x.shape[1])
        out[:, :mm] += x[:, :mm] * g * k[:mm] * duck[:mm] * quiet[:mm] * fade[:mm]

    wt_ = water(TOTAL + 1)
    bed(wt_, 0, T['gate'], 0.5)
    bed(wt_, T['ghat'], T['meher'], 0.6)
    bed(birds(TOTAL + 1), T['gate'], T['ghat'], 0.35)
    bed(sfx.crickets(TOTAL + 1), T['meher'], TOTAL, 0.8)
    bed(sfx.wind(TOTAL + 1, 0.5), T['meher'], TOTAL, 0.3)
    tn = sfx.tune(TOTAL + 1, 'eerie', seed=95)        # this story's own music-box tune (the same seed in all 3 parts)
    m2 = min(m, tn.shape[1])
    out[:, :m2] += tn[:, :m2] * 0.14 * quiet[:m2] * (1 - 0.35 * np.clip(env[:m2], 0, 1)) * fade[:m2]
    for k in range(4):
        put(sfx.footstep(0.6), T['gate'] + 0.1 + k * 0.6, 0.3, pan=-0.3)
    put(sfx.anklet(), T['payal'] - 0.05, 0.6, pan=0.2)
    put(sfx.anklet(), T['payal'] + 0.6, 0.5, pan=0.1)
    put(sfx.anklet(), T['steps'] + 0.4, 0.55)
    put(splash(), T['ghat2'] - 0.55, 0.6)
    put(sfx.sting(), T['l6'] + L(6)['dur'] * 0.5, 0.3)
    put(sfx.whoosh(0.6), T['meher'] + 0.05, 0.3)
    nl = 6
    span = T['l8'] + L(8)['dur'] - T['hall'] - 0.6
    for i in range(nl):
        put(lamp_on(), T['hall'] + 0.6 + span * (i + 0.5) / nl, 0.35, pan=(i - 2.5) / 4)
    put(sfx.choir(3.0), T['l8'] + wt(8, 'इत्र'), 0.25)
    put(sfx.anklet(), T['stairs'] + 0.3, 0.45)
    put(sfx.riser(1.5), T['away'] - 1.0, 0.25)
    put(sfx.strings(), T['away'], 0.5)
    put(sfx.anklet(), T['away'] + 0.5, 0.35, pan=0.2)
    put(sfx.footstep(1.0), T['step'] + 0.3, 0.5)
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
        line, bad = variety(SHOTS, TOTAL)
        print(line)
        for b in bad:
            print('  FIX:', b)
        print({k: round(v, 2) for k, v in T.items()})
        print('PAD', round(PAD, 2), 'TOTAL', round(TOTAL, 2))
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
        final = out / 'Raat_ki_Kahani_Bhookha_Mahal_Part1.mp4'
        tmp = out / 'final.part.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(vid), '-i', str(HERE / 'mix.wav'), '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                        '-shortest', '-movflags', '+faststart', str(tmp)], check=True)
        os.replace(tmp, final)
        print('done', final, round(TOTAL, 2))


if __name__ == '__main__':
    main(sys.argv[1:])
