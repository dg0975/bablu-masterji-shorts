"""Flat, bright 2D cartoon look (the "Hindi kahani" style): solid colours, clean dark outlines, simple shapes,
people who talk with their hands and their mouths. Everything is drawn with OpenCV at twice the size and scaled
down, so a frame takes a fraction of a second (no watercolour, no light map).

    c = Canvas();  c.cam(zoom, cx, cy);  room_inside(c, t);  man.draw(c, 330, 1560, 0.95, **pose);  img = c.out()

World units are canvas pixels at zoom 1 (1080 x 1920). A Villager is 1000 units tall at s = 1 and stands with
his feet at (x, y). Nothing here is random per frame: rain, blinks and ripples are functions of time, so the
picture never flickers.
"""
import contextlib
import json
import math
import os

import cv2
import numpy as np

from .geom import catmull, ellipse

SS = 2
INK = '#2a2024'


def rgb(c):
    if isinstance(c, str):
        c = c.lstrip('#')
        return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    return tuple(int(v) for v in c)


def mixc(a, b, u):
    a, b = rgb(a), rgb(b)
    return tuple(int(round(a[i] + (b[i] - a[i]) * u)) for i in range(3))


class Canvas:
    def __init__(self, w=1080, h=1920, free=False):
        self.w, self.h = w, h
        self.im = np.zeros((h * SS, w * SS, 3), np.uint8)
        self.z, self.cx, self.cy = 1.0, w / 2.0, h / 2.0
        self.free = free                              # True: the camera may pan past the 0..w, 0..h picture (a wider set)
        self.stats = dict(size=0.0, people=0, life=set(), cast=[])      # what this frame shows, for anim/tools/film_check.py

    def cam(self, z, cx, cy):
        """Zoom z with the world point (cx, cy) in the middle of the screen (kept inside the picture unless the
        canvas is free)."""
        hw, hh = self.w / 2 / z, self.h / 2 / z
        self.z = z
        if self.free:
            self.cx, self.cy = cx, cy
        else:
            self.cx = min(max(cx, hw), self.w - hw)
            self.cy = min(max(cy, hh), self.h - hh)

    @contextlib.contextmanager
    def far(self, k):
        """Depth: draw a layer that follows the camera only k of the way (0.3 = distant hills and sky, 0.6 = the far
        side of the street, 1 = where the people stand, 1.2 = something close to the lens). When the camera pans or
        pushes in, far layers move less than near ones, and the flat picture gets depth.
            with c.far(0.4):
                life.clouds(c, t); hills(c)"""
        z, cx, cy = self.z, self.cx, self.cy
        self.z = 1 + (z - 1) * k
        self.cx = self.w / 2 + (cx - self.w / 2) * k
        self.cy = self.h / 2 + (cy - self.h / 2) * k
        try:
            yield self
        finally:
            self.z, self.cx, self.cy = z, cx, cy

    def P(self, pts):
        a = np.asarray(pts, float).reshape(-1, 2)
        x = ((a[:, 0] - self.cx) * self.z + self.w / 2) * SS
        y = ((a[:, 1] - self.cy) * self.z + self.h / 2) * SS
        return np.round(np.stack([x, y], 1) * 16).astype(np.int32)

    def lw(self, v):
        return max(1, int(round(v * self.z * SS)))

    def poly(self, pts, fill=None, line=3.0, lc=INK, closed=True):
        q = self.P(pts)
        if fill is not None:
            cv2.fillPoly(self.im, [q], rgb(fill), cv2.LINE_AA, 4)
        if line:
            cv2.polylines(self.im, [q], closed, rgb(lc), self.lw(line), cv2.LINE_AA, 4)

    def blob(self, pts, fill=None, line=3.0, lc=INK, n=8):
        self.poly(catmull(pts, closed=True, n=n), fill, line, lc)

    def oval(self, cx, cy, rx, ry, fill=None, line=3.0, lc=INK, rot=0.0):
        self.poly(ellipse(cx, cy, max(0.5, rx), max(0.5, ry), rot, n=36), fill, line, lc)

    def stroke(self, pts, width=3.0, color=INK, n=6):
        q = self.P(catmull(pts, n=n) if len(pts) > 2 else pts)
        cv2.polylines(self.im, [q], False, rgb(color), self.lw(width), cv2.LINE_AA, 4)

    def tube(self, pts, width, fill, line=3.0, lc=INK, n=8):
        """A limb: one thick rounded line through its joints, with an outline."""
        q = self.P(catmull(pts, n=n) if len(pts) > 2 else pts)
        if line:
            cv2.polylines(self.im, [q], False, rgb(lc), self.lw(width + 2 * line), cv2.LINE_AA, 4)
        cv2.polylines(self.im, [q], False, rgb(fill), self.lw(width), cv2.LINE_AA, 4)

    def vgrad(self, y0, y1, c0, c1):
        """Fill the whole frame with a vertical gradient between world heights y0 and y1."""
        rows = (np.arange(self.h * SS) / SS - self.h / 2) / self.z + self.cy
        u = np.clip((rows - y0) / max(1e-6, y1 - y0), 0, 1)[:, None]
        col = np.array(rgb(c0), float) * (1 - u) + np.array(rgb(c1), float) * u
        self.im[:] = col.astype(np.uint8)[:, None, :]

    def flash(self, a, color=(238, 243, 255)):
        if a > 0:
            self.im = (self.im * (1 - a) + np.array(color, np.float32) * a).astype(np.uint8)

    def out(self):
        log = os.environ.get('TOON_STATS')            # film_check.py samples frames and reads what each one showed
        if log:
            with open(log, 'a') as fh:
                fh.write(json.dumps(dict(size=round(self.stats['size'], 3), people=self.stats['people'], life=sorted(self.stats['life']),
                                         cast=self.stats['cast'], w=self.w, h=self.h)) + '\n')
        return cv2.resize(self.im, (self.w, self.h), interpolation=cv2.INTER_AREA)


# ======================================================================= weather
def rain(c, t, n=230, seed=3, wind=0.2, color='#dcecf7', speed=2300.0, length=64.0, box=None, width=2.2):
    """Slanting rain streaks. Each streak falls at its own steady speed, so the rain is the same on every run."""
    c.stats['life'].add('rain')
    x0, y0, x1, y1 = box or (-260, -120, c.w + 60, c.h + 120)
    r = np.random.default_rng(seed)
    xs, ph, sp = r.uniform(x0, x1, n), r.uniform(0, 1, n), r.uniform(0.8, 1.25, n)
    span = y1 - y0
    for i in range(n):
        yy = ((ph[i] + t * sp[i] * speed / span) % 1.0) * span + y0
        xx = xs[i] + wind * (yy - y0)
        L = length * sp[i]
        c.stroke([(xx, yy), (xx + wind * L, yy + L)], width, color)


def bolt(c, x, y, h, seed=1, width=7.0):
    """A lightning bolt from (x, y) down h units."""
    r = np.random.default_rng(seed)
    pts, px = [(x, y)], x
    for k in range(1, 9):
        px += r.uniform(-60, 60)
        pts.append((px, y + h * k / 8))
    c.stroke(pts, width * 2.6, '#bcd4ff', n=1)
    c.stroke(pts, width, '#fffbe6', n=1)
    c.stroke([pts[4], (pts[4][0] + 90, pts[4][1] + h * 0.16), (pts[4][0] + 70, pts[4][1] + h * 0.3)], width * 0.6, '#fffbe6', n=1)


def flash_at(t, times, peak=0.75, tau=0.14):
    """Screen flash strength for lightning at the given times (a double flicker each)."""
    a = 0.0
    for t0 in times:
        for dt, k in ((0.0, 1.0), (0.16, 0.6)):
            if t >= t0 + dt:
                a = max(a, peak * k * math.exp(-(t - t0 - dt) / tau))
    return a


# ======================================================================= sets
def village_outside(c, t, flash=0.0, bolt_on=False, wind=1.0):
    """A mud hut with a thatched roof in the monsoon: dark clouds, hills, a tree tossing in the wind, a fence, puddles.
    Drawn in depth layers (sky, hills, the hut), so a camera that moves shows depth."""
    c.stats['life'].update(('clouds', 'tree', 'water'))
    with c.far(0.3):                                  # far away: the sky. When the camera moves it hardly moves at all
        c.vgrad(0, 980, mixc('#56677f', '#dfe9f5', flash), mixc('#a9bccb', '#f2f6fb', flash))
        for k, (cx, cy, r) in enumerate(((180, 150, 190), (470, 90, 230), (800, 170, 210), (1010, 80, 170), (-20, 60, 160), (640, 230, 150))):
            dx = (12 * t + 40 * k) % 60 - 30
            c.oval(cx + dx, cy, r * 1.25, r * 0.62, mixc('#4b586e', '#9fb0c6', flash * 0.7), 0)
        for cx, cy, r in ((320, 250, 170), (900, 300, 160), (80, 300, 150)):
            c.oval(cx + (8 * t) % 40 - 20, cy, r * 1.3, r * 0.5, mixc('#5f6f86', '#b4c3d6', flash * 0.7), 0)
        if bolt_on:
            bolt(c, 760, 210, 470, seed=4)
    with c.far(0.55):                                 # the hills: nearer than the sky, farther than the hut
        c.blob([(-160, 1260), (-160, 800), (160, 730), (380, 800), (620, 720), (860, 790), (1240, 740), (1240, 1260)], '#7d9a86', 0)
        c.blob([(-160, 1260), (-160, 880), (240, 850), (560, 900), (840, 860), (1240, 900), (1240, 1260)], '#62865f', 0)
    c.poly([(0, 990), (1080, 990), (1080, 1920), (0, 1920)], '#6aa84a', 0)
    c.poly([(0, 1420), (1080, 1380), (1080, 1920), (0, 1920)], '#5c9a40', 0)
    c.blob([(430, 1215), (585, 1215), (700, 1500), (860, 1930), (300, 1930), (380, 1500)], '#a98458', 0)
    # tree behind the hut
    c.poly([(905, 720), (965, 720), (985, 1240), (880, 1240)], '#6b4a2e', 3)
    for k, (cx, cy, r, col) in enumerate(((940, 520, 230, '#2f7332'), (800, 600, 150, '#3a8438'), (1040, 640, 150, '#3a8438'),
                                          (930, 430, 150, '#44923f'))):
        c.oval(cx + wind * (9 + 3 * k) * math.sin(1.5 * t + 1.3 * k), cy + wind * 4 * math.sin(2.1 * t + k), r, r * 0.86, col, 3)
    # the hut
    c.poly([(170, 800), (830, 800), (830, 1225), (170, 1225)], '#dcb97c', 3)
    c.poly([(170, 1150), (830, 1150), (830, 1225), (170, 1225)], '#b98f58', 0)
    c.poly([(170, 800), (830, 800), (830, 870), (170, 870)], '#b9955f', 0)          # shadow under the eave
    c.poly([(170, 800), (830, 800), (830, 1225), (170, 1225)], None, 3)
    c.poly([(432, 930), (566, 930), (566, 1225), (432, 1225)], '#6f4c2d', 3)
    for x in (476, 522):
        c.stroke([(x, 934), (x, 1222)], 2.2, '#4f351f')
    c.oval(548, 1085, 7, 7, '#d8a431', 2)
    c.poly([(640, 905), (750, 905), (750, 1000), (640, 1000)], mixc('#f3cf6a', '#fff6cf', flash), 3)
    c.stroke([(695, 905), (695, 1000)], 3)
    c.stroke([(640, 952), (750, 952)], 3)
    roof = [(80, 812), (150, 700), (480, 510), (850, 700), (920, 812), (880, 868), (500, 842), (120, 868)]
    c.blob(roof, '#c99b3d', 3, n=5)
    for k in range(17):
        x = 130 + k * 47
        yt = 520 + abs(x - 480) * 0.52
        c.stroke([(x + (480 - x) * 0.45, yt + 40), (x + (480 - x) * 0.2, (yt + 850) / 2 + 30), (x, 850)], 2.2, '#a67c2c')
    c.stroke([(120, 868), (500, 842), (880, 868)], 5, '#8f6a22')
    # fence, puddles
    for k in range(5):
        x = 20 + k * 62
        c.tube([(x, 1330), (x + 4, 1180)], 16, '#8a6238', 3)
    c.tube([(0, 1235), (290, 1225)], 10, '#8a6238', 3)
    for k, (px, py, rx) in enumerate(((250, 1620, 150), (820, 1500, 120), (600, 1800, 170))):
        c.oval(px, py, rx, rx * 0.2, '#8eb8d4', 2.5, '#6f9cba')
        u = (t * 1.1 + 0.37 * k) % 1.0
        c.oval(px + rx * 0.3 * math.sin(k * 2.1), py, rx * 0.55 * u, rx * 0.11 * u, None, 2, '#d9ecf8')
    c.flash(flash * 0.35)


