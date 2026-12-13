"""'Tapakti chhat': a 30 s sample in the flat, bright cartoon look (anim/gn/toon.py), Gemini voices, code-made sound.
Frames are drawn straight into the video (a frame takes a fraction of a second, nothing is cached).

    python3 film.py plan            # print the timeline
    python3 film.py stills 3.2,9.5  # check frames
    python3 film.py video           # draw, mix, mux -> out/

Story: it has rained on the village for three days. Kishan's roof leaks, so he asks old Kaka for a place to
sleep. Kaka says there is no room. Lightning, and Kaka's own roof starts to leak on his turban. Kishan laughs
and takes him out under his umbrella.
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
                   KALAM, POP_B, POP_M, W, H, FPS, SR)
from gn import toon, life  # noqa: E402
from gn.rigs import track, ease, ease_out  # noqa: E402

LINES = json.loads((HERE / 'voice' / 'lines.json').read_text())
WHO = ['narrator', 'kishan', 'kaka', 'kaka', 'kishan', 'narrator']      # who speaks L1..L6
YELLOW = (255, 214, 10)

KISHAN = toon.Villager(skin='#c98d5f', kurta='#2f7fc1', hair='#1c1512', scarf='#c8402f', sleeves='half')
KAKA = toon.Villager(skin='#b97d52', kurta='#8a5a3c', turban='#2f8f5b', moustache='#f2efe8', old=True, sleeves='full')


def L(n):
    return LINES[n - 1]


def read_wav(path):
    o = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'],
                       capture_output=True, check=True).stdout
    return np.frombuffer(o, np.int16).astype(np.float64) / 32768


# ================================================================== timeline
def plan():
    """Shots (id, start, end) and the start time of every voice line, built from the voice lengths."""
    T = {}
    T['l1'] = 1.7
    T['run'] = 2.5                                   # Kishan hurries up the path to the door
    T['in'] = T['l1'] + L(1)['dur'] + 1.1            # cut: inside, he comes in
    T['l2'] = T['in'] + 1.15
    T['cu_k'] = T['l2'] + 1.25                       # close on Kishan
    T['cu_a'] = T['l2'] + L(2)['dur'] + 0.2          # close on Kaka
    T['l3'] = T['cu_a'] + 0.2
    T['wide2'] = T['l3'] + L(3)['dur'] + 0.3         # wide again
    T['bolt'] = T['wide2'] + 0.35                    # lightning
    T['drip'] = T['bolt'] + 0.8                      # the first drop lands on Kaka
    T['roof'] = T['wide2'] + 0.85                    # insert: the thatch above him, drop after drop
    T['cu_a2'] = T['drip'] + 0.75
    T['l4'] = T['cu_a2'] + 0.15
    T['cu_k2'] = T['l4'] + L(4)['dur'] + 0.35
    T['l5'] = T['cu_k2'] + 0.2
    T['out'] = T['l5'] + L(5)['dur'] + 0.35          # cut: outside, under one umbrella
    T['l6'] = T['out'] + 1.3
    T['moral'] = T['l6'] + L(6)['dur'] + 0.3
    T['end'] = T['moral'] + 2.6
    cuts = [('outside', 0.0), ('room_wide', T['in']), ('room_kishan', T['cu_k']), ('room_kaka', T['cu_a']),
            ('room_wide2', T['wide2']), ('roof', T['roof']), ('room_kaka2', T['cu_a2']), ('room_kishan2', T['cu_k2']), ('outside2', T['out'])]
    shots = [dict(id=a, start=s, end=(cuts[i + 1][1] if i + 1 < len(cuts) else T['end'])) for i, (a, s) in enumerate(cuts)]
    lines = [dict(n=n, who=WHO[n - 1], start=T[f'l{n}'], **L(n)) for n in range(1, 7)]
    return shots, lines, T


SHOTS, VLINES, T = plan()
TOTAL = T['end']
for _s in SHOTS:                                      # the background each shot is drawn on (build.variety counts them)
    _s['place'] = 'lane' if _s['id'].startswith('outside') else 'roof' if _s['id'] == 'roof' else 'room'
TALK = {}                                             # mouth curves per line


def mouth(who, t):
    for Lr in VLINES:
        if Lr['who'] == who and Lr['start'] <= t < Lr['start'] + Lr['dur']:
            if Lr['n'] not in TALK:
                TALK[Lr['n']] = toon.talk_curve(read_wav(HERE / 'voice' / f"{Lr['key']}.wav"), SR, FPS)
            cur = TALK[Lr['n']]
            return float(cur[min(len(cur) - 1, int((t - Lr['start']) * FPS))])
    return 0.0


# ================================================================== acting
K0 = dict(la1=8, la2=8, ra1=8, ra2=8, lean=0, head=0, brow=0.2, smile=0.1, look=0.6)
A0 = dict(la1=20, la2=-100, ra1=20, ra2=-100, lean=0, head=0, brow=-0.3, smile=-0.3, look=0.6)   # hands folded at the belly


def kishan_pose(t):
    plead = dict(K0, la1=30, la2=-112, ra1=30, ra2=-112, lean=5, head=3, brow=0.9, smile=-0.1)
    roof = dict(K0, la1=30, la2=-100, ra1=44, ra2=128, lean=1, head=-6, brow=0.9, smile=-0.1)
    chest = dict(K0, ra1=25, ra2=-128, head=4, brow=0.0, smile=0.8)
    a, b, c = T['l2'], T['bolt'], T['l5']
    P = track(t, [(T['in'], dict(K0, lean=6, brow=0.7, smile=-0.2)), (a - 0.1, dict(K0, lean=4, brow=0.7, smile=-0.2)),
                  (a + 0.15, plead), (a + 0.75, plead), (a + 1.05, roof), (a + 2.1, roof), (a + 2.45, dict(plead, lean=7, head=4)),
                  (T['cu_a'], dict(plead, lean=7, head=4)), (T['cu_a'] + 0.4, dict(K0, brow=0.6, smile=-0.3)),
                  (b - 0.05, dict(K0, brow=0.6, smile=-0.3)),
                  (b + 0.12, dict(K0, la1=62, la2=40, ra1=62, ra2=40, lean=-5, head=-4, brow=1.0, smile=-0.4)),
                  (b + 0.6, dict(K0, brow=0.5, look=0.7)), (T['drip'] + 0.9, dict(K0, brow=0.1, smile=0.5, look=0.7)),
                  (c - 0.1, dict(K0, brow=0.0, smile=0.7)), (c + 0.15, chest), (c + 1.3, chest),
                  (c + 1.6, dict(chest, la1=72, la2=38, head=-3, lean=-3, smile=0.9)), (T['out'], dict(chest, la1=72, la2=38, head=-3, lean=-3, smile=0.9))])
    return P


def kaka_pose(t):
    a, b, d = T['l3'], T['bolt'], T['cu_a2']
    no = dict(A0, ra1=34, ra2=126, brow=-0.9, smile=-0.7, lean=-3)
    away = dict(A0, ra1=66, ra2=30, brow=-0.8, smile=-0.6, lean=2)
    head_ = dict(A0, la1=150, la2=100, ra1=150, ra2=100, brow=1.0, smile=-0.6, look=0.2, head=2)
    P = track(t, [(T['in'], dict(A0, look=-0.5)), (T['in'] + 0.7, dict(A0, look=-0.5)), (T['in'] + 1.0, dict(A0, head=3)),
                  (a - 0.25, dict(A0, brow=-0.6)), (a + 0.05, no), (a + 1.0, no), (a + 1.3, away), (a + L(3)['dur'], away),
                  (T['wide2'] + 0.1, dict(A0, brow=-0.5, smile=-0.5)), (b - 0.05, dict(A0, brow=-0.5, smile=-0.5)),
                  (b + 0.12, dict(A0, la1=62, la2=40, ra1=62, ra2=40, head=-5, brow=1.0, smile=-0.5, look=0.0)),
                  (b + 0.65, dict(A0, head=-9, brow=0.6, smile=-0.4, look=0.0)), (d - 0.15, dict(A0, head=-9, brow=0.8, smile=-0.4, look=0.0)),
                  (d + 0.2, head_), (T['cu_k2'], head_), (T['cu_k2'] + 0.4, dict(A0, la1=120, la2=110, brow=0.7, smile=-0.2)),
                  (T['out'], dict(A0, la1=120, la2=110, brow=0.7, smile=-0.2))])
    P = dict(P)
    if a + 0.05 < t < a + 1.05:                       # "na beta na": the hand wags, the head shakes
        k = math.sin(math.pi * (t - a - 0.05) / 1.0)
        P['ra2'] += 20 * k * math.sin(2 * math.pi * 3.2 * (t - a))
        P['head'] += 7 * k * math.sin(2 * math.pi * 3.2 * (t - a) + 0.6)
    return P


# Where Kishan walks: toon.Walker turns him the way he goes and steps with the ground he covers (no sliding feet).
RUN_UP = toon.Walker([(T['run'], 930, 1960, 0.95), (T['in'] - 0.25, 500, 1236, 0.34)])             # up the path to the door: his back to us
WALK_IN = toon.Walker([(T['in'] + 0.1, 40, 1600, 0.95), (T['in'] + 1.0, 330, 1600, 0.95, toon.TALK)], rest=toon.TALK)   # in through the door, then
                                                                                                    # he stands turned to Kaka


def alive(P, who, t, ph):
    """Breathing, a little sway, blinks and the mouth: nobody ever stands frozen."""
    m = mouth(who, t)
    P = dict(P)
    P['bob'] = 4 * math.sin(2 * math.pi * t / 3.1 + ph) + 6 * m
    P['lean'] = P.get('lean', 0) + 0.8 * math.sin(2 * math.pi * t / 4.3 + ph)
    P['head'] = P.get('head', 0) + 1.5 * math.sin(2 * math.pi * t / 3.7 + ph) + 2.5 * m * math.sin(2 * math.pi * 2.2 * t)
    P['blink'] = toon.blink_at(t, ph)
    P['mouth'] = m
    return P


def drip_hit(t):
    """How hard the latest drop has just hit Kaka's turban (1 at the moment it lands, fading to 0)."""
    if t < T['drip']:
        return 0.0
    v = ((t - T['drip']) % 0.45) / 0.175
    return max(0.0, 1 - v)


