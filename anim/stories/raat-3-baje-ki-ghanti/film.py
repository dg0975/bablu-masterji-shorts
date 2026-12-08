"""Animated version: code-drawn characters that move (15 drawings a second, like a cartoon), Gemini voices,
code-made horror sound. Frames are drawn in parallel, then camera moves / subtitles at 30 fps.

    python3 build2.py plan            # print the timeline
    python3 build2.py stills 3.2,9.5  # check composed frames
    python3 build2.py draw            # draw all animation frames (parallel)
    python3 build2.py video           # compose, mix, mux -> out/
"""
import json
import math
import os
import subprocess
import sys
from multiprocessing import Pool
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).parent
ANIM = HERE.parents[1]                       # anim/ (engine in anim/gn, helpers in anim/video)
for _p in (ANIM / 'video', ANIM, HERE):
    sys.path.insert(0, str(_p))
import sfx  # noqa: E402
from build import (font, layout_words, render_text_block, blit, pill, plain, keys, warp, shake, flash_a,  # noqa: E402
                   finish_frame, write_wav, smooth, ANTON, POP_B, POP_M, KALAM, RED, W, H, FPS, SR)
from PIL import Image, ImageDraw, ImageFilter  # noqa: E402

AFPS = 30                     # a new drawing every frame (smooth)
FR = HERE / 'frames'
LINES = json.loads((HERE / 'voice' / 'lines.json').read_text())
TEASER, ENDCARD = 1.8, 2.6


def L(n):
    return LINES[n - 1]


def wt(n, i):
    """start of word i of line n, from the line start"""
    return L(n)['words'][i]['t']


# ================================================================== timeline
def plan():
    shots, lines = [], []
    t = 0.0

    def shot(sid, dur, ev, **kw):
        nonlocal t
        s = dict(id=sid, start=t, end=t + dur, ev=ev, **kw)
        shots.append(s)
        t += dur
        return s

    def line(n, at):
        lines.append(dict(n=n, start=at, **L(n)))

    shot('teaser', TEASER, dict(appear=-5, lean=-5, snap=0.35), kind='bed')
    # 1 sofa
    s0 = t
    l1 = s0 + 0.5
    ding = l1 + L(1)['dur'] - 0.12
    l2 = ding + 1.05
    shot('sofa', (l2 + L(2)['dur'] + 0.75) - s0, dict(ding=ding - s0, up=l2 - s0 - 0.15, look=l2 - s0 + 0.85))
    line(1, l1); line(2, l2)
    # 2 hallway, walks to the door
    shot('hall_in', 3.15, dict(stop=2.1, peep=2.3), kind='hall', mode='approach')
    # 3 peephole
    s0 = t
    shot('peep', 0.25 + L(3)['dur'] + 0.5, {}, kind='peep')
    line(3, s0 + 0.25)
    # 4 bell again, he jumps back
    s0 = t
    l4 = s0 + 0.2
    shot('hall_jump', 0.2 + L(4)['dur'] + 0.7, dict(ding=l4 - s0 + wt(4, 1) + 0.38), kind='hall', mode='jump')
    line(4, l4)
    # 5 phone + reflection
    s0 = t
    l5 = s0 + 0.55
    l6 = l5 + L(5)['dur'] + 0.35
    ev = dict(open=l5 + L(5)['dur'] - 0.3 - s0, refl0=l6 + wt(6, 5) - s0, reveal=l6 + wt(6, 8) - s0)
    shot('phone', l6 + L(6)['dur'] + 0.75 - s0, ev)
    line(5, l5); line(6, l6)
    # 6 he turns round
    s0 = t
    l7 = s0 + 0.4
    shot('turn', 0.4 + L(7)['dur'] + 0.6, dict(l7=0.4, curtain=0.4 + wt(7, 6)))
    line(7, l7)
    # 7 CCTV in the morning
    s0 = t
    l8 = s0 + 0.3
    l9 = l8 + L(8)['dur'] + 0.35
    look = l9 + L(9)['dur'] + 0.1
    shot('cctv', look + 1.1 - s0, dict(play=1.0, point=l9 - s0 + 0.2, look=look - s0))
    line(8, l8); line(9, l9)
    # 8 bed: she was already inside
    s0 = t
    l10 = s0 + 0.4
    l11 = l10 + L(10)['dur'] + 0.6
    snap = l11 + L(11)['dur'] + 0.35
    shot('bed', snap + 1.45 - s0, dict(appear=l11 + 0.15 - s0, lean=l11 + 0.75 - s0, snap=snap - s0), kind='bed')
    line(10, l10); line(11, l11)
    shot('end', ENDCARD, {}, kind='end')
    return shots, lines, t