def room_inside(c, t, flash=0.0, shelf=True, lantern_x=390.0, lit=True, swing=1.0):
    """Inside a village house: plastered wall, wooden beam, a window and an open door with the rain outside, a cot,
    a shelf with brass pots, a hanging lantern that sways on its wire (swing=0: still)."""
    c.stats['life'].update(('lantern', 'rain'))
    c.vgrad(0, 1300, '#e9c684', '#deb46c')
    c.poly([(0, 1060), (1080, 1060), (1080, 1300), (0, 1300)], '#c8975a', 0)
    c.stroke([(0, 1060), (1080, 1060)], 4, '#a87a45')
    c.poly([(0, 1300), (1080, 1300), (1080, 1920), (0, 1920)], '#9c8466', 0)
    for k in range(-4, 9):
        c.stroke([(540 + (k * 150 - 540) * 0.72 + 150, 1300), (k * 190 - 200, 1920)], 3, '#85704f')
    c.stroke([(0, 1300), (1080, 1300)], 5, '#6f5a3c')
    c.poly([(0, 0), (1080, 0), (1080, 96), (0, 96)], '#6b4a2e', 3)
    for x in (140, 420, 700, 980):
        c.poly([(x - 26, 96), (x + 26, 96), (x + 20, 150), (x - 20, 150)], '#5a3d25', 3)
    # the open door on the left: rain and dark sky outside
    sky = mixc('#5c6d84', '#eef3fb', flash)
    c.poly([(0, 520), (176, 520), (176, 1300), (0, 1300)], sky, 0)
    c.poly([(0, 1120), (176, 1090), (176, 1300), (0, 1300)], mixc('#557a4c', '#cfe3c8', flash), 0)
    rain(c, t, n=26, seed=11, wind=0.2, box=(-40, 520, 150, 1300), length=50)
    c.poly([(176, 500), (214, 500), (214, 1300), (176, 1300)], '#6b4a2e', 3)
    c.poly([(0, 484), (214, 484), (214, 522), (0, 522)], '#6b4a2e', 3)
    # the window: hills, rain, lightning; shutters open into the room
    c.poly([(610, 330), (930, 330), (930, 700), (610, 700)], sky, 0)
    c.blob([(610, 700), (610, 600), (700, 560), (800, 600), (880, 550), (930, 580), (930, 700)], mixc('#6f8f7a', '#dbe8dc', flash), 0)
    if flash > 0.35:
        bolt(c, 800, 340, 250, seed=7, width=5)
    rain(c, t, n=40, seed=12, wind=0.2, box=(560, 330, 900, 700), length=44)
    c.poly([(610, 330), (930, 330), (930, 700), (610, 700)], None, 4)
    for x0, x1 in ((592, 520), (948, 1020)):
        c.poly([(x0, 322), (x1, 352), (x1, 728), (x0, 708)], '#7a5636', 3)
        xm = (x0 + x1) / 2
        c.stroke([(xm, 338), (xm, 716)], 2.5, '#5a3d25')
    c.poly([(584, 306), (956, 306), (956, 334), (584, 334)], '#6b4a2e', 3)
    c.poly([(584, 696), (956, 696), (956, 730), (584, 730)], '#6b4a2e', 3)
    if shelf:                                        # shelf with brass pots
        c.poly([(250, 640), (520, 640), (520, 662), (250, 662)], '#7a5636', 3)
        for x, r in ((300, 38), (385, 46), (470, 34)):
            c.oval(x, 640 - r * 0.8, r, r * 0.8, '#d9a730', 3)
            c.oval(x, 640 - r * 1.5, r * 0.6, r * 0.2, '#b98a22', 3)
            c.oval(x - r * 0.35, 640 - r * 0.95, r * 0.16, r * 0.3, '#f3d77a', 0)
    # hanging lantern with a warm glow on the wall (lit=False: it has gone out)
    lx = lantern_x + swing * (11 * math.sin(1.25 * t) + 4 * math.sin(2.9 * t))
    g = 1 + 0.04 * math.sin(t * 7.0) + 0.02 * math.sin(t * 17.0)
    if lit:
        c.oval(lx, 330, 150 * g, 150 * g, '#f1d28f', 0)
        c.oval(lx, 330, 96 * g, 96 * g, '#f8e2a6', 0)
    c.stroke([(lantern_x, 96), ((lantern_x + lx) / 2, 180), (lx, 262)], 3, '#3a2c22')
    c.poly([(lx - 28, 262), (lx + 28, 262), (lx + 20, 284), (lx - 20, 284)], '#3a2c22', 3)
    c.blob([(lx - 22, 284), (lx + 22, 284), (lx + 34, 330), (lx + 20, 372), (lx - 20, 372), (lx - 34, 330)], '#ffe9a3' if lit else '#8d8573', 3)
    if lit:
        c.blob([(lx - 7, 362), (lx, 318 - 6 * math.sin(t * 9)), (lx + 7, 362)], '#f08a24', 0, n=4)
    c.poly([(lx - 26, 372), (lx + 26, 372), (lx + 32, 394), (lx - 32, 394)], '#3a2c22', 3)
    # the cot with a folded blanket
    for x in (640, 1050):
        c.tube([(x, 1250), (x, 1400)], 26, '#8a6238', 3)
    c.poly([(610, 1210), (1090, 1210), (1090, 1262), (610, 1262)], '#b98b4e', 3)
    for k in range(13):
        x = 622 + k * 36
        c.stroke([(x, 1214), (x + 20, 1258)], 2, '#8a6238')
    c.blob([(820, 1150), (1040, 1146), (1060, 1206), (812, 1210)], '#c9553c', 3, n=5)
    c.stroke([(826, 1178), (1050, 1174)], 3, '#8f3423')
    c.flash(flash * 0.3)


def umbrella(c, hx, hy, s, tilt=0.0, color='#26262e'):
    """A big black umbrella held at (hx, hy): shaft, hooked handle, canopy with ribs."""
    a = math.radians(tilt)
    ux, uy = math.sin(a), -math.cos(a)
    top = (hx + ux * 430 * s, hy + uy * 430 * s)
    c.stroke([(hx - ux * 60 * s, hy - uy * 60 * s), top], 7 * s, '#5a4634')
    c.stroke([(hx - ux * 60 * s, hy - uy * 60 * s), (hx - ux * 86 * s + 16 * s, hy - uy * 86 * s), (hx - ux * 70 * s + 34 * s, hy - uy * 70 * s)], 9 * s, '#7a2b22')
    nx, ny = -uy, ux
    R = 330 * s
    pts = []
    for k in range(13):
        th = math.pi * k / 12
        pts.append((top[0] - nx * R * math.cos(th) + ux * R * 0.62 * math.sin(th), top[1] - ny * R * math.cos(th) + uy * R * 0.62 * math.sin(th)))
    base = []
    for k in range(1, 12):                           # scalloped lower edge between the ribs
        dip = -20 * s * abs(math.sin(math.pi * k / 3.0))
        base.append((top[0] + nx * R * (1 - k / 6.0) + ux * dip, top[1] + ny * R * (1 - k / 6.0) + uy * dip))
    c.poly(pts + base, color, 3.5)
    tip = (top[0] + ux * R * 0.62, top[1] + uy * R * 0.62)
    for k in (-0.66, -0.33, 0.0, 0.33, 0.66):
        c.stroke([tip, (top[0] + nx * R * k, top[1] + ny * R * k)], 2, '#4a4a56')
    c.stroke([tip, (tip[0] + ux * 24 * s, tip[1] + uy * 24 * s)], 6 * s, '#5a4634')
    return top


# ======================================================================= people
HIP, SHO, NECK, HEADC = 430.0, 745.0, 792.0, 884.0
HS = 0.9                         # head size (1.0 = a big cartoon head)
UA, FA = 150.0, 140.0
STRIDE = 280.0                   # ground covered by one full walk cycle (two steps) of a figure at s = 1
LEG = 205.0                      # thigh = shin
TURN_MAX = 1.45                  # radians at turn = 1: a side view that still shows a little of the far cheek

# part ids for the outline pass: parts with the same id melt into one shape
(_LEGF, _LEGN, _SHINF, _SHINN, _SHOEF, _SHOEN, _TOEF, _TOEN, _SKIRT, _TORSO, _COLLAR, _STRAP, _NECK, _SCARF, _ARML, _ARMR, _SLVL,
 _SLVR, _CUFL, _CUFR, _HANDL, _HANDR, _EARF, _EARN, _HEAD, _HAIR, _TURBAN, _TAIL, _BUN, _CAP, _BAND, _VISOR) = range(10, 42)


def _phi(v):
    return 0.5 * (1.0 + math.erf(v / math.sqrt(2.0)))


