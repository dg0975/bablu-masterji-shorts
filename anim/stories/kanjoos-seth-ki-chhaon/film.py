"""'Kanjoos Seth ki Chhaon': a ~4.5-minute Sunday story in the flat cartoon look (anim/gn/toon.py), the demo of the
weekend long videos. The script (every line, shot and pause) is in script.py.

    python3 film.py plan            # print the timeline
    python3 film.py stills 3.2,9.5  # check frames
    python3 film.py video           # draw, mix, mux -> out/

Story: Seth Dhaniram, the stingiest man in Sonpur, even charges old Bhola Kaka rent for the neem tree's shade. Kamla,
who runs the tea stall across the chowk, gives tea on credit to everyone. One evening a storm blows the roof off the
Seth's shop; the people he charged carry his grain sacks to Kamla's stall. Next morning a board on the tree says
"shade free, tea free, from Seth Dhaniram"... in small letters, "only on Sundays".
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
import script as SC  # noqa: E402
import places  # noqa: E402
from build import (font, layout_words, render_text_block, blit, pill, plain, write_wav, smooth, EndText,  # noqa: E402
                   KALAM, POP_B, POP_M, RED, W, H, FPS, SR)
from gn import toon  # noqa: E402
from gn.toon import mixc  # noqa: E402
from gn.rigs import track, ease, ease_out  # noqa: E402

WIDE = os.environ.get('WIDE') == '1'                  # 16:9 (1920x1080) for the YouTube long video; else 9:16
FW, FH = (1920, 1080) if WIDE else (W, H)


class WideCanvas(toon.Canvas):
    """16:9 canvas over the same world: the camera is free (no clamping to a 1080x1920 world)."""
    def cam(self, z, cx, cy):
        self.z, self.cx, self.cy = z, cx, cy


def new_canvas():
    return WideCanvas(FW, FH) if WIDE else toon.Canvas(W, H)


VOICE = HERE / 'voice' / 'lines.json'
if VOICE.exists():
    LINES = json.loads(VOICE.read_text())
else:                                                   # before the voice exists: estimated lengths, for stills only
    LINES = []
    for k, x in enumerate(SC.LINES):
        ws = x[2].split()
        LINES.append(dict(key=f'L{k + 1}', text=x[2], dur=0.36 * len(ws) + 0.3,
                          words=[dict(w=w, t=0.36 * i, d=0.33) for i, w in enumerate(ws)]))

# ---------------------------------------------------------------- the people (each a different shape)
SETH = toon.Villager(skin='#c48a5c', kurta='#efe1b4', lower='#f4f0e6', hair='#3a3236', moustache='#1c1512', glasses=True,
                     belly=1.0, collar='#8a2f2f', face='round', eye=0.85, sleeves='full')
KAMLA = toon.Villager(skin='#b9774f', kurta='#f2b134', lower='#c2185b', lower_kind='saree', hair='#1a1214', hair_style='bun',
                      scarf='#c2185b', face='round', eye=1.0)
BHOLA = toon.Villager(skin='#a8704a', kurta='#8fa3b8', lower='#e9e3d3', turban='#c8402f', old=True, face='long', eye=0.8,
                      stubble=True, scarf='#d9a63a', sleeves='half')
GOLU = toon.Villager(skin='#c98d5f', kurta='#3aa35b', lower='#36445e', lower_kind='pants', hair='#18120f', face='round', eye=1.2,
                     sleeves='half')
PEOPLE = dict(seth=SETH, kamla=KAMLA, bhola=BHOLA, golu=GOLU)
SCALE = dict(seth=0.85, kamla=0.84, bhola=0.9, golu=0.6)


def read_wav(path):
    o = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'],
                       capture_output=True, check=True).stdout
    return np.frombuffer(o, np.int16).astype(np.float64) / 32768


# ================================================================== timeline
def plan():
    t, T, lines, shots, n = 0.0, {}, [], [], 0
    for kind, who, txt, mood, shot, pre, post, act in SC.S:
        t += pre
        if kind == 'beat':
            T[who] = t
            shots.append(dict(id=shot, start=t, act=act, ev=who))
            t += post
        else:
            n += 1
            Lr = LINES[n - 1]
            T[f'l{n}'] = t
            lines.append(dict(n=n, who=who, start=t, shot=shot, act=act, **Lr))
            shots.append(dict(id=shot, start=t, act=act, ln=n))
            t += Lr['dur'] + post
    T['card'] = t + 0.3
    T['end'] = T['card'] + EndText.LEN + 0.2
    merged = []
    for s in shots:                                   # one shot per run of the same view
        if merged and merged[-1]['id'] == s['id'] and merged[-1]['act'] == s['act']:
            continue
        merged.append(s)
    for i, s in enumerate(merged):
        s['end'] = merged[i + 1]['start'] if i + 1 < len(merged) else T['end']
    return merged, lines, T


SHOTS, VLINES, T = plan()
TOTAL = T['end']
TALK = {}


def L(n):
    return VLINES[n - 1]


def lend(n):
    return L(n)['start'] + L(n)['dur']


def act_at(t):
    if t < T['storm_in']:
        return 'day'
    return 'evening' if t < T['night_to_day'] else 'morning'


def mouth(who, t):
    for Lr in VLINES:
        if Lr['who'] == who and Lr['start'] <= t < Lr['start'] + Lr['dur']:
            if Lr['n'] not in TALK:
                wav = HERE / 'voice' / f"{Lr['key']}.wav"
                TALK[Lr['n']] = toon.talk_curve(read_wav(wav), SR, FPS) if wav.exists() else \
                    np.abs(np.sin(np.arange(int(Lr['dur'] * FPS)) * 0.9)) * 0.8
            cur = TALK[Lr['n']]
            return float(cur[min(len(cur) - 1, int((t - Lr['start']) * FPS))])
    return 0.0


def speaking(who, t):
    return any(Lr['who'] == who and Lr['start'] <= t < Lr['start'] + Lr['dur'] for Lr in VLINES)


def current_speaker(t):
    for Lr in VLINES:
        if Lr['start'] - 0.2 <= t < Lr['start'] + Lr['dur'] + 0.3 and Lr['who'] != 'narrator':
            return Lr['who']
    return None


# ================================================================== the place: Sonpur chowk
HOR = 760
SHOP_X1, TAPRI_X0 = 440, 690
COUNTER_Y = 1300


def roof_pts(fly):
    """Thatched roof of the shop; fly 0..1 = carried away by the storm (up and to the left, spinning)."""
    pts = [(-30, 700), (40, 600), (230, 540), (420, 600), (470, 700)]
    if fly <= 0:
        return pts
    cx, cy = 220, 620
    a = -2.4 * fly
    dx, dy = -900 * fly, -760 * fly - 200 * fly * fly
    return [(cx + (x - cx) * math.cos(a) - (y - cy) * math.sin(a) + dx, cy + (x - cx) * math.sin(a) + (y - cy) * math.cos(a) + dy)
            for x, y in pts]


def chowk_back(c, t, act, fly=0.0, wind=0.0, board=False):
    day = act == 'day'
    morn = act == 'morning'
    eve = act == 'evening'
    if eve:
        c.vgrad(0, HOR + 60, '#3b4458', '#7d8597')
    elif morn:
        c.vgrad(0, HOR + 60, '#f3b27a', '#fde7c0')
    else:
        c.vgrad(0, HOR + 60, '#4fa3e3', '#cfeaff')
    if day:
        c.oval(880, 170, 120, 120, '#fff1b8', 0)
        c.oval(880, 170, 76, 76, '#ffd84a', 0)
    if morn:
        c.oval(170, HOR - 40, 200, 150, '#fff0c8', 0)
        c.oval(170, HOR - 30, 90, 90, '#ffd27a', 0)
    for k, (cx, cy, r) in enumerate(((180, 130, 110), (600, 90, 140), (960, 300, 120), (380, 300, 90), (-420, 420, 120), (1450, 380, 130),
                                    (-200, 560, 90), (1650, 560, 100))):
        dx = ((14 + 60 * wind) * t + 47 * k) % 160 - 80
        col = '#5a6378' if eve else ('#fff6e6' if morn else '#ffffff')
        c.oval(cx + dx, cy, r * 1.3, r * 0.42, col, 0)
        c.oval(cx + dx + r * 0.4, cy - r * 0.2, r * 0.6, r * 0.4, col, 0)
    if day or morn:                                   # birds
        for k in range(4):
            bx = (90 * t + 230 * k) % 2600 - 700
            by = 230 + 40 * math.sin(t * 0.7 + k) + 30 * k
            fl = 10 * math.sin(t * 9 + k)
            c.stroke([(bx - 18, by - fl), (bx, by), (bx + 18, by - fl)], 3.5, '#3a3a44')
    hills = '#7f9a8c' if day else ('#4d5868' if eve else '#a7b08f')
    c.blob([(-900, HOR + 40), (-900, HOR - 60), (-560, HOR - 110), (-260, HOR - 50), (-60, HOR - 40), (200, HOR - 90), (430, HOR - 40),
            (640, HOR - 100), (880, HOR - 50), (1140, HOR - 90), (1400, HOR - 40), (1700, HOR - 110), (2000, HOR - 60), (2000, HOR + 40)], hills, 0)
    field = '#9bc15a' if day else ('#5d6b4a' if eve else '#b9c86a')
    c.poly([(-900, HOR), (2000, HOR), (2000, 1480), (-900, 1480)], field, 0)
    for k in range(-6, 15):
        c.stroke([(-40 + k * 150, HOR + 10), (-200 + k * 190, 1480)], 2.5, mixc(field, '#3a4a20', 0.25))
    ground = '#d8b47a' if not eve else '#8f7a5a'
    c.poly([(-900, 1440), (2000, 1440), (2000, 1920), (-900, 1920)], ground, 0)
    if WIDE:
        side_houses(c, t, act, wind)
    for px, py, r in ((120, 1820, 40), (480, 1880, 30), (900, 1830, 36), (700, 1500, 20), (300, 1520, 22)):
        c.oval(px, py, r, r * 0.35, mixc(ground, '#6b5030', 0.25), 0)
    if eve:                                           # puddles, rippling
        for k, (px, py, rx) in enumerate(((260, 1780, 170), (760, 1830, 150), (520, 1620, 90))):
            c.oval(px, py, rx, rx * 0.18, '#6f86a3', 2.5, '#4d6078')
            u = (t * 1.2 + 0.31 * k) % 1.0
            c.oval(px, py, rx * 0.6 * u, rx * 0.11 * u, None, 2, '#c6d4e6')
    # neem trunk and crown
    sw = (4 + 26 * wind) * math.sin(t * (1.1 + 2.2 * wind)) + 8 * wind * math.sin(t * 5.3)
    c.poly([(500, 1560), (610, 1560), (590, 1120), (600, 760), (540, 720), (512, 1120)], '#7a5536', 3)
    for pts in ([(560, 900), (420, 760), (330, 700)], [(575, 860), (720, 740), (800, 700)], [(560, 1000), (470, 960)]):
        c.tube([(x + sw * (900 - y) / 600, y) for x, y in pts], 30, '#7a5536', 3)
    c.stroke([(530, 1500), (545, 1300), (532, 1150)], 3, '#5a3d25')
    c.stroke([(590, 1460), (580, 1250)], 3, '#5a3d25')
    leaf = '#3f8f3a' if day else ('#2d5136' if eve else '#4f9a42')
    leaf2 = mixc(leaf, '#ffffff', 0.12)
    for k, (cx, cy, r) in enumerate(((560, 420, 260), (330, 560, 190), (800, 560, 200), (450, 300, 170), (700, 330, 180), (220, 690, 120),
                                    (900, 700, 120), (560, 640, 210))):
        d = sw * (1 - cy / 900) * 1.4 + 3 * math.sin(t * 1.7 + k)
        c.oval(cx + d, cy, r, r * 0.8, leaf if k % 2 == 0 else leaf2, 3, '#1f4a22')
    for k in range(26):                               # small leaf clusters on the crown edge
        a = k / 26 * 2 * math.pi
        cx, cy = 560 + 430 * math.cos(a), 520 + 300 * math.sin(a) * (1 if math.sin(a) < 0 else 0.6)
        c.oval(cx + sw * 0.8, cy, 36, 26, leaf2, 2, '#1f4a22')
    if board:                                         # the new board on the trunk (its words are drawn by the Composer)
        c.tube([(470, 765), (640, 765)], 8, '#5a3d25', 0)
        c.poly([(430, 780), (690, 780), (690, 950), (430, 950)], '#f6e7b8', 4, '#6b4a2e')
        c.poly([(442, 792), (678, 792), (678, 938), (442, 938)], None, 2, '#b98f58')
    # the shop (left): back wall, shelves with sacks and jars, the open front
    c.poly([(0, 690), (SHOP_X1, 690), (SHOP_X1, 1480), (0, 1480)], '#d9925b', 3)
    c.poly([(30, 720), (410, 720), (410, 1300), (30, 1300)], '#6b4a33', 3)
    for y in (850, 1000):
        c.poly([(40, y), (400, y), (400, y + 16), (40, y + 16)], '#a3764a', 2)
        for k in range(5):
            x = 70 + k * 72
            c.poly([(x - 22, y - 64), (x + 22, y - 64), (x + 26, y), (x - 26, y)], ['#e5b33e', '#c7553a', '#e8e1c8', '#6fae4a', '#d98a3a'][k],
                   2.5)
            c.oval(x, y - 64, 18, 6, '#ffffff', 2)
    for k, x in enumerate((90, 200, 310)):            # grain sacks on the floor
        if fly > 0 and t > T.get('carry', 1e9) + 0.6 + 1.2 * k:
            continue
        c.blob([(x - 52, 1300), (x - 48, 1180), (x - 20, 1150), (x + 20, 1150), (x + 48, 1180), (x + 52, 1300)], '#c9a46a', 3, n=4)
        c.stroke([(x - 30, 1160), (x, 1175), (x + 30, 1160)], 3, '#8a6a3e')
    c.poly([(150, 610), (300, 610), (300, 668), (150, 668)], '#8a2f2f', 3)        # the shop sign
    rp = roof_pts(fly)
    if fly < 1:
        c.blob(rp, '#c99b3d', 3, n=4)
        for k in range(10):
            x0 = rp[0][0] + (rp[-1][0] - rp[0][0]) * k / 9
            y0 = rp[0][1] + (rp[-1][1] - rp[0][1]) * k / 9
            c.stroke([(x0, y0), (rp[2][0] + (x0 - rp[2][0]) * 0.3, rp[2][1] + (y0 - rp[2][1]) * 0.3)], 2.2, '#a67c2c')
    # the tea stall (right): tin roof on poles, shelf with jars and glasses
    c.poly([(TAPRI_X0 + 20, 760), (1080, 760), (1080, 1480), (TAPRI_X0 + 20, 1480)], '#7d5a3c', 3)
    c.poly([(TAPRI_X0 + 50, 800), (1060, 800), (1060, 1300), (TAPRI_X0 + 50, 1300)], '#5a3f2a', 3)
    c.poly([(TAPRI_X0 + 70, 960), (1040, 960), (1040, 976), (TAPRI_X0 + 70, 976)], '#a3764a', 2)
    for k in range(6):
        x = TAPRI_X0 + 110 + k * 52
        c.poly([(x - 14, 900), (x + 14, 900), (x + 12, 960), (x - 12, 960)], '#e6f2f8', 2.5)
        c.poly([(x - 12, 930), (x + 12, 930), (x + 12, 958), (x - 12, 958)], '#c98a3a', 0)
    tilt = 6 * wind * math.sin(t * 7)
    c.poly([(TAPRI_X0, 760 + tilt), (1090, 700 - tilt), (1090, 740 - tilt), (TAPRI_X0, 800 + tilt)], '#9aa4ae', 3)
    for k in range(9):
        x = TAPRI_X0 + 20 + k * 45
        c.stroke([(x, 762 + tilt - (x - TAPRI_X0) * 0.15), (x, 798 + tilt - (x - TAPRI_X0) * 0.15)], 2, '#6d7680')
    for x in (TAPRI_X0 + 10, 1068):
        c.tube([(x, 790), (x, 1480)], 16, '#6b4a2e', 2.5)
    c.poly([(TAPRI_X0 + 60, 690), (TAPRI_X0 + 300, 690), (TAPRI_X0 + 300, 740), (TAPRI_X0 + 60, 740)], '#2e7d6e', 3)   # stall sign


def side_houses(c, t, act, wind):
    """Only in 16:9: the rest of the chowk. Left: a mud house with a tiled roof, a charpai and clay pots.
    Right: a hand pump, a haystack and another house."""
    eve, morn = act == 'evening', act == 'morning'
    wall, wall2 = ('#c98f5b', '#a8703f') if not eve else ('#8c6a4c', '#6f5238')
    c.poly([(-680, 980), (-90, 980), (-90, 1480), (-680, 1480)], wall, 3)
    c.poly([(-720, 990), (-385, 820), (-50, 990)], '#a8462e' if not eve else '#7a3a2a', 3)
    for k in range(7):
        c.stroke([(-690 + k * 95, 985), (-385 + (k - 3) * 30, 830)], 2.5, '#7a2f1e')
    c.poly([(-450, 1220), (-330, 1220), (-330, 1480), (-450, 1480)], '#6b4a2e', 3)
    c.oval(-345, 1350, 6, 6, '#e8c24a', 0)
    c.poly([(-620, 1100), (-520, 1100), (-520, 1190), (-620, 1190)], '#3d2c22' if not morn else '#ffe7a8', 3)
    c.stroke([(-570, 1100), (-570, 1190)], 3, '#6b4a2e')
    c.poly([(-240, 1100), (-140, 1100), (-140, 1190), (-240, 1190)], '#3d2c22', 3)
    # charpai and pots
    c.poly([(-640, 1600), (-300, 1600), (-280, 1640), (-620, 1640)], '#b98a4e', 3)
    for k in range(9):
        c.stroke([(-620 + k * 38, 1604), (-600 + k * 38, 1636)], 2, '#7a5530')
    for x in (-628, -292):
        c.tube([(x, 1640), (x, 1700)], 14, '#6b4a2e', 2)
    for k, x in enumerate((-200, -150)):
        c.oval(x, 1600 - 10 * k, 34 - 6 * k, 30 - 6 * k, '#b5653a', 3)
        c.oval(x, 1574 - 10 * k, 16, 6, '#7a3f1a', 2)
    # hand pump
    c.tube([(1160, 1640), (1160, 1500)], 18, '#3f6f8f', 3)
    c.tube([(1160, 1500), (1240, 1470 + 20 * math.sin(t * 0.8))], 10, '#3f6f8f', 2.5)
    c.tube([(1160, 1540), (1120, 1560)], 12, '#3f6f8f', 2.5)
    c.oval(1160, 1650, 60, 14, '#7d8b96', 2.5)
    # haystack
    sw = 6 * wind * math.sin(t * 6)
    c.blob([(1250, 1640), (1270 + sw, 1460), (1360 + sw, 1380), (1450 + sw, 1460), (1470, 1640)], '#d9b44a' if not eve else '#9c8440', 3, n=5)
    for k in range(6):
        c.stroke([(1290 + k * 30, 1630), (1300 + k * 26 + sw, 1470 + 12 * (k % 2))], 2, '#a8862e')
    # the house on the right
    c.poly([(1520, 1020), (1900, 1020), (1900, 1480), (1520, 1480)], wall2, 3)
    c.poly([(1490, 1030), (1710, 900), (1930, 1030)], '#c99b3d' if not eve else '#8a7034', 3)
    c.poly([(1640, 1260), (1760, 1260), (1760, 1480), (1640, 1480)], '#5a3d25', 3)
    c.poly([(1560, 1110), (1620, 1110), (1620, 1170), (1560, 1170)], '#3d2c22', 3)


def chowk_front(c, t, act, kettle=True):
    eve = act == 'evening'
    # shop counter with a brass scale and a coin box
    c.poly([(0, COUNTER_Y), (SHOP_X1 + 10, COUNTER_Y), (SHOP_X1 + 10, 1480), (0, 1480)], '#a8743f', 3)
    c.poly([(0, COUNTER_Y), (SHOP_X1 + 10, COUNTER_Y), (SHOP_X1 + 10, COUNTER_Y + 22), (0, COUNTER_Y + 22)], '#c48f55', 3)
    for k in range(4):
        c.stroke([(20 + k * 110, COUNTER_Y + 40), (20 + k * 110, 1470)], 2.5, '#8a5a2e')
    c.stroke([(360, COUNTER_Y - 120), (360, COUNTER_Y)], 4, '#6b4a22')
    c.stroke([(300, COUNTER_Y - 120), (420, COUNTER_Y - 120)], 4, '#6b4a22')
    for x in (300, 420):
        c.stroke([(x, COUNTER_Y - 120), (x - 22, COUNTER_Y - 60), (x + 22, COUNTER_Y - 60), (x, COUNTER_Y - 120)], 2, '#6b4a22')
        c.oval(x, COUNTER_Y - 58, 30, 9, '#d9a730', 2.5)
    c.poly([(60, COUNTER_Y - 50), (150, COUNTER_Y - 50), (150, COUNTER_Y), (60, COUNTER_Y)], '#5a3d25', 2.5)
    # tea stall counter with the clay stove, the kettle and its steam
    c.poly([(TAPRI_X0, COUNTER_Y), (1080, COUNTER_Y), (1080, 1480), (TAPRI_X0, 1480)], '#8d6e4f', 3)
    c.poly([(TAPRI_X0, COUNTER_Y), (1080, COUNTER_Y), (1080, COUNTER_Y + 20), (TAPRI_X0, COUNTER_Y + 20)], '#b08a62', 3)
    sx = TAPRI_X0 + 90
    c.poly([(sx - 60, COUNTER_Y - 70), (sx + 60, COUNTER_Y - 70), (sx + 70, COUNTER_Y), (sx - 70, COUNTER_Y)], '#a0522d', 3)
    if not eve or t > T['calm']:
        for k in range(3):
            fl = 1 + 0.2 * math.sin(t * 13 + k * 2)
            c.blob([(sx - 30 + k * 30 - 10, COUNTER_Y - 70), (sx - 30 + k * 30, COUNTER_Y - 70 - 34 * fl), (sx - 30 + k * 30 + 10, COUNTER_Y - 70)],
                   '#ff8a1e', 0, n=4)
    if kettle:
        c.blob([(sx - 46, COUNTER_Y - 76), (sx - 50, COUNTER_Y - 140), (sx - 20, COUNTER_Y - 168), (sx + 20, COUNTER_Y - 168), (sx + 50, COUNTER_Y - 140),
                (sx + 46, COUNTER_Y - 76)], '#7d8590', 3, n=4)
        c.tube([(sx + 46, COUNTER_Y - 120), (sx + 84, COUNTER_Y - 150)], 10, '#7d8590', 2.5)
        c.oval(sx, COUNTER_Y - 172, 16, 8, '#5d646e', 2)
        if not eve or t > T['calm']:
            for k in range(4):
                u = (t * 0.45 + k * 0.25) % 1.0
                c.oval(sx + 84 + 30 * u + 12 * math.sin(t * 2 + k), COUNTER_Y - 160 - 150 * u, 14 + 22 * u, 10 + 16 * u,
                       mixc('#ffffff', '#cfd6dd', u), 0)
    for k in range(3):                                # little clay cups
        x = TAPRI_X0 + 220 + k * 44
        c.poly([(x - 14, COUNTER_Y - 36), (x + 14, COUNTER_Y - 36), (x + 10, COUNTER_Y), (x - 10, COUNTER_Y)], '#b5653a', 2)
    # the bench in front of the stall
    c.poly([(640, 1590), (960, 1590), (960, 1616), (640, 1616)], '#8a6238', 3)
    for x in (664, 936):
        c.tube([(x, 1616), (x, 1690)], 16, '#6b4a2e', 2.5)


def rain_on(c, t, k=1.0):
    box = None
    if WIDE:                                          # rain over what the camera sees
        hw, hh = c.w / 2 / c.z, c.h / 2 / c.z
        box = (c.cx - hw - 300, c.cy - hh - 150, c.cx + hw + 100, c.cy + hh + 150)
    toon.rain(c, t, n=int(150 * k), seed=3, wind=0.45, length=70, color='#c9d6e8', box=box)


def flying_leaves(c, t, k=1.0):
    for i in range(int(14 * k)):
        u = (t * 0.55 + i * 0.071) % 1.0
        x = (1800 - 2600 * u) if WIDE else (1150 - 1350 * u)
        y = 300 + (i * 97) % 900 + 80 * math.sin(t * 3 + i)
        c.oval(x, y, 14, 7, '#4f7d3a', 1.5, '#1f4a22', rot=t * 6 + i)


# ================================================================== the people's movement and acting
def walk_x(t, keys):
    """x along eased keyframes, and how fast it is changing (for the step cycle and facing)."""
    x = track(t, keys)
    x2 = track(t + 1 / 30, keys)
    return x, (x2 - x) * 30


def alive(P, who, t, ph):
    m = mouth(who, t)
    P = dict(P)
    P['bob'] = P.get('bob', 0) + 4 * math.sin(2 * math.pi * t / 3.1 + ph) + 6 * m
    P['lean'] = P.get('lean', 0) + 0.8 * math.sin(2 * math.pi * t / 4.3 + ph)
    P['head'] = P.get('head', 0) + 1.5 * math.sin(2 * math.pi * t / 3.7 + ph) + 2.5 * m * math.sin(2 * math.pi * 2.2 * t)
    P['blink'] = max(P.get('blink', 0), toon.blink_at(t, ph))
    P['mouth'] = m
    if speaking(who, t) and not P.get('_busy'):      # the free hand talks
        k = min(1.0, (t - next(Lr['start'] for Lr in VLINES if Lr['who'] == who and Lr['start'] <= t < Lr['start'] + Lr['dur'])) / 0.25)
        P['ra1'] = P.get('ra1', 8) + 34 * k
        P['ra2'] = P.get('ra2', 6) + (40 + 28 * math.sin(2 * math.pi * 1.4 * t + ph)) * k
    P.pop('_busy', None)
    return P  # may still hold 'cup' (popped by draw_person)


def facing(who, t, x):
    sp = current_speaker(t)
    if sp and sp != who and sp in POS_CACHE:
        return max(-1.0, min(1.0, (POS_CACHE[sp] - x) / 250))
    return 0.0


POS_CACHE = {}
PH = dict(seth=0.3, kamla=1.4, bhola=2.2, golu=0.9)


def seth_state(t):
    act = act_at(t)
    P = dict(la1=22, la2=10, ra1=22, ra2=10, brow=-0.2, smile=0.2)
    if act == 'day':
        x, y, inside = 215, 1560, True
        if T['l4'] - 0.1 <= t < lend(4):              # counting coins: the right hand ticks, eyes down
            k = math.sin(2 * math.pi * 2.0 * (t - T['l4']))
            P.update(ra1=30, ra2=-60 + 25 * k, la1=26, la2=-90, look=0.0, brow=0.4, _busy=True)
            if t > lend(4) - 1.0:
                P.update(brow=1.0, smile=-0.8, la1=70, la2=40, ra1=70, ra2=40)
        if T['l8'] <= t < lend(8) + 0.6:              # snaps the toffee in two and hands half over
            P.update(la1=48, la2=-40, ra1=60, ra2=-30, smile=0.9, brow=-0.5, _busy=True)
        if T['l12'] <= t < lend(12):                  # "ruko ruko!": both hands up
            k = ease(min(1.0, (t - T['l12']) / 0.3))
            P.update(la1=22 + 110 * k, la2=40, ra1=22 + 110 * k, ra2=40, brow=-0.8, smile=-0.3, lean=4, _busy=True)
        if T['l16'] <= t < lend(16) + 0.4:
            P.update(ra1=100, ra2=60, brow=-0.9, smile=-0.6, _busy=True)
        if T['l26'] <= t < lend(27):                  # grumbles with his arms folded
            P.update(la1=24, la2=-108, ra1=24, ra2=-108, brow=-0.7, smile=-0.6, _busy=True)
        P['look'] = facing('seth', t, x) if 'look' not in P else P['look']
        return dict(x=x, y=y, s=SCALE['seth'], inside=inside, P=P, step=0.0, flip=False)
    if act == 'evening':
        x, v = walk_x(t, [(T['storm_in'] + 0.4, 215.0), (T['storm_in'] + 1.6, 300.0)])
        y = track(t, [(T['storm_in'] + 0.4, 1560.0), (T['storm_in'] + 1.6, 1710.0)])
        inside = t < T['storm_in'] + 0.9
        st = math.sin(2 * math.pi * 1.8 * t) if abs(v) > 5 else 0.0
        P.update(brow=1.0, smile=-0.8, la1=40, la2=50, ra1=40, ra2=50)
        if t >= T['l30']:                             # waving at the sky, at the roof, at everyone
            k = math.sin(2 * math.pi * 1.6 * t)
            P.update(la1=120 + 25 * k, la2=40, ra1=120 - 25 * k, ra2=40, lean=3 * k, _busy=True)
        fall = T['l32'] + 0.55 * L(32)['dur']
        down = 0.0
        if t >= fall:                                 # slips into the mud and sits there, flailing
            u = min(1.0, (t - fall) / 0.35)
            down = ease_out(u)
            k = math.sin(2 * math.pi * 2.4 * t)
            P.update(la1=140 + 20 * k, la2=30, ra1=140 - 20 * k, ra2=30, lean=-8 * (1 - u) + 2 * k, brow=1.0, smile=-0.9, _busy=True)
        up = ease(min(1.0, max(0.0, (t - T['calm']) / 0.8)))
        down *= 1 - up
        y += 300 * down
        if t >= T['calm']:                            # wet and quiet, then ashamed and grateful
            P.update(la1=16, la2=6, ra1=16, ra2=6, brow=0.9, smile=-0.3, lean=0, wet=1)
        if T['l43'] <= t < lend(43) + 0.5:
            P.update(ra1=60, ra2=-70, smile=0.4, brow=0.5, _busy=True)
        if t >= T['l45']:                             # holds his tea
            P.update(ra1=34, ra2=-104, smile=0.8, brow=0.3, cup=True, _busy=True)
        P['look'] = facing('seth', t, x)
        P['wet'] = 1 if t < T['calm'] + 3 else 0
        return dict(x=x, y=y, s=SCALE['seth'], inside=inside, P=P, step=st, flip=False, mud=down)
    x = 240.0                                         # morning: beside his new board, sheepish
    P.update(la1=24, la2=-100, ra1=24, ra2=-100, smile=0.5, brow=0.6)
    if T['l50'] <= t < lend(50) + 0.4:
        P.update(ra1=120, ra2=80, smile=0.6, head=-6, _busy=True)
    P['look'] = facing('seth', t, x)
    return dict(x=x, y=1720, s=SCALE['seth'], inside=False, P=P, step=0.0, flip=False)


def carry_x(t, a, b, ph):
    """Back and forth between the shop (a) and the stall (b) with a sack (only on the way to the stall)."""
    u = ((t - T['carry']) / 2.6 + ph) % 1.0
    if u < 0.5:
        return a + (b - a) * ease(u / 0.5), True
    return b + (a - b) * ease((u - 0.5) / 0.5), False


CARRY_END = None


def carrying(t):
    return T['carry'] <= t < T['l38'] - 0.2


def person_state(who, t):
    act = act_at(t)
    P = dict(la1=10, la2=8, ra1=10, ra2=8, brow=0.0, smile=0.3)
    sack, v = False, 0
    if who == 'kamla':
        x, y, inside = 960, 1560, True
        if act == 'evening':
            x, v = walk_x(t, [(T['l36'] - 0.2, 960.0), (T['l36'] + 0.8, 880.0)])
            y = track(t, [(T['l36'] - 0.2, 1560.0), (T['l36'] + 0.8, 1700.0)])
            inside = t < T['l36'] + 0.3
            P.update(brow=0.8, smile=-0.2)
            if T['l36'] <= t < lend(36):
                P.update(la1=130, la2=30, brow=0.9, smile=0.0, _busy=True)
            if carrying(t):
                x, sack = carry_x(t, 330, 820, 0.0)
            if t >= T['calm']:
                x = track(t, [(T['calm'], 820.0), (T['calm'] + 1.0, 860.0)])
                P.update(smile=0.6, brow=0.2)
            if t >= T['l45'] - 0.6:                   # brings the Seth his tea
                x = track(t, [(T['l45'] - 0.6, 860.0), (T['l45'] + 0.6, 470.0)])
                P.update(ra1=60, ra2=-60, smile=0.9, _busy=True)
        elif act == 'day':
            if T['l18'] <= t < lend(22):              # pours and hands out tea
                P.update(ra1=50, ra2=-40, smile=0.8)
            if T['l24'] <= t < lend(24):
                P.update(la1=30, la2=-110, smile=0.7, brow=-0.3)
    elif who == 'bhola':
        if act == 'day':
            x, v = walk_x(t, [(T['bhola_in'], 1250.0), (T['bhola_in'] + 2.6, 560.0), (T['l17'] + 0.6, 560.0), (T['l17'] + 3.0, 690.0)])
            y = track(t, [(T['bhola_in'] + 2.6, 1700.0), (T['l17'] + 0.6, 1700.0), (T['l17'] + 3.0, 1720.0)])
            P.update(brow=0.6, smile=-0.1, wet=0)
            if T['l10'] <= t < T['l12']:              # fans himself with his gamchha
                P.update(ra1=120, ra2=70 + 30 * math.sin(2 * math.pi * 2.2 * t), smile=0.5, brow=-0.2, _busy=True)
            if T['l13'] <= t < lend(13):
                P.update(la1=60, la2=50, ra1=60, ra2=50, brow=1.0, smile=-0.6, _busy=True)
            if t >= T['l18'] + 1.0:                   # his cup of tea
                P.update(ra1=34, ra2=-104, smile=0.6, brow=0.1, cup=True, _busy=True)
            inside = False
        elif act == 'evening':
            x, y = 700.0, 1720.0
            v = 0
            P.update(brow=0.9, smile=-0.3)
            if carrying(t):
                x, sack = carry_x(t, 330, 820, 0.33)
            if T['l38'] - 0.2 <= t:
                x = track(t, [(T['l38'] - 0.2, 640.0), (T['l38'] + 0.6, 560.0)])
                P.update(smile=0.5, brow=0.4)
            if T['l42'] <= t < lend(42):
                P.update(ra1=110, ra2=40, smile=0.7, brow=-0.2, _busy=True)
            inside = False
        else:
            x, y, v, inside = 860.0, 1720.0, 0, False
            P.update(smile=0.8, brow=0.2)
            if T['l48'] <= t < lend(48):
                P.update(la1=70, la2=40, ra1=70, ra2=40, smile=1.0, brow=0.6, _busy=True)
    else:                                             # golu
        if act == 'day':
            x, v = walk_x(t, [(0.0, 690.0), (T['l4'] + 0.3, 690.0), (T['l4'] + 1.8, 440.0), (lend(8) + 0.3, 440.0), (lend(8) + 1.8, 640.0),
                               (T['l20'] - 0.2, 640.0), (T['l20'] + 1.2, 820.0)])
            y = 1770.0
            P.update(smile=0.6, brow=0.2)
            if T['l5'] <= t < lend(7):
                P.update(ra1=70, ra2=-40, smile=0.4, brow=0.6, _busy=True)
            if T['l8'] <= t < lend(8) + 1.0:          # half a toffee?!
                P.update(brow=1.0, smile=-0.6, la1=60, la2=50, ra1=60, ra2=50, _busy=True)
            if T['l15'] <= t < lend(15) or T['l25'] <= t < lend(25):   # laughing
                k = math.sin(2 * math.pi * 3 * t)
                P.update(la1=20, la2=-100, ra1=20, ra2=-100, smile=1.0, brow=-0.3, bob=6 * abs(k), lean=3 * k, _busy=True)
            if t >= T['l22'] + 0.6:
                P.update(ra1=34, ra2=-104, smile=0.9, cup=True, _busy=True)
        elif act == 'evening':
            x, y, v = 560.0, 1790.0, 0
            P.update(brow=0.8, smile=0.2)
            if carrying(t):
                x, sack = carry_x(t, 330, 820, 0.66)
            if t >= T['calm']:
                x = 700.0
        else:
            x, y, v = 600.0, 1790.0, 0
            if T['l47'] <= t < lend(47) or T['l49'] <= t < lend(49):   # reading the board, pointing up
                P.update(ra1=150, ra2=10, smile=0.8, brow=0.4, look=-0.6, _busy=True)
        inside = False
    if sack:
        v = 1
        P.update(la1=30, la2=-96, ra1=30, ra2=-96, lean=6, brow=0.7, _busy=True)
    moving = abs(v) > 8 if not sack else True
    st = math.sin(2 * math.pi * 1.8 * t) if moving else 0.0
    if moving:
        P['bob'] = P.get('bob', 0) + 8 * abs(st)
    if act == 'evening' and t < T['calm'] + 2:
        P['wet'] = 1
    P.setdefault('look', facing(who, t, x))
    return dict(x=x, y=y, s=SCALE[who], inside=inside, P=P, step=st, flip=False, sack=sack)


def state(who, t):
    st = seth_state(t) if who == 'seth' else person_state(who, t)
    POS_CACHE[who] = st['x']
    return st


def draw_person(c, who, st, t, ph):
    P = alive(st['P'], who, t, ph)
    cup = P.pop('cup', False)
    info = PEOPLE[who].draw(c, st['x'], st['y'], st['s'], flip=st['flip'], step=st['step'], t=t, **P)
    if st.get('sack'):
        hx = (info['hand_l'][0] + info['hand_r'][0]) / 2
        hy = (info['hand_l'][1] + info['hand_r'][1]) / 2
        r = 120 * st['s']
        c.blob([(hx - r, hy + r * 0.5), (hx - r * 0.9, hy - r * 0.6), (hx - r * 0.3, hy - r * 0.9), (hx + r * 0.3, hy - r * 0.9),
                (hx + r * 0.9, hy - r * 0.6), (hx + r, hy + r * 0.5)], '#c9a46a', 3, n=4)
    if cup:                                           # a cup of tea in the right hand
        hx, hy = info['hand_r']
        u = st['s']
        c.poly([(hx - 22 * u, hy - 50 * u), (hx + 22 * u, hy - 50 * u), (hx + 16 * u, hy - 4 * u), (hx - 16 * u, hy - 4 * u)], '#b5653a', 2.5)
        c.oval(hx, hy - 50 * u, 22 * u, 6 * u, '#7a3f1a', 1.5)
        if True:
            k = (t * 0.6) % 1.0
            c.stroke([(hx, hy - 60 * u), (hx + 10 * u * math.sin(t * 3), hy - (60 + 60 * k) * u)], 3 * u + 1, '#ffffff')
    if who == 'seth' and act_at(t) == 'day':
        if T['l4'] - 0.1 <= t < lend(4):              # the coins on the counter
            for k in range(3):
                c.oval(260 + k * 34, COUNTER_Y - 8, 16, 6, '#e8c24a', 2)
        if T['l8'] <= t < lend(8) + 0.6:              # half a toffee in his hand
            hx, hy = info['hand_r']
            c.blob([(hx - 18, hy - 10), (hx + 2, hy - 18), (hx + 6, hy + 6), (hx - 14, hy + 10)], '#e0414f', 2, n=4)
    return info


# ================================================================== camera and frames
def head_of(who, t):
    st = state(who, t)
    return st['x'], st['y'] - 884 * st['s']


def camera(s, t):
    lt, d = t - s['start'], s['end'] - s['start']
    u = ease(min(1.0, lt / max(0.1, d)))
    sid = s['id']
    if WIDE:
        if sid == 'wide':
            return 0.84 + 0.03 * u, 540, 1180
        if sid == 'shop':
            return 1.18 + 0.04 * u, 300, 1180
        if sid == 'tapri':
            return 1.15 + 0.04 * u, 790, 1200
        if sid == 'board':
            return 1.5 + 0.06 * u, 560, 900
        hx, hy = head_of(sid, t)
        return 1.42 + 0.05 * u, hx, hy + 200
    if sid == 'wide':
        return 1.0 + 0.04 * u, 540, 960 + 20 * u
    if sid == 'shop':
        return 1.32 + 0.05 * u, 270, 1010
    if sid == 'tapri':
        return 1.3 + 0.05 * u, 780, 1080
    if sid == 'board':
        return 1.55 + 0.08 * u, 560, 1000
    hx, hy = head_of(sid, t)
    z = 1.75 + 0.06 * u
    return z, hx, hy + 150


PLACES = ('gaon', 'dream', 'kuan', 'field', 'stormfield')
PLACE_CAM = dict(gaon=(0.85, 0.9, 550, 1250), dream=(0.95, 1.12, 620, 1120), kuan=(0.9, 0.96, 520, 1300),
                 field=(0.85, 0.88, 560, 1300), stormfield=(0.85, 0.92, 560, 1150))


def place_scene(s, t):
    lt, d = t - s['start'], s['end'] - s['start']
    u = ease(min(1.0, lt / max(0.1, d)))
    z0, z1, cx, cy = PLACE_CAM[s['id']]
    c = new_canvas()
    c.cam(z0 + (z1 - z0) * u, cx, cy)
    sid = s['id']
    if sid == 'gaon':
        g = places.gaon(c, t, morning=s['act'] == 'morning')
    elif sid == 'dream':
        def seth_sleeping():
            awake = t >= lend(4) - 1.4
            k = math.sin(2 * math.pi * 1.8 * t)
            P = dict(la1=26, la2=-90, ra1=30, ra2=-60 + 30 * k, brow=0.3, smile=0.4, blink=1.0, look=0.0, head=3 * k)
            if awake:
                w = min(1.0, (t - (lend(4) - 1.4)) / 0.25)
                P.update(blink=0.0, brow=1.0, smile=-0.8, la1=26 + 90 * w, la2=40, ra1=30 + 90 * w, ra2=40, head=0)
            P['mouth'] = mouth('seth', t)
            P['bob'] = 4 * math.sin(2 * math.pi * t / 3.1)
            return SETH.draw(c, 640, 1720, 0.95, t=t, **P)
        g = places.dream(c, t, seth_sleeping, T, L)
    elif sid == 'kuan':
        def talk(tt, ph):
            on = math.sin(tt * 0.9 + ph) > -0.1
            return (0.45 + 0.45 * math.sin(tt * 13 + ph * 3)) if on else 0.0
        g = places.kuan(c, t, talk, lambda tt, ph: toon.blink_at(tt, ph))
    elif sid == 'field':
        def bhola_walk():
            u2 = min(1.0, max(0.0, (t - T['bhola_in']) / (T['l11'] - T['bhola_in'])))
            y = 1040 + 760 * u2
            sc = 0.12 + 0.8 * u2 ** 1.3
            st = math.sin(2 * math.pi * 1.4 * t)
            k = math.sin(2 * math.pi * 1.1 * t)
            P = dict(la1=12 + 14 * st, la2=14, ra1=125 + 10 * k, ra2=70 + 30 * k, brow=1.0, smile=-0.5, mouth=0.35 + 0.15 * k,
                     bob=8 * abs(st), lean=3, look=0.0, blink=toon.blink_at(t, 2.2))
            info = BHOLA.draw(c, 560 + 40 * u2, y, sc, step=st, t=t, **P)
            hx, hy = info.get('head', (560, y - 884 * sc)) if isinstance(info, dict) else (560, y - 884 * sc)
            for j in range(2):                         # sweat drops
                v = (t * 1.6 + j * 0.5) % 1.0
                dx = (-1) ** j * 70 * sc
                c.blob([(560 + 40 * u2 + dx - 8 * sc, y - 880 * sc + 120 * sc * v), (560 + 40 * u2 + dx, y - 910 * sc + 120 * sc * v),
                        (560 + 40 * u2 + dx + 8 * sc, y - 880 * sc + 120 * sc * v)], '#8fd3ff', 1.5, n=4)
        g = places.field(c, t, bhola_walk)
    else:
        g = places.stormfield(c, t, T['storm_in'])
    img = c.out()
    flash = 0.0
    if sid == 'stormfield' and T['storm_in'] + 3.2 <= t < T['storm_in'] + 3.7:
        flash = 0.6 * math.exp(-(t - T['storm_in'] - 3.2) / 0.12)
    if g:
        k, tint, vig, gl = g
        glows = []
        for _, x, y, r, col, a in gl:
            glows.append(((x - c.cx) * c.z + FW / 2, (y - c.cy) * c.z + FH / 2, r * c.z, col, a))
        if k > 0 or glows:
            img = toon.night(img, k, tint=tint, vignette=vig, glows=glows)
    return img, s, flash, c


def scene(t):
    s = next((x for x in SHOTS if x['start'] <= t < x['end']), SHOTS[-1])
    if s['id'] in PLACES and t < T['card']:
        return place_scene(s, t)
    act = s['act'] if t < T['card'] else act_at(T['card'] - 0.01)
    c = new_canvas()
    c.cam(*camera(s, t))
    storm = act == 'evening' and t < T['calm']
    wind = 0.0
    if storm:
        wind = min(1.0, (t - T['storm_in']) / 1.0)
    fly = 0.0
    if act == 'evening':
        fly = ease(min(1.0, max(0.0, (t - (T['l29'] + 0.5 * L(29)['dur'])) / 1.6)))
    sts = {w: state(w, t) for w in ('seth', 'kamla', 'bhola', 'golu')}
    for w in sts:
        POS_CACHE[w] = sts[w]['x']
    chowk_back(c, t, act, fly=fly, wind=wind, board=act == 'morning')
    inside = [w for w in sts if sts[w]['inside']]
    for w in inside:
        draw_person(c, w, sts[w], t, PH[w])
    chowk_front(c, t, act)
    outside = sorted([w for w in sts if not sts[w]['inside']], key=lambda w: sts[w]['y'])
    for w in outside:
        draw_person(c, w, sts[w], t, PH[w])
        if w == 'seth' and sts[w].get('mud', 0) > 0.02:   # the mud he sits in
            m = sts[w]['mud']
            x, y = sts[w]['x'], 1720
            c.blob([(x - 170 * m, y + 10), (x - 120 * m, y - 50 * m), (x, y - 70 * m), (x + 130 * m, y - 46 * m), (x + 180 * m, y + 12),
                    (x, y + 40)], '#6b4f33', 3, n=5)
            for k in range(3):
                u = (t * 2 + k * 0.33) % 1.0
                c.oval(x - 120 + 120 * k, y - 60 * u, 10, 10, '#6b4f33', 2)
    if storm:
        flying_leaves(c, t, wind)
        if t > T['storm_in'] + 1.0:
            rain_on(c, t, min(1.0, (t - T['storm_in'] - 1.0) / 1.0) * (1.7 if WIDE else 1.0))
    img = c.out()
    flash = 0.0
    if act == 'evening':
        if storm:
            fl = toon.flash_at(t, [T['storm_in'] + 1.2, T['l29'] + 0.5 * L(29)['dur'], T['l33'] + 0.3], peak=0.7)
            img = toon.night(img, 0.62, tint=(0.52, 0.58, 0.78), vignette=0.55)
            flash = fl * 0.6
        else:                                         # after the rain: a soft orange dusk
            img = toon.night(img, 0.35, tint=(0.95, 0.72, 0.6), vignette=0.4)
    elif act == 'morning':
        img = toon.night(img, 0.12, tint=(1.0, 0.9, 0.78), vignette=0.25)
    return img, s, flash, c


class Composer:
    def __init__(self):
        self.badge = pill('रविवार की कहानी', font(POP_B, 34), fill=(46, 125, 110, 225))
        self.title = plain('कंजूस सेठ की छाँव', font(POP_B, 100 if not WIDE else 92), fg=(255, 244, 214, 255), stroke=9)
        self.handle = plain('@bablu.masterji', font(POP_M, 30), fg=(255, 255, 255, 150), stroke=2)
        self.card = EndText('SETH YA KAMLA?', 'AAP KAUN HO? COMMENT KARO')
        bf = font(KALAM, 54)
        self.board1 = plain('छाँव मुफ़्त, चाय मुफ़्त', bf, fg=(110, 40, 30, 255), stroke=0)
        self.board2 = plain('सेठ धनीराम की तरफ़ से', font(KALAM, 40), fg=(60, 40, 30, 255), stroke=0)
        self.board3 = plain('(सिर्फ़ रविवार)', font(KALAM, 24), fg=(60, 40, 30, 255), stroke=0)
        self.sign1 = plain('धनीराम किराना', font(POP_B, 26), fg=(255, 236, 200, 255), stroke=0)
        self.sign2 = plain('कमला टी स्टॉल', font(POP_B, 26), fg=(255, 255, 255, 255), stroke=0)
        f = font(KALAM, 66 if not WIDE else 58)
        maxw = 900 if not WIDE else 1500
        self.subs = []
        for Lr in VLINES:
            ws = [w['w'] for w in Lr['words']]
            rows, space = layout_words(ws, f, maxw)
            for mw in range(maxw, 300, -30):
                r2, sp2 = layout_words(ws, f, mw)
                if len(r2) != len(rows):
                    break
                rows, space = r2, sp2
            states = [render_text_block(rows, space, f, (lambda i, k=k: (255, 214, 10, 255) if i == k else (255, 255, 255, 255)), lh=86)
                      for k in range(-1, len(ws))]
            self.subs.append(dict(start=Lr['start'], end=Lr['start'] + Lr['dur'] + 0.15, times=[Lr['start'] + w['t'] for w in Lr['words']],
                                  states=states))

    def world_text(self, out, c, img, wx, wy, base_scale):
        z = c.z
        im = cv2.resize(img, None, fx=z * base_scale, fy=z * base_scale, interpolation=cv2.INTER_AREA)
        sx = (wx - c.cx) * z + FW / 2
        sy = (wy - c.cy) * z + FH / 2
        blit(out, im, int(sx - im.shape[1] / 2), int(sy - im.shape[0] / 2), 1.0)

    def frame(self, t):
        img, s, flash, c = scene(t)
        x = img.astype(np.float32)
        lt = t - s['start']
        if t < 0.5:
            x *= t / 0.5
        for a in (T['storm_in'], T['night_to_day']):  # dip to black between the acts
            if a - 0.45 <= t < a + 0.45:
                x *= abs(t - a) / 0.45
        if flash > 0:
            x = x * (1 - flash) + np.array((232, 240, 255), np.float32) * flash
        out = np.ascontiguousarray(np.clip(x, 0, 255).astype(np.uint8))
        act = s['act']
        fly = 0.0
        if act == 'evening':
            fly = min(1.0, max(0.0, (t - (T['l29'] + 0.5 * L(29)['dur'])) / 0.3))
        chowk = s['id'] not in PLACES
        if fly < 0.5 and chowk:
            self.world_text(out, c, self.sign1, 225, 640, 1.0)
        if chowk:
            self.world_text(out, c, self.sign2, TAPRI_X0 + 180, 716, 1.0)
        if act == 'morning' and chowk:
            self.world_text(out, c, self.board1, 556, 822, 0.5)
            self.world_text(out, c, self.board2, 556, 884, 0.54)
            self.world_text(out, c, self.board3, 590, 924, 0.7)
        if t >= T['card']:
            out = self.end_card(out, t - T['card'])
        else:
            blit(out, self.badge, FW // 2 - self.badge.shape[1] // 2, 60 if not WIDE else 34, 1.0)
            a = min(1.0, max(0.0, (t - 0.3) / 0.3), max(0.0, (T['l1'] + 3.2 - t) / 0.4))
            if a > 0:
                blit(out, self.title, FW // 2 - self.title.shape[1] // 2, (250 if not WIDE else 170) - self.title.shape[0] // 2, a)
            for it in self.subs:
                if it['start'] - 0.05 <= t < it['end']:
                    k = sum(1 for v in it['times'] if v <= t) - 1
                    im = it['states'][k + 1]
                    fade = min(1.0, (t - it['start'] + 0.05) / 0.12, (it['end'] - t) / 0.12)
                    sy = (1640 if s['id'] in PEOPLE else 1560) if not WIDE else 975
                    blit(out, im, FW // 2 - im.shape[1] // 2, sy - im.shape[0] // 2, fade)
        if WIDE:
            blit(out, self.handle, FW - self.handle.shape[1] - 36, 26, 1.0)
        else:
            blit(out, self.handle, W // 2 - self.handle.shape[1] // 2, 1838, 1.0)
        return out

    def end_card(self, frame, u):
        if not WIDE:
            return self.card.draw(frame, u)
        a = min(1.0, max(0.0, u / 0.35))
        x = frame.astype(np.float32)
        soft = cv2.GaussianBlur(x, (0, 0), 1 + 13 * a)
        out = np.ascontiguousarray((soft * (1 - 0.62 * a)).astype(np.uint8))
        sc = 1.0 + 0.04 * max(0.0, u)
        big = cv2.resize(self.card.big, None, fx=sc, fy=sc, interpolation=cv2.INTER_LINEAR)
        blit(out, big, FW // 2 - big.shape[1] // 2, 440 - big.shape[0] // 2, min(1.0, max(0.0, u / 0.3)))
        blit(out, self.card.sub, FW // 2 - self.card.sub.shape[1] // 2, 590, min(1.0, max(0.0, (u - 0.35) / 0.3)))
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
    duck = 1 - 0.6 * np.clip(env, 0, 1)
    tune = sfx.tune(TOTAL + 1, 'desi', seed=11)
    m = min(n, tune.shape[1])
    lvl = np.ones(m) * 0.13
    a, b = int(T['storm_in'] * SR), int((T['calm'] + 0.5) * SR)
    lvl[a:b] = 0.03                                    # the storm: the tune almost stops
    lvl = smooth(lvl, int(SR * 0.6))
    fade = np.clip(np.arange(m) / (SR * 1.5), 0, 1) * np.clip((TOTAL - np.arange(m) / SR) / 2.0, 0, 1)
    out[:, :m] += tune[:, :m] * lvl * duck[:m] * fade
    nd = lend(4) - T['l3'] + 0.6
    put(sfx.crickets(nd), T['l3'] - 0.2, 0.7)
    storm_d = T['calm'] - T['storm_in'] + 1.0
    wd = sfx.wind(storm_d, 1.6)
    rn = sfx.rain(storm_d - 1.0)
    put(wd, T['storm_in'], 1.0)
    put(rn, T['storm_in'] + 1.0, 1.2)
    for tt in (T['storm_in'] + 1.2, T['l29'] + 0.5 * L(29)['dur'], T['l33'] + 0.3):
        put(sfx.thunder(), tt + 0.12, 0.9)
    put(sfx.whoosh(0.8), T['l29'] + 0.5 * L(29)['dur'], 0.9)
    put(sfx.plop(), T['l32'] + 0.55 * L(32)['dur'] + 0.2, 1.0)
    put(sfx.whoosh(0.4), T['l32'] + 0.55 * L(32)['dur'], 0.6)
    for k in range(int((T['l38'] - T['carry']) / 0.45)):
        put(sfx.footstep(0.9), T['carry'] + k * 0.45, 0.5)
    for k in range(5):
        put(sfx.footstep(0.7), T['bhola_in'] + 0.2 + k * 0.52, 0.35)
    put(sfx.click(), T['l8'] + 0.4, 0.6)               # the toffee snaps
    for k in range(3):
        put(sfx.click(), T['l4'] + 0.2 + 0.45 * k, 0.3)  # coins
    out = np.tanh(out * 1.1) * 0.9
    return out[:, :int(TOTAL * SR)]


# ================================================================== main
def main(argv):
    cmd = argv[0] if argv else 'plan'
    if cmd == 'plan':
        for s in SHOTS:
            print(f"{s['id']:6s} {s['act']:8s} {s['start']:7.2f} {s['end']:7.2f}")
        for Lr in VLINES:
            print(f"  L{Lr['n']:<3d}{Lr['who']:9s}{Lr['start']:7.2f}-{Lr['start'] + Lr['dur']:7.2f}  {Lr['text'][:40]}")
        print('TOTAL', round(TOTAL, 1))
        return
    C = Composer()
    if cmd == 'stills':
        outd = HERE / ('stills16x9' if WIDE else 'stills')
        outd.mkdir(exist_ok=True)
        for tv in [float(v) for v in argv[1].split(',')]:
            cv2.imwrite(str(outd / f't{tv:06.2f}.jpg'), cv2.cvtColor(C.frame(tv), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 88])
        return
    if cmd == 'video':
        out = HERE / 'out'
        out.mkdir(exist_ok=True)
        vid = HERE / ('video_noaudio_16x9.mp4' if WIDE else 'video_noaudio.mp4')
        nf = int(round(TOTAL * FPS))
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{FW}x{FH}', '-r', str(FPS),
                              '-i', '-', '-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', str(vid)],
                             stdin=subprocess.PIPE)
        for k in range(nf):
            p.stdin.write(C.frame(k / FPS).tobytes())
            if k % 300 == 0:
                print('frame', k, '/', nf, flush=True)
        p.stdin.close()
        if p.wait() != 0:
            raise SystemExit('encode failed')
        write_wav(HERE / 'mix.wav', mix())
        final = out / ('Kanjoos_Seth_ki_Chhaon_16x9.mp4' if WIDE else 'Kanjoos_Seth_ki_Chhaon.mp4')
        tmp = out / 'final.part.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(vid), '-i', str(HERE / 'mix.wav'), '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                        '-shortest', '-movflags', '+faststart', str(tmp)], check=True)
        os.replace(tmp, final)
        print('done', final, round(TOTAL, 2))


if __name__ == '__main__':
    main(sys.argv[1:])