# ================================================================== drawing (parallel)
def make_shot(s):
    import shots as G
    sid, ev = s['id'], s['ev']
    if sid == 'sofa':
        return G.SofaShot(ev)
    if s.get('kind') == 'hall':
        return G.HallShot(ev, s['mode'])
    if sid == 'peep':
        return G.PeepShot(ev, str(HERE / 'assets' / '04_peephole.png'))
    if sid == 'phone':
        return G.PhoneShot(ev)
    if sid == 'turn':
        return G.TurnShot(ev)
    if sid == 'cctv':
        return G.CCTVShot(ev)
    if s.get('kind') == 'bed':
        return G.BedShot(ev)
    return None


def draw_shot(s):
    out = FR / s['id']
    out.mkdir(parents=True, exist_ok=True)
    n = int(math.ceil((s['end'] - s['start']) * AFPS)) + 1
    todo = [k for k in range(n) if not (out / f'{k:04d}.jpg').exists()]
    if not todo:
        return s['id'], 0
    sh = make_shot(s)
    if sh is None:
        return s['id'], 0
    for k in todo:
        img = sh.draw(k / AFPS)
        cv2.imwrite(str(out / f'{k:04d}.part.jpg'), cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 94])
        os.replace(out / f'{k:04d}.part.jpg', out / f'{k:04d}.jpg')
    return s['id'], len(todo)


# ================================================================== camera, effects, overlays
def bed_cam():
    from gn.geom import Cam
    return Cam(eye=(-1.05, 1.32, 1.75), target=(-1.95, 1.0, 3.9), f=700, cx=W / 2, cy=H / 2)


def cam_keys(s):
    ev, d = s['ev'], s['end'] - s['start']
    sid = s['id']
    if sid == 'teaser':
        hx, hy = bed_cam()((-2.33, 1.45, 3.28))
        return [(0, 1.4, hx + 60, hy + 120), (0.33, 1.42, hx + 55, hy + 110), (0.5, 1.75, hx + 10, hy + 40), (d, 1.82, hx + 8, hy + 36)]
    if sid == 'sofa':
        return [(0, 1.3, 520, 640), (1.3, 1.3, 520, 650), (2.6, 1.32, 430, 960), (ev['ding'], 1.38, 420, 985),
                (ev['ding'] + 0.3, 1.5, 410, 975), (ev['up'], 1.5, 410, 975), (ev['up'] + 1.0, 1.5, 470, 900), (d, 1.52, 470, 895)]
    if sid == 'hall_in':
        return [(0, 1.15, 520, 1060), (d, 1.22, 600, 1040)]
    if sid == 'peep':
        return [(0, 1.04, 540, 900), (d, 1.16, 540, 905)]
    if sid == 'hall_jump':
        return [(0, 1.25, 620, 1020), (ev['ding'], 1.27, 610, 1020), (ev['ding'] + 0.5, 1.2, 520, 1030), (d, 1.24, 500, 1030)]
    if sid == 'phone':
        rv = ev['reveal']
        return [(0, 1.0, 640, 1080), (rv - 0.05, 1.14, 670, 1130), (rv + 0.22, 1.6, 722, 1058), (d, 1.66, 722, 1050)]
    if sid == 'turn':
        return [(0, 1.3, 430, 840), (0.3, 1.07, 440, 880), (d, 1.15, 425, 800)]
    if sid == 'cctv':
        return [(0, 1.0, 540, 1000), (ev['point'], 1.12, 560, 1010), (ev['look'] - 0.2, 1.2, 545, 1020),
                (ev['look'] + 0.7, 1.62, 500, 1015), (d, 1.66, 498, 1012)]
    if sid == 'bed':
        hx, hy = bed_cam()((-2.33, 1.45, 3.28))
        return [(0, 1.0, 540, 960), (ev['appear'], 1.08, 500, 960), (ev['lean'] + 1.8, 1.3, hx + 90, hy + 150),
                (ev['snap'] - 0.05, 1.36, hx + 70, hy + 120), (ev['snap'] + 0.2, 1.78, hx + 10, hy + 40), (d, 1.84, hx + 8, hy + 36)]
    return [(0, 1.0, 540, 960)]