class _Fig:
    """Paints one figure so that it reads as one body. Every part goes to the picture as a flat colour and to an
    id map; ink() then draws one even outline wherever two different ids (or the figure and the background)
    meet. Parts that share an id melt into each other (arm and hand, face and nose), and joint() removes the
    line where a limb leaves the body, so nothing looks stuck on."""

    def __init__(self, c):
        self.c = c
        ids = getattr(c, '_ids', None)
        if ids is None or ids.shape != c.im.shape[:2]:
            ids = c._ids = np.zeros(c.im.shape[:2], np.uint8)
        self.ids = ids
        self.reset()

    def reset(self):
        self.lo = np.array([1 << 30, 1 << 30], np.int64)
        self.hi = -self.lo
        self.joints = []

    def _q(self, pts, pad=0.0):
        q = self.c.P(pts)
        p = int(pad * self.c.z * SS) + 2
        self.lo = np.minimum(self.lo, (q.min(0) >> 4) - p)
        self.hi = np.maximum(self.hi, (q.max(0) >> 4) + p)
        return q

    def poly(self, pts, fill, gid):
        q = self._q(pts)
        cv2.fillPoly(self.c.im, [q], rgb(fill), cv2.LINE_AA, 4)
        cv2.fillPoly(self.ids, [q], int(gid), cv2.LINE_8, 4)

    def blob(self, pts, fill, gid, n=8):
        self.poly(catmull(pts, closed=True, n=n), fill, gid)

    def oval(self, cx, cy, rx, ry, fill, gid, rot=0.0):
        self.poly(ellipse(cx, cy, max(0.5, rx), max(0.5, ry), rot, n=36), fill, gid)

    def tube(self, pts, width, fill, gid, n=8):
        q = self._q(catmull(pts, n=n) if len(pts) > 2 else pts, width / 2)
        lw = self.c.lw(width)
        cv2.polylines(self.c.im, [q], False, rgb(fill), lw, cv2.LINE_AA, 4)
        cv2.polylines(self.ids, [q], False, int(gid), lw, cv2.LINE_8, 4)

    # ---- details that must stay inside their part (a shadow side, stubble, finger lines)
    def _box(self, q, pad):
        H, W = self.ids.shape
        x0, y0 = (q.min(0) >> 4) - pad
        x1, y1 = (q.max(0) >> 4) + pad + 1
        x0, y0, x1, y1 = max(0, int(x0)), max(0, int(y0)), min(W, int(x1)), min(H, int(y1))
        return (x0, y0, x1, y1) if x1 > x0 and y1 > y0 else None

    def dpoly(self, pts, fill, gid):
        q = self.c.P(pts)
        b = self._box(q, 2)
        if b is None:
            return
        x0, y0, x1, y1 = b
        m = np.zeros((y1 - y0, x1 - x0), np.uint8)
        cv2.fillPoly(m, [q - np.array([x0 << 4, y0 << 4], np.int32)], 255, cv2.LINE_8, 4)
        self.c.im[y0:y1, x0:x1][(m > 0) & (self.ids[y0:y1, x0:x1] == gid)] = rgb(fill)

    def dblob(self, pts, fill, gid, n=6):
        self.dpoly(catmull(pts, closed=True, n=n), fill, gid)

    def dstroke(self, pts, width, color, gid, n=6):
        q = self.c.P(catmull(pts, n=n) if len(pts) > 2 else pts)
        lw = self.c.lw(width)
        b = self._box(q, lw + 1)
        if b is None:
            return
        x0, y0, x1, y1 = b
        m = np.zeros((y1 - y0, x1 - x0), np.uint8)
        cv2.polylines(m, [q - np.array([x0 << 4, y0 << 4], np.int32)], False, 255, lw, cv2.LINE_8, 4)
        self.c.im[y0:y1, x0:x1][(m > 0) & (self.ids[y0:y1, x0:x1] == gid)] = rgb(color)

    def joint(self, p, r, a, b):
        """No outline between the parts a and b within r of the point p (where a limb leaves the body)."""
        q = self.c.P([p])[0] >> 4
        self.joints.append((int(q[0]), int(q[1]), max(2, int(r * self.c.z * SS)), int(a), int(b)))

    def ink(self, line=3.0, color=INK, only=None, keep=False):
        """Draw the outline of everything painted so far (only=[ids]: just around those parts)."""
        c = self.c
        H, W = self.ids.shape
        lw = max(2.0, line * c.z * SS)
        pad = int(lw) + 4
        x0, y0 = int(max(self.lo[0] - pad, 0)), int(max(self.lo[1] - pad, 0))
        x1, y1 = int(min(self.hi[0] + pad, W)), int(min(self.hi[1] + pad, H))
        if x1 > x0 and y1 > y0:
            ids = self.ids[y0:y1, x0:x1]
            k3 = np.ones((3, 3), np.uint8)
            b = cv2.dilate(ids, k3) != cv2.erode(ids, k3)
            if only is not None:
                b &= cv2.dilate(np.isin(ids, only).astype(np.uint8), k3) > 0
            for jx, jy, r, ga, gb in self.joints:
                u0, v0 = max(jx - r - x0, 0), max(jy - r - y0, 0)
                u1, v1 = min(jx + r + 1 - x0, x1 - x0), min(jy + r + 1 - y0, y1 - y0)
                if u1 <= u0 or v1 <= v0:
                    continue
                sub = ids[v0:v1, u0:u1]
                na = cv2.dilate((sub == ga).astype(np.uint8), k3) > 0
                nb = cv2.dilate((sub == gb).astype(np.uint8), k3) > 0
                yy, xx = np.ogrid[v0:v1, u0:u1]
                disc = (xx - (jx - x0)) ** 2 + (yy - (jy - y0)) ** 2 <= r * r
                b[v0:v1, u0:u1] &= ~(na & nb & disc)
            # widen the 2 px seam to the line width: blur, then a steep threshold (even width, round ends, soft edge)
            sg = 0.4 * lw
            v = cv2.GaussianBlur(b.astype(np.uint8) * 255, (0, 0), sg)
            val = lambda d: 255.0 * (_phi((d + 1) / sg) - _phi((d - 1) / sg))
            thr, slope = val(lw / 2), max(1.0, val(lw / 2 - 0.5) - val(lw / 2 + 0.5))
            m = v > max(1.0, thr - slope / 2)
            if m.any():
                al = np.clip((v[m].astype(np.float32) - thr) / slope + 0.5, 0.0, 1.0)[:, None]
                roi = c.im[y0:y1, x0:x1]
                roi[m] = (roi[m] * (1 - al) + np.array(rgb(color), np.float32) * al).astype(np.uint8)
        if not keep:
            self.done()

    def done(self):
        """Clear the id map for the next figure."""
        H, W = self.ids.shape
        x0, y0 = int(max(self.lo[0] - 8, 0)), int(max(self.lo[1] - 8, 0))
        x1, y1 = int(min(self.hi[0] + 8, W)), int(min(self.hi[1] + 8, H))
        if x1 > x0 and y1 > y0:
            self.ids[y0:y1, x0:x1] = 0
        self.reset()


