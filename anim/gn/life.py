"""Living backgrounds for the flat cartoon films: things that move by themselves behind and around the people, so
a wide shot looks like a cartoon film and not like a painted backdrop (owner, 13 Dec 2026).

    from gn import toon, life
    with c.far(0.35):                        # far layer: sky
        life.clouds(c, t)
        life.birds(c, t, y=420)
    life.tree(c, 930, 1240, 640, t)          # the place itself, with its trees swaying
    life.smoke(c, 300, 690, t)
    life.clothesline(c, 60, 1050, 400, 1030, t)
    life.hen(c, 240, 1700, 1.0, t)
    life.dog(c, 820, 1640, 1.0, t)
    life.passerby(c, t, WOMAN, x0=-120, x1=1200, y=1300, s=0.42, t0=2.0, carry='pot')

Every function is a pure function of the time t (and a seed): nothing flickers from frame to frame, and the same
t always gives the same picture. World units are the canvas pixels at zoom 1, like everything in toon.py. Each
call notes itself on the canvas (c.stats['life']); anim/tools/film_check.py counts them: a shot with people needs
at least two living things behind them.

Sky and air:   clouds, birds, bats, stars, moon, leaves, butterflies, fireflies, motes, gust, fog
Plants:        tree (round / palm / banyan / bush), grass, field
Village:       smoke, fire, clothesline, flag, water, lantern, bulb
Indoors:       fan, curtain, clock, lantern, bulb, motes
Animals:       dog, cow, hen, cat, perched (a bird on a wall or wire)
People:        passerby (someone walking through the background), with a pot or a bundle on the head
Your own:      mark(c, name) for a moving thing you draw yourself
"""
import math

import cv2
import numpy as np

from . import toon
from .geom import catmull, ellipse
from .toon import INK, SS, mixc, rgb


def mark(c, name):
    """Note a living thing on this frame (call it for a moving thing you draw yourself)."""
    c.stats['life'].add(name)


def _rng(seed):
    return np.random.default_rng(int(seed))


def _veil(c, pts, color, a):
    """A see-through patch of colour (fog, a glow): the polygon `pts`, blended over the picture with strength a."""
    q = c.P(pts)
    H, W = c.im.shape[:2]
    x0, y0 = np.maximum(q.min(0) >> 4, 0)
    x1, y1 = np.minimum((q.max(0) >> 4) + 1, [W, H])
    if x1 <= x0 or y1 <= y0 or a <= 0:
        return
    m = np.zeros((y1 - y0, x1 - x0), np.uint8)
    cv2.fillPoly(m, [q - np.array([x0 << 4, y0 << 4], np.int32)], 255, cv2.LINE_AA, 4)
    roi = c.im[y0:y1, x0:x1]
    col = np.empty_like(roi)
    col[:] = rgb(color)
    al = cv2.merge([m, m, m])
    blend = cv2.addWeighted(roi, 1 - a, col, a, 0)
    np.copyto(roi, blend, where=al > 127)


def over(img):
    """A canvas laid over a finished frame (after toon.night has made it dark), for lights that must stay bright:
    fireflies, a pair of eyes, a far window. Its camera is the plain screen. Draw, then take c.out() as the frame."""
    c = toon.Canvas(img.shape[1], img.shape[0])
    c.im = cv2.resize(img, None, fx=SS, fy=SS, interpolation=cv2.INTER_LINEAR)
    return c


# ============================================================================ sky and air
def clouds(c, t, y=260.0, n=4, speed=10.0, seed=1, color='#ffffff', shade='#dfe7f1', scale=1.0, span=(-320.0, 1400.0)):
    """Puffy clouds drifting across (speed in units a second, negative = to the left); they wrap around."""
    mark(c, 'clouds')
    r = _rng(seed)
    L = span[1] - span[0]
    for k in range(n):
        x = span[0] + (r.uniform(0, L) + speed * (0.6 + 0.8 * r.random()) * t) % L
        yy, s = y + r.uniform(-90, 90), scale * r.uniform(0.7, 1.3)
        for dx, dy, rx, ry in ((-70, 14, 78, 40), (0, -6, 96, 58), (78, 12, 84, 44), (10, 26, 150, 34)):
            c.oval(x + dx * s, yy + (dy + 12) * s, rx * s, ry * s, shade, 0)
        for dx, dy, rx, ry in ((-70, 8, 74, 38), (0, -14, 92, 56), (78, 6, 80, 42), (10, 18, 146, 30)):
            c.oval(x + dx * s, yy + dy * s, rx * s, ry * s, color, 0)


def _flock(c, t, n, y, speed, seed, color, size, flap, jag, span):
    r = _rng(seed)
    L = span[1] - span[0]
    d = 1.0 if speed >= 0 else -1.0
    lead = span[0] + (r.uniform(0, L) + speed * t) % L
    for k in range(n):
        row = (k + 1) // 2
        x = lead - d * row * 46 * size * (0.8 + 0.4 * r.random())
        yy = y + (row * 26 * (1 if k % 2 else -1) + r.uniform(-10, 10)) * size + 10 * math.sin(0.7 * t + k)
        w = 24 * size * r.uniform(0.85, 1.15)
        a = math.sin(2 * math.pi * flap * t + r.uniform(0, 6.28))
        if jag:                                       # a bat: sharp wings with a notch
            pts = [(x - w, yy - w * 0.5 * a), (x - w * 0.5, yy + w * 0.12 - w * 0.2 * a), (x, yy), (x + w * 0.5, yy + w * 0.12 - w * 0.2 * a),
                   (x + w, yy - w * 0.5 * a)]
            c.poly(pts, None, 4.2 * size, color, closed=False)
            c.oval(x, yy, 5 * size, 6 * size, color, 0)
        else:                                         # a bird: two curved wings beating
            c.stroke([(x - w, yy - w * 0.55 * a), (x - w * 0.45, yy - w * 0.28 * a - 4 * size), (x, yy)], 4.0 * size, color)
            c.stroke([(x, yy), (x + w * 0.45, yy - w * 0.28 * a - 4 * size), (x + w, yy - w * 0.55 * a)], 4.0 * size, color)


