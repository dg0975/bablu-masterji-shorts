"""Sets: rooms and places built in simple 3D (metres) and painted through a Cam.

Each function paints washes + ink for its geometry and adds its lights to the Painter.
"""
import math
import numpy as np

from .geom import Cam, catmull, ellipse, rect, soft_poly, box_faces, lerp, bez
from .core import col

INK_W = 2.4


def quad(cam, a, b, c, d, n=1):
    return cam.poly([a, b, c, d], n)


def edge(p, cam, a, b, w=INK_W, ref=3.0, **kw):
    """Ink a 3D edge; the line gets thinner with distance (ref = depth in metres where width = w)."""
    kw.setdefault('over', 5)
    kw.setdefault('sketch', 1)
    kw.setdefault('jit', 0.6)
    c = cam.clip_seg(a, b)
    if c is None:
        return
    a, b = c
    ts = np.linspace(0, 1, 24)
    pts = [cam(a + (b - a) * t) for t in ts]
    z = np.array([cam.depth(a + (b - a) * t) for t in ts])
    prof = np.clip(ref / np.maximum(z, 0.3), 0.35, 1.6)
    p.line(pts, w=w, wprof=prof, **kw)


WALL, WALL_DARK = '#a39474', '#4a4032'          # old ochre plaster and its damp / dirt colour (reference art)
WALL_SIDE, CEILING = '#8e8166', '#7d7767'


def wall_texture(p, shape, base, dark, rng, damp=True, peel=0, scale='L', cracks=0):
    """Old plaster: a few large damp patches with clear edges, dirt, vertical drip streaks, flaked paint and
    hairline cracks (cracks = how many)."""
    p.stains(shape, dark, cover=0.36, scale=scale, opacity=0.2, soft=0.3)
    p.stains(shape, dark, cover=0.22, scale='M', opacity=0.13, soft=0.35)
    if damp:
        p.stains(shape, dark, cover=0.22, scale='V', opacity=0.17, soft=0.5)
    if peel:
        m = p.noise_mask(shape, cover=0.03 * peel, scale='S', soft=0.08)
        p.wash(m, '#efe6d3', opacity=0.35, wobble=1.0, edge=0.9)
    if cracks:
        q = np.asarray(shape, float)
        x0, y0, x1, y1 = q[:, 0].min(), q[:, 1].min(), q[:, 0].max(), q[:, 1].max()
        for _ in range(cracks):
            cx, cy = rng.uniform(x0, x1), rng.uniform(y0, y0 + (y1 - y0) * 0.7)
            crack(p, cx, cy, rng.uniform(70, 190), rng.uniform(50, 130), rng, w=1.0)


def crack(p, x, y, length, ang, rng, w=0.9, depth=2):
    pts = [(x, y)]
    a = math.radians(ang)
    for i in range(int(length / 9)):
        a += rng.normal(0, 0.45)
        x += math.cos(a) * 9
        y += math.sin(a) * 9
        pts.append((x, y))
        if depth and rng.random() < 0.08:
            crack(p, x, y, length * 0.4, math.degrees(a) + rng.choice([-50, 50]), rng, w * 0.7, depth - 1)
    p.line(pts, w=w, taper=0.6, jit=0.3, alpha=0.75)


def cobweb(p, x, y, r, ang0, ang1, rng, alpha=0.55):
    angs = np.linspace(math.radians(ang0), math.radians(ang1), 6)
    spokes = [[(x, y), (x + math.cos(a) * r * rng.uniform(0.8, 1.1), y + math.sin(a) * r * rng.uniform(0.8, 1.1))]
              for a in angs]
    for s in spokes:
        p.line(s, w=0.9, alpha=alpha, taper=0.5, jit=0.2)
    for k in np.linspace(0.25, 0.95, 4):
        pts = []
        for i in range(len(angs) - 1):
            a0, a1 = angs[i], angs[i + 1]
            p0 = (x + math.cos(a0) * r * k, y + math.sin(a0) * r * k)
            p1 = (x + math.cos(a1) * r * k, y + math.sin(a1) * r * k)
            mid = ((p0[0] + p1[0]) / 2 - math.cos((a0 + a1) / 2) * r * 0.06,
                   (p0[1] + p1[1]) / 2 - math.sin((a0 + a1) / 2) * r * 0.06)
            pts += bez(p0, mid, p1, 6)[:-1]
        p.line(pts, w=0.8, alpha=alpha * 0.9, taper=0.3, jit=0.2)