class Villager:
    """A person in the flat style. Looks are set once; draw() takes the pose.

    Where he stands and faces: x, y (the feet), s (size), turn (-1 .. 1: 0 = towards us, +0.6 = three-quarter
    view to the right, +1 = side view to the right, negative = to the left), headturn (the head alone, added to
    turn: a listener looks at the speaker), back=True (seen from behind, walking away), flip (mirrors him).
    Walking: walk = the walk phase (one full cycle = two steps = toon.STRIDE * s of ground; toon.Walker works it out
    from the path, so the feet never slide), pace (0 .. 1: how big the steps are; 0 = standing). The knees bend,
    the feet roll, the arms swing against the legs, the body rises and falls. step (-1 .. 1) still lifts the feet
    in turn on the spot.
    Acting: lean (deg), bob (units), head (tilt deg), look (-1 .. 1), blink (0 .. 1), mouth (0 .. 1 open), brow (-1
    angry .. +1 worried), smile (-1 .. 1), la1/la2 and ra1/ra2 (left / right arm on screen: upper-arm angle from
    hanging down, then the elbow bend, degrees; positive swings away from the body and up, a negative bend brings
    the hand in front of the chest), lf / rf (deg: the arm lifted forward, to where he faces: pointing ahead in a
    turned view), hold = 'umbrella' in the right hand, wet (drops running off the head), hollow (0 .. 1: the eyes
    turn into black hollows, for a ghost).
    Looks: lower_kind 'dhoti' | 'pants' | 'saree', hair_style 'short' | 'bun' | 'quiff', glasses, straps (colour of a
    backpack's straps), face 'round' | 'long', eye (eye size, 1 = big cartoon eyes), stubble, collar (colour of a
    jacket collar), belly (0 .. 1: a round, stout tummy), cap (colour of a peaked guard cap), headsize (1 = usual; about 1.3 for a
    child). Mix these so two
    people never look like the same doll.
    draw() returns where the head, top of the head, hands, mouth and feet ended up (for props, drips and light)."""

    def __init__(self, skin='#c98d5f', kurta='#2f7fc1', lower='#f4f0e6', hair='#1c1512', turban=None, moustache=None,
                 scarf=None, old=False, sleeves='half', lower_kind='dhoti', hair_style='short', glasses=False, straps=None,
                 face='round', eye=1.0, stubble=False, collar=None, belly=0.0, cap=None, headsize=1.0):
        self.belly = belly
        self.headsize = headsize                     # 1 = the usual head; a child gets a bigger one (about 1.3) on a smaller body
        self.cap = cap                               # colour of a peaked guard / watchman cap (None = no cap)
        self.hair_style, self.glasses, self.straps = hair_style, glasses, straps
        self.face, self.eye, self.stubble, self.collar = face, eye, stubble, collar
        self.skin, self.kurta, self.lower, self.hair = skin, kurta, lower, hair
        self.turban, self.moustache, self.scarf, self.old = turban, moustache, scarf, old
        self.sleeves, self.lower_kind = sleeves, lower_kind
        self.skin_sh = mixc(skin, '#5a3320', 0.28)
        self.kurta_sh = mixc(kurta, '#1a1420', 0.25)

    def draw(self, c, x, y, s=1.0, flip=False, lean=0.0, bob=0.0, head=0.0, look=0.0, blink=0.0, mouth=0.0, brow=0.0,
             smile=0.2, la1=8.0, la2=6.0, ra1=8.0, ra2=6.0, hold=None, wet=0.0, step=0.0, hollow=0.0, t=0.0,
             turn=0.0, walk=None, pace=1.0, back=False, headturn=0.0, lf=0.0, rf=0.0, swing=1.0):
        f = -1.0 if flip else 1.0
        c.stats['people'] += 1
        c.stats['size'] = max(c.stats['size'], s * c.z)        # how big he is on screen: 1 = full figure, 1.5 = a close-up
        c.stats['cast'].append([round(x, 1), round(s, 3), 0.0 if back else round(f * max(-1.0, min(1.0, turn + headturn)), 3),
                                round(mouth, 2)])              # where he stands, his size, which way he faces, is he speaking
        pace = min(1.0, max(0.0, pace))
        th = 0.0 if back else max(-1.0, min(1.0, turn)) * TURN_MAX
        thh = max(-1.0, min(1.0, (0.0 if back else turn) + headturn)) * TURN_MAX
        cs, sn, csh, snh = math.cos(th), math.sin(th), math.cos(thh), math.sin(thh)
        wx = math.sqrt(cs * cs + 0.36 * sn * sn)      # the body is less deep than it is wide
        zs = -1.0 if back else 1.0                    # seen from behind, "forward" is away from us
        bw = self.belly
        A = wbob = sway = 0.0
        if walk is not None:
            A = STRIDE / 4 * pace
            wbob = pace * (-12.0 + 10.0 * (0.5 - 0.5 * math.cos(4 * math.pi * walk)))    # lowest with the feet apart
            sway = -5.0 * pace * math.sin(2 * math.pi * walk) * cs                         # over the standing leg
            lean = lean + 3.0 * sn * pace
        bobt = bob + wbob
        la, ha = math.radians(lean), math.radians(head)
        cl, sl, ch, sh = math.cos(la), math.sin(la), math.cos(ha), math.sin(ha)
        hoff = 14.0 * sn

        def G(px, py):                               # legs and feet: on the ground
            return (x + f * px * s, y + py * s)

        def U(px, py):                               # upper body: leans about the hips, rides the bob
            dx, dy = px + sway, py + HIP
            return (x + f * (dx * cl - dy * sl) * s, y + (dx * sl + dy * cl - HIP - bobt) * s)

        hsz = HS * self.headsize

        def Hd(px, py):                              # head: tilts about the neck
            dx, dy = px * hsz, py * hsz - (HEADC - NECK) * self.headsize
            return U(dx * ch - dy * sh + hoff, dx * sh + dy * ch - NECK)

        def M(F, pts):
            return [F(px, py) for px, py in pts]

        def P3(X, Y, Z):                             # body space (X sideways, Y height, Z forward) -> the figure's plane
            return (X * cs + Z * sn, Y + 0.10 * Z * cs * zs)

        def depth(X, Z):                             # how near to us a point of the body is
            return (Z * cs - X * sn) * zs

        w = lambda v: v * s
        fig = _Fig(c)
        # ------------------------------------------------------------------ legs (hip, knee, ankle: the knee bends)
        legs = {}
        for g in (-1, 1):
            lift = max(0.0, g * step) * 46.0
            Z = pitch = 0.0
            if walk is not None:
                p = (walk + (0.0 if g < 0 else 0.5)) % 1.0
                if p < 0.5:                           # on the ground, the body passes over it
                    u = p / 0.5
                    Z = A * (1 - 2 * u)
                    pitch = 14 * max(0.0, 1 - u / 0.22) - 22 * max(0.0, (u - 0.72) / 0.28)
                else:                                 # in the air, swinging forward
                    u = (p - 0.5) / 0.5
                    Z = A * (2 * u * u * (3 - 2 * u) - 1)
                    lift += 46 * pace * math.sin(math.pi * u) ** 0.9
                    pitch = -22 * (1 - u) + 14 * u
                pitch *= pace
            Hj = np.array([g * 50.0 + sway, -(428.0 + bobt), 0.0])
            An = np.array([g * 52.0, -24.0 - lift, Z])
            d = An - Hj
            dn = float(np.linalg.norm(d))
            dv = d / dn
            dist = min(dn, 2 * LEG - 1.0)
            An = Hj + dv * dist
            kd = np.array([g * 0.32, 0.0, 1.0])       # the knee bends forward and a little outward
            kd = kd - dv * float(kd @ dv)
            kd /= np.linalg.norm(kd)
            K = Hj + dv * dist / 2 + kd * math.sqrt(max(0.0, LEG * LEG - dist * dist / 4))
            legs[g] = dict(h=np.array(P3(*Hj)), k=np.array(P3(*K)), a=np.array(P3(*An)), pitch=pitch,
                           z=depth(An[0], An[2]) + 0.5 * depth(K[0], K[2]))
        order = sorted((-1, 1), key=lambda g: legs[g]['z'])
        side = abs(sn)
        dr = 1.0 if sn >= 0 else -1.0
        feet = {}

        def foot(g, near, sandal):
            L_ = legs[g]
            ax, ay = L_['a']
            def lr(sgn, a_, b_, c_, d_):              # heel-top, toe-top, toe-bottom, heel-bottom -> left to right on screen
                q = [(sgn * a_[0], a_[1]), (sgn * b_[0], b_[1]), (sgn * c_[0], c_[1]), (sgn * d_[0], d_[1])]
                return q if sgn > 0 else [q[1], q[0], q[3], q[2]]
            fr = lr(g, (-30, -18), (54, -18), (66, 0), (-34, 2))
            if back:
                fr = lr(g, (-36, -22), (38, -22), (44, 0), (-40, 2))
            sd = lr(dr, (-36, -27), (44, -21), (88, 0), (-42, 2))
            tf = lr(g, (-16, -34), (20, -36), (34, -12), (-20, -10))
            ts = lr(dr, (-22, -36), (22, -34), (50, -13), (-26, -11))
            r = -math.radians(L_['pitch']) * side * dr
            cr, sr = math.cos(r), math.sin(r)

            def shape(a_, b_):
                pts = [((1 - side) * p[0] + side * q[0], (1 - side) * p[1] + side * q[1]) for p, q in zip(a_, b_)]
                return [(px * cr - (py + 12) * sr, px * sr + (py + 12) * cr - 12) for px, py in pts]
            sole = shape(fr, sd)
            dy = -max(0.0, max(py for _, py in sole) - 2.0)
            base = (ax, ay + 24.0 + dy)
            fig.blob([G(base[0] + px, base[1] + py) for px, py in sole], '#5a3a22', _SHOEN if near else _SHOEF, n=4)
            if sandal:
                fig.blob([G(base[0] + px, base[1] + py) for px, py in shape(tf, ts)], self.skin, _TOEN if near else _TOEF, n=4)
            feet[g] = G(ax, ay + 24.0)

        if self.lower_kind == 'saree':
            hs = 9.0 * pace * math.sin(2 * math.pi * walk) if walk is not None else 0.0
            for i, g in enumerate(order):
                ax = legs[g]['a'][0] * 0.55
                lf_ = max(0.0, -24.0 - legs[g]['a'][1]) * 0.4
                fig.blob(M(G, [(ax - 30, -20 - lf_), (ax + 30 + 26 * sn, -22 - lf_), (ax + 40 + 34 * sn, -lf_), (ax - 34, 2 - lf_)]),
                         self.skin, _TOEN if i else _TOEF, n=4)
                feet[g] = G(ax, 0)
            sk = [(-112, -452), (112, -452), (124, -240), (142, -24), (60, -12), (0, -20), (-60, -12), (-142, -24), (-124, -240)]
            low = lambda Y: max(0.0, (Y + 300) / 280.0)
            SKp = lambda X, Y: (X * wx + sn * 8 + hs * low(Y) * (1.0 if side > 0.2 else 0.5), Y)
            fig.blob([U(*SKp(*p)) for p in sk[:2]] + [G(*SKp(*p)) for p in sk[2:]], self.lower, _SKIRT, n=5)
            for px in (-84, -50, -16, 18, 52, 86):
                fig.dstroke([G(*SKp(px * 0.7, -430)), G(*SKp(px * 0.9, -220)), G(*SKp(px * 1.15, -22))], 2.2, mixc(self.lower, '#4a4654', 0.4), _SKIRT)
            fig.dstroke([G(*SKp(-138, -48)), G(*SKp(0, -42)), G(*SKp(138, -48))], 3, mixc(self.lower, '#4a4654', 0.55), _SKIRT)
        else:
            for i, g in enumerate(order):
                L_ = legs[g]
                hp, kn, an = L_['h'], L_['k'], L_['a']
                near = i == 1
                if self.lower_kind == 'pants':
                    sh_ = (an - kn) / (np.linalg.norm(an - kn) + 1e-6)
                    fig.tube(M(G, [tuple(hp), tuple(kn), tuple(an - sh_ * 30)]), w(74), self.lower, _LEGN if near else _LEGF)
                    foot(g, near, False)
                else:
                    fig.tube(M(G, [tuple(kn + (hp - kn) * 0.2), tuple(kn + (an - kn) * 0.5), tuple(an + (an - kn) * 0.04)]), w(40),
                             self.skin, _SHINN if near else _SHINF)
                    foot(g, near, True)
                    end = kn + (an - kn) * 0.16
                    gid = _LEGN if near else _LEGF
                    fig.tube(M(G, [tuple(hp), tuple(kn + (hp - kn) * 0.45), tuple(end)]), w(106), self.lower, gid)
                    ax_ = end - hp
                    nrm = np.array([-ax_[1], ax_[0]]) / (np.linalg.norm(ax_) + 1e-6)
                    for o in (-24, 22):
                        fig.dstroke(M(G, [tuple(hp + ax_ * 0.25 + nrm * o), tuple(hp + ax_ * 0.62 + nrm * o * 1.1), tuple(end + nrm * o * 0.9)]),
                                    2.2, mixc(self.lower, '#6b6257', 0.45), gid)
        # ------------------------------------------------------------------ arms (worked out first, drawn by depth)
        SX = 110.0 + 18 * bw
        arms = {}
        for g, a1, a2, fw_ in ((-1, la1, la2, lf), (1, ra1, ra2, rf)):
            sw, fl = math.radians(fw_), 0.0
            if walk is not None and not (hold and g == 1):
                rest = max(0.0, 1 - (abs(a1 - 8) + abs(a2 - 6)) / 50.0)       # an arm that is acting does not swing
                k = 19.0 * pace * swing * rest
                sw += math.radians(k) * math.cos(2 * math.pi * walk) * (-1.0 if g < 0 else 1.0)
                fl = math.radians(12.0 * pace * rest + 0.55 * k * max(0.0, math.cos(2 * math.pi * walk) * (-1.0 if g < 0 else 1.0)))
            r1, r2 = math.radians(a1), math.radians(a1 + a2)
            d1 = np.array([g * math.sin(r1), math.cos(r1) * math.cos(sw), math.cos(r1) * math.sin(sw)])
            d2 = np.array([g * math.sin(r2), math.cos(r2) * math.cos(sw + fl), math.cos(r2) * math.sin(sw + fl)])
            S3 = np.array([g * SX, -SHO, 0.0])
            E3 = S3 + UA * d1
            W3 = E3 + FA * d2
            pj = lambda v: np.array([v[0] * cs + v[2] * sn * zs + 10.0 * sn, v[1]])
            S, E, Wr = pj(S3), pj(E3), pj(W3)
            d = pj(d2) - np.array([10.0 * sn, 0.0])
            dl = float(np.linalg.norm(d))
            d = d / dl if dl > 0.15 else np.array([0.0, 1.0])
            arms[g] = dict(S=S, E=E, W=Wr, d=d, z=depth(S3[0] + 0.5 * (W3[0] - S3[0]), 0.5 * W3[2]), zs=depth(S3[0], 0.0))
        full = self.sleeves == 'full'
        hand, fingers = {}, []

        def arm(g, joint=True):
            a = arms[g]
            S, E, Wr, d = a['S'], a['E'], a['W'], a['d']
            gA, gS, gC, gH = (_ARML, _SLVL, _CUFL, _HANDL) if g < 0 else (_ARMR, _SLVR, _CUFR, _HANDR)
            pts = M(U, [tuple(S), tuple(E), tuple(Wr)])
            if full:
                fig.tube(pts, w(52), self.kurta, gA)
                fig.tube(M(U, [tuple(Wr - (Wr - E) * 0.1), tuple(Wr)]), w(56), self.kurta_sh, gC)
            else:
                fig.tube(pts, w(46), self.skin, gA)
                gH = gA                                # bare arm and hand are one piece of skin
            Hc = Wr + d * 26
            rot = math.atan2(d[1], d[0] * f) + math.pi / 2
            n2 = np.array([-d[1], d[0]]) * (-g)
            fig.oval(*U(*(Wr + d * 14 + n2 * 24)), w(10), w(15), self.skin, gH, rot=rot - 0.5 * g * f)
            fig.oval(*U(*Hc), w(27), w(31), self.skin, gH, rot=rot)
            if not full:
                fig.tube(M(U, [tuple(S), tuple(S + (E - S) * 0.6)]), w(58), self.kurta, gS)
            if joint:
                fig.joint(U(*S), 46.0 * s, gA if full else gS, _TORSO)
                if not full:
                    fig.joint(U(*S), 46.0 * s, gA, _TORSO)
            for k in (-1, 0, 1):
                fingers.append((M(U, [tuple(Hc + d * 8 + n2 * 9 * k), tuple(Hc + d * 28 + n2 * 9 * k)]), gH))
            hand[g] = U(*Hc)
            return [gA, gS, gC, gH]

        behind = [g for g in (-1, 1) if side > 0.22 and arms[g]['zs'] < 0]
        for g in behind:
            arm(g, joint=False)
        # ------------------------------------------------------------------ kurta
        bell = lambda Y: math.exp(-((Y + 500.0) / 150.0) ** 2)

        def Tb(X, Y, bx=0.0):                         # the outline of the body as it turns (bx: how far the belly adds here)
            k_ = (1 + 0.45 * side) if X * sn > 0 else (1 - side)
            return U((X + (bx * k_ if X else 0.0)) * wx + sn * 10.0, Y)

        def tx(X, Y=-600.0):                          # where a point of the chest lands as the body turns
            return X * cs + (70.0 + 44.0 * bw * bell(Y)) * math.sqrt(max(0.0, 1 - (X / 132.0) ** 2)) * sn

        def Tf(X, Y):
            return U(tx(X, Y), Y)

        body = [(-112, -770, -14), (-60, -800, 0), (60, -800, 0), (112, -770, 14), (124, -640, 40), (118, -500, 78), (136, -352, 50),
                (0, -338 + 10 * bw, 0), (-136, -352, -50), (-118, -500, -78), (-124, -640, -40)]
        fig.blob([Tb(X, Y, e * bw) for X, Y, e in body], self.kurta, _TORSO, n=5)
        fig.dblob([U(-260, -790), U(-70 * wx + sn * 10, -770), U(-64 * wx + sn * 10, -520), U(-76 * wx + sn * 10, -352), U(-260, -340)],
                  self.kurta_sh, _TORSO, n=5)
        if not back:
            fig.dstroke([Tf(0, -786), Tf(0, -600)], 2.5, self.kurta_sh, _TORSO)
            for py in (-740, -690, -640):
                bx, by = Tf(8, py)
                if side < 0.93:
                    c.oval(bx, by, w(5 * max(0.4, cs)), w(5), mixc(self.kurta, '#ffffff', 0.6), 1.5)
        fig.dstroke([Tb(96, -420), Tb(100, -352)], 2.2, self.kurta_sh, _TORSO)
        if self.collar:
            if back:
                fig.blob(M(U, [(-84, -800), (0, -812), (84, -800), (88, -752), (0, -740), (-88, -752)]), self.collar, _COLLAR, n=4)
            else:
                for g in (-1, 1):
                    fig.blob([Tf(g * 6, -770), Tf(g * 64, -806), Tf(g * 84, -760), Tf(g * 40, -700)], self.collar, _COLLAR, n=4)
                fig.dstroke([Tf(0, -760), Tf(0, -360)], 4, self.collar, _TORSO)
        if self.straps:
            for g in (-1, 1):
                if back or depth(g * 84, 60) > -40:
                    fig.tube([Tf(g * 70, -792), Tf(g * 84, -640), Tf(g * 110, -520)], w(20), self.straps, _STRAP)
        # ------------------------------------------------------------------ neck, scarf
        fig.tube([Hd(0, 62), U(hoff * 0.6, -772)], w(58), self.skin, _NECK)
        if not back:
            fig.blob([Tf(-30, -790), Tf(0, -770), Tf(30, -790), Tf(16, -752), Tf(-16, -752)], self.skin, _NECK, n=4)
        if self.scarf:
            if back:
                fig.blob(M(U, [(-78, -806), (0, -796), (78, -806), (86, -762), (0, -748), (-86, -762)]), self.scarf, _SCARF, n=4)
            else:
                fig.blob([Tf(*p) for p in [(-70, -800), (0, -772), (70, -800), (92, -770), (60, -730), (0, -742), (-52, -700), (-70, -520),
                                           (-112, -520), (-104, -720), (-96, -776)]], self.scarf, _SCARF, n=5)
                for py in (-560, -620, -680):
                    fig.dstroke([Tf(-108, py), Tf(-70, py + 4)], 3, mixc(self.scarf, '#ffffff', 0.7), _SCARF)
        # ------------------------------------------------------------------ head
        nk = abs(snh)
        RH, BF = 96.0, 66.0 + 22.0 * nk ** 3
        a_lim = math.atan2(RH * csh, BF * nk + 1e-9)  # past this angle a point of the face is behind the edge of the head

        def fx(X):                                    # where a point of the face lands as the head turns
            a_ = math.asin(max(-1.0, min(1.0, X / RH)))
            a_ = min(a_, a_lim) if snh > 0 else max(a_, -a_lim)
            return RH * math.sin(a_) * csh + BF * math.cos(a_) * snh

        def fw(X):                                    # and how much narrower it looks there
            return csh - snh * BF * X / (RH * RH * math.sqrt(max(0.05, 1 - (X / RH) ** 2)))

        def Fc(X, Y):
            return Hd(fx(X), Y)

        def Fo(X, Y):                                 # the outline of the head: the jaw swings to the facing side, the skull back
            j = min(1.0, max(0.0, (Y + 20.0) / 134.0))
            return Hd(X + snh * (26.0 * j * j - 9.0 * (1 - j)), Y)

        def sidek(sd):                                # (how far this side of the head has gone to the back, come to the front)
            v = sd * snh
            return max(0.0, -v), max(0.0, v)

        hc = '#e9e6df' if self.old else self.hair
        ear_x = {g: g * 90.0 * csh - 6.0 * snh for g in (-1, 1)}
        ear_near = {g: (-g * snh) > 0.12 for g in (-1, 1)}

        def ear(g, gid):
            ex = ear_x[g]
            fig.oval(*Hd(ex, 6), w(17 + 5 * abs(snh)), w(27), self.skin, gid)
            c_ = Hd(ex, 8)
            fig.dpoly(ellipse(c_[0], c_[1], w(8), w(15), 0.0, n=20), self.skin_sh, gid)

        for g in (-1, 1):
            if not ear_near[g]:
                ear(g, _EARF)
        face = [(0, -108), (62, -100), (90, -50), (92, 10), (80, 62), (48, 100), (0, 114), (-48, 100), (-80, 62), (-92, 10), (-90, -50),
                (-62, -100)]
        if self.face == 'long':
            face = [(0, -112), (56, -104), (82, -54), (82, 14), (70, 72), (42, 118), (0, 134), (-42, 118), (-70, 72), (-82, 14), (-82, -54),
                    (-56, -104)]
        fig.blob([Fo(*p) for p in face], self.skin, _HEAD, n=6)
        if nk > 0.15 and not back:                    # the nose: part of the face, it shows once the head has turned
            n0, d_ = fx(0), (1.0 if snh > 0 else -1.0)
            fig.blob(M(Hd, [(n0 - d_ * 16, -2), (n0 + d_ * (6 + 26 * nk), 28), (n0 + d_ * (2 + 14 * nk), 44), (n0 - d_ * 16, 48)]), self.skin, _HEAD, n=4)
        if not back:
            if self.stubble:
                fig.dblob([Fc(*p) for p in [(-74, 40), (-58, 98), (0, 128), (58, 98), (74, 40), (48, 72), (0, 62), (-48, 72)]],
                          mixc(self.skin, '#2a2226', 0.3), _HEAD, n=5)
            fig.dblob([Hd(-200, -60), Fo(-70, -10), Fo(-66, 50), Fo(-40, 96), Hd(-40, 150), Hd(-200, 150)], self.skin_sh, _HEAD, n=5)
            if self.old:
                for py in (-74, -60):
                    fig.dstroke([Fc(-34, py + 3), Fc(0, py), Fc(34, py + 3)], 2, self.skin_sh, _HEAD)
                for g in (-1, 1):
                    fig.dstroke([Fc(g * 56, 22), Fc(g * 64, 44), Fc(g * 56, 66)], 2, self.skin_sh, _HEAD)

        def hair_shape(outer, fringe):
            """Hair as the head turns: `outer` runs over the skull from the left ear to the right ear, `fringe` back
            along the forehead. The side that turns away grows down to the nape, the facing side clears the cheek."""
            (bl, fl_), (br, fr_) = sidek(-1), sidek(1)
            ql, qr = min(1.0, max(0.0, (bl - 0.3) / 0.5)), min(1.0, max(0.0, (br - 0.3) / 0.5))
            pts = []
            if ql > 0:
                pts += [(-(86 - 40 * ql), -18 + 108 * ql), (-(96 + 2 * ql), -18 + 62 * ql)]
            m = len(outer)
            for i, (X, Y) in enumerate(outer):
                u = i / (m - 1)
                e0, e1 = max(0.0, 1 - u * 3), max(0.0, u * 3 - 2)          # weight of the left / right end
                X2 = X - 10 * snh * (1 - e0) * (1 - e1) + 12 * fl_ * e0 - 12 * fr_ * e1
                Y2 = Y - 60 * (fl_ * e0 + fr_ * e1)
                pts.append((X2, Y2))
            if qr > 0:
                pts += [(96 + 2 * qr, -18 + 62 * qr), (86 - 40 * qr, -18 + 108 * qr)]
            if br > 0.05:
                xe = min(ear_x[1], 78.0)
                pts += [(xe - 20, -8), (xe - 22, -44)]
            lim_r, lim_l = outer[-1][0] - 12 * fr_ - 8, outer[0][0] + 12 * fl_ + 8
            for X, Y in fringe:
                if (X > 60 and br > 0.05) or (X < -60 and bl > 0.05):
                    continue
                pts.append((min(lim_r, max(lim_l, fx(X))), Y - 26 * (fr_ if X > 60 else fl_ if X < -60 else 0.0)))
            if bl > 0.05:
                xe = max(ear_x[-1], -78.0)
                pts += [(xe + 22, -44), (xe + 20, -8)]
            return M(Hd, pts)

        if back:
            fig.blob(M(Hd, [(-98, 30), (-102, -76), (-60, -130), (0, -144), (60, -130), (102, -76), (98, 30), (62, 76), (0, 92), (-62, 76)]),
                     hc, _HAIR, n=6)
            if self.hair_style == 'bun' and not self.turban:
                fig.oval(*Hd(0, -96), w(46), w(40), hc, _BUN)
        elif self.turban or self.cap:
            fig.blob(hair_shape([(-96, -20), (-98, -84), (-56, -122), (0, -128), (56, -122), (98, -84), (96, -20)],
                                [(84, -30), (60, -62), (0, -72), (-60, -62), (-84, -30)]), hc, _HAIR, n=6)
        elif self.hair_style == 'bun':
            fig.oval(*Hd(10 * csh - 74 * snh, -150 + 46 * nk), w(44), w(36), hc, _BUN)
            fig.blob(hair_shape([(-98, 0), (-100, -76), (-60, -128), (0, -140), (60, -128), (100, -76), (98, 0)],
                                [(84, -44), (50, -84), (0, -108), (-50, -84), (-84, -44)]), hc, _HAIR, n=6)
            fig.dstroke([Fc(0, -138), Fc(0, -106)], 2.5, mixc(hc, '#3a3a44', 0.5), _HAIR)
            for g in (-1, 1):
                fig.dstroke([Fc(g * 10, -128), Fc(g * 52, -104), Fc(g * 80, -58)], 2, mixc(hc, '#3a3a44', 0.4), _HAIR)
        else:
            fig.blob(hair_shape([(-96, -20), (-98, -84), (-56, -132), (10, -142), (72, -120), (100, -64), (96, -16)],
                                [(82, -56), (48, -84), (-6, -76), (-52, -86), (-82, -58)]), hc, _HAIR, n=6)
            fig.dstroke([Hd(-40 - 9 * snh, -128), Hd(-10 - 6 * snh, -100), Fc(28, -86)], 2.5, mixc(hc, '#ffffff', 0.25), _HAIR)
            if self.hair_style == 'quiff':           # a tall swept-up front (the influencer's hair)
                q0 = 30.0 * snh
                fig.blob(M(Hd, [(-78 + q0, -112), (-60 + q0, -176), (-6 + q0, -214), (62 + q0, -206), (104 + q0, -168), (84 + q0, -118),
                                (20 + q0, -128)]), hc, _HAIR, n=6)
                fig.dstroke(M(Hd, [(-40 + q0, -150), (10 + q0, -190), (70 + q0, -184)]), 3, mixc(hc, '#ffffff', 0.3), _HAIR)
        if self.turban:
            tsh = -9.0 * snh
            low = [(56, -70), (0, -78), (-56, -70)] if not back else [(60, -52), (0, -44), (-60, -52)]
            tb = [(-106, -44), (-120 + tsh, -104), (-80 + tsh, -164), (tsh, -186), (80 + tsh, -164), (120 + tsh, -104), (106, -44)]
            fig.blob(M(Hd, tb) + [Fc(*p) if not back else Hd(*p) for p in low], self.turban, _TURBAN, n=6)
            dk = mixc(self.turban, '#200808', 0.35)
            for pts in ([(-104, -70), (-40, -130), (40, -150), (96, -124)], [(-80, -150), (-10, -110), (70, -84)],
                        [(-112, -100), (-50, -86), (10, -60)], [(30, -176), (80, -130), (104, -76)]):
                fig.dstroke([Hd(px * (1 - 0.12 * nk) + tsh + 14 * snh, py) for px, py in pts], 3, dk, _TURBAN)
            tx_ = 104.0 * csh * (-1.0 if back else 1.0)
            fig.blob(M(Hd, [(tx_ - 20, -150), (tx_ + 18, -176), (tx_ + 30, -132), (tx_, -112)]), self.turban, _TAIL, n=4)
        if self.cap:                                  # peaked guard cap: crown, dark band, a badge, the visor
            cd = mixc(self.cap, '#0a0a14', 0.35)
            csh_ = -8.0 * snh
            fig.blob(M(Hd, [(-98, -76), (-118 + csh_, -136), (-80 + csh_, -184), (csh_, -198), (80 + csh_, -184), (118 + csh_, -136), (98, -76)]),
                     self.cap, _CAP, n=6)
            fig.poly(M(Hd, [(-100, -100), (100, -100), (98, -70), (-98, -70)]), cd, _BAND)
            if not back:
                vs, vw = 62.0 * snh, 1 - 0.3 * nk
                fig.blob(M(Hd, [(-104 * vw + vs, -72), (vs, -84), (104 * vw + vs, -72), (92 * vw + vs, -52), (vs, -58), (-92 * vw + vs, -52)]),
                         '#15151c', _VISOR, n=4)
        for g in (-1, 1):
            if ear_near[g] and not back:
                ear(g, _EARN)
        # ---- the outline of everything so far, then the face on top of it
        fig.ink(keep=True)
        my = 76
        if self.cap and not back and nk < 0.9:
            b_ = Fc(0, -134)
            c.oval(b_[0], b_[1], w(17 * max(0.35, csh)), w(19), '#e0b844', 2.5)
        if not back:
            bc = '#d9d6cf' if self.old else self.hair
            for g in (-1, 1):
                ex, ey = g * 38, -10
                k = fw(ex)
                if k < 0.3:
                    continue
                k = max(k, 0.5)
                op = max(0.0, 1 - blink)
                if hollow > 0.5:
                    c.oval(*Fc(ex, ey), w(23 * k), w(27), '#0d0a0e', 3)
                    c.oval(*Fc(ex, ey + 2), w(4.5 * (hollow - 0.5) * 2), w(4.5 * (hollow - 0.5) * 2), '#e9eef7', 0)
                    continue
                es = self.eye
                if op < 0.2:
                    c.stroke([Fc(ex - 20 * es, ey), Fc(ex, ey + 6 * es), Fc(ex + 20 * es, ey)], 3.5)
                else:
                    cx_, cy_ = Fc(ex, ey)
                    lk = look + 0.9 * snh * (1 - 0.5 * abs(look))          # a turned head looks where it faces
                    c.oval(cx_, cy_, w(21 * es * k), w(24 * op * es), '#fffdf6', 3)
                    px_ = f * lk * 8 * es * k * s
                    c.oval(cx_ + px_, cy_ + 2 * s, w(10.5 * es * min(1.0, k + 0.12)), w(min(12, 24 * op - 2) * es), '#2a1a12', 0)
                    c.oval(cx_ + px_ - 3 * s, cy_ - 3 * s, w(3.4 * es), w(3.4 * es), '#ffffff', 0)
                c.tube([Fc(g * 16, -46 - 13 * brow), Fc(g * 40, -52 - 3 * abs(brow)), Fc(g * 62, -44 + 7 * brow)], w(8), bc, 0)
            nd = 1.0 if snh > 0.1 else -1.0
            n0 = fx(0)
            c.stroke(M(Hd, [(n0 + nd * 3, 6), (n0 + nd * (13 + 12 * nk), 34), (n0 - nd * 5, 40)]), 3, self.skin_sh)
            if self.glasses:
                for g in (-1, 1):
                    if fw(g * 38) >= 0.3:
                        c.oval(*Fc(g * 38, -8), w(31 * fw(g * 38)), w(31), None, 4, '#2a2024')
                c.stroke([Fc(-8, -10), Fc(8, -10)], 4)
            # mouth (and moustache over it)
            mk = max(0.3, csh)
            if mouth < 0.1:
                fig.dstroke([Fc(-26, my - 9 * smile), Fc(0, my + 7 * smile), Fc(26, my - 9 * smile)], 4, INK, _HEAD)
            else:
                rx, ry = (19 + 8 * mouth) * mk, 5 + 24 * mouth
                mx = fx(0) - (0.35 * rx * snh)
                mc = Hd(mx, my + 5 * mouth)
                fig.dpoly(ellipse(mc[0], mc[1], w(rx + 3), w(ry + 3), 0.0, n=28), INK, _HEAD)
                fig.dpoly(ellipse(mc[0], mc[1], w(rx), w(ry), 0.0, n=28), '#5a1c1c', _HEAD)
                tc = Hd(mx, my + 5 * mouth + ry * 0.45)
                fig.dpoly(ellipse(tc[0], tc[1], w(rx * 0.6), w(ry * 0.42), 0.0, n=20), '#d9655f', _HEAD)
                if mouth > 0.3:
                    fig.dpoly(M(Hd, [(mx - rx * 0.6, my + 5 * mouth - ry * 0.78), (mx + rx * 0.6, my + 5 * mouth - ry * 0.78),
                                     (mx + rx * 0.5, my + 5 * mouth - ry * 0.4), (mx - rx * 0.5, my + 5 * mouth - ry * 0.4)]), '#fffdf6', _HEAD)
            if self.moustache:
                lift = 3 * mouth
                mp = catmull([Fc(*p) for p in [(0, 46 - lift), (30, 42 - lift), (60, 52 - lift), (84, 40 - lift), (74, 66 - lift),
                                               (36, 66 - lift), (0, 58 - lift), (-36, 66 - lift), (-74, 66 - lift), (-84, 40 - lift),
                                               (-60, 52 - lift), (-30, 42 - lift)]], closed=True, n=5)
                if nk < 0.25:                         # seen from the front the tips may stand out past the cheeks
                    c.poly(mp, self.moustache, 3)
                else:
                    fig.dstroke(mp + mp[:1], 6, INK, _HEAD, n=1)
                    fig.dpoly(mp, self.moustache, _HEAD)
        if wet > 0:
            for k, (px, py) in enumerate(((-70, -150), (40, -170), (96, -110), (-104, -80))):
                u = (t * 1.3 + 0.27 * k) % 1.0
                c.blob(M(Hd, [(px, py + 150 * u - 12), (px + 7, py + 150 * u + 4), (px, py + 150 * u + 12), (px - 7, py + 150 * u + 4)]),
                       '#9fd0ee', 2, '#5f9cc4', n=4)
        # ------------------------------------------------------------------ the arms in front, with their own outline
        gids = []
        for g in sorted([g for g in (-1, 1) if g not in behind], key=lambda g: arms[g]['z']):
            gids += arm(g)
        fig.ink(only=gids, keep=True)
        for pts, gid in fingers:
            fig.dstroke(pts, 2, self.skin_sh, gid)
        fig.done()
        if hold == 'umbrella':
            umbrella(c, hand[1][0], hand[1][1], s, tilt=-4 * f)
        return dict(head=Hd(0, 0), top=Hd(0, -180), hand_l=hand[-1], hand_r=hand[1], mouth=Hd(fx(0) if not back else 0, my),
                    foot_l=feet.get(-1), foot_r=feet.get(1))