def drips(c, t, x, y_top):
    """Drops falling from the beam onto Kaka's turban (one every 0.45 s), with a splash when each one lands."""
    for k in range(int(max(0.0, t - T['drip'] + 0.35) / 0.45) + 1):
        u = (t - (T['drip'] - 0.35 + 0.45 * k)) / 0.35
        if 0 <= u < 1:
            yy = 150 + (y_top - 150) * u * u
            c.blob([(x, yy - 20), (x + 9, yy + 2), (x, yy + 13), (x - 9, yy + 2)], '#9fd0ee', 2.5, '#4f8fbb', n=4)
        elif 1 <= u < 1.5:
            v = (u - 1) / 0.5
            for sg in (-1, 1):
                c.stroke([(x + sg * 8, y_top - 4), (x + sg * (20 + 26 * v), y_top - 26 - 18 * v), (x + sg * (34 + 40 * v), y_top - 8)], 3,
                         '#9fd0ee')


# ---- what lives in the places (owner, 13 Dec 2026: movement in the background, like a cartoon film)
NEIGHBOUR = toon.Villager(skin='#b9794c', kurta='#6f8f5a', lower='#e9e2d0', hair='#1c1512', moustache='#1c1512', sleeves='full')


def lane_life(c, t, storm):
    """The lane in the storm: a neighbour hurries home with a bundle on his head, the dog shelters under the eave,
    the washing somebody forgot whips about, leaves fly, the wind draws its streaks."""
    life.clothesline(c, 20, 1150, 300, 1120, t, n=3, seed=2, wind=2.4 if storm else 1.2)
    if storm:
        life.passerby(c, t, NEIGHBOUR, x0=-160, x1=1260, y=1330, s=0.4, t0=0.3, speed=1.5, carry='bundle', lean=6)
        life.gust(c, t, n=3, box=(0, 620, 1080, 1250))
    if storm:                                         # the dog shelters under the eave; when the rain eases it comes out, tail going
        life.dog(c, 780, 1236, 0.5, t, flip=True, wag=0.15, pant=False, color='#b98a5a')
    else:
        life.dog(c, 930, 1330, 0.62, t, flip=True, wag=1.0, color='#b98a5a')
    life.leaves(c, t, n=9 if storm else 4, box=(-300, 350, 900, 1500), wind=230.0 if storm else 90.0, seed=4)


