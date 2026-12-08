"""Flat, bright 2D cartoon look (the "Hindi kahani" style): solid colours, clean dark outlines, simple shapes,
people who talk with their hands and their mouths. Everything is drawn with OpenCV at twice the size and scaled
down, so a frame takes a fraction of a second (no watercolour, no light map).

    c = Canvas();  c.cam(zoom, cx, cy);  room_inside(c, t);  man.draw(c, 330, 1560, 0.95, **pose);  img = c.out()

World units are canvas pixels at zoom 1 (1080 x 1920). A Villager is 1000 units tall at s = 1 and stands with
his feet at (x, y). Nothing here is random per frame: rain, blinks and ripples are functions of time, so the
picture never flickers.
"""
import math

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
    def __init__(self, w=1080, h=1920):
        self.w, self.h = w, h
        self.im = np.zeros((h * SS, w * SS, 3), np.uint8)
        self.z, self.cx, self.cy = 1.0, w / 2.0, h / 2.0

    def cam(self, z, cx, cy):
        """Zoom z with the world point (cx, cy) in the middle of the screen (kept inside the picture)."""
        hw, hh = self.w / 2 / z, self.h / 2 / z
        self.z = z
        self.cx = min(max(cx, hw), self.w - hw)
        self.cy = min(max(cy, hh), self.h - hh)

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
        return cv2.resize(self.im, (self.w, self.h), interpolation=cv2.INTER_AREA)


# ======================================================================= weather
def rain(c, t, n=230, seed=3, wind=0.2, color='#dcecf7', speed=2300.0, length=64.0, box=None, width=2.2):
    """Slanting rain streaks. Each streak falls at its own steady speed, so the rain is the same on every run."""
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
def village_outside(c, t, flash=0.0, bolt_on=False):
    """A mud hut with a thatched roof in the monsoon: dark clouds, hills, a tree, a fence, puddles, rain."""
    c.vgrad(0, 980, mixc('#56677f', '#dfe9f5', flash), mixc('#a9bccb', '#f2f6fb', flash))
    for k, (cx, cy, r) in enumerate(((180, 150, 190), (470, 90, 230), (800, 170, 210), (1010, 80, 170), (-20, 60, 160), (640, 230, 150))):
        dx = (12 * t + 40 * k) % 60 - 30
        c.oval(cx + dx, cy, r * 1.25, r * 0.62, mixc('#4b586e', '#9fb0c6', flash * 0.7), 0)
    for cx, cy, r in ((320, 250, 170), (900, 300, 160), (80, 300, 150)):
        c.oval(cx + (8 * t) % 40 - 20, cy, r * 1.3, r * 0.5, mixc('#5f6f86', '#b4c3d6', flash * 0.7), 0)
    if bolt_on:
        bolt(c, 760, 210, 470, seed=4)
    c.blob([(-60, 1010), (-60, 800), (160, 730), (380, 800), (620, 720), (860, 790), (1140, 740), (1140, 1010)], '#7d9a86', 0)
    c.blob([(-60, 1030), (-60, 880), (240, 850), (560, 900), (840, 860), (1140, 900), (1140, 1030)], '#62865f', 0)
    c.poly([(0, 990), (1080, 990), (1080, 1920), (0, 1920)], '#6aa84a', 0)
    c.poly([(0, 1420), (1080, 1380), (1080, 1920), (0, 1920)], '#5c9a40', 0)
    c.blob([(430, 1215), (585, 1215), (700, 1500), (860, 1930), (300, 1930), (380, 1500)], '#a98458', 0)
    # tree behind the hut
    c.poly([(905, 720), (965, 720), (985, 1240), (880, 1240)], '#6b4a2e', 3)
    for cx, cy, r, col in ((940, 520, 230, '#2f7332'), (800, 600, 150, '#3a8438'), (1040, 640, 150, '#3a8438'), (930, 430, 150, '#44923f')):
        c.oval(cx, cy, r, r * 0.86, col, 3)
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