# ------------------------------------------------------------------ corridor
def corridor(p, cam, rng, length=15.0, width=2.2, height=3.0, tube_z=2.4, lit=True):
    """Old Indian apartment-building corridor seen down its length."""
    X0, X1, Y1 = -width / 2, width / 2, height
    Z0, Z1 = 0.25, length
    dado = 1.15
    wall_up, wall_low = '#a99d80', '#4a5d55'
    # back wall + barred window with moonlight
    back = quad(cam, (X0, 0, Z1), (X1, 0, Z1), (X1, Y1, Z1), (X0, Y1, Z1))
    p.fill(back, '#7d7563')
    win = quad(cam, (-0.42, 1.05, Z1), (0.42, 1.05, Z1), (0.42, 2.25, Z1), (-0.42, 2.25, Z1))
    p.fill(win, '#55688c')
    tx0, ty0 = cam((-0.42, 1.5, Z1)); tx1, ty1 = cam((0.42, 2.25, Z1))
    p.fill(catmull([(tx0, ty0), (tx0 + 6, ty0 - 9), (tx0 + 14, ty0 - 4), (tx0 + 22, ty0 - 14), (tx1, ty0 - 6), (tx1, ty0 + 20), (tx0, ty0 + 20)], n=4), '#1d2230')
    for k in range(5):
        x = -0.42 + 0.84 * (k + 1) / 6
        edge(p, cam, (x, 1.05, Z1), (x, 2.25, Z1), w=1.8, sketch=0)
    p.outline(win, w=2.0)
    # ceiling
    ceil = quad(cam, (X0, Y1, Z0), (X1, Y1, Z0), (X1, Y1, Z1), (X0, Y1, Z1), 4)
    p.fill(ceil, '#6f675a')
    p.stains(ceil, '#2e2a25', cover=0.45, scale='L', opacity=0.35, soft=0.8)
    # floor: old mosaic tiles
    floor = quad(cam, (X0, 0, Z0), (X1, 0, Z0), (X1, 0, Z1), (X0, 0, Z1), 4)
    p.fill(floor, '#867b6a')
    p.stains(floor, '#3e362d', cover=0.45, scale='M', opacity=0.3, soft=0.8)
    for i in range(1, 7):
        x = X0 + width * i / 7
        edge(p, cam, (x, 0, Z0), (x, 0, 8), w=1.2, alpha=0.5, sketch=0, over=0)
    z = Z0 + 0.3
    while z < 8:
        edge(p, cam, (X0, 0, z), (X1, 0, z), w=1.2, alpha=0.5, sketch=0, over=0)
        z += 0.45
    # side walls
    for X in (X0, X1):
        up = quad(cam, (X, dado, Z0), (X, dado, Z1), (X, Y1, Z1), (X, Y1, Z0), 4)
        lo = quad(cam, (X, 0, Z0), (X, 0, Z1), (X, dado, Z1), (X, dado, Z0), 4)
        p.fill(up, wall_up)
        wall_texture(p, up, wall_up, '#5f5642', rng, peel=1)
        p.fill(lo, wall_low)
        wall_texture(p, lo, wall_low, '#1e2a27', rng)
        edge(p, cam, (X, dado, Z0), (X, dado, Z1), w=2.0)
        edge(p, cam, (X, 0, Z0), (X, 0, Z1), w=2.4)
        edge(p, cam, (X, Y1, Z0), (X, Y1, Z1), w=2.4)
    for a, b in (((X0, 0, Z1), (X1, 0, Z1)), ((X0, Y1, Z1), (X1, Y1, Z1)),
                 ((X0, 0, Z1), (X0, Y1, Z1)), ((X1, 0, Z1), (X1, Y1, Z1))):
        edge(p, cam, a, b, w=2.0)

    def door(X, zc, hinge_near, grill=False, shoes=False):
        s = 1 if X > 0 else -1
        X = X - s * 0.005
        za, zb = zc - 0.5, zc + 0.5
        frame = quad(cam, (X, 0, za - 0.09), (X, 0, zb + 0.09), (X, 2.22, zb + 0.09), (X, 2.22, za - 0.09), 2)
        p.fill(frame, '#6b5238')
        panel = quad(cam, (X, 0, za), (X, 0, zb), (X, 2.12, zb), (X, 2.12, za), 2)
        p.fill(panel, '#5a3d27')
        p.stains(panel, '#2a1a10', cover=0.4, scale='S', opacity=0.3, soft=0.8)
        for (y0, y1) in ((0.22, 0.95), (1.15, 1.92)):
            pr = quad(cam, (X, y0, za + 0.12), (X, y0, zb - 0.12), (X, y1, zb - 0.12), (X, y1, za + 0.12))
            p.shade(pr, '#2a1b12', opacity=0.45)
            p.outline(pr, w=1.4, alpha=0.85)
        p.outline(frame, w=2.4, sketch=1)
        p.outline(panel, w=1.8)
        hz = zb - 0.12 if hinge_near else za + 0.12
        p.line([cam((X - s * 0.03, 1.0, hz)), cam((X - s * 0.03, 1.0, hz + (-0.09 if hinge_near else 0.09)))], w=3.2)
        if grill:
            for k in range(1, 9):
                zz = za + (zb - za) * k / 9
                edge(p, cam, (X - s * 0.07, 0.05, zz), (X - s * 0.07, 2.08, zz), w=1.6, sketch=0, over=0)
            for yy in (0.45, 1.05, 1.65):
                edge(p, cam, (X - s * 0.07, yy, za), (X - s * 0.07, yy, zb), w=1.6, sketch=0, over=0)
        mat = quad(cam, (X - s * 0.02, 0.005, za + 0.12), (X - s * 0.42, 0.005, za + 0.12),
                   (X - s * 0.42, 0.005, zb - 0.12), (X - s * 0.02, 0.005, zb - 0.12))
        p.fill(mat, '#6a4038', opacity=0.85)
        p.hatch(mat, angle=10, sp=5, alpha=0.3)
        p.outline(mat, w=1.2, alpha=0.7)
        if shoes:
            for dz in (0.0, 0.16):
                zz = zc - 0.25 + dz
                sh = soft_poly([cam((X - s * 0.5, 0.01, zz)), cam((X - s * 0.78, 0.01, zz + 0.02)),
                                cam((X - s * 0.78, 0.01, zz + 0.11)), cam((X - s * 0.5, 0.01, zz + 0.10))], 0.2)
                p.fill(sh, '#3a2a24')
                p.outline(sh, w=1.4)
                a, b = cam((X - s * 0.6, 0.012, zz + 0.01)), cam((X - s * 0.6, 0.012, zz + 0.10))
                p.line([a, (a[0] * 0.5 + b[0] * 0.5 + 3, a[1] * 0.5 + b[1] * 0.5 - 4), b], w=2.0)

    doors = [(X0, 2.6, True, False, True), (X0, 6.4, True, True, False), (X0, 10.2, False, False, False),
             (X0, 13.4, True, False, False), (X1, 4.4, False, True, False), (X1, 8.3, True, False, True),
             (X1, 12.0, True, False, False)]
    for d in sorted(doors, key=lambda a: -a[1]):
        door(*d)

    # conduit pipe + switch board
    edge(p, cam, (X1 - 0.03, 2.78, Z0), (X1 - 0.03, 2.78, Z1), w=3.0, sketch=0)
    sb = quad(cam, (X1 - 0.01, 1.3, 6.0), (X1 - 0.01, 1.3, 6.25), (X1 - 0.01, 1.55, 6.25), (X1 - 0.01, 1.55, 6.0))
    p.fill(sb, '#b0a993')
    p.outline(sb, w=1.6)
    edge(p, cam, (X1 - 0.02, 1.55, 6.12), (X1 - 0.02, 2.78, 6.12), w=1.6, sketch=0)

    def tube(X, z, alive):
        s = 1 if X > 0 else -1
        fx = quad(cam, (X - s * 0.02, 2.55, z - 0.62), (X - s * 0.02, 2.55, z + 0.62),
                  (X - s * 0.02, 2.66, z + 0.62), (X - s * 0.02, 2.66, z - 0.62))
        tb = quad(cam, (X - s * 0.09, 2.51, z - 0.58), (X - s * 0.09, 2.51, z + 0.58),
                  (X - s * 0.09, 2.575, z + 0.58), (X - s * 0.09, 2.575, z - 0.58))
        p.fill(fx, '#8f8a78')
        p.outline(fx, w=1.8)
        p.fill(tb, '#f6f8f0' if alive else '#6f706a', wobble=0.5)
        p.outline(tb, w=1.3, alpha=0.6)
        return tb

    tube(X0, 11.0, False)
    alive = tube(X1, tube_z, True)
    for _ in range(4):
        x, y = cam((X1, rng.uniform(1.5, 2.9), rng.uniform(2.0, 9)))
        crack(p, x, y, rng.uniform(30, 90), rng.uniform(70, 110), rng)
    for _ in range(4):
        x, y = cam((X0, rng.uniform(1.5, 2.9), rng.uniform(2.0, 9)))
        crack(p, x, y, rng.uniform(30, 90), rng.uniform(70, 110), rng)
    cx, cy = cam((X0, Y1, Z0 + 0.9))
    cobweb(p, cx, cy, 120, -5, 85, rng)

    # the far end sinks into darkness
    fx0, fy0 = cam((X0, Y1, 9.0))
    p.gradient_wash(rect(0, 0, p.w, p.h), '#1a1c26', (p.w / 2, p.h / 2), (p.w / 2, p.h / 2), opacity=0.0)

    if lit:
        tx, ty = cam((X1 - 0.1, 2.54, tube_z))
        p.emissive(alive, (1.0, 1.0, 0.95), 1.7, soft=2)
        p.lamp(tx, ty, 1700, (0.7, 0.78, 0.66), k=1.0, power=1.7)
        p.lamp(tx, ty, 600, (0.45, 0.52, 0.42), k=0.55, power=1.4)
        p.glow(tx, ty, 300, (0.6, 0.8, 0.65), k=0.4)
        p.glow(tx, ty, 80, (0.95, 1.0, 0.9), k=0.6)
        rx, ry = cam((X1 - 0.45, 0.0, tube_z + 1.6))
        p.light_add(ellipse(rx, ry, 60, 180, rot=0.25), (0.3, 0.36, 0.3), k=0.9, soft=30)
        wx, wy = cam((0, 1.65, Z1))
        p.lamp(wx, wy, 260, (0.22, 0.3, 0.55), k=0.9)
        p.emissive(win, (0.5, 0.58, 0.85), 0.6, soft=2)
    return dict(alive=alive, window=win)