def lane_front(c, t):
    """Close to the lens: grass at the bottom of the picture, bending in the wind. It moves more than the lane when the
    camera moves."""
    with c.far(1.25):
        life.grass(c, -120, 1200, 1905, t, n=10, h=96, seed=3, wind=2.2, color='#3f7f32')


def room_life(c, t):
    """The room: the door cloth breathes in the storm wind, dust drifts in the lantern light, a moth circles it, the
    cat on the cot watches the two men."""
    life.curtain(c, 0, 522, 118, 560, t, color='#a8553a', wind=1.9)
    life.motes(c, t, n=16, box=(230, 190, 560, 640))
    life.butterflies(c, t, n=1, box=(384, 300, 396, 312), seed=6, colors=('#e6dcc4',))
    life.cat(c, 986, 1152, 0.62, t, flip=True, color='#3a3238', eyes='#e0c94a')


def roof_leak(c, t):
    """Insert: the thatch over Kaka's head, seen from below. A wet patch on the beam, and drop after drop lets go."""
    c.vgrad(0, 1920, '#4a3518', '#6b4d22')
    for r in range(13):                               # rows of straw
        y = 60 + r * 150
        c.poly([(0, y), (1080, y + 30), (1080, y + 120), (0, y + 90)], '#7a5a28' if r % 2 else '#6c4f22', 0)
        for k in range(16):
            x = (k * 73 + r * 31) % 1080
            c.stroke([(x, y + 8 + 0.028 * x), (x + 26, y + 84 + 0.028 * x)], 3, '#55401c')
        c.stroke([(0, y), (1080, y + 30)], 4, '#3d2c12')
    c.poly([(0, 700), (1080, 780), (1080, 930), (0, 850)], '#6b4426', 3)                  # the beam
    for k in range(5):
        c.stroke([(0, 730 + 26 * k), (540, 772 + 26 * k), (1080, 810 + 26 * k)], 2.5, '#4f3119')
    for x in (190, 880):                              # rope lashings
        c.poly([(x, 700 + 0.074 * x), (x + 46, 704 + 0.074 * x), (x + 46, 856 + 0.074 * x), (x, 852 + 0.074 * x)], '#c9b27a', 3)
    lx, ly = 560.0, 892.0                             # the leak
    c.blob([(lx - 150, ly - 150), (lx + 40, ly - 190), (lx + 190, ly - 110), (lx + 130, ly - 10), (lx - 60, ly + 4), (lx - 170, ly - 60)],
           '#3a2916', 0, n=6)
    c.blob([(lx - 70, ly - 90), (lx + 30, ly - 110), (lx + 80, ly - 50), (lx - 10, ly - 20)], '#2c1f10', 0, n=6)
    c.stroke([(lx - 40, ly - 80), (lx + 10, ly - 92), (lx + 46, ly - 66)], 3, '#8fb9d6')                      # a wet shine
    k0 = int(max(0.0, t - T['drip'] + 0.35) / 0.45)
    for k in (k0, k0 + 1):                            # each drop swells on the beam, lets go, and falls out of the picture
        let_go = T['drip'] - 0.35 + 0.45 * k
        u = (t - let_go) / 0.4
        if -1.0 <= u < 0:
            r = 6 + 13 * (1 + u)
            c.blob([(lx, ly - 6), (lx + r * 0.8, ly + r * 0.7), (lx, ly + r * 1.9), (lx - r * 0.8, ly + r * 0.7)], '#9fd0ee', 2.5, '#4f8fbb', n=4)
        elif 0 <= u < 1.2:
            yy = ly + 20 + 1300 * u * u
            c.blob([(lx, yy - 26), (lx + 15, yy + 4), (lx, yy + 22), (lx - 15, yy + 4)], '#9fd0ee', 2.5, '#4f8fbb', n=4)
    glow = 0.06 + 0.02 * math.sin(t * 9)                 # lantern light from below
    c.im = np.clip(c.im.astype(np.float32) * (0.82 + glow), 0, 255).astype(np.uint8)