TALK = 0.6                       # how far two people turn to each other when they talk: a three-quarter view


def face_to(x, other_x, amount=TALK, flip=False):
    """The `turn` that makes someone standing at x face someone (or something) at other_x: people who talk look at
    each other, not at the camera.  KISHAN.draw(c, 330, y, s, turn=toon.face_to(330, 760), ...)  With flip=True the
    figure is mirrored, so pass flip=True here too. amount: 0.6 for a talk, 0.35 for a glance, 1.0 for a side view."""
    d = amount if other_x > x else -amount
    return -d if flip else d


def framing(people, size=1.2, lead=0.0, head_room=0.16, w=1080, h=1920):
    """The camera for a shot of one or more people that does not crowd them: `people` is [(x, y, s), ...] (where each
    stands and how big), `size` is how big the biggest of them appears on screen (figure scale x zoom):
        0.9-1.0  a wide shot: whole figures with the place around them
        1.1-1.3  a medium shot, knees up: the size for talking; the place and what moves in it stay in the picture
        over 1.45  a close-up: a short beat only (a shock, a whisper, a tear), never a whole speech
    lead moves the middle of the picture sideways (to favour the one who speaks); head_room is the share of the
    picture left free above the tallest head. Returns (zoom, cx, cy) for c.cam(*...). Blend two of these over a shot
    for a slow push or pan."""
    smax = max(p[2] for p in people)
    z = size / smax
    cx = sum(p[0] for p in people) / len(people) + lead
    top = min(p[1] - 1000.0 * p[2] for p in people)
    return z, cx, top + (h / 2 - head_room * h) / z


