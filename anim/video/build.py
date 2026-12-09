"""Build the short: timeline from the voice lines, camera moves + effects on the code-made frames,
word-by-word red subtitles, code-made horror sound, one encode per scene, concat, mix, mux.

    python3 build.py --stills 1.0,5.2,...   # check frames only
    python3 build.py                         # full render -> out/3_baje_ki_ghanti.mp4
"""
import json
import math
import os
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import sfx
try:                                   # only the first (stills) video used these
    from script import SHOTS, TITLE
except ImportError:
    SHOTS, TITLE = [], ''

HERE = Path(__file__).parent
ANIM = HERE.parent
FR = ANIM / 'out'
W, H, FPS = 1080, 1920, 30
SR = sfx.SR
KALAM = str(ANIM.parent / 'engine' / 'assets' / 'fonts' / 'Kalam-Bold.ttf')
ANTON = str(ANIM / 'fonts' / 'Anton-Regular.ttf')
POP_B = str(ANIM.parent / 'engine' / 'assets' / 'fonts' / 'Poppins-Bold.ttf')
POP_M = str(ANIM.parent / 'engine' / 'assets' / 'fonts' / 'Poppins-Medium.ttf')
RED = (235, 32, 32)
TEASER = 1.7
END = 2.9


# ================================================================== timeline
def load_line(key):
    m = json.loads((HERE / 'tts' / f'{key}.json').read_text())
    a, sr = read_wav(HERE / 'tts' / f'{key}.wav')
    w = m['words']
    s0 = max(0.0, w[0]['t'] - 0.06)
    e = w[-1]['t'] + w[-1]['d'] + 0.2
    toks = [t for t in m['text'].replace('।', ' ').split() if t.strip()]
    disp = toks if len(toks) == len(w) else [x['w'] for x in w]
    return dict(key=key, audio=a[int(s0 * SR):int(e * SR)], dur=e - s0,
                words=[dict(t=x['t'] - s0, d=x['d'], w=d_) for x, d_ in zip(w, disp)])


def read_wav(path):
    out = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(out, np.int16).astype(np.float64) / 32768, SR


def timeline():
    t = TEASER
    shots = []
    for si, shot in enumerate(SHOTS):
        start = t
        cur = start + (0.45 if si == 0 else 0.3)
        lines = []
        for li, _ in enumerate(shot['lines']):
            if (si, li) == (2, 2):
                cur += 0.5                      # silence before the reveal
            if (si, li) == (5, 1):
                cur += 0.2
            L = load_line(f'{si}_{li}')
            L['start'] = cur
            lines.append(L)
            cur += L['dur'] + 0.28
        ev = {}
        if si == 0:
            ev['ding'] = lines[-1]['start'] + lines[-1]['dur'] - 0.12
            cur = ev['ding'] + 1.15
        if si == 2:
            ev['reveal'] = lines[2]['start'] + lines[2]['words'][3]['t']
            cur += 0.6
        if si == 4:
            ev['old'] = lines[2]['start'] + lines[2]['words'][1]['t']
            cur += 0.35
        if si == 5:
            cur += 0.45
            wl = load_line('5_w')
            wl['start'] = cur
            ev['whisper'] = cur
            lines.append(wl)
            cur += wl['dur'] + 0.15
            ev['hit'] = cur
            cur += 1.05
        end = cur + (0.15 if si in (0, 5) else 0.35)
        shots.append(dict(i=si, start=start, end=end, lines=lines, ev=ev, id=shot['id'], img=shot['img']))
        t = end
    return shots, t + END


# ================================================================== text
def font(path, size):
    return ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM)


SUB_F = font(KALAM, 70)
SUB_Y = {'sofa': 1640, 'reflection': 1715, 'spin': 1640, 'bedside': 1690}


def layout_words(words, f, maxw=930):
    space = f.getlength(' ') * 1.05
    rows, row, wsum = [], [], 0
    for i, w in enumerate(words):
        lw = f.getlength(w)
        if row and wsum + space + lw > maxw:
            rows.append(row)
            row, wsum = [], 0
        row.append((i, w, lw))
        wsum += (space if len(row) > 1 else 0) + lw
    if row:
        rows.append(row)
    return rows, space


