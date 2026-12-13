"""'Sunsaan sadak': a 30 s horror story in the flat cartoon look, built to frighten: a lonely road at night seen from
behind the walker, a figure that is nearer in every flash of lightning, silence, then her face.

    python3 film.py plan            # print the timeline
    python3 film.py stills 3.2,9.5  # check frames
    python3 film.py video           # draw, mix, mux -> out/

Story: at midnight Arjun walks home along an empty road. Anklets ring behind him. He turns: nobody. Lightning: a
woman in white, far away. Lightning again: nearer. His torch dies. The road is empty, but she whispers at his ear.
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
from gn import toon, life  # noqa: E402
from gn.rigs import track, ease, ease_out  # noqa: E402

LINES = json.loads((HERE / 'voice' / 'lines.json').read_text())
WHO = ['narrator', 'narrator', 'arjun', 'ghost', 'narrator']
ARJUN = toon.Villager(skin='#b67d54', kurta='#24424e', lower='#2b2f3a', lower_kind='pants', hair='#15131a', sleeves='full',
                      face='long', eye=0.7, stubble=True, collar='#172a31')
AHEAD = toon.Road(seed=1, tree=(-7.0, 34.0), lamp=(3.7, 27.0))     # the way home
BEHIND = toon.Road(seed=5, tree=(6.8, 20.0), lamp=None)            # the way he came
DARK = (0.17, 0.22, 0.44)
SPEED, STOP = 1.25, 6.7


def L(n):
    return LINES[n - 1]


def read_wav(path):
    o = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'],
                       capture_output=True, check=True).stdout
    return np.frombuffer(o, np.int16).astype(np.float64) / 32768


# ================================================================== timeline
def plan():
    T = dict(l1=1.0, payal1=6.4, payal2=7.5, l2=7.0)
    T['face1'] = T['l2'] + 1.7                        # close on Arjun, listening
    T['back'] = T['l2'] + L(2)['dur'] + 0.1           # he turns round: the road behind him
    T['l3'] = T['back'] + 1.2
    T['flash1'] = T['l3'] + L(3)['dur'] + 0.5         # far away
    T['payal3'] = T['flash1'] + 1.0
    T['flash2'] = T['flash1'] + 1.9                   # nearer
    T['dies'] = T['flash2'] + 1.0                     # the torch goes out
    T['payal4'] = T['dies'] + 0.5
    T['flash3'] = T['dies'] + 1.2                     # the road is empty
    T['face2'] = T['flash3'] + 0.7                    # close on Arjun in the dark
    T['l4'] = T['face2'] + 1.1
    T['close2'] = T['l4'] - 0.1                      # only now the close-up: her whisper at his ear (3 s, the film's one long close-up)
    T['jump'] = T['l4'] + L(4)['dur'] + 0.55          # her face
    T['black'] = T['jump'] + 1.0
    T['final'] = T['black'] + 0.8                     # the empty road, his torch on it
    T['l5'] = T['final'] + 0.4
    T['end'] = T['l5'] + L(5)['dur'] + 1.2
    cuts = [('walk', 0.0), ('face1', T['face1']), ('back', T['back']), ('stand', T['face2']), ('face2', T['close2']), ('jump', T['jump']),
            ('black', T['black']), ('final', T['final'])]
    shots = [dict(id=a, start=s, end=(cuts[i + 1][1] if i + 1 < len(cuts) else T['end'])) for i, (a, s) in enumerate(cuts)]
    lines = [dict(n=n, who=WHO[n - 1], start=T[f'l{n}'], **L(n)) for n in range(1, 6)]
    return shots, lines, T


SHOTS, VLINES, T = plan()
TOTAL = T['end']
PLACE = dict(walk='road ahead', face1='the road, facing him', back='road behind', stand='the road, facing him', face2='his face',
             jump='her face', black='dark', final='road ahead')
for _s in SHOTS:                                      # the background each shot is drawn on (build.variety counts them)
    _s['place'] = PLACE[_s['id']]
FLASHES = [T['flash1'], T['flash2'], T['flash3']]
TALK = {}


def mouth(who, t):
    for Lr in VLINES:
        if Lr['who'] == who and Lr['start'] <= t < Lr['start'] + Lr['dur']:
            if Lr['n'] not in TALK:
                TALK[Lr['n']] = toon.talk_curve(read_wav(HERE / 'voice' / f"{Lr['key']}.wav"), SR, FPS)
            cur = TALK[Lr['n']]
            return float(cur[min(len(cur) - 1, int((t - Lr['start']) * FPS))])
    return 0.0


def walked(t):
    """Metres walked: steady, then he slows to a stop when he hears the anklets."""
    if t <= STOP - 0.6:
        return SPEED * t
    u = min(1.0, (t - (STOP - 0.6)) / 0.6)
    return SPEED * (STOP - 0.6) + SPEED * 0.6 * (u - u * u / 2)


def moving(t):
    return max(0.0, min(1.0, (STOP - t) / 0.6))


def lamp_flicker(t, bad=0.0):
    v = math.sin(t * 23.0) + math.sin(t * 7.3 + 1.0) + bad * math.sin(t * 41.0)
    return 0.15 if v > 1.45 - bad else 1.0


def torch_power(t):
    if t >= T['dies']:
        return 0.0
    if t >= T['dies'] - 0.7:                          # it stutters before it goes
        return 1.0 if math.sin(t * 46.0) > -0.2 else 0.15
    return 1.0


def flash_of(t):
    return toon.flash_at(t, FLASHES, peak=1.0, tau=0.16)


# ================================================================== frames
def road_life(c, t, road):
    """What lives on the road at night (owner, 13 Dec 2026: movement in the background): low fog sliding over the
    tarmac, bats crossing the sky, grass close to the lens bending in the wind."""
    life.bats(c, t, n=3, y=330, speed=-150, seed=3, color='#0b0d16')
    life.fog(c, t, road.HOR + 10, road.HOR + 170, n=5, seed=2, color='#93a3c8', a=0.2, speed=12)
    with c.far(1.2):
        life.grass(c, -160, 250, 1900, t, n=4, h=120, seed=7, wind=1.6, color='#1d3a27')
        life.grass(c, 830, 1240, 1900, t, n=4, h=120, seed=8, wind=1.6, color='#1d3a27')


def lights(img, t, seed=5):
    """Fireflies over the finished dark frame (they must stay bright)."""
    c2 = life.over(img)
    life.fireflies(c2, t, n=12, box=(0, 860, 1080, 1500), seed=seed)
    return c2.out()


def scene(t):
    s = next((x for x in SHOTS if x['start'] <= t < x['end']), SHOTS[-1])
    sid, lt = s['id'], t - s['start']
    c = toon.Canvas(W, H)
    flash = 0.0
    if sid == 'black':
        return np.zeros((H, W, 3), np.uint8), s, 0.0
    if sid == 'walk':
        mv = moving(t)
        bob = 10 * abs(math.sin(2 * math.pi * 0.95 * t)) * mv
        halt = max(0.0, t - STOP)
        c.cam(1.04 + 0.03 * halt, 540 + 5 * math.sin(2 * math.pi * 0.475 * t) * mv, 960 - bob * 0.4)
        on = lamp_flicker(t)
        info = AHEAD.draw(c, t, walked(t), on)
        road_life(c, t, AHEAD)
        toon.back_view(c, bob=bob + 4 * math.sin(t * 2.1), turn=0.035 * math.sin(1.9 * halt) * min(1.0, halt))
        tx, ty = AHEAD.pt(0.25 + 0.5 * math.sin(t * 0.8) + 0.5 * min(1.0, halt) * math.sin(t * 5.3), 0, 7.5)
        glows = [(tx, ty, 430, (1.0, 0.93, 0.72), 0.95), (800, 1560, 200, (1.0, 0.93, 0.72), 0.5)]
        if 'lamp' in info:
            hx, hy, k, pool = info['lamp']
            glows += [(hx, hy, 9 * k, (1.0, 0.85, 0.5), 1.25 * on), (pool[0], pool[1], 11 * k, (1.0, 0.85, 0.5), 0.5 * on)]
        img = lights(toon.night(c.out(), 1.0, tint=DARK, glows=glows), t)
    elif sid == 'back':
        f = flash_of(t)
        flash = f * 0.3
        turn = 1 - ease_out(min(1.0, lt / 0.45))
        c.cam(1.04 + 0.12 * lt / (s['end'] - s['start']), 540, 960)          # a slow, steady creep towards the dark
        BEHIND.draw(c, t, 0.0, 0.0)
        road_life(c, t, BEHIND)
        z = 0.0                                       # she is only there while the lightning lasts, nearer each time
        if T['flash1'] <= t < T['flash1'] + 0.55:
            z = 27.0
        if T['flash2'] <= t < T['flash2'] + 0.6:
            z = 10.5
        if z:
            gx, gy = BEHIND.pt(0.3 if z > 20 else -0.5, 0, z)
            toon.ghost(c, gx, gy, 1.95 * BEHIND.F / z, t=t, tilt=0 if z > 20 else 14, lift=40)
        toon.back_view(c, bob=6 * math.sin(t * 2.6) + 2.5 * math.sin(t * 31) * (t > T['flash2']), turn=turn)
        sweep = track(t, [(T['back'], 2.6), (T['back'] + 0.9, -1.6), (T['l3'] + 0.4, 1.5), (T['flash1'] - 0.1, 0.2), (T['flash2'], -0.3),
                          (T['dies'], 0.1)])
        tx, ty = BEHIND.pt(sweep, 0, 8.0)
        pw = torch_power(t)
        glows = [(tx, ty, 430, (1.0, 0.93, 0.72), 0.95 * pw), (800 + turn * 520, 1560, 200, (1.0, 0.93, 0.72), 0.5 * pw)]
        img = toon.night(c.out(), 1.0 - 0.72 * f, tint=tuple(np.array(DARK) * (1 - f) + np.array((0.62, 0.7, 0.95)) * f), glows=glows)
    elif sid in ('face1', 'stand'):                   # he stands on the road, facing us, and the road he came by lies dark
        u = lt / (s['end'] - s['start'])              # behind him: filmed from a distance, so the night around him is in the picture
        first = sid == 'face1'
        man = (540, 1760, 1.02) if first else (560, 1700, 0.8)
        z0, x0, y0 = toon.framing([man], 1.14 if first else 0.86)
        z1, x1, y1 = toon.framing([man], 1.24 if first else 0.98)
        c.cam(z0 + (z1 - z0) * u, x0 + (x1 - x0) * u, y0 + (y1 - y0) * u)
        BEHIND.draw(c, t, 0.0, 0.0)
        road_life(c, t, BEHIND)
        if first:                                     # he hears the anklets: the head turns one way, then the other
            look = track(t, [(T['face1'], 0.0), (T['face1'] + 0.5, -0.9), (T['face1'] + 1.2, -0.9), (T['face1'] + 1.7, 0.9), (T['back'], 0.9)])
            P = dict(brow=0.8, smile=-0.4, look=look, headturn=0.45 * look, mouth=mouth('arjun', t), blink=toon.blink_at(t, 0.4, 2.2),
                     lean=0.6 * math.sin(2 * math.pi * t / 2.0), bob=4 * math.sin(2 * math.pi * 1.4 * t), ra1=24, ra2=-70)
        else:                                         # the torch is dead. He does not dare to turn; far behind him, she stands on the road
            gx, gy = BEHIND.pt(-2.2, 0, 15.0)
            toon.ghost(c, gx, gy, 1.95 * BEHIND.F / 15.0, t=t, lift=40)
            P = dict(brow=1.0, smile=-0.7, look=0.0, mouth=0.26 + 0.1 * math.sin(2 * math.pi * 2.6 * t), blink=0.0,
                     head=1.2 * math.sin(2 * math.pi * 8.5 * t), lean=1.2 * math.sin(2 * math.pi * 9.0 * t), bob=4 * math.sin(2 * math.pi * 2.6 * t),
                     step=0.22 * math.sin(2 * math.pi * 9.0 * t))
        info = ARJUN.draw(c, man[0], man[1], man[2], wet=1, t=t, **P)
        if first:                                     # the torch in his hand, lighting him from below
            hx, hy = info['hand_r']
            c.tube([(hx - 10, hy + 26), (hx + 8, hy - 30)], 22, '#3c4048', 3)
            c.oval(hx + 10, hy - 36, 16, 10, '#fff3c4', 3)
            sx, sy = c.P([(hx, hy - 200)])[0] / 16 / toon.SS
            img = lights(toon.night(c.out(), 1.0, tint=DARK, glows=[(sx, sy, 520, (1.0, 0.9, 0.68), 0.95)]), t)
        else:
            img = lights(toon.night(c.out(), 1.0, tint=(0.24, 0.3, 0.55), glows=[(300, 500, 900, (0.55, 0.65, 1.0), 0.3)]), t, seed=9)
    elif sid == 'face2':                              # the film's one close-up, 3 s: his face, and hers coming out of the dark at his ear
        c.cam(1.0 + 0.07 * ease(lt / (s['end'] - s['start'])), 520, 940)
        look = track(t, [(T['close2'], 0.0), (T['l4'] + 0.5, 0.0), (T['l4'] + 1.7, 0.95), (T['jump'], 1.0)])
        P = dict(brow=1.0, smile=-0.7, look=look, mouth=0.28 + 0.1 * math.sin(2 * math.pi * 2.6 * t), blink=0.0,
                 head=track(t, [(T['close2'], 0.0), (T['jump'] - 0.5, 0.0), (T['jump'], 7.0)]) + 1.2 * math.sin(2 * math.pi * 8.5 * t),
                 lean=1.3 * math.sin(2 * math.pi * 9.0 * t), bob=5 * math.sin(2 * math.pi * 2.6 * t))

        def draw(with_her):
            c.vgrad(0, 1920, '#162038', '#0c1220')
            c.blob([(-40, 1100), (-40, 930), (200, 880), (480, 930), (760, 870), (1120, 920), (1120, 1100)], '#0e1626', 0)
            life.fog(c, t, 960, 1120, n=4, seed=4, color='#8493b8', a=0.16, speed=14)
            if with_her:
                toon.ghost_face(c, 842 - 40 * with_her, 800 + 30 * (1 - with_her), 0.5, grin=0.12 * with_her, t=t, tilt=9)
            ARJUN.draw(c, 430, 2700, 2.0, wet=1, t=t, **P)
            return c.out()

        a = 0.9 * ease((t - T['l4'] + 0.5) / 2.0)
        img = draw(0.0).astype(np.float32)
        if a > 0:
            img = img * (1 - a) + draw(a).astype(np.float32) * a
        img = toon.night(img.astype(np.uint8), 1.0, tint=(0.2, 0.26, 0.5), glows=[(300, 760, 900, (0.55, 0.65, 1.0), 0.42),
                                                                                  (850, 800, 330, (0.6, 0.7, 1.0), 0.35 * a)])
    elif sid == 'jump':
        c.vgrad(0, 1920, '#0a0c14', '#05060a')
        u = ease_out(min(1.0, lt / 0.16))
        sc = 0.7 + 0.85 * u + 0.12 * lt
        toon.ghost_face(c, 540 + 10 * math.sin(lt * 70), 900 + 60 * (1 - u), sc, grin=0.25 + 0.75 * u, t=t, tilt=-7 + 5 * math.sin(lt * 37) * math.exp(-lt * 3))
        img = toon.night(c.out(), 0.45, tint=(0.6, 0.7, 1.0), vignette=0.9)
        flash = 0.85 * math.exp(-lt / 0.07)
    else:                                             # final: nobody; his torch lies on the road, still on
        u = lt / (s['end'] - s['start'])
        c.cam(1.0 + 0.16 * u, 540, 960 + 80 * u)
        on = lamp_flicker(t, bad=0.9)
        info = AHEAD.draw(c, t, walked(STOP), on)
        road_life(c, t, AHEAD)
        bx, by = AHEAD.pt(0.5, 0, 4.2)
        c.tube([(bx - 46, by + 6), (bx + 30, by - 8)], 30, '#3c4048', 3)
        c.oval(bx + 40, by - 10, 13, 20, '#fff3c4', 3)
        glows = [(bx + 230, by - 40, 330, (1.0, 0.93, 0.72), 0.9 * (0.8 + 0.2 * math.sin(t * 19)))]
        if 'lamp' in info:
            hx, hy, k, pool = info['lamp']
            glows += [(hx, hy, 9 * k, (1.0, 0.85, 0.5), 1.25 * on), (pool[0], pool[1], 11 * k, (1.0, 0.85, 0.5), 0.5 * on)]
        img = lights(toon.night(c.out(), 1.0, tint=DARK, glows=glows), t)
    return img, s, flash


class Composer:
    def __init__(self):
        self.badge = pill('रात की कहानी', font(POP_B, 34))
        self.title = plain('सुनसान सड़क', font(POP_B, 116), fg=(245, 242, 235, 255), stroke=9)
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
        if t > TOTAL - 0.6:
            x *= max(0.0, (TOTAL - t) / 0.6)
        out = np.ascontiguousarray(np.clip(x, 0, 255).astype(np.uint8))
        if s['id'] == 'jump':                         # the whole picture shakes
            dx, dy = int(16 * math.sin(lt * 83) * math.exp(-lt * 2.2)), int(12 * math.sin(lt * 67 + 1) * math.exp(-lt * 2.2))
            out = np.roll(np.roll(out, dx, axis=1), dy, axis=0)
        if s['id'] != 'jump':
            blit(out, self.badge, W // 2 - self.badge.shape[1] // 2, 60, 1.0 if s['id'] != 'black' else 0.4)
        a = min(1.0, max(0.0, (t - 0.4) / 0.3), max(0.0, (T['l1'] + 2.4 - t) / 0.4))
        if a > 0:
            blit(out, self.title, W // 2 - self.title.shape[1] // 2, 250 - self.title.shape[0] // 2, a)
        for it in self.subs:
            if it['start'] - 0.05 <= t < it['end']:
                k = sum(1 for v in it['times'] if v <= t) - 1
                im = it['states'][k + 1]
                fade = min(1.0, (t - it['start'] + 0.05) / 0.12, (it['end'] - t) / 0.12)
                sy = 1650 if s['id'] in ('face1', 'face2') else 1130       # on his chest in the close-ups, on the road otherwise
                blit(out, im, W // 2 - im.shape[1] // 2, sy - im.shape[0] // 2, fade)
        blit(out, self.handle, W // 2 - self.handle.shape[1] // 2, 1838, 1.0)
        return out


# ================================================================== sound
def ghost_voice(a):
    x = a + sfx.lp(a, 220) * 0.4
    x = x / (np.abs(x).max() + 1e-6) * 0.85
    return sfx.reverb(x, 0.45, sfx.IR_HALL)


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
        if Lr['n'] == 4:
            put(ghost_voice(a), Lr['start'], 1.6, pan=0.5)
        else:
            put(sfx.voice(a), Lr['start'], 1.0)
        vo[int(Lr['start'] * SR):int((Lr['start'] + Lr['dur']) * SR)] = 1
    env = smooth(smooth(vo, int(SR * 0.12)), int(SR * 0.12))
    duck = 1 - 0.5 * np.clip(env, 0, 1)
    quiet = np.ones(n)                                 # the night goes silent before she speaks, and after her face
    for a, b in ((T['flash3'] + 0.3, T['jump']), (T['black'], T['final'] + 0.2)):
        quiet[int(a * SR):int(b * SR)] = 0.0
    quiet = smooth(quiet, int(SR * 0.25))
    cr = sfx.crickets(TOTAL)
    wd = sfx.wind(TOTAL, 0.6)
    dr = sfx.drone(TOTAL, [(T['flash3'] + 0.3, T['jump'] + 0.05), (T['black'], T['final'])])
    m = min(n, cr.shape[1], wd.shape[1], dr.shape[1])
    fade = np.clip(np.arange(m) / (SR * 1.0), 0, 1) * np.clip((TOTAL - np.arange(m) / SR) / 1.2, 0, 1)
    out[:, :m] += (cr[:, :m] * 1.0 * quiet[:m] + wd[:, :m] * 0.35 * quiet[:m] + dr[:, :m] * 0.3) * duck[:m] * fade
    tn = sfx.tune(TOTAL + 1, 'eerie', seed=7)         # a soft, sad music-box tune under the story; it goes silent with the night
    m2 = min(m, tn.shape[1])
    out[:, :m2] += tn[:, :m2] * 0.15 * quiet[:m2] * (1 - 0.35 * np.clip(env[:m2], 0, 1)) * fade[:m2]
    k = 0
    while 0.25 + k * 0.526 < STOP - 0.2:
        put(sfx.footstep(0.8), 0.25 + k * 0.526, 0.5)
        k += 1
    for name, g, pan in (('payal1', 0.35, -0.3), ('payal2', 0.45, -0.3), ('payal3', 0.6, 0.0), ('payal4', 0.9, 0.5)):
        put(sfx.anklet(), T[name], g, pan)
    put(sfx.whoosh(0.5), T['back'] - 0.1, 0.6)
    for name, g in (('flash1', 0.85), ('flash2', 1.0), ('flash3', 0.7)):
        put(sfx.thunder(), T[name] + 0.1, g)
    put(sfx.sting(), T['flash1'] + 0.05, 0.4)
    put(sfx.strings(), T['flash2'] + 0.05, 0.45)
    put(sfx.click(), T['dies'], 0.8)
    put(sfx.heartbeat(7, 96), T['dies'] + 0.2, 0.6)
    put(sfx.heartbeat(5, 120), T['l4'] - 0.9, 0.55)
    put(sfx.riser(1.6), T['jump'] - 1.6, 0.4)
    put(sfx.hit(), T['jump'], 1.0)
    put(sfx.strings(), T['jump'], 1.0)
    put(sfx.sting(), T['jump'], 0.6)
    put(sfx.anklet(), T['black'] + 0.45, 0.3)
    put(sfx.anklet(), T['l5'] + L(5)['dur'] + 0.25, 0.5)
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
        line, bad = variety(SHOTS, TOTAL)             # many different backgrounds and scenes: fix every FIX line before drawing
        print(line)
        for b in bad:
            print('  FIX:', b)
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
        final = out / 'Raat_ki_Kahani_Sunsaan_Sadak_30s.mp4'
        tmp = out / 'final.part.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(vid), '-i', str(HERE / 'mix.wav'), '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                        '-shortest', '-movflags', '+faststart', str(tmp)], check=True)
        os.replace(tmp, final)
        print('done', final, round(TOTAL, 2))


if __name__ == '__main__':
    main(sys.argv[1:])