# ------------------------------------------------------------------ living room
def moon_patch(cam, corners3, d):
    """Where light through a window (3D corners) lands on the floor, light direction d."""
    out = []
    for c in corners3:
        c = np.asarray(c, float)
        t = -c[1] / d[1]
        out.append(c + np.asarray(d) * t)
    return out


def clock(p, x, y, r, hour=3.0, minute=0.0, lit=0.0):
    face = ellipse(x, y, r, r * 0.97)
    p.fill(ellipse(x, y, r * 1.12, r * 1.09), '#4a3324')
    p.outline(ellipse(x, y, r * 1.12, r * 1.09), w=2.4, sketch=1)
    p.fill(face, '#d8d0bd')
    p.shade(ellipse(x + r * 0.15, y + r * 0.18, r * 0.95, r * 0.9), '#6a6a78', opacity=0.35)
    p.outline(face, w=2.0)
    for k in range(12):
        a = k / 12 * 2 * math.pi
        r0, r1 = (0.78, 0.94) if k % 3 == 0 else (0.86, 0.94)
        p.line([(x + math.sin(a) * r * r0, y - math.cos(a) * r * r0), (x + math.sin(a) * r * r1, y - math.cos(a) * r * r1)],
               w=3.2 if k % 3 == 0 else 1.8, taper=0)
    ah = (hour % 12 + minute / 60) / 12 * 2 * math.pi
    am = minute / 60 * 2 * math.pi
    p.line([(x - math.sin(ah) * r * 0.12, y + math.cos(ah) * r * 0.12), (x + math.sin(ah) * r * 0.52, y - math.cos(ah) * r * 0.52)], w=r * 0.085, taper=0.2)
    p.line([(x - math.sin(am) * r * 0.14, y + math.cos(am) * r * 0.14), (x + math.sin(am) * r * 0.78, y - math.cos(am) * r * 0.78)], w=r * 0.055, taper=0.2)
    p.fill(ellipse(x, y, r * 0.06, r * 0.06), '#1a1410', wobble=0)
    return face