def room_inside(c, t, flash=0.0, shelf=True, lantern_x=390.0, lit=True):
    """Inside a village house: plastered wall, wooden beam, a window and an open door with the rain outside, a cot,
    a shelf with brass pots, a hanging lantern."""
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
    lx = lantern_x
    g = 1 + 0.04 * math.sin(t * 7.0) + 0.02 * math.sin(t * 17.0)
    if lit:
        c.oval(lx, 330, 150 * g, 150 * g, '#f1d28f', 0)
        c.oval(lx, 330, 96 * g, 96 * g, '#f8e2a6', 0)
    c.stroke([(lx, 96), (lx, 262)], 3, '#3a2c22')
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


class Villager:
    """A villager in the flat style, seen from the front. Looks are set once; draw() takes the pose:
    lean (deg), bob (units), head (tilt deg), look (-1..1), blink (0..1), mouth (0..1 open), brow (-1 angry ..
    +1 worried), smile (-1..1), la1/la2 and ra1/ra2 (left / right arm on screen: upper-arm angle from hanging down,
    then the elbow bend, degrees; positive swings away from the body and up, a negative bend brings the hand in
    front of the chest), hold = 'umbrella' in the right hand, step (-1..1, walking: the feet lift in turn),
    wet (drops running off the head), hollow (0..1: the eyes turn into black hollows, for a ghost). flip=True mirrors
    the whole figure (he faces the other way). Looks: lower_kind 'dhoti' | 'pants' | 'saree', hair_style 'short' | 'bun',
    glasses, straps (colour of a backpack's straps)."""

    def __init__(self, skin='#c98d5f', kurta='#2f7fc1', lower='#f4f0e6', hair='#1c1512', turban=None, moustache=None,
                 scarf=None, old=False, sleeves='half', lower_kind='dhoti', hair_style='short', glasses=False, straps=None):
        self.hair_style, self.glasses, self.straps = hair_style, glasses, straps
        self.skin, self.kurta, self.lower, self.hair = skin, kurta, lower, hair
        self.turban, self.moustache, self.scarf, self.old = turban, moustache, scarf, old
        self.sleeves, self.lower_kind = sleeves, lower_kind
        self.skin_sh = mixc(skin, '#5a3320', 0.28)
        self.kurta_sh = mixc(kurta, '#1a1420', 0.25)

    def draw(self, c, x, y, s=1.0, flip=False, lean=0.0, bob=0.0, head=0.0, look=0.0, blink=0.0, mouth=0.0, brow=0.0,
             smile=0.2, la1=8.0, la2=6.0, ra1=8.0, ra2=6.0, hold=None, wet=0.0, step=0.0, hollow=0.0, t=0.0):
        f = -1.0 if flip else 1.0
        la, ha = math.radians(lean), math.radians(head)
        cl, sl, ch, sh = math.cos(la), math.sin(la), math.cos(ha), math.sin(ha)

        def G(px, py):                               # legs and feet: planted on the ground
            return (x + f * px * s, y + py * s)

        def U(px, py):                               # upper body: leans about the hips, rides the breathing bob
            dx, dy = px, py + HIP
            return (x + f * (dx * cl - dy * sl) * s, y + (dx * sl + dy * cl - HIP - bob) * s)

        def Hd(px, py):                              # head: tilts about the neck
            dx, dy = px * HS, py * HS - (HEADC - NECK)
            return U(dx * ch - dy * sh, dx * sh + dy * ch - NECK)

        def M(F, pts):
            return [F(px, py) for px, py in pts]

        w = lambda v: v * s
        # ---- legs
        if self.lower_kind == 'dhoti':
            for sg in (-1, 1):
                ly = -max(0.0, sg * step) * 46          # walking: the feet lift in turn
                c.tube(M(G, [(sg * 52, -190), (sg * 50, -40 + ly)]), w(40), self.skin, 3)
                c.blob(M(G, [(sg * 20, -18 + ly), (sg * 92, -18 + ly), (sg * 104, ly), (sg * 16, 2 + ly)]), '#5a3a22', 3, n=4)
                c.blob(M(G, [(sg * 34, -34 + ly), (sg * 70, -36 + ly), (sg * 84, -12 + ly), (sg * 30, -10 + ly)]), self.skin, 3, n=4)
            dh = [(-108, -452), (108, -452), (122, -300), (104, -170), (54, -150), (8, -190), (0, -260), (-8, -190), (-54, -150),
                  (-104, -170), (-122, -300)]
            c.blob(M(U, dh[:2]) + M(G, dh[2:]), self.lower, 3, n=5)
            for px in (-66, -30, 30, 66):
                c.stroke(M(G, [(px * 0.8, -420), (px, -300), (px * 0.92, -176)]), 2.2, mixc(self.lower, '#6b6257', 0.45))
        elif self.lower_kind == 'saree':
            for sg in (-1, 1):
                c.blob(M(G, [(sg * 26, -20), (sg * 86, -22), (sg * 98, 0), (sg * 22, 2)]), self.skin, 3, n=4)
            sk = [(-112, -452), (112, -452), (124, -240), (142, -24), (60, -12), (0, -20), (-60, -12), (-142, -24), (-124, -240)]
            c.blob(M(U, sk[:2]) + M(G, sk[2:]), self.lower, 3, n=5)
            for px in (-84, -50, -16, 18, 52, 86):
                c.stroke(M(G, [(px * 0.7, -430), (px * 0.9, -220), (px * 1.15, -22)]), 2.2, mixc(self.lower, '#4a4654', 0.4))
            c.stroke(M(G, [(-138, -48), (0, -42), (138, -48)]), 3, mixc(self.lower, '#4a4654', 0.55))
        else:
            for sg in (-1, 1):
                c.tube([U(sg * 50, -440)] + M(G, [(sg * 54, -220), (sg * 52, -30)]), w(74), self.lower, 3)
                c.blob(M(G, [(sg * 16, -22), (sg * 92, -22), (sg * 104, 0), (sg * 12, 2)]), '#5a3a22', 3, n=4)
        # ---- kurta
        body = [(-112, -770), (-60, -800), (60, -800), (112, -770), (124, -640), (118, -500), (136, -352), (0, -338), (-136, -352),
                (-118, -500), (-124, -640)]
        c.blob(M(U, body), self.kurta, 3, n=5)
        c.blob(M(U, [(-112, -760), (-70, -770), (-64, -520), (-76, -352), (-136, -352), (-118, -500), (-124, -640)]), self.kurta_sh, 0, n=5)
        c.blob(M(U, body), None, 3, n=5)
        c.stroke(M(U, [(0, -786), (0, -600)]), 2.5, self.kurta_sh)
        for py in (-740, -690, -640):
            c.oval(*U(8, py), w(5), w(5), mixc(self.kurta, '#ffffff', 0.6), 1.5)
        c.stroke(M(U, [(96, -420), (100, -352)]), 2.2, self.kurta_sh)
        if self.straps:
            for sg in (-1, 1):
                c.tube(M(U, [(sg * 70, -792), (sg * 84, -640), (sg * 110, -520)]), w(20), self.straps, 2.5)
        # ---- neck, scarf
        c.tube(M(U, [(0, -820), (0, -772)]), w(58), self.skin, 3)
        c.blob(M(U, [(-30, -790), (0, -770), (30, -790), (16, -752), (-16, -752)]), self.skin, 0, n=4)
        if self.scarf:
            c.blob(M(U, [(-70, -800), (0, -772), (70, -800), (92, -770), (60, -730), (0, -742), (-52, -700), (-70, -520), (-112, -520),
                         (-104, -720), (-96, -776)]), self.scarf, 3, n=5)
            for py in (-560, -620, -680):
                c.stroke(M(U, [(-108, py), (-70, py + 4)]), 3, mixc(self.scarf, '#ffffff', 0.7))
        # ---- head
        for sg in (-1, 1):
            c.oval(*Hd(sg * 90, 6), w(17), w(27), self.skin, 3)
            c.oval(*Hd(sg * 90, 8), w(8), w(15), self.skin_sh, 0)
        face = [(0, -108), (62, -100), (90, -50), (92, 10), (80, 62), (48, 100), (0, 114), (-48, 100), (-80, 62), (-92, 10), (-90, -50),
                (-62, -100)]
        c.blob(M(Hd, face), self.skin, 3, n=6)
        c.blob(M(Hd, [(-90, -40), (-70, -10), (-66, 50), (-40, 96), (-48, 100), (-80, 62), (-92, 10)]), self.skin_sh, 0, n=5)
        if self.old:
            for py in (-74, -60):
                c.stroke(M(Hd, [(-34, py + 3), (0, py), (34, py + 3)]), 2, self.skin_sh)
            for sg in (-1, 1):
                c.stroke(M(Hd, [(sg * 56, 22), (sg * 64, 44), (sg * 56, 66)]), 2, self.skin_sh)
        hc = '#e9e6df' if self.old else self.hair
        if self.turban:
            for sg in (-1, 1):
                c.blob(M(Hd, [(sg * 70, -70), (sg * 96, -64), (sg * 100, -10), (sg * 84, -22)]), hc, 3, n=4)
            tb = [(-106, -44), (-120, -104), (-80, -164), (0, -186), (80, -164), (120, -104), (106, -44), (56, -70), (0, -78), (-56, -70)]
            c.blob(M(Hd, tb), self.turban, 3, n=6)
            dk = mixc(self.turban, '#200808', 0.35)
            for pts in ([(-104, -70), (-40, -130), (40, -150), (96, -124)], [(-80, -150), (-10, -110), (70, -84)],
                        [(-112, -100), (-50, -86), (10, -60)], [(30, -176), (80, -130), (104, -76)]):
                c.stroke(M(Hd, pts), 3, dk)
            c.blob(M(Hd, [(84, -150), (122, -176), (134, -132), (104, -112)]), self.turban, 3, n=4)
        elif self.hair_style == 'bun':
            c.oval(*Hd(10, -150), w(44), w(36), hc, 3)
            hair = [(-98, 0), (-100, -76), (-60, -128), (0, -140), (60, -128), (100, -76), (98, 0), (84, -44), (50, -84), (0, -108),
                    (-50, -84), (-84, -44)]
            c.blob(M(Hd, hair), hc, 3, n=6)
            c.stroke(M(Hd, [(0, -138), (0, -106)]), 2.5, mixc(hc, '#3a3a44', 0.5))
            for sg in (-1, 1):
                c.stroke(M(Hd, [(sg * 10, -128), (sg * 52, -104), (sg * 86, -52)]), 2, mixc(hc, '#3a3a44', 0.4))
        else:
            hair = [(-96, -20), (-98, -84), (-56, -132), (10, -142), (72, -120), (100, -64), (96, -16), (82, -56), (48, -84), (-6, -76),
                    (-52, -86), (-82, -58)]
            c.blob(M(Hd, hair), hc, 3, n=6)
            c.stroke(M(Hd, [(-40, -128), (-10, -100), (28, -86)]), 2.5, mixc(hc, '#ffffff', 0.25))
        # eyes, brows
        bc = '#d9d6cf' if self.old else self.hair
        for sg in (-1, 1):
            ex, ey = sg * 38, -10
            op = max(0.0, 1 - blink)
            if hollow > 0.5:
                c.oval(*Hd(ex, ey), w(23), w(27), '#0d0a0e', 3)
                c.oval(*Hd(ex, ey + 2), w(4.5 * (hollow - 0.5) * 2), w(4.5 * (hollow - 0.5) * 2), '#e9eef7', 0)
                continue
            if op < 0.2:
                c.stroke(M(Hd, [(ex - 20, ey), (ex, ey + 6), (ex + 20, ey)]), 3.5)
            else:
                c.oval(*Hd(ex, ey), w(21), w(24 * op), '#fffdf6', 3)
                c.oval(*Hd(ex + look * 8, ey + 2), w(10.5), w(min(12, 24 * op - 2)), '#2a1a12', 0)
                c.oval(*Hd(ex + look * 8 - 3, ey - 3), w(3.4), w(3.4), '#ffffff', 0)
            c.tube(M(Hd, [(sg * 16, -46 - 13 * brow), (sg * 40, -52 - 3 * abs(brow)), (sg * 62, -44 + 7 * brow)]), w(8), bc, 0)
        c.stroke(M(Hd, [(-3, 6), (-13, 34), (5, 40)]), 3, self.skin_sh)
        if self.glasses:
            for sg in (-1, 1):
                c.oval(*Hd(sg * 38, -8), w(31), w(31), None, 4, '#2a2024')
            c.stroke(M(Hd, [(-8, -10), (8, -10)]), 4)
        # mouth (and moustache over it)
        my = 76
        if mouth < 0.1:
            c.stroke(M(Hd, [(-26, my - 9 * smile), (0, my + 7 * smile), (26, my - 9 * smile)]), 4)
        else:
            rx, ry = 19 + 8 * mouth, 5 + 24 * mouth
            c.oval(*Hd(0, my + 5 * mouth), w(rx), w(ry), '#5a1c1c', 3)
            c.oval(*Hd(0, my + 5 * mouth + ry * 0.45), w(rx * 0.6), w(ry * 0.42), '#d9655f', 0)
            if mouth > 0.3:
                c.poly(M(Hd, [(-rx * 0.6, my + 5 * mouth - ry * 0.78), (rx * 0.6, my + 5 * mouth - ry * 0.78),
                              (rx * 0.5, my + 5 * mouth - ry * 0.4), (-rx * 0.5, my + 5 * mouth - ry * 0.4)]), '#fffdf6', 0)
        if self.moustache:
            lift = 3 * mouth
            c.blob(M(Hd, [(0, 46 - lift), (30, 42 - lift), (60, 52 - lift), (84, 40 - lift), (74, 66 - lift), (36, 66 - lift), (0, 58 - lift),
                          (-36, 66 - lift), (-74, 66 - lift), (-84, 40 - lift), (-60, 52 - lift), (-30, 42 - lift)]), self.moustache, 3, n=5)
        if wet > 0:
            for k, (px, py) in enumerate(((-70, -150), (40, -170), (96, -110), (-104, -80))):
                u = (t * 1.3 + 0.27 * k) % 1.0
                c.blob(M(Hd, [(px, py + 150 * u - 12), (px + 7, py + 150 * u + 4), (px, py + 150 * u + 12), (px - 7, py + 150 * u + 4)]),
                       '#9fd0ee', 2, '#5f9cc4', n=4)
        # ---- arms (one tube each), sleeves, hands
        hand = {}
        for sg, a1, a2 in ((-1, la1, la2), (1, ra1, ra2)):
            S = np.array([sg * 110.0, -SHO])
            r1, r2 = math.radians(a1), math.radians(a1 + a2)
            E = S + UA * np.array([sg * math.sin(r1), math.cos(r1)])
            Wr = E + FA * np.array([sg * math.sin(r2), math.cos(r2)])
            pts = M(U, [tuple(S), tuple(E), tuple(Wr)])
            full = self.sleeves == 'full'
            c.tube(pts, w(46 if not full else 52), self.kurta if full else self.skin, 3)
            if not full:
                c.tube(M(U, [tuple(S), tuple(S + (E - S) * 0.6)]), w(58), self.kurta, 3)
            else:
                c.tube(M(U, [tuple(Wr - (Wr - E) * 0.1), tuple(Wr)]), w(56), self.kurta_sh, 3)
            d = (Wr - E) / FA
            Hc = Wr + d * 26
            c.oval(*U(*Hc), w(27), w(31), self.skin, 3, rot=math.atan2(d[1], d[0] * f) + math.pi / 2)
            n2 = np.array([-d[1], d[0]]) * (-sg)
            c.oval(*U(*(Wr + d * 14 + n2 * 24)), w(10), w(15), self.skin, 3, rot=math.atan2(d[1], d[0] * f) + math.pi / 2 - 0.5 * sg * f)
            for k in (-1, 0, 1):
                c.stroke(M(U, [tuple(Hc + d * 8 + n2 * 9 * k), tuple(Hc + d * 28 + n2 * 9 * k)]), 2, self.skin_sh)
            hand[sg] = U(*Hc)
        if hold == 'umbrella':
            umbrella(c, hand[1][0], hand[1][1], s, tilt=-4 * f)
        return dict(head=Hd(0, 0), top=Hd(0, -180), hand_l=hand[-1], hand_r=hand[1], mouth=Hd(0, my))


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