# ================================================================== frames
def camera(s, t):
    lt, d = t - s['start'], s['end'] - s['start']
    u = ease(lt / d)
    sid = s['id']
    if sid == 'outside':
        return 1.0 + 0.1 * u, 540 - 20 * u, 960 + 60 * u
    if sid == 'outside2':
        return 1.12 + 0.1 * u, 530, 1160 - 40 * u
    if sid in ('room_wide', 'room_wide2'):
        return 1.0 + 0.05 * u, 540, 960
    if sid == 'roof':
        return 1.4 + 0.15 * u, 560, 930 + 50 * u
    # The talk is filmed from a comfortable distance (owner, 13 Dec 2026): both men stay in the picture with the room
    # around them, the camera only leans towards the one who speaks and drifts. No head-and-shoulders close-ups.
    two = [(330, 1600, 0.95), (760, 1600, 0.92)]
    lean = -70 if sid.startswith('room_kishan') else 70
    z0, x0, y0 = toon.framing(two, 1.16, lead=lean * 0.5)
    z1, x1, y1 = toon.framing(two, 1.26, lead=lean)
    return z0 + (z1 - z0) * u, x0 + (x1 - x0) * u, y0 + (y1 - y0) * u


def scene(t):
    s = next(x for x in SHOTS if x['start'] <= t < x['end']) if t < TOTAL else SHOTS[-1]
    c = toon.Canvas(W, H)
    c.cam(*camera(s, t))
    sid = s['id']
    if sid == 'outside':
        fl = toon.flash_at(t, [0.7])
        toon.village_outside(c, t, fl, bolt_on=0.7 <= t < 0.82, wind=1.6)
        lane_life(c, t, storm=True)
        toon.rain(c, t, n=170, seed=3)
        if t >= T['run']:                             # Kishan hurries up the path to Kaka's door, one arm over his head
            P = dict(K0, lean=2, la1=150, la2=96, brow=0.8, smile=-0.2, look=0.4, blink=toon.blink_at(t, 0.3))
            KISHAN.draw(c, wet=1, t=t, **RUN_UP.at(t), **P)
        toon.rain(c, t, n=70, seed=5, width=2.8, length=84)
        lane_front(c, t)
    elif sid == 'outside2':
        fl = toon.flash_at(t, [T['l6'] + 1.9], peak=0.4)
        toon.village_outside(c, t, fl, wind=1.2)
        lane_life(c, t, storm=False)
        toon.rain(c, t, n=170, seed=3)
        lt = t - s['start']
        nod = 4 * math.sin(2 * math.pi * 1.4 * lt) * math.exp(-lt / 1.2)
        PA = alive(dict(A0, smile=0.8, brow=0.3, look=0.5, head=3 + nod), 'kaka', t, 1.3)
        PK = alive(dict(K0, ra1=48, ra2=118, smile=0.9, brow=0.1, look=0.5, head=-2), 'kishan', t, 0.2)
        KAKA.draw(c, 410, 1640, 0.8, turn=toon.face_to(410, 650, 0.45), t=t, **PA)                  # they look at each other, smiling
        KISHAN.draw(c, 650, 1650, 0.83, flip=True, turn=toon.face_to(650, 410, 0.45, flip=True), hold='umbrella', t=t, **PK)
        toon.rain(c, t, n=60, seed=5, width=2.8, length=84)
        lane_front(c, t)
    elif sid == 'roof':
        roof_leak(c, t)
    else:
        fl = toon.flash_at(t, [T['bolt']])
        toon.room_inside(c, t, fl)
        room_life(c, t)
        jump = 0.0
        if T['bolt'] <= t < T['bolt'] + 0.45:         # both start at the thunder
            jump = 34 * math.sin(math.pi * (t - T['bolt']) / 0.45)
        PK = alive(kishan_pose(t), 'kishan', t, 0.2)
        PK['bob'] += jump
        PA = alive(kaka_pose(t), 'kaka', t, 1.3)
        PA['bob'] += jump * 0.8
        hit = drip_hit(t)                             # each drop makes him duck and blink
        PA['blink'] = max(PA['blink'], hit)
        info = KAKA.draw(c, 760, 1600 + 7 * hit, 0.92, flip=True, turn=toon.face_to(760, 330, flip=True), t=t, **PA)   # he faces Kishan:
                                                      # people who talk look at each other, not at the camera (owner, 13 Dec 2026)
        if t >= T['drip'] - 0.35:
            drips(c, t, info['top'][0] + 6, info['top'][1] + 26)
        KISHAN.draw(c, wet=1.0, t=t, **WALK_IN.at(t), **PK)                                 # walks in, then stands turned to Kaka
    return c.out(), s