def birds(c, t, n=5, y=420.0, speed=70.0, seed=1, color='#2b2b33', size=1.0, span=(-260.0, 1340.0)):
    """A small flock flying across, wings beating (negative speed = to the left); it comes round again."""
    mark(c, 'birds')
    _flock(c, t, n, y, speed, seed, color, size, 2.6, False, span)


def bats(c, t, n=4, y=380.0, speed=-120.0, seed=2, color='#17141c', size=1.0, span=(-260.0, 1340.0)):
    """Bats flitting across a night sky."""
    mark(c, 'bats')
    _flock(c, t, n, y, speed, seed, color, size, 5.5, True, span)


def stars(c, t, n=40, box=(0, 0, 1080, 700), seed=1, color='#f4f1dc'):
    """Stars that twinkle."""
    mark(c, 'stars')
    r = _rng(seed)
    x0, y0, x1, y1 = box
    for k in range(n):
        x, y = r.uniform(x0, x1), r.uniform(y0, y1)
        s = r.uniform(1.6, 3.6) * (0.7 + 0.3 * math.sin(t * r.uniform(1.5, 4.0) + r.uniform(0, 6.28)))
        c.oval(x, y, s, s, color, 0)


def moon(c, x, y, r=90.0, t=0.0, color='#f3efd6', cloud='#2a3350', drift=14.0):
    """The moon with thin clouds sliding across it."""
    mark(c, 'moon')
    _veil(c, ellipse(x, y, r * 1.9, r * 1.9, 0, n=40), color, 0.10)
    c.oval(x, y, r, r, color, 0)
    for dx, dy, rr in ((-0.3, -0.25, 0.2), (0.25, 0.1, 0.14), (-0.1, 0.4, 0.11)):
        c.oval(x + dx * r, y + dy * r, rr * r, rr * r, mixc(color, '#8b8f9c', 0.28), 0)
    for k in range(3):
        cx = x - 3.2 * r + ((drift * t + k * 2.3 * r) % (6.4 * r))
        cy = y + (k - 1) * r * 0.55
        _veil(c, ellipse(cx, cy, r * 1.5, r * 0.2, 0, n=30), cloud, 0.62)


def leaves(c, t, n=10, box=(0, 300, 1080, 1700), seed=1, wind=60.0, colors=('#c9892b', '#a8b23a', '#7c9a2e')):
    """Leaves coming down, turning as they fall and drifting with the wind."""
    mark(c, 'leaves')
    r = _rng(seed)
    x0, y0, x1, y1 = box
    for k in range(n):
        u = (t * r.uniform(0.10, 0.2) + r.random()) % 1.0
        x = r.uniform(x0, x1) + wind * u * 3 + 34 * math.sin(u * 9 + k)
        y = y0 + (y1 - y0) * u
        c.oval(x, y, 11, 5.5, colors[k % len(colors)], 1.6, rot=t * r.uniform(1.5, 3.5) + k)


def butterflies(c, t, n=3, box=(100, 1200, 980, 1650), seed=1, colors=('#f2c531', '#e86a9a', '#7fc0ee')):
    """Butterflies wandering about, wings opening and closing."""
    mark(c, 'butterflies')
    r = _rng(seed)
    x0, y0, x1, y1 = box
    for k in range(n):
        cx, cy = r.uniform(x0, x1), r.uniform(y0, y1)
        p, q = r.uniform(0, 6.28), r.uniform(0, 6.28)
        x = cx + 110 * math.sin(0.5 * t + p) + 30 * math.sin(1.7 * t + q)
        y = cy + 60 * math.sin(0.8 * t + q) + 12 * math.sin(7 * t + p)
        w = 4 + 10 * abs(math.sin(9 * t + p))
        col = colors[k % len(colors)]
        for sg in (-1, 1):
            c.oval(x + sg * w * 0.9, y - 4, w, 11, col, 1.6, rot=sg * 0.35)
            c.oval(x + sg * w * 0.7, y + 8, w * 0.7, 7, mixc(col, '#ffffff', 0.25), 1.6, rot=-sg * 0.3)
        c.stroke([(x, y - 9), (x, y + 12)], 3, INK)


def fireflies(c, t, n=14, box=(0, 900, 1080, 1700), seed=1, color='#d8f27a'):
    """Fireflies in the dark: slow, wandering lights that come and go."""
    mark(c, 'fireflies')
    r = _rng(seed)
    x0, y0, x1, y1 = box
    for k in range(n):
        p, q = r.uniform(0, 6.28), r.uniform(0, 6.28)
        x = r.uniform(x0, x1) + 46 * math.sin(0.35 * t + p)
        y = r.uniform(y0, y1) + 30 * math.sin(0.5 * t + q)
        b = max(0.0, math.sin(t * r.uniform(0.8, 1.6) + p))
        if b > 0.05:
            _veil(c, ellipse(x, y, 16, 16, 0, n=20), color, 0.22 * b)
            c.oval(x, y, 3.2 * b + 1, 3.2 * b + 1, color, 0)