class Walker:
    """Smooth travel over the ground with a real walk: give the stops, get where he is and how he steps.

        bhola = toon.Walker([(2.0, 180, 1560, 0.90), (5.5, 700, 1560, 0.90), (9.0, 700, 1560, 0.90), (12.0, 300, 1600, 0.96)])
        BHOLA.draw(c, **bhola.at(t), **alive(bhola_pose(t), t))

    keys: (time, x, y, scale) or (time, x, y, scale, facing). Between two different places he walks, easing out of
    the stop and into the next one; he turns to face the way he goes (a three-quarter view), and the walk phase
    follows the ground he covers, so the feet never slide. Standing, he turns back to `rest` (0 = towards us, 0.35
    = a little to the right, towards the person he talks to) or to the facing given in that key. Going away up
    the picture (y falling, scale shrinking) he shows his back; coming down towards us he faces us.
    at(t) -> dict(x, y, s, turn, walk, pace, back): pass it straight to Villager.draw. Do not also pass `step`."""

    def __init__(self, keys, rest=0.0, turn=0.62, fps=60):
        keys = sorted(keys, key=lambda k: k[0])
        if len(keys) == 1:
            keys = [keys[0], (keys[0][0] + 1.0,) + tuple(keys[0][1:])]
        tk = np.array([k[0] for k in keys], float)
        P = np.array([k[1:4] for k in keys], float)
        nk = len(keys)
        mt = np.zeros_like(P)                         # speed through each key: zero at the ends and wherever he stops
        for i in range(1, nk - 1):
            if np.abs(P[i, :2] - P[i - 1, :2]).max() > 0.5 and np.abs(P[i, :2] - P[i + 1, :2]).max() > 0.5:
                mt[i] = (P[i + 1] - P[i - 1]) / (tk[i + 1] - tk[i - 1])
        self.t0, self.fps = float(tk[0]) - 0.3, fps   # a little standing before and after, so starts and stops ease
        ts = self.t0 + np.arange(int(round((tk[-1] - tk[0] + 0.8) * fps)) + 1) / fps
        sg = np.clip(np.searchsorted(tk, ts, side='right') - 1, 0, nk - 2)
        h = (tk[sg + 1] - tk[sg])[:, None]
        u = np.clip((ts - tk[sg]) / h[:, 0], 0, 1)[:, None]
        Q = ((2 * u ** 3 - 3 * u ** 2 + 1) * P[sg] + (u ** 3 - 2 * u ** 2 + u) * h * mt[sg]
             + (-2 * u ** 3 + 3 * u ** 2) * P[sg + 1] + (u ** 3 - u ** 2) * h * mt[sg + 1])
        X, Y, S = Q[:, 0], Q[:, 1], Q[:, 2]
        vx = np.gradient(X) * fps / S
        vy = np.gradient(Y) * fps / S * 2.2            # ground covered up / down the picture is seen foreshortened
        sp = np.hypot(vx, vy)
        self.x, self.y, self.s = X, Y, S
        g = lambda a, sec: cv2.GaussianBlur(a.reshape(1, -1).astype(np.float32), (0, 0), max(0.5, sec * fps), borderType=cv2.BORDER_REPLICATE)[0]
        self.pace = np.clip(g(np.clip(sp / 150.0, 0, 1) ** 0.7, 0.07), 0, 1)
        self.pace[sp < 1.0] *= np.clip(g((sp >= 1.0).astype(np.float32), 0.12)[sp < 1.0] * 2.0, 0, 1)
        face = np.array([(k[4] if len(k) > 4 else rest) for k in keys], float)
        stand = face[np.abs(ts[:, None] - tk[None, :]).argmin(1)]      # standing: the facing of the nearest stop
        moving = sp > 30.0
        hz = np.divide(vx, sp, out=np.zeros_like(vx), where=sp > 1e-6)
        dp = np.divide(vy, sp, out=np.zeros_like(vy), where=sp > 1e-6)
        away = moving & (dp < -0.75)
        target = np.where(moving, turn * np.sign(hz) * np.clip(np.abs(hz) * 1.6, 0, 1), stand)
        target = np.where(away, 0.0, target)
        self.turn = g(target, 0.085)
        self.back = g(away.astype(np.float32), 0.05) > 0.5
        # a step covers less of the picture when he is turned only part of the way: step that much more often,
        # so the foot on the ground stays where it was put down
        fore = np.maximum(0.45, np.abs(np.sin(self.turn * TURN_MAX)))
        self.walk = np.cumsum(np.hypot(vx / fore, vy)) / fps / STRIDE

    def at(self, t):
        i = (t - self.t0) * self.fps
        j = int(min(max(i, 0), len(self.x) - 1))
        k = min(j + 1, len(self.x) - 1)
        u = min(max(i - j, 0.0), 1.0)
        L = lambda a: float(a[j] + (a[k] - a[j]) * u)
        return dict(x=L(self.x), y=L(self.y), s=L(self.s), turn=L(self.turn), walk=L(self.walk), pace=L(self.pace), back=bool(self.back[j]))