def curtain(p, top_l, top_r, bot_l, bot_r, rng, folds=6, color='#b5b0a3', sway=0.0, sway_dir=1):
    """A thin cotton curtain panel (2D corners) with folds; sway>0 billows it sideways."""
    def P(u, v):
        a = lerp(top_l, top_r, u)
        b = lerp(bot_l, bot_r, u)
        x, y = lerp(a, b, v)
        bulge = sway * math.sin(math.pi * min(1, v * 1.1)) * (0.5 + 0.5 * u) * v
        return (x + sway_dir * bulge, y - abs(bulge) * 0.25 * v)
    outline = [P(u, 0) for u in np.linspace(0, 1, 10)]
    hem = []
    for u in np.linspace(1, 0, 40):
        x, y = P(u, 1)
        hem.append((x, y + 10 * math.sin(u * folds * 2 * math.pi)))
    poly = outline + [P(1, v) for v in np.linspace(0, 1, 20)] + hem + [P(0, v) for v in np.linspace(1, 0, 20)]
    p.fill(poly, color, opacity=0.95)
    for k in range(folds):
        u = (k + 0.5) / folds
        spine = [P(u + 0.03 * math.sin(v * 3 + k), v) for v in np.linspace(0, 1, 12)]
        from .people import ribbon
        p.shade(ribbon(spine, 6, 34), '#3b3a40', opacity=0.42)
        p.line(spine, w=1.6, taper=0.5, alpha=0.8)
    p.outline(poly, w=2.0, sketch=1)
    return poly