class Composer:
    def __init__(self):
        self.badge = pill('गाँव की कहानी', font(POP_B, 34), fill=(24, 120, 70, 235))
        self.title = plain('टपकती छत', font(POP_B, 124), fg=YELLOW + (255,), stroke=9)
        self.handle = plain('@bablu.masterji', font(POP_M, 30), fg=(255, 255, 255, 190), stroke=2)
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
            states = [render_text_block(rows, space, f, (lambda i, k=k: YELLOW + (255,) if i == k else (255, 255, 255, 255)), lh=92)
                      for k in range(-1, len(ws))]
            self.subs.append(dict(start=Lr['start'], end=Lr['start'] + Lr['dur'] + 0.15, times=[Lr['start'] + w['t'] for w in Lr['words']],
                                  states=states))
        f2 = font(KALAM, 62)
        rows, space = layout_words('सीख: मुसीबत में जो साथ दे, वही अपना।'.split(), f2, 760)
        self.moral = render_text_block(rows, space, f2, lambda i: (YELLOW if i == 0 else (255, 255, 255)) + (255,), lh=84)

    def frame(self, t):
        out, s = scene(t)
        out = np.ascontiguousarray(out)
        lt = t - s['start']
        if lt < 0.1 and s['start'] > 0:               # a quick dip at every cut
            out = (out * (0.55 + 4.5 * lt)).astype(np.uint8)
        blit(out, self.badge, W // 2 - self.badge.shape[1] // 2, 60, 1.0)
        a = min(1.0, t / 0.25, max(0.0, (T['l1'] + 1.6 - t) / 0.4))
        if a > 0:
            pop = 1 + 0.12 * math.exp(-t / 0.12) * math.cos(t * 22)
            ti = cv2.resize(self.title, None, fx=pop, fy=pop, interpolation=cv2.INTER_LINEAR)
            blit(out, ti, W // 2 - ti.shape[1] // 2, 250 - ti.shape[0] // 2, a)
        for it in self.subs:
            if it['start'] - 0.05 <= t < it['end']:
                k = sum(1 for x in it['times'] if x <= t) - 1
                img = it['states'][k + 1]
                fade = min(1.0, (t - it['start'] + 0.05) / 0.12, (it['end'] - t) / 0.12)
                blit(out, img, W // 2 - img.shape[1] // 2, 1560 - img.shape[0] // 2, fade)
        if t >= T['moral']:
            blit(out, self.moral, W // 2 - self.moral.shape[1] // 2, 1560 - self.moral.shape[0] // 2, min(1.0, (t - T['moral']) / 0.3))
        blit(out, self.handle, W // 2 - self.handle.shape[1] // 2, 1838, 1.0)
        if t > TOTAL - 0.3:
            out = (out * max(0.0, (TOTAL - t) / 0.3)).astype(np.uint8)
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
        out[:, s:e] += x[:, :e - s] * g

    for Lr in VLINES:
        put(sfx.voice(read_wav(HERE / 'voice' / f"{Lr['key']}.wav")), Lr['start'], 1.0)
        vo[int(Lr['start'] * SR):int((Lr['start'] + Lr['dur']) * SR)] = 1
    bed = np.zeros((2, n))
    for s in SHOTS:                                   # rain: loud outside, muffled in the room
        inside = s['place'] != 'lane'
        x = sfx.rain(s['end'] - s['start'] + 0.2, inside)
        a = int(s['start'] * SR)
        e = min(n, a + x.shape[1])
        fade = np.clip(np.arange(e - a) / (SR * 0.12), 0, 1)
        bed[:, a:e] += x[:, :e - a] * fade * (1.0 if inside else 1.5)
    env = smooth(smooth(vo, int(SR * 0.12)), int(SR * 0.12))
    out += bed * (1 - 0.45 * np.clip(env, 0, 1))
    put(sfx.thunder(), 0.7 + 0.15, 0.9)
    put(sfx.thunder(), T['bolt'] + 0.12, 1.0)
    put(sfx.thunder(), T['l6'] + 1.9 + 0.3, 0.4)
    for k in range(3):
        put(sfx.footstep(0.8), T['in'] + 0.2 + k * 0.3, 0.6)
    k = 0
    while T['drip'] + 0.45 * k < T['out'] - 0.1:
        put(sfx.plop(), T['drip'] + 0.45 * k, 0.55)
        k += 1
    tn = sfx.tune(TOTAL + 1, 'desi', seed=5)          # a light tune under the whole story (every video has one)
    m = min(n, tn.shape[1])
    fade = np.clip(np.arange(m) / (SR * 1.5), 0, 1) * np.clip((TOTAL - np.arange(m) / SR) / 1.5, 0, 1)
    out[:, :m] += tn[:, :m] * 0.13 * (1 - 0.45 * np.clip(env[:m], 0, 1)) * fade
    out = np.tanh(out * 1.1) * 0.9
    return out[:, :int(TOTAL * SR)]


# ================================================================== main
def main(argv):
    cmd = argv[0] if argv else 'plan'
    if cmd == 'plan':
        for s in SHOTS:
            print(f"{s['id']:13s} {s['start']:6.2f} {s['end']:6.2f}")
        for Lr in VLINES:
            print(f"  L{Lr['n']} {Lr['who']:8s} {Lr['start']:6.2f}-{Lr['start'] + Lr['dur']:6.2f}  {Lr['text']}")
        line, bad = variety(SHOTS, TOTAL)             # many different backgrounds and scenes: fix every FIX line before drawing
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
        final = out / 'Gaon_ki_Kahani_Tapakti_Chhat_30s.mp4'
        tmp = out / 'final.part.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(vid), '-i', str(HERE / 'mix.wav'), '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                        '-shortest', '-movflags', '+faststart', str(tmp)], check=True)
        os.replace(tmp, final)
        print('done', final, round(TOTAL, 2))


if __name__ == '__main__':
    main(sys.argv[1:])