def motes(c, t, n=18, box=(200, 500, 900, 1300), seed=1, color='#fff2c4'):
    """Dust floating in a beam of light, indoors."""
    mark(c, 'motes')
    r = _rng(seed)
    x0, y0, x1, y1 = box
    for k in range(n):
        x = r.uniform(x0, x1) + 24 * math.sin(0.3 * t + k)
        y = y0 + ((r.uniform(0, y1 - y0) - 14 * t * r.uniform(0.4, 1.0)) % (y1 - y0))
        _veil(c, ellipse(x, y, 3.5, 3.5, 0, n=10), color, 0.55)


def gust(c, t, n=5, box=(0, 500, 1080, 1500), seed=1, color='#eef4f8', speed=900.0):
    """Cartoon wind: curled streaks sweeping across."""
    mark(c, 'gust')
    r = _rng(seed)
    x0, y0, x1, y1 = box
    L = (x1 - x0) + 600
    for k in range(n):
        u = ((t * speed * r.uniform(0.7, 1.2) + r.uniform(0, L)) % L)
        x, y = x0 - 300 + u, r.uniform(y0, y1)
        ln = r.uniform(140, 260)
        c.stroke([(x - ln, y), (x - ln * 0.4, y - 10), (x, y), (x + 26, y - 22), (x + 8, y - 34), (x - 10, y - 22)], 3.2, color)


def fog(c, t, y0=1100.0, y1=1500.0, n=5, seed=1, color='#c9d3df', a=0.28, speed=18.0, span=(-400.0, 1480.0)):
    """Low fog drifting sideways in soft bands."""
    mark(c, 'fog')
    r = _rng(seed)
    L = span[1] - span[0]
    for k in range(n):
        x = span[0] + (r.uniform(0, L) + speed * (0.5 + r.random()) * t * (1 if k % 2 else -1)) % L
        y = r.uniform(y0, y1)
        _veil(c, ellipse(x, y, r.uniform(280, 460), r.uniform(40, 80), 0, n=36), color, a * r.uniform(0.6, 1.0))


# ============================================================================ plants
def tree(c, x, y, h=560.0, t=0.0, kind='round', seed=1, wind=1.0, leaf='#3a8438', trunk='#6b4a2e', line=3.0):
    """A tree standing at (x, y) and h tall, its crown swaying. kind: 'round' (neem, mango), 'palm', 'banyan' (wide,
    with hanging roots), 'bush'."""
    mark(c, 'tree')
    r = _rng(seed)
    sw = lambda ph, f=0.9: wind * math.sin(f * t + ph + seed)
    lite, dark = mixc(leaf, '#ffffff', 0.16), mixc(leaf, '#0c2a12', 0.25)
    if kind == 'palm':
        top = (x + 26 * sw(0, 0.6) + h * 0.06, y - h)
        c.tube([(x, y), (x + h * 0.07, y - h * 0.5), top], h * 0.06, trunk, line)
        for k in range(7):
            a = -2.9 + k * 0.48 + 0.10 * sw(k, 1.3)
            ln = h * 0.42
            tip = (top[0] + ln * math.cos(a), top[1] + ln * math.sin(a) * 0.6 + ln * 0.42)
            mid = (top[0] + ln * 0.55 * math.cos(a), top[1] + ln * 0.5 * math.sin(a) - ln * 0.12)
            c.tube([top, mid, tip], h * 0.035, dark if k % 2 else leaf, line)
        c.oval(top[0], top[1], h * 0.04, h * 0.04, '#7a5a2e', line)
        return
    if kind == 'bush':
        for k, (dx, dy, rr) in enumerate(((-0.42, -0.3, 0.42), (0.4, -0.28, 0.4), (0, -0.48, 0.5))):
            c.oval(x + dx * h + 6 * sw(k), y + dy * h, rr * h, rr * h * 0.8, leaf if k < 2 else lite, line)
        return
    wide = 1.7 if kind == 'banyan' else 1.0
    tw = h * (0.13 if kind == 'banyan' else 0.075)
    c.poly([(x - tw, y), (x - tw * 0.7, y - h * 0.5), (x - tw * 0.9, y - h * 0.62), (x + tw * 0.9, y - h * 0.62), (x + tw * 0.7, y - h * 0.5),
            (x + tw, y)], trunk, line)
    c.stroke([(x - tw * 0.3, y - 10), (x - tw * 0.2, y - h * 0.5)], 2.2, mixc(trunk, '#1a0f08', 0.4))
    cy, R = y - h * 0.72, h * 0.3
    if kind == 'banyan':
        for k in range(9):                            # hanging roots
            rx = x + (k - 4) * R * wide * 0.36
            ln = R * r.uniform(0.7, 1.5)
            c.stroke([(rx, cy + R * 0.3), (rx + 5 * sw(k, 1.1), cy + R * 0.3 + ln * 0.5), (rx + 12 * sw(k + 1, 1.1), cy + R * 0.3 + ln)], 3,
                     mixc(trunk, '#1a0f08', 0.2))
    puffs = [(-0.95, 0.12, 0.7, dark), (0.95, 0.14, 0.7, dark), (-0.5, -0.32, 0.82, leaf), (0.52, -0.3, 0.8, leaf), (0.0, 0.05, 1.0, leaf),
             (0.02, -0.62, 0.78, lite)]
    for k, (dx, dy, rr, col) in enumerate(puffs):
        px = x + dx * R * wide + R * 0.07 * sw(k * 1.7) * (1.2 - dy)
        c.oval(px, cy + dy * R + R * 0.02 * sw(k, 1.7), rr * R * (wide if kind == 'banyan' else 1.0), rr * R * 0.86, col, line)
    for k in range(4):
        px, py = x + r.uniform(-0.7, 0.7) * R * wide, cy + r.uniform(-0.6, 0.2) * R
        c.stroke([(px - 14, py), (px + 6 * sw(k), py - 8), (px + 16, py)], 2.4, lite)