def render_text_block(rows, space, f, colors, lh, pad=40, stroke=6, shadow=10):
    widths = [sum(lw for _, _, lw in r) + space * (len(r) - 1) for r in rows]
    bw = int(max(widths) + pad * 2)
    bh = int(lh * len(rows) + pad * 2)
    txt = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(txt)
    for ri, r in enumerate(rows):
        x = (bw - widths[ri]) / 2
        y = pad + ri * lh
        for i, w, lw in r:
            d.text((x, y), w, font=f, fill=colors(i), stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
            x += lw + space
    sh = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
    sh.paste((0, 0, 0, 200), (0, 0), txt.split()[3])
    sh = sh.filter(ImageFilter.GaussianBlur(shadow))
    out = Image.alpha_composite(sh, txt)
    return np.asarray(out).astype(np.float32) / 255


class Subs:
    def __init__(self, shots):
        self.items = []
        for s in shots:
            for L in s['lines']:
                ws = [w['w'] for w in L['words']]
                rows, space = layout_words(ws, SUB_F)
                ghost = L['key'].endswith('_w')
                states = []
                for k in range(-1, len(ws)):
                    def colors(i, k=k):
                        if ghost:
                            return (205, 20, 20, 255)
                        return RED + (255,) if i == k else (245, 242, 235, 255)
                    states.append(render_text_block(rows, space, SUB_F, colors, lh=92))
                self.items.append(dict(start=L['start'], end=L['start'] + L['dur'] + 0.2,
                                       times=[L['start'] + w['t'] for w in L['words']], states=states,
                                       y=SUB_Y.get(s['id'], 1470)))

    def draw(self, frame, t):
        for it in self.items:
            if it['start'] - 0.05 <= t < it['end']:
                k = sum(1 for x in it['times'] if x <= t) - 1
                img = it['states'][k + 1]
                fade = min(1.0, (t - it['start'] + 0.05) / 0.12, (it['end'] - t) / 0.12)
                blit(frame, img, W // 2 - img.shape[1] // 2, it['y'] - img.shape[0] // 2, fade)


def blit(frame, rgba, x, y, alpha=1.0):
    h, w = rgba.shape[:2]
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(frame.shape[1], x + w), min(frame.shape[0], y + h)   # any frame size (9:16 or 16:9)
    if x1 <= x0 or y1 <= y0:
        return
    sub = rgba[y0 - y:y1 - y, x0 - x:x1 - x]
    a = sub[..., 3:4] * alpha
    reg = frame[y0:y1, x0:x1].astype(np.float32)
    frame[y0:y1, x0:x1] = (reg * (1 - a) + sub[..., :3] * 255 * a).astype(np.uint8)


def hook_block():
    f = font(ANTON, 132)
    rows = []
    for line in ('GHANTI BAJI,', '*KOI* NAHI THA'):
        rows.append([(i, w.strip('*'), f.getlength(w.strip('*'))) for i, w in enumerate(line.split())])
    red = {('KOI',)}
    def colors(i, rows=rows):
        return (245, 242, 235, 255)
    # draw manually so the starred word is red
    space = f.getlength(' ')
    widths = [sum(lw for _, _, lw in r) + space * (len(r) - 1) for r in rows]
    pad, lh = 40, 150
    bw, bh = int(max(widths) + pad * 2), int(lh * 2 + pad * 2)
    txt = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(txt)
    for ri, r in enumerate(rows):
        x = (bw - widths[ri]) / 2
        for i, w, lw in r:
            fill = RED + (255,) if w == 'KOI' else (245, 242, 235, 255)
            d.text((x, pad + ri * lh), w, font=f, fill=fill, stroke_width=7, stroke_fill=(0, 0, 0, 255))
            x += lw + space
    sh = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
    sh.paste((0, 0, 0, 220), (0, 0), txt.split()[3])
    sh = sh.filter(ImageFilter.GaussianBlur(12))
    return np.asarray(Image.alpha_composite(sh, txt)).astype(np.float32) / 255


def pill(text, fnt, fill=(150, 16, 16, 220), fg=(250, 245, 240, 255), padx=30, pady=14):
    w = int(fnt.getlength(text)) + padx * 2
    asc, desc = fnt.getmetrics()
    h = asc + desc + pady * 2
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 2, fill=fill)
    d.text((padx, pady - 2), text, font=fnt, fill=fg)
    return np.asarray(im).astype(np.float32) / 255


def plain(text, fnt, fg=(250, 248, 240, 150), stroke=0):
    w = int(fnt.getlength(text)) + 20
    asc, desc = fnt.getmetrics()
    im = Image.new('RGBA', (w, asc + desc + 20), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10, 8), text, font=fnt, fill=fg, stroke_width=stroke, stroke_fill=(0, 0, 0, 200))
    return np.asarray(im).astype(np.float32) / 255