SUB_Y = dict(sofa=1640, hall_in=1640, peep=1470, hall_jump=1640, phone=1715, turn=1640, cctv=1640, bed=1700)
SUB_F = font(KALAM, 70)


class Subs:
    def __init__(self, lines, shots):
        self.items = []
        for Lr in lines:
            ws = [w['w'] for w in Lr['words']]
            rows, space = layout_words(ws, SUB_F)
            states = [render_text_block(rows, space, SUB_F, (lambda i, k=k: RED + (255,) if i == k else (245, 242, 235, 255)), lh=92)
                      for k in range(-1, len(ws))]
            sid = next(s['id'] for s in shots if s['start'] <= Lr['start'] < s['end'])
            self.items.append(dict(start=Lr['start'], end=Lr['start'] + Lr['dur'] + 0.15,
                                   times=[Lr['start'] + w['t'] for w in Lr['words']], states=states, y=SUB_Y.get(sid, 1470)))

    def draw(self, frame, t):
        for it in self.items:
            if it['start'] - 0.05 <= t < it['end']:
                k = sum(1 for x in it['times'] if x <= t) - 1
                img = it['states'][k + 1]
                fade = min(1.0, (t - it['start'] + 0.05) / 0.12, (it['end'] - t) / 0.12)
                blit(frame, img, W // 2 - img.shape[1] // 2, it['y'] - img.shape[0] // 2, fade)


def hook_img():
    f = font(ANTON, 140)
    rows = [[('RAAT', 0), ('3', 0), ('BAJE', 0)], [('GHANTI?!', 1)]]
    space = f.getlength(' ')
    widths = [sum(f.getlength(w) for w, _ in r) + space * (len(r) - 1) for r in rows]
    pad, lh = 40, 158
    bw, bh = int(max(widths) + pad * 2), int(lh * 2 + pad * 2)
    txt = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(txt)
    for ri, r in enumerate(rows):
        x = (bw - widths[ri]) / 2
        for w, red in r:
            d.text((x, pad + ri * lh), w, font=f, fill=(RED + (255,)) if red else (245, 242, 235, 255), stroke_width=7, stroke_fill=(0, 0, 0, 255))
            x += f.getlength(w) + space
    sh = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
    sh.paste((0, 0, 0, 220), (0, 0), txt.split()[3])
    sh = sh.filter(ImageFilter.GaussianBlur(12))
    return np.asarray(Image.alpha_composite(sh, txt)).astype(np.float32) / 255


class Composer:
    def __init__(self):
        self.shots, self.lines, self.total = plan()
        self.subs = Subs(self.lines, self.shots)
        self.badge = pill('RAAT KI KAHANI', font(POP_B, 30))
        self.handle = plain('@bablu.masterji', font(POP_M, 30), fg=(250, 248, 240, 140))
        self.hook = hook_img()
        self.cache = {}
        from build import circle_mask
        self.circle = circle_mask(540, 900, 455, 6)
        r = np.random.default_rng(4)
        peep = next(s for s in self.shots if s['id'] == 'peep')
        d = peep['end'] - peep['start']
        self.flick = [(r.uniform(0.2, d - 0.2), r.uniform(0.05, 0.12)) for _ in range(5)]
        end = next(s for s in self.shots if s['id'] == 'end')
        bg = cv2.imread(str(FR / 'bed' / '0000.jpg'))
        bg = cv2.cvtColor(bg, cv2.COLOR_BGR2RGB).astype(np.float32) if bg is not None else np.zeros((H, W, 3), np.float32)
        self.end_bg = (cv2.GaussianBlur(bg, (0, 0), 14) * 0.38).astype(np.uint8)
        self.end_big = plain('NAYI KAHANI', font(ANTON, 170), fg=(245, 242, 235, 255), stroke=6)
        self.end_sub = plain('KAL SHAAM 4 BAJE', font(ANTON, 86), fg=RED + (255,), stroke=5)
        self.end_t0 = end['start']

    def drawn(self, sid, lt):
        k = int(lt * AFPS + 1e-6)
        key = (sid, k)
        if key not in self.cache:
            self.cache.clear()
            path = FR / sid / f'{k:04d}.jpg'
            if not path.exists():
                ks = sorted(int(p.stem) for p in (FR / sid).glob('[0-9][0-9][0-9][0-9].jpg'))
                path = FR / sid / f'{min(ks, key=lambda x: abs(x - k)):04d}.jpg'
            self.cache[key] = cv2.cvtColor(cv2.imread(str(path)), cv2.COLOR_BGR2RGB)
        return self.cache[key]

    def frame(self, s, t):
        sid, ev = s['id'], s['ev']
        lt = t - s['start']
        d = s['end'] - s['start']
        if sid == 'end':
            return self.end_frame(t)
        src = self.drawn(sid, lt)
        z, cx, cy = keys(lt, cam_keys(s))
        dx = dy = 0.0
        flash, fade = 0.0, 1.0
        if sid == 'teaser':
            a, b = shake(lt, 0.35, 0.8, 11, 4); dx += a; dy += b
            flash = flash_a(lt, 0.4, 0.62)
        if sid == 'sofa':
            a, b = shake(lt, ev['ding'], 0.45, 7, 1); dx += a; dy += b
        if sid == 'hall_jump':
            a, b = shake(lt, ev['ding'] + 0.1, 0.5, 9, 2); dx += a; dy += b
        if sid == 'phone':
            a, b = shake(lt, ev['reveal'], 0.5, 9, 2); dx += a; dy += b
            flash = flash_a(lt, ev['reveal'] + 0.02, 0.55)
        if sid == 'bed':
            a, b = shake(lt, ev['snap'], 0.7, 12, 3); dx += a; dy += b
            flash = flash_a(lt, ev['snap'], 0.7)
            fade = min(1.0, max(0.0, (d - lt) / 0.6))
        if sid == 'turn' and lt < 0.3:
            fr = np.zeros((H, W, 3), np.float32)
            for k in range(4):
                fr += warp(src, z * (1 + 0.05 * k * (1 - lt / 0.3)), cx, cy, dx, dy).astype(np.float32)
            f = (fr / 4).astype(np.uint8)
        else:
            f = warp(src, z, cx, cy, dx, dy)
        x = f.astype(np.float32)
        if sid == 'peep':
            fl = 1.0
            for ft, fd in self.flick:
                if ft <= lt < ft + fd:
                    fl = 0.55
            fl *= 0.96 + 0.04 * math.sin(t * 47)
            cm = warp(self.circle[..., 0], z, cx, cy)[..., None]
            x *= 1 - cm * (1 - fl)
        if sid != 'teaser' and sid != 'sofa':
            fade = min(fade, (lt * FPS) / 3 + 0.25)
        if sid not in ('bed',):
            fade = min(fade, (d - lt) * FPS / 3 + 0.2)
        out = finish_frame(x, t, fade, flash)
        if sid == 'teaser':
            blit(out, self.hook, W // 2 - self.hook.shape[1] // 2, 150, 1.0)
        first = self.shots[1]['start']
        if first <= t < first + 0.6:
            blit(out, self.hook, W // 2 - self.hook.shape[1] // 2, 150, 1 - (t - first) / 0.6)
        if t >= first:
            blit(out, self.badge, W // 2 - self.badge.shape[1] // 2, 64, min(1.0, (t - first) / 0.3))
        self.subs.draw(out, t)
        blit(out, self.handle, W // 2 - self.handle.shape[1] // 2, 1838, 1.0)
        return out

    def end_frame(self, t):
        u = t - self.end_t0
        fade = min(1.0, u / 0.35, (ENDCARD - u) / 0.25 + 0.1)
        out = finish_frame(self.end_bg.astype(np.float32), t, 1.0)
        s = 1.0 + 0.04 * u
        big = cv2.resize(self.end_big, None, fx=s, fy=s, interpolation=cv2.INTER_LINEAR)
        blit(out, big, W // 2 - big.shape[1] // 2, 780 - big.shape[0] // 2, min(1.0, u / 0.3))
        blit(out, self.end_sub, W // 2 - self.end_sub.shape[1] // 2, 940, min(1.0, max(0.0, (u - 0.35) / 0.3)))
        blit(out, self.handle, W // 2 - self.handle.shape[1] // 2, 1838, 1.0)
        return (out.astype(np.float32) * fade).astype(np.uint8)


# ================================================================== sound
def mix(shots, lines, total):
    n = int(total * SR) + SR
    out = np.zeros((2, n))
    vo = np.zeros(n)

    def put(x, t, g=1.0):
        s = int(max(0.0, t) * SR)
        if x.ndim == 1:
            x = np.stack([x, x])
        e = min(n, s + x.shape[1])
        out[:, s:e] += x[:, :e - s] * g

    for Lr in lines:
        a = read_wav(HERE / 'voice' / f"{Lr['key']}.wav")
        put(sfx.voice(a), Lr['start'], 1.0)
        vo[int(Lr['start'] * SR):int((Lr['start'] + Lr['dur']) * SR)] = 1
    S = {s['id']: s for s in shots}
    hush = []
    put(sfx.sting(), 0.35, 0.7)
    put(sfx.hit(), 0.33, 0.5)
    s = S['sofa']; e = s['ev']; b = s['start']
    put(sfx.doorbell(), b + e['ding'] - 0.05, 0.85)
    put(sfx.heartbeat(5, 96), b + e['ding'] + 0.6, 0.55)
    s = S['hall_in']; b = s['start']
    k = 0
    while k * 0.475 < s['ev']['stop'] - 0.1:
        put(sfx.footstep(0.9), b + 0.1 + k * 0.475, 0.7)
        k += 1
    s = S['peep']; b = s['start']
    put(sfx.buzz(s['end'] - s['start']), b, 0.5)
    put(sfx.wind(s['end'] - s['start'], 0.5), b, 0.5)
    s = S['hall_jump']; e = s['ev']; b = s['start']
    put(sfx.doorbell(), b + e['ding'] - 0.05, 0.9)
    put(sfx.whoosh(0.5), b + e['ding'] + 0.1, 0.6)
    put(sfx.footstep(1.6), b + e['ding'] + 0.52, 0.9)
    put(sfx.heartbeat(4, 110), b + e['ding'] + 0.8, 0.6)
    s = S['phone']; e = s['ev']; b = s['start']
    put(sfx.click(), b + e['open'] - 0.05, 0.8)
    put(sfx.beep(), b + e['open'] + 0.05, 0.5)
    put(sfx.riser(2.2), b + e['reveal'] - 2.2, 0.55)
    put(sfx.strings(), b + e['reveal'], 0.8)
    put(sfx.sting(), b + e['reveal'], 0.55)
    hush.append((b + e['reveal'] - 1.2, b + e['reveal'] + 0.1))
    s = S['turn']; e = s['ev']; b = s['start']
    put(sfx.whoosh(0.6), b - 0.15, 0.7)
    put(sfx.heartbeat(6, 84), b + 0.4, 0.7)
    put(sfx.wind(3.0, 1.0), b + e['curtain'] - 0.3, 0.85)
    s = S['cctv']; e = s['ev']; b = s['start']
    put(sfx.static(s['end'] - s['start']), b, 0.3)
    put(sfx.click(), b + 0.95, 0.8)
    put(sfx.beep(), b + 1.0, 0.4)
    put(sfx.choir(2.6), b + e['look'] - 0.2, 4.0)
    put(sfx.sting(), b + e['look'] + 0.35, 0.4)
    s = S['bed']; e = s['ev']; b = s['start']
    hush.append((b, b + e['snap'] + 0.05))
    put(sfx.heartbeat(5, 64), b + 0.3, 0.5)
    put(sfx.choir(3.0), b + e['appear'] - 0.2, 3.2)
    put(sfx.hit(), b + e['snap'], 0.95)
    put(sfx.sting(), b + e['snap'], 0.5)
    bed = sfx.drone(total, hush)
    env = smooth(smooth(vo, int(SR * 0.12)), int(SR * 0.12))
    duck = 1 - 0.5 * np.clip(env, 0, 1)
    fade = np.clip(np.arange(bed.shape[1]) / (SR * 1.2), 0, 1) * np.clip((total - np.arange(bed.shape[1]) / SR) / 1.5, 0, 1)
    out[:, :bed.shape[1]] += bed * 0.32 * duck[:bed.shape[1]] * fade
    out = np.tanh(out * 1.1) * 0.9
    return out[:, :int(total * SR)]


def read_wav(path):
    o = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'],
                       capture_output=True, check=True).stdout
    return np.frombuffer(o, np.int16).astype(np.float64) / 32768


# ================================================================== main
def encode(path, frames_iter, n):
    tmp = path.with_suffix('.part.mp4')
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', str(FPS),
                          str(tmp)], stdin=subprocess.PIPE)
    for f in frames_iter:
        p.stdin.write(f.tobytes())
    p.stdin.close()
    if p.wait() != 0:
        raise SystemExit('encode failed')
    os.replace(tmp, path)


def main(argv):
    cmd = argv[0] if argv else 'plan'
    shots, lines, total = plan()
    if cmd == 'plan':
        for s in shots:
            print(f"{s['id']:10s} {s['start']:6.2f} {s['end']:6.2f} {round(s['end'] - s['start'], 2):5.2f}",
                  {k: round(v, 2) for k, v in s['ev'].items()})
        print('total', round(total, 2), 'drawn frames', sum(int(math.ceil((s['end'] - s['start']) * AFPS)) + 1 for s in shots if s['id'] not in ('end', 'peep')))
        return
    if cmd == 'draw':
        todo = [s for s in shots if s['id'] != 'end']
        order = sorted(todo, key=lambda s: -(s['end'] - s['start']) * {'turn': 1.8, 'sofa': 1.2, 'phone': 1.05}.get(s['id'], 0.8))
        with Pool(2) as pool:
            for sid, n in pool.imap_unordered(draw_shot, order):
                print('drawn', sid, n, flush=True)
        return
    C = Composer()
    if cmd == 'stills':
        outd = HERE / 'stills'
        outd.mkdir(exist_ok=True)
        for tv in [float(v) for v in argv[1].split(',')]:
            s = next(s for s in C.shots if s['start'] <= tv < s['end'])
            fr = C.frame(s, tv)
            cv2.imwrite(str(outd / f"t{tv:05.2f}_{s['id']}.jpg"), cv2.cvtColor(fr, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])
        return
    if cmd == 'video':
        sc = HERE / 'scenes'
        sc.mkdir(exist_ok=True)
        lst = []
        for i, s in enumerate(C.shots):
            n0, n1 = int(round(s['start'] * FPS)), int(round(s['end'] * FPS))
            path = sc / f"{i:02d}_{s['id']}.mp4"
            encode(path, (C.frame(s, k / FPS) for k in range(n0, n1)), n1 - n0)
            lst.append(f"file '{path}'")
            print('scene', s['id'], n1 - n0, flush=True)
        (sc / 'list.txt').write_text('\n'.join(lst) + '\n')
        vid = HERE / 'video_noaudio.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(sc / 'list.txt'), '-c', 'copy', str(vid)], check=True)
        st = mix(C.shots, C.lines, total)
        write_wav(HERE / 'mix.wav', st)
        out = HERE / 'out'
        out.mkdir(exist_ok=True)
        final = out / 'Raat_ki_Kahani_3_Baje_ki_Ghanti_animated.mp4'
        tmp = out / 'final.part.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(vid), '-i', str(HERE / 'mix.wav'), '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                        '-shortest', '-movflags', '+faststart', str(tmp)], check=True)
        os.replace(tmp, final)
        print('done', final, round(total, 2))


if __name__ == '__main__':
    main(sys.argv[1:])