def grass(c, x0, x1, y, t, n=14, h=46.0, seed=1, wind=1.0, color='#4f9a3a'):
    """Tufts of grass along a line, bending as waves of wind pass through."""
    mark(c, 'grass')
    r = _rng(seed)
    for k in range(n):
        bx = x0 + (x1 - x0) * (k + r.random() * 0.8) / n
        by = y + r.uniform(-8, 8)
        b = wind * 12 * math.sin(1.7 * t - bx * 0.012 + r.uniform(0, 1.0))
        hh = h * r.uniform(0.7, 1.2)
        for j, dx in enumerate((-11, 0, 11)):
            c.stroke([(bx + dx * 0.4, by), (bx + dx * 0.8 + b * 0.4, by - hh * 0.55), (bx + dx * 1.5 + b, by - hh * (1.0 if j == 1 else 0.78))], 4.0,
                     color if j != 1 else mixc(color, '#ffffff', 0.18))


def field(c, x0, x1, y0, y1, t, rows=6, seed=1, wind=1.0, color='#d9b84a'):
    """A standing crop seen from afar: rows that the wind ripples."""
    mark(c, 'field')
    r = _rng(seed)
    for k in range(rows):
        y = y0 + (y1 - y0) * k / max(1, rows - 1)
        step = 26 + 10 * k
        col = mixc(color, '#5a4a10', 0.1 * (rows - k) / rows)
        for j in range(int((x1 - x0) / step) + 1):
            bx = x0 + j * step + r.uniform(-6, 6)
            b = wind * (4 + 2 * k) * math.sin(1.4 * t - bx * 0.01 + k)
            c.stroke([(bx, y), (bx + b, y - (16 + 7 * k))], 3.0 + 0.5 * k, col)


# ============================================================================ village things
def smoke(c, x, y, t, n=7, rise=300.0, drift=60.0, color='#e3e3e3', to='#bfd6e6', seed=1, size=1.0):
    """Smoke rising from a chimney or a cooking fire at (x, y): puffs that climb, spread and thin out into `to` (the
    colour of the sky behind)."""
    mark(c, 'smoke')
    for k in sorted(range(n), key=lambda k: -((t * 0.22 + k / n) % 1.0)):
        u = (t * 0.22 + k / n) % 1.0
        px = x + drift * u * u + 22 * u * math.sin(4 * u + k + seed)
        rr = (12 + 44 * u) * size * (1 - 0.5 * max(0.0, u - 0.7) / 0.3)
        c.oval(px, y - rise * u, rr, rr * 0.82, mixc(color, to, u * 0.9), 0)


def fire(c, x, y, t, s=1.0, sparks=5, seed=1):
    """A small fire (a chulha, a camp fire) at (x, y): the flames lick about and throw sparks."""
    mark(c, 'fire')
    fl = lambda k, f: math.sin(f * t + k * 2.1 + seed)
    c.tube([(x - 70 * s, y + 8 * s), (x + 60 * s, y - 6 * s)], 18 * s, '#5b3b22', 3)
    c.tube([(x - 56 * s, y - 8 * s), (x + 72 * s, y + 8 * s)], 16 * s, '#6d4526', 3)
    for k, (w, h, col) in enumerate(((54, 96, '#e2562a'), (38, 72, '#f39a2a'), (20, 44, '#ffe27a'))):
        w, h = w * s, h * s * (1 + 0.14 * fl(k, 11))
        lx = x + 10 * s * fl(k, 7)
        c.blob([(x - w, y), (x - w * 0.6, y - h * 0.5), (lx, y - h), (x + w * 0.6, y - h * 0.5), (x + w, y), (x, y + 6 * s)], col,
               3 if k == 0 else 0, n=6)
    r = _rng(seed)
    for k in range(sparks):
        u = (t * r.uniform(0.5, 0.9) + r.random()) % 1.0
        c.oval(x + r.uniform(-30, 30) * s + 24 * s * math.sin(5 * u + k), y - (90 + 190 * u) * s, 3.2 * (1 - u) + 0.6, 3.2 * (1 - u) + 0.6,
               '#ffd27a', 0)


def clothesline(c, x0, y0, x1, y1, t, n=4, seed=1, wind=1.0, colors=('#d9534f', '#f2efe6', '#3f8fc4', '#e8b53a', '#7c5aa8')):
    """Washing on a line between two points, flapping."""
    mark(c, 'clothesline')
    r = _rng(seed)
    sag = 0.07 * abs(x1 - x0)
    pt = lambda u: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u + sag * 4 * u * (1 - u))
    c.stroke([pt(0), pt(0.25), pt(0.5), pt(0.75), pt(1)], 3, '#5a4a3a')
    for k in range(n):
        u = (k + 0.5 + r.uniform(-0.15, 0.15)) / n
        w = (x1 - x0) / n * r.uniform(0.5, 0.75)
        h = r.uniform(110, 190)
        (ax, ay), (bx, by) = pt(u - w / 2 / (x1 - x0)), pt(u + w / 2 / (x1 - x0))
        f1 = wind * 16 * math.sin(2.3 * t + k * 1.9 + seed)
        f2 = wind * 9 * math.sin(3.4 * t + k * 0.7)
        col = colors[(k + seed) % len(colors)]
        c.blob([(ax, ay), (bx, by), (bx + f1 * 0.5, by + h * 0.5), (bx + f1 + f2, by + h), ((ax + bx) / 2 + f1, (ay + by) / 2 + h + 6),
                (ax + f1 - f2, ay + h), (ax + f1 * 0.5, ay + h * 0.5)], col, 3, n=4)
        c.stroke([((ax + bx) / 2, (ay + by) / 2 + 12), ((ax + bx) / 2 + f1 * 0.6, (ay + by) / 2 + h * 0.8)], 2, mixc(col, '#2a2024', 0.3))