# ================================================================== camera + effects
def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def ease_out(u):
    u = min(1.0, max(0.0, u))
    return 1 - (1 - u) ** 3


def keys(t, ks):
    """ks: list of (time, zoom, cx, cy); smooth interpolation."""
    if t <= ks[0][0]:
        return ks[0][1:]
    for a, b in zip(ks, ks[1:]):
        if t <= b[0]:
            u = ease((t - a[0]) / max(1e-6, b[0] - a[0]))
            return tuple(a[i] + (b[i] - a[i]) * u for i in (1, 2, 3))
    return ks[-1][1:]


def warp(img, z, cx, cy, dx=0.0, dy=0.0, rot=0.0):
    half_w, half_h = W / 2 / z, H / 2 / z
    cx = min(max(cx, half_w), W - half_w)
    cy = min(max(cy, half_h), H - half_h)
    M = cv2.getRotationMatrix2D((cx, cy), rot, z)
    M[0, 2] += W / 2 - cx + dx
    M[1, 2] += H / 2 - cy + dy
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


def shake(t, t0, dur, amp, seed=0):
    if t < t0 or t > t0 + dur:
        return 0.0, 0.0
    k = 1 - (t - t0) / dur
    return (amp * k * math.sin(t * 91 + seed) * math.cos(t * 37), amp * k * math.sin(t * 73 + 2 * seed))


def flash_a(t, t0, peak=0.75, tau=0.13):
    if t < t0:
        return 0.0
    return peak * math.exp(-(t - t0) / tau)