def blink_at(t, phase=0.0, every=3.4):
    """Blink amount (0..1) for a character: a quick blink every few seconds."""
    u = (t + phase) % every
    return max(0.0, 1 - abs(u - 0.1) / 0.1) if u < 0.2 else 0.0


def talk_curve(wav, sr, fps=30):
    """Mouth opening (0..1) for every video frame of a voice line, from how loud it is."""
    hop = sr // fps
    n = len(wav) // hop
    if n == 0:
        return np.zeros(1)
    e = np.sqrt((wav[:n * hop].reshape(n, hop) ** 2).mean(1))
    e = e / (np.percentile(e, 92) + 1e-6)
    m = np.clip((e - 0.12) / 0.75, 0, 1) ** 0.8
    out = np.zeros(n)
    for i in range(n):                                # open fast, close a little slower
        prev = out[i - 1] if i else 0.0
        out[i] = prev + (m[i] - prev) * (0.75 if m[i] > prev else 0.5)
    return out


_VIG = {}


def night(img, k=1.0, tint=(0.46, 0.55, 0.90), vignette=0.6, glows=()):
    """Night grade for a finished frame: a cool tint and darker edges. glows = [(x, y, r, (r, g, b), strength)] in
    screen pixels put warm light back where a lamp or a lit window is."""
    h, w = img.shape[:2]
    if (h, w) not in _VIG:
        X, Y = np.meshgrid(np.linspace(-1, 1, w, dtype=np.float32), np.linspace(-1, 1, h, dtype=np.float32))
        _VIG[(h, w)] = (np.clip((np.sqrt(X * X + (Y * 0.85) ** 2) - 0.45) / 0.9, 0, 1) ** 1.5, X, Y)
    vg, X, Y = _VIG[(h, w)]
    x = img.astype(np.float32)
    light = np.ones((h, w, 3), np.float32) * (1 - k * (1 - np.array(tint, np.float32)))
    light *= (1 - vignette * k * vg)[..., None]
    for gx, gy, r, col, st in glows:
        d = np.sqrt((X * w / 2 + w / 2 - gx) ** 2 + (Y * h / 2 + h / 2 - gy) ** 2) / max(1.0, r)
        light += (np.clip(1 - d, 0, 1) ** 2)[..., None] * np.array(col, np.float32) * st
    return np.clip(x * light, 0, 255).astype(np.uint8)


