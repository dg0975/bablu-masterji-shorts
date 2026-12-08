"""'Raat ka mehmaan': a 30 s horror story in the flat cartoon look (anim/gn/toon.py) with a night grade, Gemini
voices, code-made sound. Frames are drawn straight into the video.

    python3 film.py plan            # print the timeline
    python3 film.py stills 3.2,9.5  # check frames
    python3 film.py video           # draw, mix, mux -> out/

Story: on a stormy night Vikram, a traveller, sees a hut with a light. An old woman lets him in. He asks why the
photo on the wall, her photo, has a garland on it. "Because nobody has lived in this house for ten years."
Lightning: she is gone, the lantern is out. But the photo is smiling now.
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
from gn.rigs import track, ease, ease_out  # noqa: E402

LINES = json.loads((HERE / 'voice' / 'lines.json').read_text())
WHO = ['narrator', 'amma', 'vikram', 'amma', 'narrator', 'narrator']

VIKRAM = toon.Villager(skin='#c98d5f', kurta='#a8323a', lower='#39424f', lower_kind='pants', hair='#1c1512', glasses=True,
                       straps='#4a3626', sleeves='full')
AMMA = toon.Villager(skin='#cdb39b', kurta='#b9b3c6', lower='#d9d6e0', lower_kind='saree', scarf='#e6e3ec', old=True,
                     hair_style='bun', sleeves='half')
LANTERN = (250.0, 330.0)
PIC = (330, 330, 550, 620)                           # the photo on the wall


def L(n):
    return LINES[n - 1]


def wt(n, i):
    return L(n)['words'][i]['t']


def read_wav(path):
    o = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'],
                       capture_output=True, check=True).stdout
    return np.frombuffer(o, np.int16).astype(np.float64) / 32768


# ================================================================== timeline
def plan():
    T = {}
    T['l1'] = 1.2
    T['walk'] = 2.0                                  # Vikram comes up the path
    T['in'] = T['l1'] + L(1)['dur'] + 0.5            # cut: inside
    T['l2'] = T['in'] + 0.5
    T['cu_v'] = T['l2'] + L(2)['dur'] + 0.2          # close on Vikram
    T['l3'] = T['cu_v'] + 0.2
    T['pic1'] = T['l3'] + wt(3, 2) - 0.15            # the photo with the garland
    T['cu_a'] = T['l3'] + L(3)['dur'] + 0.25         # close on Amma
    T['l4'] = T['cu_a'] + 0.25
    T['hollow'] = T['l4'] + wt(4, 7) - 0.05          # "koi nahin rehta": her eyes go black
    T['wide2'] = T['l4'] + L(4)['dur'] + 0.45
    T['bolt'] = T['wide2'] + 0.3                     # lightning: she is gone, the lantern is out
    T['l5'] = T['bolt'] + 0.45
    T['pic2'] = T['l5'] + L(5)['dur'] + 0.3          # the photo again
    T['l6'] = T['pic2'] + 0.35
    T['punch'] = T['l6'] + L(6)['dur'] + 0.15        # the photo moves
    T['end'] = T['punch'] + 1.2
    cuts = [('outside', 0.0), ('wide', T['in']), ('vikram', T['cu_v']), ('pic1', T['pic1']), ('amma', T['cu_a']),
            ('wide2', T['wide2']), ('pic2', T['pic2'])]
    shots = [dict(id=a, start=s, end=(cuts[i + 1][1] if i + 1 < len(cuts) else T['end'])) for i, (a, s) in enumerate(cuts)]
    lines = [dict(n=n, who=WHO[n - 1], start=T[f'l{n}'], **L(n)) for n in range(1, 7)]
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


# ================================================================== acting
V0 = dict(la1=8, la2=8, ra1=8, ra2=8, lean=0, head=0, brow=0.3, smile=0.0, look=0.6)
M0 = dict(la1=20, la2=-100, ra1=20, ra2=-100, lean=0, head=0, brow=0.2, smile=0.4, look=0.6)


def vikram_pose(t):
    hands = dict(V0, la1=30, la2=-112, ra1=30, ra2=-112, head=4, smile=0.3)             # hands together, thankful
    point = dict(V0, la1=14, la2=-40, ra1=62, ra2=92, head=-7, lean=-2, brow=0.7, look=0.5)   # points up at the photo
    scared = dict(V0, la1=34, la2=-118, ra1=40, ra2=-110, lean=-6, head=-3, brow=1.0, smile=-0.6, look=0.8)
    b = T['bolt']
    return track(t, [(T['in'], dict(V0, lean=5, brow=0.6)), (T['l2'] + 0.5, dict(V0, lean=3, brow=0.4)), (T['l2'] + 0.9, hands),
                     (T['cu_v'], hands), (T['l3'] + 0.25, dict(hands, head=-4, brow=0.6, smile=0.0, look=0.5)), (T['l3'] + 0.7, point),
                     (T['cu_a'], point), (T['cu_a'] + 0.5, dict(V0, brow=0.7, smile=-0.2)), (b - 0.05, dict(V0, brow=0.8, smile=-0.3)),
                     (b + 0.12, dict(V0, la1=64, la2=40, ra1=64, ra2=40, lean=-6, head=-5, brow=1.0, smile=-0.6)),
                     (b + 0.7, scared), (b + 1.5, dict(scared, look=-0.8, head=4)), (b + 2.3, dict(scared, look=0.9, head=-2)),
                     (T['pic2'], dict(scared, look=0.3, head=-8))])


def amma_pose(t):
    come = dict(M0, ra1=58, ra2=34, head=5, smile=0.6, lean=-2)                          # an arm out: come in
    return track(t, [(T['in'], dict(M0, smile=0.3)), (T['l2'] - 0.1, dict(M0, smile=0.3)), (T['l2'] + 0.25, come), (T['l2'] + 1.5, come),
                     (T['l2'] + 1.9, dict(M0, head=3, smile=0.5)), (T['l3'], dict(M0, smile=0.4)),
                     (T['l3'] + 1.3, dict(M0, smile=0.1, look=0.9, head=-2)), (T['l4'], dict(M0, smile=0.1, brow=0.0)),
                     (T['hollow'] - 0.2, dict(M0, smile=0.3, brow=0.0, head=3)), (T['hollow'] + 0.6, dict(M0, smile=1.0, brow=-0.2, head=8)),
                     (T['bolt'], dict(M0, smile=1.0, brow=-0.2, head=9))])


def alive(P, who, t, ph, k=1.0):
    m = mouth(who, t)
    P = dict(P)
    P['bob'] = (4 * math.sin(2 * math.pi * t / 3.1 + ph) + 6 * m) * k
    P['lean'] = P.get('lean', 0) + 0.8 * k * math.sin(2 * math.pi * t / 4.3 + ph)
    P['head'] = P.get('head', 0) + (1.5 * math.sin(2 * math.pi * t / 3.7 + ph) + 2.5 * m * math.sin(2 * math.pi * 2.2 * t)) * k
    P['blink'] = toon.blink_at(t, ph)
    P['mouth'] = m
    return P


def portrait(c, t, alive_=0.0, tilt=0.0):
    """Her framed photo with a marigold garland. alive_ > 0: the face in it has changed (smile, black eyes)."""
    x0, y0, x1, y1 = PIC
    c.poly([(x0 - 14, y0 - 14), (x1 + 14, y0 - 14), (x1 + 14, y1 + 14), (x0 - 14, y1 + 14)], '#5a3d25', 3)
    c.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], '#cdbf9f', 0)
    AMMA.draw(c, (x0 + x1) / 2, y0 + 118 + 884 * 0.27, 0.27, smile=0.15 + 0.85 * alive_, hollow=alive_, head=tilt, look=0.0,
              brow=-0.3 * alive_, t=t)
    wall = toon.mixc('#e9c684', '#deb46c', (y1 + 40) / 1300.0)
    c.poly([(x0 - 60, y1 + 14), (x1 + 60, y1 + 14), (x1 + 60, y1 + 190), (x0 - 60, y1 + 190)], wall, 0)
    for a, b in (((x0 - 14, y0 - 14), (x1 + 14, y0)), ((x0 - 14, y1), (x1 + 14, y1 + 14)), ((x0 - 14, y0), (x0, y1)), ((x1, y0), (x1 + 14, y1))):
        c.poly([a, (b[0], a[1]), b, (a[0], b[1])], '#5a3d25', 0)
    c.poly([(x0 - 14, y0 - 14), (x1 + 14, y0 - 14), (x1 + 14, y1 + 14), (x0 - 14, y1 + 14)], None, 3)
    c.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], None, 2.5)
    c.stroke([((x0 + x1) / 2, y0 - 14), ((x0 + x1) / 2, y0 - 60)], 2.5, '#3a2c22')
    n = 23                                            # the garland hangs from the top corners across the picture
    for k in range(n):
        u = k / (n - 1)
        sag = 1 - (2 * u - 1) ** 2                    # it sways a little in the draught
        gx = x0 - 8 + (x1 - x0 + 16) * u + 5 * sag * math.sin(2 * math.pi * t / 2.3)
        gy = y0 + 6 + (y1 - y0 - 52) * sag + 2.5 * sag * math.sin(2 * math.pi * t / 1.15 + 1.0)
        c.oval(gx, gy, 10.5, 10.5, '#f39a1e' if k % 2 else '#f6c21c', 1.6, '#a85f10')


# ================================================================== frames
def camera(s, t):
    lt, d = t - s['start'], s['end'] - s['start']
    u = ease(lt / d)
    sid = s['id']
    if sid == 'outside':
        return 1.0 + 0.12 * u, 540 - 20 * u, 960 + 70 * u
    if sid in ('wide', 'wide2'):
        return 1.0 + 0.05 * u, 540, 960
    if sid == 'vikram':
        return 1.6 + 0.05 * u, 300, 850
    if sid == 'amma':
        return 1.55 + 0.3 * ease(max(0.0, (t - T['l4']) / (T['wide2'] - T['l4']))), 772, 850
    if sid == 'pic1':
        return 2.5 + 0.2 * u, 440, 490
    z = 2.4 + 0.5 * ease(min(1.0, lt / (T['punch'] - s['start'])))                    # pic2
    if t >= T['punch']:
        z += 1.0 * ease_out(min(1.0, (t - T['punch']) / 0.14))
    return z, 440, 470 - 10 * ease(min(1.0, max(0.0, (t - T['punch']) / 0.14)))


def scene(t):
    s = next((x for x in SHOTS if x['start'] <= t < x['end']), SHOTS[-1])
    c = toon.Canvas(W, H)
    c.cam(*camera(s, t))
    S = lambda x, y, r=0.0: ((x - c.cx) * c.z + W / 2, (y - c.cy) * c.z + H / 2, r * c.z)
    sid = s['id']
    flash = 0.0
    if sid == 'outside':
        flash = toon.flash_at(t, [0.6])
        toon.village_outside(c, t, 0.0, bolt_on=0.6 <= t < 0.72)
        toon.rain(c, t, n=170, seed=3)
        u = (t - T['walk']) / (T['in'] - 0.3 - T['walk'])
        if u >= 0:                                    # Vikram comes up the path, an arm over his head
            v = ease(min(1.0, u)) * 0.6 + min(1.0, u) * 0.4
            x, y, sc = 930 + (500 - 930) * v, 1960 + (1236 - 1960) * v, 0.95 + (0.34 - 0.95) * v
            st = math.sin(2 * math.pi * 2.6 * t) if u < 1 else 0.0
            P = dict(V0, lean=6 if u < 1 else 2, la1=18 + 14 * st, la2=40, ra1=150, ra2=96, brow=0.8, smile=-0.3, look=0.4,
                     bob=9 * abs(st), blink=toon.blink_at(t, 0.3))
            VIKRAM.draw(c, x, y, sc, flip=True, step=st, wet=1, t=t, **P)
        toon.rain(c, t, n=70, seed=5, width=2.8, length=84)
        gx, gy, gr = S(695, 952, 300)
        img = toon.night(c.out(), 0.92, glows=[(gx, gy, gr, (1.0, 0.8, 0.42), 0.95)])
    else:
        gone = t >= T['bolt'] + 0.04                  # after the lightning she is not there and the lantern is out
        flash = toon.flash_at(t, [T['bolt']], peak=0.95) if sid == 'wide2' else 0.0
        toon.room_inside(c, t, 0.0, shelf=False, lantern_x=LANTERN[0], lit=not gone)
        after = sid == 'pic2'
        tilt = 4 * ease(min(1.0, max(0.0, (t - T['l6']) / (T['punch'] - T['l6'])))) if after else 0.0   # it creeps
        if after and t >= T['punch']:                 # the photo: her head drops to one side
            tilt += 14 * ease_out(min(1.0, (t - T['punch']) / 0.12)) + 1.5 * math.sin(40 * (t - T['punch'])) * math.exp(-(t - T['punch']) * 7)
        portrait(c, t, 1.0 if after else 0.0, tilt)
        if sid not in ('pic1', 'pic2'):
            jump = 30 * math.sin(math.pi * (t - T['bolt']) / 0.45) if T['bolt'] <= t < T['bolt'] + 0.45 else 0.0
            if not gone:
                PA = alive(amma_pose(t), 'amma', t, 1.3, k=0.5 if t < T['hollow'] else 0.15)
                hol = min(1.0, max(0.0, (t - T['hollow']) / 0.5 + 0.5)) if t >= T['hollow'] else 0.0
                if hol:
                    PA['blink'] = 0.0
                AMMA.draw(c, 772, 1600, 0.86, flip=True, hollow=hol, t=t, **PA)
            kx, st = 250.0, 0.0
            u = (t - T['in'] - 0.1) / 0.85
            if u < 1:                                 # he comes in through the door
                kx = 40 + (250 - 40) * ease_out(max(0.0, u))
                st = math.sin(2 * math.pi * 3.0 * t) * (1 - ease(max(0.0, u) ** 2))
            PV = alive(vikram_pose(t), 'vikram', t, 0.2)
            PV['bob'] += jump + 9 * abs(st)
            if gone:                                  # alone: he backs towards the door, shaking, mouth open
                back = ease(min(1.0, (t - T['bolt'] - 0.5) / 1.6))
                kx -= 46 * back
                st = math.sin(2 * math.pi * 2.2 * t) * back * (1 - back) * 4
                PV['lean'] += 1.6 * math.sin(2 * math.pi * 9 * t)
                PV['mouth'] = 0.45
            VIKRAM.draw(c, kx, 1600, 0.95, step=max(-1.0, min(1.0, st)), wet=1, t=t, **PV)
        if gone:
            gx, gy, gr = S(770, 515, 520)             # only the storm light from the window is left
            img = toon.night(c.out(), 1.0, tint=(0.36, 0.44, 0.78), glows=[(gx, gy, gr, (0.5, 0.6, 0.95), 0.5)])
        else:
            gx, gy, gr = S(LANTERN[0], LANTERN[1], 620)
            k = 0.78 + (0.12 * min(1.0, (t - T['hollow']) / 0.6) if t >= T['hollow'] else 0.0)
            img = toon.night(c.out(), k, glows=[(gx, gy, gr, (1.0, 0.82, 0.5), 0.8)])
    return img, s, flash


class Composer:
    def __init__(self):
        self.badge = pill('रात की कहानी', font(POP_B, 34))
        self.title = plain('रात का मेहमान', font(POP_B, 112), fg=(245, 242, 235, 255), stroke=9)
        self.handle = plain('@bablu.masterji', font(POP_M, 30), fg=(255, 255, 255, 170), stroke=2)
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
        out, s, flash = scene(t)
        x = out.astype(np.float32)
        lt = t - s['start']
        if s['id'] == 'outside' and t < 0.4:
            x *= t / 0.4
        elif lt < 0.1 and s['start'] > 0:
            x *= 0.45 + 5.5 * lt
        if t >= T['punch']:
            flash = max(flash, 0.6 * math.exp(-(t - T['punch']) / 0.1))
        if flash > 0:
            x = x * (1 - flash) + np.array((232, 240, 255), np.float32) * flash
        if t > TOTAL - 0.45:
            x *= max(0.0, (TOTAL - t) / 0.45)
        out = np.ascontiguousarray(np.clip(x, 0, 255).astype(np.uint8))
        blit(out, self.badge, W // 2 - self.badge.shape[1] // 2, 60, 1.0)
        a = min(1.0, max(0.0, (t - 0.3) / 0.25), max(0.0, (T['l1'] + 2.2 - t) / 0.4))
        if a > 0:
            blit(out, self.title, W // 2 - self.title.shape[1] // 2, 250 - self.title.shape[0] // 2, a)
        for it in self.subs:
            if it['start'] - 0.05 <= t < it['end']:
                k = sum(1 for v in it['times'] if v <= t) - 1
                img = it['states'][k + 1]
                fade = min(1.0, (t - it['start'] + 0.05) / 0.12, (it['end'] - t) / 0.12)
                blit(out, img, W // 2 - img.shape[1] // 2, 1590 - img.shape[0] // 2, fade)
        blit(out, self.handle, W // 2 - self.handle.shape[1] // 2, 1838, 1.0)
        return out


# ================================================================== sound
def ghost_voice(a):
    x = a + sfx.lp(a, 220) * 0.4
    x = x / (np.abs(x).max() + 1e-6) * 0.85
    return sfx.reverb(x, 0.4, sfx.IR_HALL)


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
        a = read_wav(HERE / 'voice' / f"{Lr['key']}.wav")
        if Lr['n'] == 4:
            put(ghost_voice(a), Lr['start'], 1.35)
        else:
            put(sfx.voice(a), Lr['start'], 1.0)
        vo[int(Lr['start'] * SR):int((Lr['start'] + Lr['dur']) * SR)] = 1
    env = smooth(smooth(vo, int(SR * 0.12)), int(SR * 0.12))
    duck = 1 - 0.5 * np.clip(env, 0, 1)
    bed = np.zeros((2, n))
    for s in SHOTS:
        inside = s['id'] != 'outside'
        x = sfx.rain(s['end'] - s['start'] + 0.2, inside)
        a = int(s['start'] * SR)
        e = min(n, a + x.shape[1])
        bed[:, a:e] += x[:, :e - a] * np.clip(np.arange(e - a) / (SR * 0.12), 0, 1) * (0.8 if inside else 1.3)
    hush = [(T['punch'] - 1.0, T['punch'] + 0.05)]
    dr = sfx.drone(TOTAL, hush)
    fade = np.clip(np.arange(dr.shape[1]) / (SR * 1.2), 0, 1) * np.clip((TOTAL - np.arange(dr.shape[1]) / SR) / 1.2, 0, 1)
    bed[:, :dr.shape[1]] += dr * 0.3 * fade
    out += bed * duck
    put(sfx.thunder(), 0.6 + 0.15, 0.9)
    for k in range(3):
        put(sfx.footstep(0.8), T['in'] + 0.2 + k * 0.3, 0.6)
    put(sfx.choir(2.8), T['hollow'] - 0.2, 2.6)
    put(sfx.sting(), T['hollow'], 0.4)
    put(sfx.riser(2.2), T['bolt'] - 2.2, 0.45)
    put(sfx.thunder(), T['bolt'] + 0.05, 1.1)
    put(sfx.hit(), T['bolt'], 0.9)
    put(sfx.heartbeat(6, 104), T['bolt'] + 0.6, 0.6)
    put(sfx.riser(2.2), T['punch'] - 2.2, 0.5)
    put(sfx.strings(), T['punch'], 0.85)
    put(sfx.hit(), T['punch'], 0.95)
    put(sfx.sting(), T['punch'], 0.5)
    out = np.tanh(out * 1.1) * 0.9
    return out[:, :int(TOTAL * SR)]


# ================================================================== main
def main(argv):
    cmd = argv[0] if argv else 'plan'
    if cmd == 'plan':
        for s in SHOTS:
            print(f"{s['id']:9s} {s['start']:6.2f} {s['end']:6.2f}")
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
        final = out / 'Raat_ki_Kahani_Raat_ka_Mehmaan_30s.mp4'
        tmp = out / 'final.part.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(vid), '-i', str(HERE / 'mix.wav'), '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                        '-shortest', '-movflags', '+faststart', str(tmp)], check=True)
        os.replace(tmp, final)
        print('done', final, round(TOTAL, 2))


if __name__ == '__main__':
    main(sys.argv[1:])