def living_room(p, cam, rng, clock_time=(3, 0), sway=0.0, rug=True, lights=True, moon_k=1.0, fan=(-0.45, 2.7), right_curtain=True):
    """Small Indian flat living room at night. Back wall z=4.2, window on the right, sofa on the left."""
    X0, X1, Z1, Y1 = -2.4, 2.4, 4.2, 3.0
    WIN = (0.55, 1.75, 0.85, 2.25)          # window x0, x1, y0, y1 on the back wall
    SOFA = (-1.55, 0.35, 3.45, 4.12)        # sofa x0, x1, z0, z1
    # ceiling + back wall
    ceil = quad(cam, (X0, Y1, 0.4), (X1, Y1, 0.4), (X1, Y1, Z1), (X0, Y1, Z1), 4)
    p.fill(ceil, CEILING)
    p.stains(ceil, '#3b372f', cover=0.34, scale='L', opacity=0.2, soft=0.35)
    wall = quad(cam, (X0, 0, Z1), (X1, 0, Z1), (X1, Y1, Z1), (X0, Y1, Z1))
    p.fill(wall, WALL)
    wall_texture(p, wall, WALL, WALL_DARK, rng, peel=1, cracks=5)
    # left wall
    lw = quad(cam, (X0, 0, 0.2), (X0, 0, Z1), (X0, Y1, Z1), (X0, Y1, 0.2), 4)
    p.fill(lw, WALL_SIDE)
    wall_texture(p, lw, WALL_SIDE, '#3d3529', rng, cracks=2)
    # floor
    fl = quad(cam, (X0, 0, 0.2), (X1, 0, 0.2), (X1, 0, Z1), (X0, 0, Z1), 4)
    p.fill(fl, '#7c6b58')
    p.stains(fl, '#3a3026', cover=0.3, scale='L', opacity=0.16, soft=0.35)
    for i in range(-6, 7):
        edge(p, cam, (i * 0.45, 0, 0.3), (i * 0.45, 0, Z1), w=1.1, alpha=0.4, sketch=0, over=0)
    z = 0.45
    while z < Z1:
        edge(p, cam, (X0, 0, z), (X1, 0, z), w=1.1, alpha=0.4, sketch=0, over=0)
        z += 0.45
    edge(p, cam, (X0, 0, Z1), (X1, 0, Z1), w=2.6)
    edge(p, cam, (X0, 0, Z1), (X0, Y1, Z1), w=2.4)
    edge(p, cam, (X0, Y1, Z1), (X1, Y1, Z1), w=2.4)
    edge(p, cam, (X0, Y1, 0.4), (X0, Y1, Z1), w=2.4)
    # skirting
    sk = quad(cam, (X0, 0, Z1 - 0.01), (X1, 0, Z1 - 0.01), (X1, 0.1, Z1 - 0.01), (X0, 0.1, Z1 - 0.01))
    p.fill(sk, '#3e3a3a')
    # window: dark sky, moon glow, grill
    wx0, wx1, wy0, wy1 = WIN
    frame = quad(cam, (wx0 - 0.08, wy0 - 0.08, Z1), (wx1 + 0.08, wy0 - 0.08, Z1), (wx1 + 0.08, wy1 + 0.08, Z1), (wx0 - 0.08, wy1 + 0.08, Z1))
    p.fill(frame, '#5b4a3c')
    glass = quad(cam, (wx0, wy0, Z1), (wx1, wy0, Z1), (wx1, wy1, Z1), (wx0, wy1, Z1))
    p.fill(glass, '#3d4f78')
    gx0, gy0 = cam((wx0, wy1, Z1)); gx1, gy1 = cam((wx1, wy0, Z1))
    # far buildings silhouette
    sil = [(gx0, gy1)]
    x = gx0
    while x < gx1:
        hgt = rng.uniform(0.15, 0.45) * (gy1 - gy0)
        wdt = rng.uniform(0.12, 0.3) * (gx1 - gx0)
        sil += [(x, gy1 - hgt), (min(gx1, x + wdt), gy1 - hgt)]
        x += wdt
    sil += [(gx1, gy1)]
    p.fill(sil, '#1b2232')
    mx, my = lerp((gx0, gy0), (gx1, gy1), 0.28)
    moon = ellipse(mx, my + (gy1 - gy0) * 0.05, (gx1 - gx0) * 0.09, (gx1 - gx0) * 0.09)
    p.fill(moon, '#e8ecf0')
    for k in range(1, 5):
        x = wx0 + (wx1 - wx0) * k / 5
        edge(p, cam, (x, wy0, Z1 - 0.02), (x, wy1, Z1 - 0.02), w=2.4, sketch=0)
    for y in (wy0 + (wy1 - wy0) * 0.33, wy0 + (wy1 - wy0) * 0.66):
        edge(p, cam, (wx0, y, Z1 - 0.02), (wx1, y, Z1 - 0.02), w=2.0, sketch=0)
    p.outline(glass, w=2.4)
    p.outline(frame, w=2.8, sketch=1)
    # curtains (left panel tied back, right panel swaying)
    ctl = cam((wx0 - 0.25, wy1 + 0.2, Z1 - 0.05)); ctr = cam((wx0 + 0.2, wy1 + 0.2, Z1 - 0.05))
    cbl = cam((wx0 - 0.25, 0.25, Z1 - 0.05)); cbr = cam((wx0 + 0.05, 0.25, Z1 - 0.05))
    curtain(p, ctl, ctr, cbl, cbr, rng, folds=4)
    rtl = cam((wx1 - 0.35, wy1 + 0.2, Z1 - 0.05)); rtr = cam((wx1 + 0.3, wy1 + 0.2, Z1 - 0.05))
    rbl = cam((wx1 - 0.25, 0.25, Z1 - 0.05)); rbr = cam((wx1 + 0.3, 0.25, Z1 - 0.05))
    cur = curtain(p, rtl, rtr, rbl, rbr, rng, folds=5, sway=sway, sway_dir=-1) if right_curtain else None
    rod = cam.line((wx0 - 0.4, wy1 + 0.22, Z1 - 0.05), (wx1 + 0.4, wy1 + 0.22, Z1 - 0.05))
    p.line(rod, w=4.0, taper=0)
    # framed photo and clock
    ph = quad(cam, (-2.0, 1.5, Z1 - 0.02), (-1.45, 1.5, Z1 - 0.02), (-1.45, 2.05, Z1 - 0.02), (-2.0, 2.05, Z1 - 0.02))
    p.fill(ph, '#3b2a1e')
    inner = quad(cam, (-1.94, 1.56, Z1 - 0.025), (-1.51, 1.56, Z1 - 0.025), (-1.51, 1.99, Z1 - 0.025), (-1.94, 1.99, Z1 - 0.025))
    p.fill(inner, '#8d8775')
    cx_, cy_ = cam((-1.72, 1.74, Z1))
    s_ = cam.scale_at((-1.72, 1.74, Z1))
    for dx in (-0.08, 0.08):
        p.fill(ellipse(cx_ + dx * s_, cy_ - 0.06 * s_, 0.035 * s_, 0.045 * s_), '#4a4338')
        p.fill(ellipse(cx_ + dx * s_, cy_ + 0.08 * s_, 0.07 * s_, 0.09 * s_), '#4a4338')
    p.outline(ph, w=2.2)
    p.outline(inner, w=1.4)
    ccx, ccy = cam((-0.55, 2.35, Z1))
    clock(p, ccx, ccy, 0.2 * cam.scale_at((-0.55, 2.35, Z1)), *clock_time)
    # sofa
    sx0, sx1, sz0, sz1 = SOFA
    def fbox(x0, x1, y0, y1, z0, z1, colr, sh='#2a2026', bulge=0.04):
        fs = box_faces(cam, x0, x1, y0, y1, z0, z1)
        for k in ('back', 'left', 'right', 'bottom', 'top', 'front'):
            if k in fs:
                poly = soft_poly(fs[k], bulge)
                p.fill(poly, colr)
                if k in ('front',):
                    p.shade(poly, sh, opacity=0.45)
                if k in ('left', 'right'):
                    p.shade(poly, sh, opacity=0.3)
                p.outline(poly, w=2.0, sketch=1)
        return fs
    sofa_c = '#7d6a4c'
    shadow_floor = quad(cam, (sx0 - 0.3, 0.002, sz0 - 0.15), (sx1 + 0.3, 0.002, sz0 - 0.15), (sx1 + 0.3, 0.002, sz1), (sx0 - 0.3, 0.002, sz1))
    p.spot_black(shadow_floor, opacity=0.55)
    fbox(sx0, sx1, 0.38, 0.95, sz1 - 0.24, sz1, sofa_c)                     # backrest
    fbox(sx0, sx1, 0.08, 0.40, sz0, sz1, sofa_c)                            # base
    for k in range(2):
        a = sx0 + (sx1 - sx0) * k / 2
        fbox(a + 0.01, a + (sx1 - sx0) / 2 - 0.01, 0.40, 0.53, sz0 + 0.02, sz1 - 0.24, '#8c7856', bulge=0.08)
    fbox(sx0 - 0.2, sx0, 0.08, 0.68, sz0 - 0.02, sz1, sofa_c, bulge=0.05)    # armrests
    fbox(sx1, sx1 + 0.2, 0.08, 0.68, sz0 - 0.02, sz1, sofa_c, bulge=0.05)
    for x in (sx0 - 0.15, sx1 + 0.15):
        for z in (sz0 + 0.05,):
            p.fill(quad(cam, (x - 0.03, 0, z), (x + 0.03, 0, z), (x + 0.03, 0.08, z), (x - 0.03, 0.08, z)), '#241a14')
    # side table with a glass of water
    fbox(sx1 + 0.35, sx1 + 0.8, 0.0, 0.55, sz0 + 0.1, sz0 + 0.55, '#4b3626')
    gx, gy = cam((sx1 + 0.57, 0.55, sz0 + 0.3))
    gs = cam.scale_at((sx1 + 0.57, 0.55, sz0 + 0.3))
    gl = [(gx - 0.035 * gs, gy - 0.13 * gs), (gx + 0.035 * gs, gy - 0.13 * gs), (gx + 0.028 * gs, gy), (gx - 0.028 * gs, gy)]
    p.fill(gl, '#9fb0c0', opacity=0.6)
    p.outline(gl, w=1.4)
    # rug
    if rug:
        rg = quad(cam, (-1.4, 0.003, 1.6), (0.7, 0.003, 1.6), (0.7, 0.003, 3.3), (-1.4, 0.003, 3.3), 3)
        p.fill(rg, '#6b4a3c')
        inner = quad(cam, (-1.25, 0.004, 1.72), (0.55, 0.004, 1.72), (0.55, 0.004, 3.18), (-1.25, 0.004, 3.18), 3)
        p.shade(inner, '#33231e', opacity=0.45)
        p.outline(inner, w=1.4, alpha=0.7)
        p.outline(rg, w=1.8)
    # ceiling fan (still)
    fc = np.array([fan[0], Y1, fan[1]]) if fan else None
    if fan:
        rod = cam.line(fc, fc + [0, -0.38, 0], 4)
        p.line(rod, w=5, taper=0)
        hub = fc + [0, -0.42, 0]
    for k in (range(3) if fan else []):
        ang = math.radians(20 + k * 120)
        d1 = np.array([math.cos(ang), 0, math.sin(ang)])
        d2 = np.array([-math.sin(ang), 0, math.cos(ang)])
        blade = [hub + d1 * 0.12 + d2 * 0.04, hub + d1 * 0.62 + d2 * 0.07, hub + d1 * 0.64 - d2 * 0.07, hub + d1 * 0.12 - d2 * 0.04]
        bp = soft_poly([cam(q) for q in blade], 0.05)
        p.fill(bp, '#4a4640')
        p.outline(bp, w=1.8)
    if fan:
        hx, hy = cam(hub)
        hs = cam.scale_at(hub)
        hubp = ellipse(hx, hy, 0.13 * hs, 0.06 * hs)
        p.fill(hubp, '#5c574e')
        p.outline(hubp, w=2.0)
    info = dict(window=glass, curtain=cur, moon=moon, sofa=SOFA, fbox=fbox)
    if lights:
        d = np.array([-0.55, -0.62, -0.56])
        d /= np.linalg.norm(d)
        corners = [(wx0, wy0, Z1), (wx1, wy0, Z1), (wx1, wy1, Z1), (wx0, wy1, Z1)]
        patch3 = moon_patch(cam, corners, d)
        patch = [cam(q) for q in patch3]
        p.light_add(patch, (0.55, 0.62, 0.85), k=0.9 * moon_k, soft=18)
        for k in range(1, 5):
            x = wx0 + (wx1 - wx0) * k / 5
            bar = moon_patch(cam, [(x - 0.02, wy0, Z1), (x + 0.02, wy0, Z1), (x + 0.02, wy1, Z1), (x - 0.02, wy1, Z1)], d)
            p.shadow([cam(q) for q in bar], k=0.6, soft=3)
        shaft = [cam(corners[0]), cam(corners[3]), cam(corners[2]), patch[2], patch[1], patch[0]]
        p.light_add([cam(corners[3]), cam(corners[2]), patch[1], patch[0]], (0.25, 0.3, 0.45), k=0.35 * moon_k, soft=40)
        p.emissive(glass, (0.42, 0.5, 0.75), 0.75, soft=2)
        p.emissive(moon, (1, 1, 1), 1.25, soft=2)
        p.glow(*np.mean(np.asarray(moon), 0), 120, (0.6, 0.7, 0.9), k=0.5)
        # moonlight through the sheer curtain
        if cur is not None:
            p.light_add(cur, (0.3, 0.35, 0.5), k=0.5 * moon_k, soft=12)
        info['patch'] = patch
    return info