# ======================================================================= a lonely road at night, and what walks on it
class Road:
    """A straight road at night seen from a walker's eyes (simple perspective). dist = metres walked so far: the
    centre-line dashes and the bushes slide towards the camera, a banyan tree and a lamp post stand at fixed spots.
    Draw it in ordinary colours, then darken it with night(); pt() gives the screen point of a place on the road."""
    F, HOR, CAMH = 1150.0, 800.0, 1.55

    def __init__(self, seed=1, tree=(-7.0, 34.0), lamp=(3.7, 22.0)):
        self.seed, self.tree, self.lamp = seed, tree, lamp

    def pt(self, x, y, z):
        return (540 + x * self.F / z, self.HOR + (self.CAMH - y) * self.F / z)

    def draw(self, c, t, dist=0.0, lamp_on=1.0):
        P, HOR = self.pt, self.HOR
        c.stats['life'].update(('clouds', 'tree') if self.tree else ('clouds',))
        c.vgrad(0, HOR, '#172446', '#3a4d7c')
        c.oval(830, 250, 150, 150, '#4a5f92', 0)
        c.oval(830, 250, 78, 78, '#e6ecf7', 0)
        for k, (cx, cy, r) in enumerate(((700, 300, 190), (980, 210, 150), (300, 160, 220), (90, 330, 170), (560, 90, 200))):
            c.oval(cx + (6 * t + 37 * k) % 50 - 25, cy, r * 1.3, r * 0.42, '#1d2a4c', 0)
        c.blob([(-40, HOR + 6), (-40, HOR - 50), (140, HOR - 78), (330, HOR - 44), (520, HOR - 70), (700, HOR - 40), (900, HOR - 84),
                (1120, HOR - 52), (1120, HOR + 6)], '#101a2c', 0)
        c.poly([(0, HOR), (1080, HOR), (1080, 1920), (0, 1920)], '#1f3528', 0)
        c.poly([P(-3.4, 0, 1.25), P(3.4, 0, 1.25), P(3.4, 0, 500), P(-3.4, 0, 500)], '#2c3a30', 0)
        c.poly([P(-2.7, 0, 1.25), P(2.7, 0, 1.25), P(2.7, 0, 500), P(-2.7, 0, 500)], '#4a4d58', 0)
        for sg in (-1, 1):
            c.stroke([P(sg * 2.7, 0, 1.25), P(sg * 2.7, 0, 500)], 3, '#6a6d78')
        for k in range(44):                           # centre-line dashes sliding towards the walker
            z0 = k * 5.0 - (dist % 5.0) + 1.6
            if z0 > 1.5:
                c.poly([P(-0.09, 0, z0), P(0.09, 0, z0), P(0.09, 0, z0 + 2.0), P(-0.09, 0, z0 + 2.0)], '#b9b6a8', 0)
        things = []
        r = np.random.default_rng(self.seed)
        offs, sides, size = r.uniform(0, 7, 26), r.integers(0, 2, 26) * 2 - 1, r.uniform(0.9, 1.9, 26)
        base = math.floor(dist / 7.0)
        for k in range(26):
            j = int(base + k) % 26                    # the same bush keeps its place and size as it comes closer
            z = (base + k) * 7.0 + offs[j] - dist + 2.0
            if z > 2.2:
                things.append((z, 'bush', sides[j] * (4.3 + 1.5 * (j % 3)), size[j]))
        if self.tree:
            things.append((self.tree[1] - dist, 'tree', self.tree[0], 1.0))
        if self.lamp:
            things.append((self.lamp[1] - dist, 'lamp', self.lamp[0], 1.0))
        info = {}
        for z, kind, x, sz in sorted(things, reverse=True):
            if z < 1.6:
                continue
            k = self.F / z
            if kind == 'bush':
                bx, by = P(x, 0, z)
                c.oval(bx, by - 0.55 * sz * k, 1.3 * sz * k, 0.75 * sz * k, '#15281d', 2.5, '#0b1610')
                c.oval(bx + 0.8 * sz * k, by - 0.4 * sz * k, 0.8 * sz * k, 0.5 * sz * k, '#132419', 2.5, '#0b1610')
            elif kind == 'tree':                      # an old banyan: thick trunk, heavy crown, roots hanging down
                tx, ty = P(x, 0, z)
                c.poly([(tx - 1.0 * k, ty), (tx + 1.0 * k, ty), (tx + 0.7 * k, ty - 5.2 * k), (tx - 0.7 * k, ty - 5.2 * k)], '#2a2622', 3, '#0d0b0a')
                for dx, dy, rr in ((0, 7.4, 4.6), (-3.6, 6.3, 3.4), (3.8, 6.5, 3.6), (-1.6, 9.2, 3.2), (2.2, 9.0, 3.0), (5.6, 5.4, 2.4)):
                    c.oval(tx + dx * k, ty - dy * k, rr * k, rr * 0.78 * k, '#14271b', 3, '#0a140e')
                for q in range(9):
                    rx_ = tx + (-4.4 + q * 1.15) * k
                    c.stroke([(rx_, ty - 4.6 * k), (rx_ + 0.12 * k * math.sin(t * 0.9 + q), ty - (1.4 + 0.5 * (q % 3)) * k)], max(1.5, 0.05 * k), '#0d0b0a')
            else:                                     # lamp post leaning over the road
                lx, ly = P(x, 0, z)
                c.tube([(lx, ly), (lx, ly - 5.0 * k), (lx - 0.9 * k, ly - 5.5 * k), (lx - 1.6 * k, ly - 5.3 * k)], max(2.0, 0.14 * k), '#3a3d46', 2, '#14161c')
                hx, hy = lx - 1.7 * k, ly - 5.2 * k
                c.oval(hx, hy, 0.34 * k, 0.16 * k, mixc('#4a4a44', '#fff0b8', lamp_on), 2, '#14161c')
                info['lamp'] = (hx, hy, k, P(x - 1.7, 0, z))
        return info


def ghost(c, x, y, h, t=0.0, tilt=0.0, lift=0.0):
    """She: a tall thin woman in white, her hair hanging over her face. (x, y) = the ground under her, h = her height
    in pixels, tilt = how far her head hangs to one side (deg), lift = how far she floats above the ground."""
    u = h / 1000.0
    sway = 10 * math.sin(2 * math.pi * t / 3.3)
    a = math.radians(tilt)

    def L(px, py):
        return (x + (px + sway * (-py / 1000.0)) * u, y + (py - lift) * u)

    def Hd(px, py):
        dx, dy = px, py + 790
        return L(dx * math.cos(a) - dy * math.sin(a), dx * math.sin(a) + dy * math.cos(a) - 790)

    M = lambda F, pts: [F(px, py) for px, py in pts]
    for sg in (-1, 1):                                # long thin arms, long fingers
        c.tube(M(L, [(sg * 80, -745), (sg * 104, -500), (sg * 96, -250)]), 30 * u, '#c3cbd9', 2.5)
        for k in (-1, 0, 1):
            c.stroke(M(L, [(sg * 96 + k * 9, -250), (sg * 98 + k * 13, -170)]), max(1.5, 5 * u), '#aab3c6')
    dress = [(-72, -770), (72, -770), (112, -420), (150, -60), (124, -8), (64, -34), (0, -6), (-64, -34), (-124, -8), (-150, -60), (-112, -420)]
    c.blob(M(L, dress), '#d9deea', 3, n=4)
    c.blob(M(L, [(20, -760), (72, -770), (112, -420), (150, -60), (124, -8), (70, -30), (60, -400)]), '#aeb6ca', 0, n=4)
    for px in (-70, -20, 34, 86):
        c.stroke(M(L, [(px * 0.5, -700), (px * 0.9, -380), (px * 1.2, -40)]), max(1.5, 3 * u), '#99a2b8')
    c.oval(*Hd(0, -868), 62 * u, 80 * u, '#c8d0de', 2.5)
    hair = [(-84, -930), (-44, -966), (44, -966), (84, -930), (104, -700), (86, -470), (44, -540), (10, -440), (-30, -530), (-74, -450), (-104, -700)]
    c.blob(M(Hd, hair), '#0a0a10', 2.5, n=5)
    for px, py in ((-60, -430), (-12, -400), (36, -470), (78, -420)):
        c.stroke(M(Hd, [(px * 0.8, -760), (px, -560), (px + 6 * math.sin(t * 1.3 + px), py)]), max(1.5, 6 * u), '#0a0a10')


def ghost_face(c, cx, cy, s, grin=0.0, t=0.0, tilt=0.0):
    """Her face, close: long and pale, eyes like two black holes with a pinprick of light, a mouth that opens far too
    wide (grin 0..1), wet black hair hanging across it."""
    a = math.radians(tilt)

    def F(px, py):
        return (cx + (px * math.cos(a) - py * math.sin(a)) * s, cy + (px * math.sin(a) + py * math.cos(a)) * s)

    M = lambda pts: [F(px, py) for px, py in pts]
    c.blob(M([(0, -470), (250, -420), (380, -120), (400, 300), (330, 760), (0, 800), (-330, 760), (-400, 300), (-380, -120), (-250, -420)]),
           '#08080d', 0, n=6)
    face = [(0, -310), (150, -280), (212, -120), (204, 70), (156, 240), (74, 350), (0, 384), (-74, 350), (-156, 240), (-204, 70),
            (-212, -120), (-150, -280)]
    c.blob(M(face), '#cdd5e2', 4, n=6)
    c.blob(M([(-204, 70), (-156, 240), (-74, 350), (0, 384), (74, 350), (156, 240), (204, 70), (120, 220), (0, 300), (-120, 220)]), '#a9b2c4', 0, n=5)
    for sg in (-1, 1):
        c.oval(*F(sg * 92, -60), 92 * s, 118 * s, '#8e97ab', 0, rot=a + sg * 0.18)
        c.oval(*F(sg * 92, -66), 72 * s, 96 * s, '#08080d', 3.5, rot=a + sg * 0.18)
        jx, jy = 3 * math.sin(t * 31 + sg), 3 * math.cos(t * 27)
        c.oval(*F(sg * 92 + jx, -60 + jy), 15 * s, 15 * s, '#8fa6ff', 0)
        c.oval(*F(sg * 92 + jx, -60 + jy), 8 * s, 8 * s, '#ffffff', 0)
        c.stroke(M([(sg * 150, 60), (sg * 120, 110), (sg * 132, 170)]), 2.5, '#8e97ab')
    for sg in (-1, 1):
        c.oval(*F(sg * 16, 96), 7 * s, 16 * s, '#3a3f4e', 0, rot=a - sg * 0.3)
    d = 150 * grin
    mouth = [(-172, 150), (-90, 186), (0, 194), (90, 186), (172, 150), (130, 214 + d), (0, 250 + d * 1.25), (-130, 214 + d)]
    c.blob(M(mouth), '#06060a', 4, n=6)
    for k in range(-5, 6):                            # a row of small uneven teeth along the top lip
        tx = k * 27
        ty = 192 - 44 * (tx / 172.0) ** 2
        c.poly(M([(tx - 10, ty - 4), (tx + 10, ty - 4), (tx + 7, ty + 20 + 6 * (k % 2)), (tx - 7, ty + 20 + 6 * (k % 2))]), '#e4e6dc', 1.5)
    for pts, wd in (([(-150, -330), (-222, 0), (-186, 420), (-236, 760)], 64), ([(176, -310), (240, 20), (214, 420), (252, 760)], 56),
                    ([(-10, -330), (-24, -190), (0, -40), (-14, 60)], 13), ([(-178, -300), (-150, -110), (-168, 120), (-140, 330)], 18),
                    ([(150, -300), (176, -60), (160, 200)], 12)):
        c.tube(M(pts), wd * s, '#08080d', 0)


def back_view(c, bob=0.0, turn=0.0, torch=True, jacket='#24424e', hair='#15131a', skin='#b67d54'):
    """The walker seen from just behind: back of the head, shoulders, the arm holding a torch. bob = up/down of his
    walk (pixels), turn = how far he has swung round (-1..1 slides him sideways out of the way)."""
    ox, oy = turn * 520, bob
    Q = lambda pts: [(px + ox, py + oy) for px, py in pts]
    c.blob(Q([(40, 1960), (70, 1740), (190, 1630), (330, 1596), (480, 1596), (620, 1630), (740, 1740), (770, 1960)]), jacket, 4, n=5)
    c.blob(Q([(300, 1620), (400, 1560), (510, 1620), (470, 1680), (340, 1680)]), mixc(jacket, '#000000', 0.3), 3, n=5)
    c.tube(Q([(404, 1600), (404, 1540)]), 110, skin, 3)
    for sg in (-1, 1):
        c.oval(404 + sg * 134 + ox, 1440 + oy, 22, 36, skin, 3)
    c.blob(Q([(404, 1270), (500, 1290), (546, 1380), (540, 1480), (492, 1560), (404, 1584), (316, 1560), (268, 1480), (262, 1380), (308, 1290)]),
           hair, 4, n=6)
    for px in (-70, -20, 36, 84):
        c.stroke(Q([(404 + px * 0.6, 1300), (404 + px, 1420), (404 + px * 0.9, 1540)]), 3, mixc(hair, '#ffffff', 0.14))
    if torch:
        c.tube(Q([(760, 1960), (800, 1760), (806, 1690)]), 84, jacket, 4)
        c.tube(Q([(806, 1690), (822, 1610)]), 48, '#3c4048', 3)
        c.oval(826 + ox, 1596 + oy, 40, 22, '#fff3c4', 3, rot=0.2)
        c.oval(800 + ox, 1700 + oy, 40, 34, skin, 3)