GRAIN = [np.random.default_rng(i).normal(0, 4.5, (H // 2, W // 2, 1)).astype(np.float32) for i in range(8)]


def finish_frame(f, t, fade=1.0, flash=0.0, flash_col=(230, 238, 255)):
    x = f.astype(np.float32)
    g = cv2.resize(GRAIN[int(t * FPS) % len(GRAIN)], (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    x += g
    if flash > 0:
        x = x * (1 - flash) + np.array(flash_col, np.float32) * flash
    if fade < 1:
        x *= fade
    return np.clip(x, 0, 255).astype(np.uint8)


def load(name):
    im = cv2.cvtColor(cv2.imread(str(FR / name)), cv2.COLOR_BGR2RGB)
    return im


# soft masks for local effects (source-image coordinates)
def circle_mask(cx, cy, r, soft=10):
    m = np.zeros((H, W), np.float32)
    cv2.circle(m, (cx, cy), r, 1.0, -1, cv2.LINE_AA)
    return cv2.GaussianBlur(m, (0, 0), soft)[..., None]


def poly_mask(pts, soft=3):
    m = np.zeros((H, W), np.float32)
    cv2.fillPoly(m, [np.int32(pts)], 1.0, cv2.LINE_AA)
    return cv2.GaussianBlur(m, (0, 0), soft)


class Shot:
    def __init__(self, s, total):
        self.s = s
        self.img = load(s['img'])
        self.t0, self.t1 = s['start'], s['end']
        ev = s['ev']
        L = s['lines']
        sid = s['id']
        T0 = self.t0
        if sid == 'sofa':
            l1 = L[1]['start']
            self.ks = [(T0, 1.32, 520, 640), (l1 - 0.2, 1.22, 515, 700), (l1 + 1.6, 1.1, 470, 1020), (self.t1, 1.16, 455, 1040)]
            self.phone = circle_mask(330, 1030, 120, 30)
        elif sid == 'peephole':
            self.ks = [(T0, 1.02, 540, 900), (self.t1, 1.16, 540, 905)]
            self.circle = circle_mask(540, 900, 455, 6)
            r = np.random.default_rng(4)
            self.flick = [(T0 + r.uniform(0.3, self.t1 - T0 - 0.3), r.uniform(0.04, 0.12)) for _ in range(6)]
        elif sid == 'reflection':
            rv = ev['reveal']
            self.ks = [(T0, 1.0, 640, 1080), (rv - 0.05, 1.16, 670, 1130), (rv + 0.22, 1.62, 722, 1058), (self.t1, 1.7, 722, 1050)]
        elif sid == 'spin':
            self.ks = [(T0, 1.3, 430, 840), (T0 + 0.35, 1.07, 440, 880), (self.t1, 1.17, 425, 800)]
            self.curtain = poly_mask([(735, 610), (960, 610), (960, 1140), (735, 1140)], 18)
            y = np.arange(H, dtype=np.float32)[:, None]
            self.cur_prof = np.clip((y - 620) / 480, 0, 1) ** 1.3
            self.X, self.Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
        elif sid == 'cctv':
            od = ev['old']
            self.ks = [(T0, 1.0, 540, 1000), (od - 0.1, 1.2, 540, 1015), (od + 1.3, 1.6, 505, 1040), (self.t1, 1.66, 500, 1040)]
            self.screen = poly_mask([(250, 820), (830, 820), (848, 1210), (232, 1210)], 2)[..., None]
        elif sid == 'bedside':
            wh, ht = ev['whisper'], ev['hit']
            self.ks = [(T0, 1.0, 540, 960), (wh, 1.16, 440, 960), (ht - 0.05, 1.3, 380, 900), (ht + 0.25, 1.55, 345, 860),
                       (self.t1, 1.6, 340, 855)]

    def frame(self, t):
        sid = self.s['id']
        ev = self.s['ev']
        src = self.img
        z, cx, cy = keys(t, self.ks)
        dx = dy = 0.0
        if sid == 'spin':
            k = 1.0 - 0.55 * (t - self.t0) / (self.t1 - self.t0)
            disp = 16 * k * np.sin(2 * np.pi * 0.9 * t + self.Y / 140) * self.cur_prof * self.curtain
            src = cv2.remap(src, self.X - disp, self.Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            beat = (t - self.t0) % (60 / 78)
            z *= 1 + 0.006 * math.exp(-beat * 12) + 0.004 * math.exp(-max(0, beat - 0.22) * 12) * (beat > 0.22)
        if sid == 'sofa':
            a, b = shake(t, ev['ding'], 0.45, 7, 1)
            dx += a; dy += b
            z *= 1 + 0.03 * ease_out((t - ev['ding']) / 0.2) * (t > ev['ding'])
        if sid == 'reflection':
            a, b = shake(t, ev['reveal'], 0.5, 9, 2)
            dx += a; dy += b
        if sid == 'bedside':
            a, b = shake(t, ev['hit'], 0.6, 11, 3)
            dx += a; dy += b
        f = warp(src, z, cx, cy, dx, dy)
        x = f.astype(np.float32)
        if sid == 'sofa':
            pm = self._warpmask(self.phone, z, cx, cy, dx, dy)
            x *= 1 + 0.12 * (0.5 + 0.5 * math.sin(t * 5.3)) * pm
        if sid == 'peephole':
            fl = 1.0
            for ft, fd in self.flick:
                if ft <= t < ft + fd:
                    fl = 0.55
            fl *= 0.96 + 0.04 * math.sin(t * 47)
            cm = self._warpmask(self.circle, z, cx, cy, dx, dy)
            x *= 1 - cm * (1 - fl)
        if sid == 'cctv':
            sm = self._warpmask(self.screen, z, cx, cy, dx, dy)
            n = np.random.default_rng(int(t * FPS)).integers(0, 255, (H // 3, W // 3), dtype=np.uint8)
            n = cv2.resize(n, (W, H), interpolation=cv2.INTER_NEAREST).astype(np.float32)[..., None]
            band_y = ((t * 260) % (H * 1.3)) - H * 0.15
            band = np.exp(-((np.arange(H, dtype=np.float32) - band_y) / 40) ** 2)[:, None, None]
            x = x * (1 - 0.16 * sm) + n * 0.16 * sm + band * 38 * sm
        fade = min(1.0, (t - self.t0) * FPS / 3 + 0.25, (self.t1 - t) * FPS / 3 + 0.15)
        if sid == 'sofa':
            fade = min(1.0, (self.t1 - t) * FPS / 3 + 0.15)
        flash = 0.0
        if sid == 'reflection':
            flash = flash_a(t, ev['reveal'] + 0.02, 0.6)
        if sid == 'bedside':
            flash = flash_a(t, ev['hit'], 0.7)
            fade = min(1.0, (t - self.t0) * FPS / 3 + 0.25, max(0.0, (self.t1 - t) / 0.6))
        return finish_frame(x, t, fade, flash)

    @staticmethod
    def _warpmask(m, z, cx, cy, dx, dy):
        mm = m if m.ndim == 2 else m[..., 0]
        w = warp(mm, z, cx, cy, dx, dy)
        return w[..., None]


class Teaser:
    def __init__(self):
        self.img = load('12_bedside.png')
        self.hook = hook_block()

    def frame(self, t):
        z0 = keys(t, [(0, 1.32, 420, 930), (0.33, 1.36, 415, 925), (0.5, 1.62, 345, 860), (TEASER, 1.7, 340, 855)])
        a, b = shake(t, 0.35, 0.8, 10, 4)
        f = warp(self.img, *z0, a, b)
        out = finish_frame(f, t, 1.0, flash_a(t, 0.4, 0.65))
        blit(out, self.hook, W // 2 - self.hook.shape[1] // 2, 150, 1.0)
        return out


class EndCard:
    def __init__(self, t0):
        self.t0 = t0
        bg = load('12_bedside.png').astype(np.float32)
        bg = cv2.GaussianBlur(bg, (0, 0), 14) * 0.38
        self.bg = bg.astype(np.uint8)
        self.big = plain('PART 2', font(ANTON, 230), fg=(245, 242, 235, 255), stroke=6)
        self.sub = plain('JALD AAYEGA...', font(ANTON, 92), fg=RED + (255,), stroke=5)

    def frame(self, t):
        u = t - self.t0
        fade = min(1.0, u / 0.35, (END - u) / 0.25 + 0.1)
        x = self.bg.astype(np.float32)
        out = finish_frame(x, t, 1.0)
        s = 1.0 + 0.04 * u
        big = cv2.resize(self.big, None, fx=s, fy=s, interpolation=cv2.INTER_LINEAR)
        blit(out, big, W // 2 - big.shape[1] // 2, 760 - big.shape[0] // 2, min(1.0, u / 0.3))
        blit(out, self.sub, W // 2 - self.sub.shape[1] // 2, 960, min(1.0, max(0.0, (u - 0.35) / 0.3)))
        return (out.astype(np.float32) * fade).astype(np.uint8)


def variety(shots, total=None, min_places=None, max_stay=15.0, max_shot=10.0):
    """How varied the picture is (owner, 10 Dec 2026: a video with many different backgrounds and scenes is not boring).
    Every shot dict carries `place`: the name of the background it is drawn on (a different place, or the same place
    from a clearly different side, such as a house from outside and its room). Returns (one report line, problems):
    too few places for the length, one place held too long without leaving it, one shot held too long.
        line, bad = variety(SHOTS, TOTAL);  print(line);  [print('  FIX:', b) for b in bad]            # in `film.py plan`"""
    total = total if total is not None else max(s['end'] for s in shots)
    if min_places is None:
        min_places = 3 if total < 40 else 4 if total < 100 else 8
    places, stay, cur, t0 = [], [0.0, None], None, 0.0
    for s in shots:
        p = s.get('place') or s['id']
        if p not in places:
            places.append(p)
        if p != cur:
            cur, t0 = p, s['start']
        if s['end'] - t0 > stay[0]:
            stay = [s['end'] - t0, p]
    longest = max(shots, key=lambda s: s['end'] - s['start'])
    bad = []
    if len(places) < min_places:
        bad.append(f'only {len(places)} places in {total:.0f} s: at least {min_places} are needed')
    if stay[0] > max_stay:
        bad.append(f"{stay[0]:.1f} s without leaving '{stay[1]}': cut away to another place or an insert within {max_stay:.0f} s")
    if longest['end'] - longest['start'] > max_shot:
        bad.append(f"shot '{longest['id']}' lasts {longest['end'] - longest['start']:.1f} s: cut it at {max_shot:.0f} s at the latest")
    line = (f"places {len(places)} ({', '.join(places)}); longest stay in one place {stay[0]:.1f} s; shots {len(shots)}, "
            f"longest {longest['end'] - longest['start']:.1f} s")
    return line, bad


class EndText:
    """End card for any film (flat cartoon look included): the picture under it goes dark and soft, a big line
    pops in, a red line follows.

        card = EndText('PART 2', 'KAL SHAAM 4 BAJE')        # last part: EndText('NAYI KAHANI', 'KAL SHAAM 4 BAJE')
        out = card.draw(out, t - T['card'])                  # in Composer.frame, for t >= T['card'] (2.6 s long)

    Draw it after the picture and before the handle; no subtitles while it shows."""
    LEN = 2.6

    def __init__(self, big, sub, sub_fg=RED, y=800):
        size = 230 if len(big) <= 7 else 170 if len(big) <= 11 else 130
        self.big = plain(big, font(ANTON, size), fg=(245, 242, 235, 255), stroke=6)
        self.sub = plain(sub, font(ANTON, 86), fg=tuple(sub_fg) + (255,), stroke=5)
        self.y = y

    def draw(self, frame, u):
        a = min(1.0, max(0.0, u / 0.35))
        x = frame.astype(np.float32)
        soft = cv2.GaussianBlur(x, (0, 0), 1 + 13 * a)
        out = np.ascontiguousarray((soft * (1 - 0.62 * a)).astype(np.uint8))
        s = 1.0 + 0.04 * max(0.0, u)
        big = cv2.resize(self.big, None, fx=s, fy=s, interpolation=cv2.INTER_LINEAR)
        blit(out, big, W // 2 - big.shape[1] // 2, self.y - big.shape[0] // 2, min(1.0, max(0.0, u / 0.3)))
        blit(out, self.sub, W // 2 - self.sub.shape[1] // 2, self.y + 150, min(1.0, max(0.0, (u - 0.35) / 0.3)))
        return out


# ================================================================== overlays shared by all scenes
class Overlay:
    def __init__(self, shots):
        self.subs = Subs(shots)
        self.badge = pill(f'{TITLE}  ·  PART 1', font(POP_B, 30))
        self.handle = plain('@bablu.masterji', font(POP_M, 30), fg=(250, 248, 240, 140))
        self.hook = hook_block()
        self.first = shots[0]['start']

    def draw(self, frame, t, endcard=False):
        if not endcard and t >= self.first:
            blit(frame, self.badge, W // 2 - self.badge.shape[1] // 2, 64, min(1.0, (t - self.first) / 0.3))
        if self.first <= t < self.first + 0.55:
            blit(frame, self.hook, W // 2 - self.hook.shape[1] // 2, 150, 1 - (t - self.first) / 0.55)
        self.subs.draw(frame, t)
        blit(frame, self.handle, W // 2 - self.handle.shape[1] // 2, 1838, 1.0)


# ================================================================== encode
def encode(path, n, t0, make):
    tmp = path.with_suffix('.part.mp4')
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                          '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast',
                          '-pix_fmt', 'yuv420p', '-r', str(FPS), str(tmp)], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(make(t0 + i / FPS).tobytes())
    p.stdin.close()
    if p.wait() == 0:
        os.replace(tmp, path)
    else:
        raise SystemExit(f'encode failed: {path}')


# ================================================================== sound
def mix(shots, total):
    n = int(total * SR) + SR
    out = np.zeros((2, n))
    vo = np.zeros(n)

    def put(x, t, g=1.0):
        s = int(t * SR)
        if x.ndim == 1:
            x = np.stack([x, x])
        e = min(n, s + x.shape[1])
        out[:, s:e] += x[:, :e - s] * g

    hush = []
    for s in shots:
        for L in s['lines']:
            if L['key'].endswith('_w'):
                g, lead = sfx.ghost_whisper(L['audio'])
                put(g, L['start'] - lead, 0.9)
                vo[int(L['start'] * SR):int((L['start'] + L['dur']) * SR)] = 1
            else:
                v = sfx.voice(L['audio'])
                put(v, L['start'], 0.95)
                vo[int(L['start'] * SR):int((L['start'] + L['dur']) * SR)] = 1
        ev = s['ev']
        if s['id'] == 'sofa':
            put(sfx.doorbell(), ev['ding'], 0.8)
        if s['id'] == 'peephole':
            put(sfx.wind(s['end'] - s['start'], 0.5), s['start'], 0.6)
        if s['id'] == 'reflection':
            put(sfx.riser(2.0), ev['reveal'] - 2.0, 0.55)
            put(sfx.strings(), ev['reveal'], 0.8)
            put(sfx.sting(), ev['reveal'], 0.6)
            hush.append((ev['reveal'] - 1.1, ev['reveal'] + 0.1))
        if s['id'] == 'spin':
            put(sfx.whoosh(0.6), s['start'] - 0.15, 0.7)
            put(sfx.heartbeat(6, 78), s['start'] + 0.3, 0.75)
            put(sfx.wind(3.5, 1.0), s['start'] + 1.6, 0.8)
        if s['id'] == 'cctv':
            put(sfx.static(s['end'] - s['start']), s['start'], 0.35)
            put(sfx.choir(2.8), ev['old'] - 0.3, 4.0)
        if s['id'] == 'bedside':
            hush.append((s['start'], ev['hit'] + 0.05))
            put(sfx.heartbeat(5, 64), s['start'] + 0.4, 0.55)
            put(sfx.hit(), ev['hit'], 0.95)
            put(sfx.sting(), ev['hit'], 0.45)
    # teaser: sting on the punch, then the bed starts
    put(sfx.sting(), 0.35, 0.75)
    put(sfx.hit(), 0.33, 0.5)
    bed = sfx.drone(total, hush)
    env = smooth(smooth(vo, int(SR * 0.12)), int(SR * 0.12))
    duck = 1 - 0.5 * np.clip(env, 0, 1)
    fade = np.clip(np.arange(bed.shape[1]) / (SR * 1.2), 0, 1) * np.clip((total - np.arange(bed.shape[1]) / SR) / 1.5, 0, 1)
    out[:, :bed.shape[1]] += bed * 0.32 * duck[:bed.shape[1]] * fade
    out = np.tanh(out * 1.1) * 0.9
    return out[:, :int(total * SR)]


def smooth(x, w):
    c = np.cumsum(np.concatenate([[0.0], x]))
    y = (c[w:] - c[:-w]) / w
    return np.concatenate([np.full(w // 2, y[0]), y, np.full(len(x) - len(y) - w // 2, y[-1])])


def write_wav(path, st):
    data = (np.clip(st.T, -1, 1) * 32767).astype(np.int16)
    p = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '2', '-i', '-', str(path)],
                       input=data.tobytes(), check=True)


# ================================================================== main
def main():
    shots, total = timeline()
    ov = Overlay(shots)
    teaser = Teaser()
    scenes = [('00_teaser', 0.0, TEASER, teaser.frame, False)]
    objs = {}
    for s in shots:
        objs[s['id']] = Shot(s, total)
        scenes.append((f'{s["i"] + 1:02d}_{s["id"]}', s['start'], s['end'], objs[s['id']].frame, False))
    endc = EndCard(shots[-1]['end'])
    scenes.append(('07_end', shots[-1]['end'], total, endc.frame, True))

    def full(make, endcard):
        def f(t):
            fr = make(t)
            if not endcard:
                ov.draw(fr, t)
            else:
                blit(fr, ov.handle, W // 2 - ov.handle.shape[1] // 2, 1838, 1.0)
            return fr
        return f

    arg = sys.argv[1:]
    if arg and arg[0] == '--stills':
        outd = HERE / 'stills'
        outd.mkdir(exist_ok=True)
        for tv in [float(v) for v in arg[1].split(',')]:
            for name, a, b, mk, endc_ in scenes:
                if a <= tv < b:
                    fr = full(mk, endc_)(tv)
                    cv2.imwrite(str(outd / f't{tv:05.2f}_{name}.jpg'), cv2.cvtColor(fr, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])
        print('total', round(total, 2))
        for s in shots:
            print(s['id'], round(s['start'], 2), round(s['end'], 2), {k: round(v, 2) for k, v in s['ev'].items()})
        return
    sc = HERE / 'scenes'
    sc.mkdir(exist_ok=True)
    frame_cursor = 0
    lst = []
    for name, a, b, mk, endc_ in scenes:
        n0 = int(round(a * FPS))
        n1 = int(round(b * FPS))
        encode(sc / f'{name}.mp4', n1 - n0, n0 / FPS, full(mk, endc_))
        lst.append(f"file '{sc / (name + '.mp4')}'")
        print('scene', name, n1 - n0, 'frames')
    (sc / 'list.txt').write_text('\n'.join(lst) + '\n')
    vid = HERE / 'video_noaudio.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(sc / 'list.txt'), '-c', 'copy', str(vid)], check=True)
    st = mix(shots, total)
    write_wav(HERE / 'mix.wav', st)
    out = HERE / 'out'
    out.mkdir(exist_ok=True)
    final = out / '3_baje_ki_ghanti.mp4'
    tmp = out / '3_baje_ki_ghanti.part.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(vid), '-i', str(HERE / 'mix.wav'), '-map', '0:v', '-map', '1:a',
                    '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                    '-shortest', '-movflags', '+faststart', str(tmp)], check=True)
    os.replace(tmp, final)
    print('done', final, round(total, 2), 's')


if __name__ == '__main__':
    main()