def flag(c, x, y, h=300.0, t=0.0, color='#e8872a', length=150.0, wind=1.0):
    """A pennant on a pole planted at (x, y), streaming in the wind."""
    mark(c, 'flag')
    c.tube([(x, y), (x, y - h)], 9, '#7a5a38', 3)
    top, bot = [], []
    for i in range(7):
        u = i / 6
        dy = wind * 20 * u * math.sin(6 * u - 5 * t)
        top.append((x + length * u, y - h + 6 + dy + 14 * u))
        bot.append((x + length * u, y - h + 86 + dy - 22 * u))
    c.poly(top + bot[::-1], color, 3)


def water(c, x0, x1, y0, y1, t, color='#6fb1d6', seed=1, shape=None):
    """A pond or a river between y0 and y1: glints sliding over it and a ring spreading now and then."""
    mark(c, 'water')
    if shape is None:
        shape = ellipse((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2, 0, n=40)
    c.poly(shape, color, 3, mixc(color, '#1d3b50', 0.45))
    r = _rng(seed)
    hi = mixc(color, '#ffffff', 0.55)
    for k in range(9):
        y = y0 + (y1 - y0) * (0.2 + 0.6 * r.random())
        half = (x1 - x0) / 2 * math.sqrt(max(0.0, 1 - ((y - (y0 + y1) / 2) / ((y1 - y0) / 2 + 1e-6)) ** 2)) * 0.8
        x = (x0 + x1) / 2 + half * math.sin(0.4 * t * (1 if k % 2 else -1) + r.uniform(0, 6.28))
        ln = r.uniform(20, 50)
        c.stroke([(x - ln, y), (x + ln, y)], 3, hi)
    u = (t * 0.5 + seed * 0.3) % 1.0
    c.oval((x0 + x1) / 2 + (x1 - x0) * 0.18, (y0 + y1) / 2, (x1 - x0) * 0.18 * u, (y1 - y0) * 0.22 * u, None, 2.2, hi)


def lantern(c, x, y, t, length=150.0, lit=True, swing=1.0, s=1.0):
    """A hurricane lantern hanging from (x, y) on its wire, swinging a little; returns where its flame is."""
    mark(c, 'lantern')
    a = swing * 0.09 * math.sin(1.25 * t) + swing * 0.03 * math.sin(2.9 * t)
    bx, by = x + length * math.sin(a), y + length * math.cos(a)
    c.stroke([(x, y), (bx, by)], 3, '#3a3034')
    ca, sa = math.cos(-a), math.sin(-a)
    T = lambda px, py: (bx + (px * ca - py * sa) * s, by + (px * sa + py * ca) * s)
    c.poly([T(-22, 0), T(22, 0), T(16, 14), T(-16, 14)], '#5a4a3a', 3)
    c.poly([T(-20, 14), T(20, 14), T(24, 66), T(-24, 66)], mixc('#f7e39a', '#fff6cf', 0.5 + 0.5 * math.sin(13 * t)) if lit else '#9aa3ad', 3)
    if lit:
        c.blob([T(-7, 60), T(0, 30 + 5 * math.sin(17 * t)), T(7, 60)], '#f39a2a', 0, n=5)
    c.poly([T(-26, 66), T(26, 66), T(20, 84), T(-20, 84)], '#5a4a3a', 3)
    return T(0, 44)


def bulb(c, x, y, t, length=220.0, lit=1.0, swing=1.0):
    """A bare bulb on its wire, swaying; lit 0 .. 1 (pass a flicker); returns where the bulb is."""
    mark(c, 'bulb')
    a = swing * 0.11 * math.sin(1.1 * t) + swing * 0.03 * math.sin(2.7 * t + 1)
    bx, by = x + length * math.sin(a), y + length * math.cos(a)
    c.stroke([(x, y), (bx, by)], 3, '#2a2024')
    c.poly([(bx - 10, by - 4), (bx + 10, by - 4), (bx + 8, by + 14), (bx - 8, by + 14)], '#4a4248', 3)
    if lit > 0.05:
        _veil(c, ellipse(bx, by + 36, 70, 70, 0, n=30), '#ffe9a6', 0.22 * lit)
    c.oval(bx, by + 36, 22, 26, mixc('#6f6a5a', '#fff3b8', lit), 3)
    return bx, by + 36


# ============================================================================ indoors
def fan(c, x, y, t, r=150.0, speed=7.0, color='#e9e3d6'):
    """A ceiling fan seen from the room, turning (speed in radians a second; 0 = stopped)."""
    mark(c, 'fan')
    c.tube([(x, y - 70), (x, y)], 8, '#6a6468', 3)
    for k in range(3):
        a = speed * t + k * 2.094
        ex, ey = x + r * math.cos(a), y + r * 0.26 * math.sin(a)
        nx, ny = -math.sin(a) * 22, math.cos(a) * 0.26 * 22 + 7
        c.poly([(x + 14 * math.cos(a), y + 4 * math.sin(a)), (ex - nx, ey - ny), (ex + nx, ey + ny)], color, 3)
    c.oval(x, y, 26, 14, '#8a8388', 3)


def curtain(c, x, y, w=160.0, h=420.0, t=0.0, color='#c0563f', wind=1.0, side=1):
    """A curtain hanging from (x, y) (its top left corner), breathing in the draught; side=1: its free edge is on the
    right."""
    mark(c, 'curtain')
    g = wind * (0.5 + 0.5 * math.sin(0.9 * t)) * (0.6 + 0.4 * math.sin(2.3 * t + 1))
    fixed, free = (x, x + w) if side > 0 else (x + w, x)
    pts_free = [(free + side * g * 46 * (i / 5) ** 1.5 + side * 7 * math.sin(3 * t + i), y + h * i / 5) for i in range(6)]
    pts_fix = [(fixed, y + h * i / 5) for i in range(6)]
    c.poly(pts_fix + pts_free[::-1], color, 3)
    for j in (0.3, 0.6):
        c.stroke([(fixed + (pts_free[i][0] - fixed) * j, y + h * i / 5) for i in range(6)], 2.2, mixc(color, '#2a1010', 0.3))
    c.tube([(x - 14, y), (x + w + 14, y)], 9, '#6b4a2e', 3)


def clock(c, x, y, t, r=64.0, hour=11.9, pendulum=True, face='#f4ecd6'):
    """A wall clock at (x, y): the second hand ticks and the pendulum swings. hour: the time it shows (11.9 = just
    before twelve); it advances with t."""
    mark(c, 'clock')
    if pendulum:
        a = 0.32 * math.sin(3.1 * t)
        c.poly([(x - r * 0.55, y + r * 0.6), (x + r * 0.55, y + r * 0.6), (x + r * 0.45, y + r * 2.5), (x - r * 0.45, y + r * 2.5)], '#6b4426', 3)
        px, py = x + r * 1.5 * math.sin(a), y + r * 0.8 + r * 1.5 * math.cos(a)
        c.stroke([(x, y + r * 0.8), (px, py)], 3, '#c9a23a')
        c.oval(px, py, r * 0.2, r * 0.2, '#e0b844', 3)
    c.oval(x, y, r, r, '#6b4426', 3)
    c.oval(x, y, r * 0.84, r * 0.84, face, 3)
    for k in range(12):
        a = k * math.pi / 6
        c.stroke([(x + r * 0.68 * math.sin(a), y - r * 0.68 * math.cos(a)), (x + r * 0.78 * math.sin(a), y - r * 0.78 * math.cos(a))], 3)
    hh = hour + t / 3600.0
    for ang, ln, wd in ((hh / 12 * 2 * math.pi, 0.42, 5), ((hh % 1) * 2 * math.pi, 0.62, 4)):
        c.stroke([(x, y), (x + r * ln * math.sin(ang), y - r * ln * math.cos(ang))], wd)
    sa = int(t) / 60 * 2 * math.pi
    c.stroke([(x, y), (x + r * 0.7 * math.sin(sa), y - r * 0.7 * math.cos(sa))], 2, '#c0392b')
    c.oval(x, y, 5, 5, INK, 0)


# ============================================================================ animals
def _local(x, y, s, flip):
    f = -1.0 if flip else 1.0
    return lambda px, py: (x + f * px * s, y + py * s)


def dog(c, x, y, s=1.0, t=0.0, flip=False, color='#c98a4a', wag=1.0, walk=None, pant=True):
    """A village dog standing at (x, y), facing right (flip: left): the tail wags, the ear flops, it pants. walk: a
    walk phase (the legs step). About 210 units tall at s = 1."""
    mark(c, 'dog')
    L = _local(x, y, s, flip)
    M = lambda pts: [L(*p) for p in pts]
    fig = toon._Fig(c)
    dark = mixc(color, '#3a2414', 0.4)
    bob = 3 * math.sin(3.2 * t)
    wg = wag * math.sin(11 * t)
    fig.tube(M([(-94, -118), (-128, -150 + 6 * wg), (-140 + 26 * wg, -196)]), 16 * s, color, 30)
    for k, (hx, fx, ph) in enumerate(((-58, -52, 0.0), (58, 52, 0.5), (-82, -86, 0.5), (78, 82, 0.0))):
        sw = 22 * math.sin(2 * math.pi * (walk + ph)) if walk is not None else 0.0
        lf = 14 * max(0.0, math.cos(2 * math.pi * (walk + ph))) if walk is not None else 0.0
        fig.tube(M([(hx, -76), (fx + sw * 0.4, -38 - lf * 0.5), (fx + sw, -8 - lf)]), 22 * s, dark if k < 2 else color, 31 + k)
        fig.oval(*L(fx + sw + 6, -4 - lf), 15 * s, 9 * s, dark if k < 2 else color, 31 + k)
    fig.blob(M([(-96, -128), (-20, -140), (62, -136), (98, -112), (92, -72), (30, -60), (-62, -62), (-104, -86)]), color, 36, n=6)
    fig.tube(M([(84, -112), (112, -150 + bob)]), 44 * s, color, 36)
    fig.oval(*L(122, -166 + bob), 42 * s, 36 * s, color, 37)
    fig.blob(M([(140, -178 + bob), (186, -172 + bob), (192, -150 + bob), (150, -140 + bob)]), mixc(color, '#ffffff', 0.25), 37, n=5)
    fl = 5 * math.sin(6 * t)
    fig.blob(M([(96, -196 + bob), (116, -202 + bob), (112, -146 + bob + fl), (90, -152 + bob + fl)]), dark, 38, n=5)
    fig.ink()
    c.oval(*L(132, -174 + bob), 5 * s, 6 * s, INK, 0)
    c.oval(*L(190, -164 + bob), 7 * s, 6 * s, INK, 0)
    c.stroke(M([(160, -148 + bob), (176, -144 + bob), (188, -150 + bob)]), 2.5)
    if pant and math.sin(5 * t) > -0.2:
        c.blob(M([(164, -146 + bob), (178, -144 + bob), (176, -124 + bob + 3 * math.sin(10 * t)), (164, -128 + bob)]), '#e77b8b', 2, n=4)


def cow(c, x, y, s=1.0, t=0.0, flip=False, color='#f2ede4', patch='#8a5a36'):
    """A cow standing at (x, y), facing right (flip: left): she chews, flicks an ear and swishes her tail. About 350
    units tall at s = 1."""
    mark(c, 'cow')
    L = _local(x, y, s, flip)
    M = lambda pts: [L(*p) for p in pts]
    fig = toon._Fig(c)
    sw = math.sin(2.3 * t)
    fig.tube(M([(-206, -280), (-236 + 10 * sw, -200), (-232 + 30 * sw, -116)]), 12 * s, color, 30)
    fig.oval(*L(-232 + 32 * sw, -100), 13 * s, 22 * s, patch, 31)
    for k, (hx, fx) in enumerate(((-108, -104), (92, 88), (-150, -158), (132, 136))):
        fig.tube(M([(hx, -150), (fx, -30)]), 36 * s, mixc(color, '#6a5a4a', 0.22) if k < 2 else color, 32 + k)
        fig.tube(M([(fx, -24), (fx, -8)]), 36 * s, '#3a2c26', 32 + k)
    fig.oval(*L(-56, -128), 44 * s, 30 * s, '#f0a9b0', 36)
    body = [(-196, -298), (-60, -318), (92, -312), (176, -286), (196, -212), (174, -142), (40, -122), (-120, -124), (-204, -152), (-220, -232)]
    fig.blob(M(body), color, 37, n=6)
    for pts in ([(-150, -300), (-70, -312), (-40, -250), (-110, -212), (-170, -240)], [(60, -260), (130, -270), (160, -210), (100, -170), (50, -200)]):
        fig.dblob(M(pts), patch, 37)
    ch = 4 * math.sin(5.2 * t)
    fig.tube(M([(170, -270), (226, -292)]), 70 * s, color, 37)
    fig.blob(M([(204, -338), (252, -350), (294, -326), (304, -266), (286, -232), (240, -236), (206, -272)]), color, 38, n=6)
    ea = 0.3 * math.sin(1.7 * t) * (1 if math.sin(0.6 * t) > 0.3 else 0.2)
    fig.oval(*L(206, -318), 30 * s, 13 * s, mixc(color, patch, 0.5), 39, rot=(-0.5 + ea) * (-1 if flip else 1))
    fig.oval(*L(282 + ch, -246), 30 * s, 24 * s, '#f0b5b8', 40)
    for hx in (226, 262):
        fig.tube(M([(hx, -344), (hx - 6, -372), (hx + 8, -390)]), 10 * s, '#e9e1c8', 41)
    fig.ink()
    c.oval(*L(262, -300), 6 * s, 8 * s * (0.2 if (t * 0.37) % 1.0 > 0.94 else 1.0), INK, 0)
    for nx in (272, 292):
        c.oval(*L(nx + ch, -250), 4 * s, 5 * s, '#8a4a52', 0)
    c.stroke(M([(266 + ch, -232), (284 + ch, -228 + 2 * math.sin(5.2 * t)), (298 + ch, -234)]), 2.5)


def hen(c, x, y, s=1.0, t=0.0, flip=False, color='#b5562a', seed=0):
    """A hen at (x, y), facing right (flip: left): she pecks at the ground, looks up, pecks again. About 110 units
    tall at s = 1."""
    mark(c, 'hen')
    L = _local(x, y, s, flip)
    M = lambda pts: [L(*p) for p in pts]
    u = (t * 0.9 + seed * 0.37) % 1.0
    down = max(0.0, math.sin(u * 2 * math.pi * 3)) if u < 0.66 else 0.0         # three pecks, then a look around
    hx, hy = 46 + 26 * down, -96 + 78 * down
    fig = toon._Fig(c)
    dark = mixc(color, '#2a1408', 0.35)
    fig.blob(M([(-70, -92), (-52, -70), (-40, -50), (-62, -44), (-84, -70)]), dark, 30, n=5)
    fig.blob(M([(-50, -74), (-10, -86), (36, -70), (44, -40), (10, -22), (-34, -24), (-56, -46)]), color, 31, n=6)
    fig.tube(M([(28, -62), (hx - 6, hy + 14)]), 22 * s, color, 31)
    fig.oval(*L(hx, hy), 17 * s, 15 * s, color, 31)
    fig.blob(M([(hx - 6, hy - 14), (hx + 2, hy - 26), (hx + 8, hy - 15), (hx + 14, hy - 22), (hx + 14, hy - 10)]), '#d8362a', 32, n=4)
    fig.poly(M([(hx + 14, hy - 4), (hx + 34, hy + 2), (hx + 14, hy + 8)]), '#e8a92a', 33)
    fig.blob(M([(-30, -62), (6, -66), (18, -44), (-14, -34)]), dark, 34, n=5)
    fig.ink(2.5)
    c.oval(*L(hx + 6, hy - 3), 3 * s, 3 * s, INK, 0)
    for lx in (-12, 8):
        c.stroke(M([(lx, -24), (lx + 2, -2), (lx + 12, 0)]), 3, '#d89a2a')
        c.stroke(M([(lx + 2, -2), (lx - 8, 0)]), 3, '#d89a2a')


def cat(c, x, y, s=1.0, t=0.0, flip=False, color='#1b181d', eyes='#d7e04a'):
    """A cat sitting at (x, y) and watching, tail flicking, eyes blinking. A black one with bright eyes for the night
    stories. About 200 units tall at s = 1."""
    mark(c, 'cat')
    L = _local(x, y, s, flip)
    M = lambda pts: [L(*p) for p in pts]
    fig = toon._Fig(c)
    fk = math.sin(2.1 * t) * (1 if math.sin(0.7 * t) > -0.2 else 0.15)
    fig.tube(M([(36, -14), (86, -10), (104 + 12 * fk, -46), (92 + 26 * fk, -84)]), 15 * s, color, 30)
    fig.blob(M([(-42, 0), (-48, -70), (-22, -122), (22, -122), (46, -70), (42, 0)]), color, 31, n=6)
    hd = 3 * math.sin(0.8 * t)
    fig.oval(*L(hd, -150), 42 * s, 35 * s, color, 32)
    for g in (-1, 1):
        fig.poly(M([(hd + g * 36, -164), (hd + g * 32, -204), (hd + g * 8, -180)]), color, 32)
    fig.ink(3 if color != '#1b181d' else 2)
    blink = 0.15 if (t * 0.31) % 1.0 > 0.95 else 1.0
    for g in (-1, 1):
        c.oval(*L(hd + g * 17, -152), 9 * s, 10 * s * blink, eyes, 0)
        c.oval(*L(hd + g * 17, -152), 2.6 * s, 8 * s * blink, '#101010', 0)
    c.poly(M([(hd - 4, -138), (hd + 4, -138), (hd, -132)]), '#e79aa5', 0)
    wc = '#d9d9d9' if color == '#1b181d' else INK
    for g in (-1, 1):
        for dy in (-4, 6):
            c.stroke(M([(hd + g * 10, -134), (hd + g * 50, -134 + dy)]), 1.6, wc)


def perched(c, x, y, s=1.0, t=0.0, color='#2b2b33', seed=0):
    """A bird sitting on a wall, a wire or a roof at (x, y): it looks one way, then the other, bobs its tail and now
    and then hops. A crow by default; '#8a6a4a' gives a sparrow, '#9aa3ad' a pigeon. About 70 units tall at s = 1."""
    mark(c, 'perched')
    ph = t * 0.55 + seed * 0.41
    face = 1.0 if (ph % 2.0) < 1.2 else -1.0
    hop = 14 * abs(math.sin(math.pi * ((ph % 3.0) - 2.7) / 0.3)) if (ph % 3.0) > 2.7 else 0.0
    L = lambda px, py: (x + face * px * s, y + (py - hop) * s)
    M = lambda pts: [L(*p) for p in pts]
    tb = 5 * math.sin(4 * t + seed)
    c.blob(M([(-58, -30 + tb), (-24, -40), (-22, -22), (-52, -14 + tb)]), mixc(color, '#000000', 0.2), 2.5, n=4)
    c.blob(M([(-30, -44), (4, -56), (28, -44), (30, -22), (4, -10), (-24, -18)]), color, 2.5, n=6)
    c.oval(*L(28, -58), 16 * s, 15 * s, color, 2.5)
    c.poly(M([(42, -62), (62, -56), (42, -50)]), '#3a3a3a' if color == '#2b2b33' else '#e8a92a', 2)
    c.oval(*L(32, -61), 2.6 * s, 2.6 * s, '#f2f2f2', 0)
    for lx in (-4, 10):
        c.stroke([L(lx, -12), L(lx, 0)], 2.5, '#4a4248')


# ============================================================================ people in the background
_WALKS = {}


def passerby(c, t, who, x0=-140.0, x1=1220.0, y=1320.0, s=0.42, t0=0.0, speed=1.0, every=None, carry=None, **pose):
    """Someone walking through the background, from x0 to x1 along the line y, starting at t0 (every: comes by again
    after so many seconds). `who` is a toon.Villager, drawn small (s around 0.3-0.5). carry: 'pot' (a matka on the
    head) or 'bundle'. Uses toon.Walker, so the walk is a real one."""
    mark(c, 'passerby')
    dur = abs(x1 - x0) / (140.0 * max(0.2, speed))
    key = (id(who), x0, x1, y, s, dur)
    if key not in _WALKS:
        _WALKS[key] = toon.Walker([(0.0, x0, y, s), (dur, x1, y, s)])
    tt = t - t0
    if every:
        tt %= every
    if tt < -0.3 or tt > dur + 0.5:
        return None
    m = _WALKS[key].at(tt)
    if carry:
        pose.setdefault('la1', 150)
        pose.setdefault('la2', 20)
    info = who.draw(c, t=t, bob=pose.pop('bob', 0.0), **m, **pose)
    if carry:
        tx, ty = info['top']
        k = s
        if carry == 'pot':
            c.blob([(tx - 60 * k, ty + 6 * k), (tx - 78 * k, ty - 60 * k), (tx - 40 * k, ty - 120 * k), (tx + 40 * k, ty - 120 * k),
                    (tx + 78 * k, ty - 60 * k), (tx + 60 * k, ty + 6 * k)], '#b5613a', 3, n=6)
            c.oval(tx, ty - 122 * k, 40 * k, 12 * k, '#8a4526', 3)
        else:
            c.blob([(tx - 90 * k, ty + 4 * k), (tx - 100 * k, ty - 70 * k), (tx - 20 * k, ty - 120 * k), (tx + 70 * k, ty - 104 * k),
                    (tx + 104 * k, ty - 40 * k), (tx + 80 * k, ty + 6 * k)], '#d9cfb8', 3, n=6)
            c.stroke([(tx - 30 * k, ty - 110 * k), (tx, ty - 60 * k), (tx + 50 * k, ty - 100 * k)], 2.5, '#8a7a5a')
    return info
