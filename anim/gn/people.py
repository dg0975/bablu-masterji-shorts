"""Characters drawn with code: Rohan (25, slim, wavy black hair, stubble, mustard t-shirt) and the
old woman (very thin, white cotton saree, grey hair in a bun, eyes hidden in shadow).

Every part is designed in a local frame (pixels at scale 1, head ~300 px tall) and placed with Tx.
"""
import math
import numpy as np

from .geom import catmull, ellipse, bez, tf, lerp, rrect

SKIN = '#ae8669'
SKIN_SH = '#573f33'
HAIR = '#121013'
SHIRT = '#b38a3a'
SHIRT_SH = '#5a4321'
PANTS = '#6f6d68'
SAREE = '#ddd7c9'
SAREE_SH = '#7f7a6e'
OLD_SKIN = '#ad8c74'
GREY_HAIR = '#bdbab2'
PANTS_SH = '#3c3b38'
GRIME = '#6b5524'
HAIR_HI = '#5c6170'


class Tx:
    """Local -> canvas affine transform. Tx(x, y, s, rot, flip, sx, sy): scale (with squash/stretch),
    rotate (degrees, clockwise on screen), mirror, then move to (x, y). Children via sub()."""

    def __init__(self, x=0.0, y=0.0, s=1.0, rot=0.0, flip=False, sx=1.0, sy=1.0, M=None):
        if M is None:
            a = math.radians(rot)
            R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
            S = np.diag([s * sx * (-1 if flip else 1), s * sy])
            M = np.zeros((2, 3))
            M[:, :2] = R @ S
            M[:, 2] = (x, y)
        self.M = M
        self.s = math.sqrt(abs(np.linalg.det(M[:, :2])))
        self.flip = np.linalg.det(M[:, :2]) < 0

    def __call__(self, pts):
        P = np.asarray(pts, float).reshape(-1, 2)
        Q = P @ self.M[:, :2].T + self.M[:, 2]
        return [tuple(q) for q in Q]

    def pt(self, x, y):
        return self([(x, y)])[0]

    def w(self, v):
        return v * self.s

    def sub(self, x, y, s=1.0, rot=0.0, sx=1.0, sy=1.0):
        """Child transform for a part attached at local (x, y), rotated / scaled in the parent's frame."""
        C = Tx(x, y, s, rot, False, sx, sy).M
        M = np.zeros((2, 3))
        M[:, :2] = self.M[:, :2] @ C[:, :2]
        M[:, 2] = self.M[:, :2] @ C[:, 2] + self.M[:, 2]
        return Tx(M=M)

    def about(self, px, py, rot=0.0, sx=1.0, sy=1.0):
        """Same frame, but rotated / scaled about the local point (px, py) (bending at a joint, breathing)."""
        return self.sub(px, py, 1.0, rot, sx, sy).sub(-px, -py)


def mir(pts):
    return [(-x, y) for x, y in pts]


def sym(right_half):
    """Closed outline from its right half (top -> bottom); mirrored for the left half."""
    left = [(-x, y) for x, y in reversed(right_half)]
    return right_half + left


def ribbon(spine, w0, w1, n=8):
    """Tapered band along a curve (hair locks, saree folds, fingers)."""
    from .geom import resample
    sp = catmull(spine, n=n) if len(spine) > 2 else spine
    q = resample(sp, 2.0)
    if len(q) < 2:
        return []
    t = np.gradient(q, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-6
    nv = np.stack([-t[:, 1], t[:, 0]], 1)
    w = np.linspace(w0, w1, len(q))[:, None] / 2
    left = q + nv * w
    right = q - nv * w
    return [tuple(v) for v in left] + [tuple(v) for v in right[::-1]]


def scallop(pts, amp=6.0, every=26.0, closed=True, rng=None):
    """Bumpy outline (curly / wavy hair edge)."""
    from .geom import resample
    rng = rng or np.random.default_rng(0)
    q = resample(pts + ([pts[0]] if closed else []), every)
    c = np.mean(q, 0)
    keys = []
    for i in range(len(q) - (1 if closed else 0)):
        a = q[i]
        b = q[(i + 1) % len(q)]
        mid = (a + b) / 2
        d = mid - c
        d /= np.linalg.norm(d) + 1e-6
        keys.append(tuple(a))
        keys.append(tuple(mid + d * amp * rng.uniform(0.5, 1.3)))
    return catmull(keys, closed=closed, n=5)


# ======================================================================= ROHAN: front head
def rohan_head_front(p, T, expr='scared', rng=None, shade_side=-1, wet=False, gaze=(0, 0)):
    """Front view head (Gemini look): lean face, tired almond eyes, thick worried brows, long nose, stubble, big
    ears, long neck, messy wavy hair. Local frame: eyes at y=-10, chin at y=121, crown about y=-160."""
    rng = rng or np.random.default_rng(1)
    W = T.w
    side = shade_side
    wide = expr == 'scared'
    sleep = expr == 'sleep'
    # neck: long and lean; its bottom follows the t-shirt collar
    neck = catmull([(-35, 60), (-37, 128), (-44, 150), (0, 176), (44, 150), (37, 128), (35, 60)], closed=True, n=7)
    p.fill(T(neck), SKIN)
    p.shade(T(catmull([(-40, 74), (40, 74), (40, 126), (0, 146), (-40, 126)], closed=True, n=6)), SKIN_SH, opacity=0.75)
    p.shade(T([(side * 36, 70), (side * 44, 150), (side * 16, 168), (side * 14, 110)]), SKIN_SH, opacity=0.35)
    for sx in (-1, 1):
        p.line(T(catmull([(sx * 30, 104), (sx * 20, 136), (sx * 7, 166)], n=6)), w=W(1.3), alpha=0.5, taper=0.7)
    p.line(T(catmull([(-6, 142), (0, 134), (6, 142)], n=5)), w=W(1.3), alpha=0.6)
    p.line(T([(-35, 92), (-37, 128), (-44, 150)]), w=W(2.4))
    p.line(T([(35, 92), (37, 128), (44, 150)]), w=W(2.0))
    # ears: big, a little out from the head
    ear = catmull([(62, -26), (77, -40), (89, -26), (89, 4), (81, 32), (66, 40)], n=8)
    inner = catmull([(70, -20), (80, -24), (81, 2), (73, 24)], n=6)
    for M in (lambda q: q, mir):
        p.fill(T(M(ear)), SKIN)
        p.shade(T(M(catmull([(68, -22), (80, -26), (82, 4), (74, 30), (66, 26)], closed=True, n=6))), SKIN_SH, opacity=0.5)
        p.line(T(M(ear)), w=W(2.1), taper=0.3)
        p.line(T(M(inner)), w=W(1.1), alpha=0.75)
    # face: long and lean, hollow cheeks
    fr = [(0, -104), (38, -100), (58, -84), (66, -50), (67, -14), (65, 20), (60, 50), (50, 78), (34, 102), (16, 117), (0, 121)]
    face = catmull(sym(fr), closed=True, n=8)
    p.fill(T(face), SKIN)
    sh_half = catmull([(side * 6, -104), (side * 38, -100), (side * 58, -84), (side * 66, -50), (side * 67, -14),
                       (side * 65, 20), (side * 60, 50), (side * 50, 78), (side * 34, 102), (side * 12, 119),
                       (side * 20, 96), (side * 36, 66), (side * 42, 30), (side * 46, -4), (side * 40, -40),
                       (side * 22, -76)], closed=True, n=6)
    p.shade(T(sh_half), SKIN_SH, opacity=0.36)
    p.hatch(T(sh_half), angle=62, sp=max(3.0, W(7)), w=max(1, W(0.8)), alpha=0.18, seg=(W(20), W(60)))
    for sx in (-1, 1):
        op = 0.34 if sx == side else 0.2
        p.shade(T(catmull([(sx * 10, -34), (sx * 34, -40), (sx * 58, -30), (sx * 56, 2), (sx * 34, 6), (sx * 12, -4)],
                          closed=True, n=6)), SKIN_SH, opacity=op)                       # eye socket
        p.shade(T(catmull([(sx * 16, 2), (sx * 32, 10), (sx * 48, 4), (sx * 34, 16)], closed=True, n=5)), SKIN_SH, opacity=0.28)
        p.shade(T(catmull([(sx * 46, 18), (sx * 63, 24), (sx * 58, 62), (sx * 44, 46)], closed=True, n=6)), SKIN_SH,
                opacity=op * 0.8)                                                         # hollow under the cheekbone
    p.shade(T(catmull([(side * 4, -40), (side * 14, -36), (side * 16, 30), (side * 10, 42), (side * 2, 40)], closed=True, n=6)),
            SKIN_SH, opacity=0.32)                                                        # nose side
    p.shade(T(catmull([(-50, 78), (-30, 104), (0, 124), (30, 104), (50, 78), (34, 96), (0, 112), (-34, 96)], closed=True, n=6)),
            SKIN_SH, opacity=0.3)
    # stubble and a thin moustache shadow
    stub = catmull([(-64, 24), (-58, 54), (-48, 80), (-32, 104), (-14, 118), (0, 121), (14, 118), (32, 104), (48, 80),
                    (58, 54), (64, 24), (50, 44), (36, 74), (20, 88), (0, 92), (-20, 88), (-36, 74), (-50, 44)], closed=True, n=6)
    p.shade(T(stub), '#2f2a33', opacity=0.22)
    lip_area = catmull([(-26, 60), (0, 55), (26, 60), (22, 70), (0, 68), (-22, 70)], closed=True, n=6)
    p.shade(T(lip_area), '#2f2a33', opacity=0.34)
    p.dots(T(stub), n=240, r=(W(0.3), W(0.6)), alpha=0.32)
    p.dots(T(lip_area), n=60, r=(W(0.3), W(0.6)), alpha=0.4)
    # eyes: almond, the upper lid covers the top of the iris (tired look); wider when scared
    for sx in (-1, 1):
        M = (lambda q: q) if sx > 0 else mir
        ex, ey = 30, -10
        if sleep:
            p.line(T(catmull(M([(ex - 18, ey + 1), (ex, ey + 5), (ex + 19, ey)]), n=6)), w=W(2.6), taper=0.5)
            p.line(T(catmull(M([(ex - 13, ey + 11), (ex, ey + 14), (ex + 14, ey + 9)]), n=6)), w=W(1.0), taper=0.7, alpha=0.6)
            continue
        o = 10.5 if wide else 8.0
        up = [(ex - 19, ey + 1), (ex - 8, ey - o), (ex + 7, ey - o - 0.5), (ex + 19, ey - 2)]
        lo = [(ex + 19, ey - 2), (ex + 8, ey + 6), (ex - 8, ey + 6.5), (ex - 19, ey + 1)]
        eye = catmull(M(up) + M(lo), closed=True, n=6)
        p.fill(T(eye), '#c8bdab', wobble=0.4)
        p.shade(T(catmull(M(up) + M([(ex + 14, ey - 4), (ex - 14, ey - 4)]), closed=True, n=6)), '#6f6a70', opacity=0.4, wobble=0.3)
        ix, iy = sx * (ex - 1) + gaze[0], ey - (0.5 if wide else 1.5) + gaze[1]
        ir = 8.0 if wide else 8.6
        p.fill(T(ellipse(ix, iy, ir, ir)), '#3a2416', wobble=0.3)
        p.fill(T(ellipse(ix, iy, ir * 0.48, ir * 0.48)), '#0b0806', wobble=0.2, edge=0.1)
        p.fill(T(ellipse(ix - 2, iy - 2.5, 1.8, 1.8)), '#f6f0e2', wobble=0.1, edge=0)
        # upper lid skin over the iris top, then the lid line and the crease
        lid = catmull(M(up) + M([(ex + 16, ey - o - 7), (ex, ey - o - 9), (ex - 16, ey - o - 5)]), closed=True, n=6)
        p.fill(T(lid), SKIN, wobble=0.3)
        p.shade(T(lid), SKIN_SH, opacity=0.45, wobble=0.3)
        p.line(T(catmull(M(up), n=6)), w=W(3.0), taper=0.45)
        p.line(T(catmull(M([(ex + 17, ey - 2), (ex + 23, ey - 4)]), n=3)), w=W(1.6), taper=0.8)
        p.line(T(catmull(M(lo), n=6)), w=W(1.3), taper=0.6, alpha=0.8)
        p.line(T(catmull(M([(ex - 16, ey - o - 5), (ex, ey - o - 9), (ex + 17, ey - o - 6)]), n=6)), w=W(1.3), taper=0.6, alpha=0.8)
        for k, dy in enumerate((12, 18)):
            p.line(T(catmull(M([(ex - 14 + 3 * k, ey + dy), (ex + 1, ey + dy + 4), (ex + 15 - 2 * k, ey + dy - 1)]), n=6)),
                   w=W(1.0), taper=0.7, alpha=0.6 - 0.2 * k)
    # brows: thick, inner ends raised (worried)
    r = 9 if wide else 4
    for sx in (-1, 1):
        M = (lambda q: q) if sx > 0 else mir
        b = [(7, -40 - r), (24, -48 - r * 0.5), (44, -46), (62, -34), (60, -29), (44, -38), (25, -39 - r * 0.4), (8, -34 - r)]
        p.fill(T(catmull(M(b), closed=True, n=5)), HAIR, wobble=0.7)
        for k in range(7):
            t = 0.08 + 0.13 * k
            x0, y0 = lerp(b[0], b[3], t)
            p.line(T(M([(x0, y0 + 4), (x0 + 7, y0 - 3)])), w=W(1.0), alpha=0.55)
    p.line(T(catmull([(-6, -50), (-4, -40)], n=3)), w=W(1.1), alpha=0.55)
    p.line(T(catmull([(6, -50), (4, -40)], n=3)), w=W(1.1), alpha=0.55)
    if wide:
        for y in (-64, -76):
            p.line(T(catmull([(-22, y + 3), (0, y), (22, y + 3)], n=6)), w=W(1.0), alpha=0.42, taper=0.8)
    # nose: long and straight
    p.line(T(catmull([(side * 9, -30), (side * 11, 0), (side * 13, 30)], n=6)), w=W(1.2), alpha=0.55, taper=0.8)
    p.line(T(catmull([(-15, 34), (-21, 44), (-13, 52), (-4, 50)], n=6)), w=W(2.1), taper=0.4)
    p.line(T(catmull([(15, 34), (21, 44), (13, 52), (4, 50)], n=6)), w=W(1.8), taper=0.4)
    for sx in (-1, 1):
        p.fill(T(ellipse(sx * 8, 49, 4.2, 2.2, rot=sx * 0.3)), '#1a100c', wobble=0.2)
        p.line(T(catmull([(sx * 22, 50), (sx * 30, 66), (sx * 32, 82)], n=6)), w=W(1.2), alpha=0.45, taper=0.7)
    p.fill(T(ellipse(2, 40, 5, 3.5)), '#bf8f6c', wobble=0.2, edge=0.1)
    # mouth: thin lips, slightly open when scared
    if wide:
        mouth = catmull([(-18, 77), (-7, 73), (0, 74), (7, 73), (18, 77), (10, 84), (0, 86), (-10, 84)], closed=True, n=6)
        p.fill(T(mouth), '#2a1210')
        p.fill(T(catmull([(-11, 77), (0, 76), (11, 77), (8, 79), (0, 79.5), (-8, 79)], closed=True, n=5)), '#cfc4b0', wobble=0.2)
        p.line(T(catmull([(-20, 77), (-8, 72), (0, 74), (8, 72), (20, 77)], n=6)), w=W(2.1))
        p.line(T(catmull([(-11, 89), (0, 92), (11, 89)], n=6)), w=W(1.4), taper=0.6, alpha=0.8)
    else:
        p.line(T(catmull([(-19, 77), (-7, 74), (0, 76), (7, 74), (19, 77)], n=6)), w=W(2.0))
        p.line(T(catmull([(-10, 87), (0, 89), (10, 87)], n=6)), w=W(1.3), taper=0.6, alpha=0.75)
    p.shade(T(catmull([(-14, 90), (0, 95), (14, 90), (0, 101)], closed=True, n=5)), SKIN_SH, opacity=0.4)
    # face outline, heavier on the shadow side
    for sx in (-1, 1):
        M = (lambda q: q) if sx > 0 else mir
        p.line(T(M(catmull(fr[1:], n=8))), w=W(2.8 if sx == side else 1.9), taper=0.3, sketch=1)
    hair_poly = rohan_hair_front(p, T, rng)
    if wet:
        for x, y, sc in ((54, -62, 1.0), (-50, -56, 0.8)):
            drop = catmull([(x, y - 9 * sc), (x + 5 * sc, y + 3 * sc), (x, y + 8 * sc), (x - 5 * sc, y + 3 * sc)], closed=True, n=5)
            p.fill(T(drop), '#c9d6dc', wobble=0.2)
            p.line(T(drop), w=W(1.2), closed=True)
    return dict(face=T(face), hair=hair_poly, neck=T(neck))


def rohan_hair_front(p, T, rng):
    """Messy, thick, wavy black hair (Gemini look): volume on top, locks falling over the forehead, curls over the
    ears, blue-grey highlight strands."""
    W = T.w
    base = [(-80, -26), (-94, -84), (-88, -142), (-60, -188), (-10, -208), (44, -202), (80, -172), (96, -118), (88, -26),
            (72, -58), (54, -90), (14, -102), (-30, -98), (-66, -74)]
    hair = scallop(catmull(base, closed=True, n=6), amp=6, every=36, rng=rng)
    p.fill(T(hair), HAIR, wobble=1.2, edge=0.15)
    # locks over the forehead, each ending in a small curl
    locks = (([(50, -140), (30, -112), (10, -94), (0, -76), (8, -62)], 34),
             ([(14, -152), (-12, -126), (-30, -104), (-38, -82), (-30, -70)], 34),
             ([(-24, -156), (-54, -128), (-70, -98), (-72, -70), (-64, -58)], 28),
             ([(74, -132), (66, -104), (62, -80), (68, -64)], 24),
             ([(34, -166), (60, -140), (66, -112)], 22))
    for spine, w0 in locks:
        p.fill(T(ribbon(catmull(spine, n=4), w0, 3)), HAIR, wobble=0.6)
    for sx in (-1, 1):
        M = (lambda q: q) if sx > 0 else mir
        p.fill(T(M(catmull([(62, -74), (84, -70), (92, -40), (84, -12), (70, -18), (66, -44)], closed=True, n=5))), HAIR, wobble=0.6)
        p.fill(T(M(ribbon([(84, -104), (98, -80), (94, -52)], 18, 3))), HAIR, wobble=0.6)
    # a few loose waves breaking the outline on top
    for k in range(5):
        a = math.radians(-150 + 120 * (k + rng.uniform(-0.3, 0.3)) / 4)
        cx, cy = 4 + 78 * math.cos(a), -112 + 82 * math.sin(a)
        d = 1 if math.cos(a) > 0 else -1
        p.fill(T(ribbon(catmull([(cx - d * 6, cy + 6), (cx + d * 12, cy - 8), (cx + d * 26, cy - 4), (cx + d * 30, cy + 8)], n=3),
                        14, 2)), HAIR, wobble=0.4)
    # highlights along the flow and dark inner strands
    for k in range(26):
        x0 = rng.uniform(-62, 66)
        y0 = -176 + abs(x0) * 0.35 + rng.uniform(-4, 34)
        d = -1 if x0 > 10 else 1
        spine = [(x0, y0), (x0 + d * (12 + rng.uniform(0, 8)), y0 + 16), (x0 + d * (16 + rng.uniform(0, 10)), y0 + 34)]
        p.wash(T(ribbon(spine, 4.0, 1.0)), HAIR_HI, opacity=0.55, wobble=0.3)
    for k in range(14):
        x0 = rng.uniform(-60, 64)
        y0 = -170 + abs(x0) * 0.3 + rng.uniform(0, 40)
        d = -1 if x0 > 10 else 1
        p.line(T(catmull([(x0, y0), (x0 + d * 12, y0 + 16), (x0 + d * 18, y0 + 36)], n=5)), w=W(1.0), alpha=0.6, taper=0.8)
    p.line(T(catmull(base[:9], n=8)), w=W(2.3), sketch=1)
    return T(hair)


# ======================================================================= ROHAN: torso, front
def rohan_torso_front(p, T, rng=None, hold_phone=True):
    """Lean young man, sloped shoulders, a mustard t-shirt with grime stains, both hands holding a phone at the
    chest. Same local frame as rohan_head_front (attach both with the same Tx). Returns phone geometry."""
    rng = rng or np.random.default_rng(2)
    W = T.w
    R = [(40, 146), (88, 160), (136, 178), (170, 206), (184, 250), (182, 304), (170, 356), (158, 450), (152, 560), (156, 900)]
    torso = catmull(R + [(-x, y) for x, y in reversed(R)], closed=True, n=8)
    p.fill(T(torso), SHIRT)
    p.stains(T(torso), GRIME, cover=0.32, scale='M', opacity=0.32)
    p.stains(T(torso), GRIME, cover=0.18, scale='S', opacity=0.28)
    for sx, op in ((-1, 0.5), (1, 0.32)):
        M = (lambda q: q) if sx > 0 else mir
        p.shade(T(M(catmull([(178, 270), (132, 320), (114, 520), (128, 900), (156, 900), (152, 560), (170, 356)], closed=True, n=6))),
                SHIRT_SH, opacity=op)
    p.shade(T(catmull([(-40, 160), (40, 160), (60, 210), (0, 226), (-60, 210)], closed=True, n=6)), SHIRT_SH, opacity=0.3)
    collar = catmull([(-46, 148), (-24, 166), (0, 172), (24, 166), (46, 148), (54, 156), (26, 181), (0, 189), (-26, 181), (-54, 156)],
                     closed=True, n=6)
    p.fill(T(collar), '#9c7630')
    p.outline(T(collar), w=W(1.7))
    p.line(T(catmull([(-48, 154), (-24, 174), (0, 180), (24, 174), (48, 154)], n=6)), w=W(0.9), alpha=0.5)
    for fold in ([(-118, 236), (-90, 286), (-74, 340)], [(120, 236), (92, 288), (78, 344)], [(-96, 560), (-74, 640), (-80, 760)],
                 [(96, 560), (80, 650), (86, 780)], [(-20, 500), (-4, 580)], [(40, 430), (16, 470)]):
        p.line(T(catmull(fold, n=6)), w=W(1.5), taper=0.6, alpha=0.7)
        p.shade(T(ribbon([(x + 6, y + 4) for x, y in fold], 12, 2)), SHIRT_SH, opacity=0.3)
    p.line(T(catmull([(-x, y) for x, y in R], n=8)), w=W(2.6), sketch=1)
    p.line(T(catmull(R, n=8)), w=W(2.2), sketch=1)
    if not hold_phone:
        return None
    PT = T.sub(0, 360, 1.0, -3)
    for sx in (-1, 1):
        M = (lambda q: q) if sx > 0 else mir
        # the arm: one tube from the shoulder (hidden in the sleeve) to the wrist at the phone
        S, E, Wr = np.array([168.0, 236.0]), np.array([196.0, 466.0]), np.array([70.0, 418.0])
        limb_chain(p, T, M(mid5(S, E, Wr)), [96, 102, 82, 84, 62], SKIN, sh_side=sx, sh_op=0.38)
        # the sleeve is built round the arm itself, so the arm comes out of its hem (never beside it)
        u = (E - S) / np.linalg.norm(E - S)
        nv = np.array([u[1], -u[0]])                     # outward
        hem_c = S + (E - S) * 0.42
        top_o, top_i = S - u * 58 + nv * 52, S - u * 40 - nv * 46
        hem_o, hem_i = hem_c + nv * 64, hem_c - nv * 62
        slv = catmull([tuple(top_i), tuple(top_o), tuple(S + nv * 62), tuple(hem_o), tuple(hem_c + u * 6), tuple(hem_i),
                       tuple(S - nv * 52)], closed=True, n=5)
        p.fill(T(M(slv)), SHIRT)
        p.stains(T(M(slv)), GRIME, cover=0.3, scale='S', opacity=0.3)
        p.shade(T(M(catmull([tuple(S + nv * 40), tuple(S + nv * 62), tuple(hem_o), tuple(hem_c + nv * 20)], closed=True, n=4))),
                SHIRT_SH, opacity=0.4)
        p.line(T(M(catmull([tuple(top_o), tuple(S + nv * 62), tuple(hem_o)], n=5))), w=W(2.2), sketch=1)
        p.line(T(M(catmull([tuple(hem_o), tuple(hem_c + u * 6), tuple(hem_i)], n=4))), w=W(1.9))
        p.line(T(M(catmull([tuple(hem_i), tuple(S - nv * 52)], n=3))), w=W(1.3), alpha=0.6)
    # phone, back towards the viewer
    phone = rrect(-48, -100, 48, 100, 12)
    p.fill(PT(phone), '#1c1f26')
    p.shade(PT(rrect(-42, -94, 42, 94, 10)), '#05070a', opacity=0.4)
    p.fill(PT(rrect(-36, -88, -4, -56, 7)), '#2d313a')
    for cx, cy in ((-26, -78), (-13, -78), (-26, -65)):
        p.fill(PT(ellipse(cx, cy, 5, 5)), '#0a0b0e', wobble=0.2)
        p.fill(PT(ellipse(cx - 1.2, cy - 1.2, 1.3, 1.3)), '#9aa4b8', wobble=0, edge=0)
    p.outline(PT(phone), w=W(2.4))
    # hands: one piece each (wrist, palm and fingers curling over the back of the phone), joined to the forearm
    hands = []
    for sx in (-1, 1):
        M = (lambda q: q) if sx > 0 else mir
        hand = catmull(M([(78, 96), (82, 40), (78, -20), (70, -44), (52, -54), (24, -46), (20, -28), (26, -6), (22, 18),
                          (26, 40), (36, 62), (50, 80), (56, 100)]), closed=True, n=6)
        hands.append(PT(hand))
        p.fill(PT(hand), SKIN)
        p.shade(PT(M(catmull([(78, 96), (82, 40), (78, -20), (66, -20), (64, 60), (60, 100)], closed=True, n=5))), SKIN_SH,
                opacity=0.4)
        p.line(PT(catmull(M([(56, 100), (50, 80), (36, 62), (26, 40), (22, 18), (26, -6), (20, -28), (24, -46), (52, -54),
                             (70, -44), (78, -20), (82, 40), (78, 96)]), n=6)), w=W(1.8))
        for fy in (-24, 0, 24):                          # gaps between the fingers
            p.line(PT(catmull(M([(46, fy - 2), (32, fy + 1), (22, fy + 4)]), n=4)), w=W(1.3), alpha=0.8, taper=0.5)
        for fy in (-36, -12, 12, 36):                    # nails
            p.fill(PT(ellipse(sx * 27, fy, 4.0, 3.2)), '#c9a58a', wobble=0.2)
        p.line(PT(catmull(M([(70, 70), (66, 40), (68, 10)]), n=4)), w=W(1.0), alpha=0.5)
    return dict(phone=PT(phone), center=PT.pt(0, 0), top=PT.pt(0, -100), hands=hands)


# ======================================================================= ROHAN: profile head
def rohan_head_profile(p, T, eyes='closed', rng=None, stubble=True, mouth='closed', brow=0.0):
    """Profile facing +x (Gemini look): long straight nose, lean jaw, tired almond eye, thick brow, big ear, long
    neck with an Adam's apple, thick wavy hair falling over the forehead. Eye at about (50, -12); neck towards +y.
    Rotate T to lie down."""
    rng = rng or np.random.default_rng(4)
    W = T.w
    neck = catmull([(26, 112), (38, 150), (34, 200), (-50, 204), (-58, 104)], n=6)
    p.fill(T(neck + [(0, 60)]), SKIN)
    p.shade(T(catmull([(22, 116), (36, 200), (-4, 202), (-6, 128)], closed=True, n=5)), SKIN_SH, opacity=0.45)
    face_pts = [(40, -122), (58, -86), (66, -46), (60, -24), (68, -6), (86, 24), (96, 38), (84, 48), (70, 50),
                (73, 60), (68, 68), (72, 77), (65, 88), (69, 102), (60, 118), (34, 124), (-6, 110), (-28, 92),
                (-62, 88), (-92, 30), (-98, -40), (-70, -122), (-10, -152)]
    face = catmull(face_pts, closed=True, n=7)
    p.fill(T(face), SKIN)
    p.shade(T(catmull([(-30, 94), (-6, 110), (34, 124), (58, 118), (38, 108), (8, 98), (-14, 80)], closed=True, n=5)), SKIN_SH,
            opacity=0.42)
    p.shade(T(catmull([(16, 22), (52, 30), (48, 72), (10, 64)], closed=True, n=5)), SKIN_SH, opacity=0.22)
    p.shade(T(catmull([(30, -34), (60, -30), (62, -4), (36, 2)], closed=True, n=5)), SKIN_SH, opacity=0.34)
    p.shade(T(catmull([(60, -22), (86, 26), (80, 44), (64, 30)], closed=True, n=5)), SKIN_SH, opacity=0.18)
    p.hatch(T(catmull([(-84, -20), (-40, -30), (-20, 40), (-30, 90), (-72, 80)], closed=True, n=5)), angle=60,
            sp=max(3.0, W(7)), w=max(1, W(0.8)), alpha=0.16, seg=(W(20), W(60)))
    if stubble:
        stub = catmull([(70, 82), (69, 102), (60, 118), (34, 124), (-6, 110), (-22, 88), (10, 82), (40, 78)], closed=True, n=5)
        p.shade(T(stub), '#2f2a33', opacity=0.18)
        p.dots(T(stub), n=110, r=(W(0.3), W(0.6)), alpha=0.32)
        p.shade(T(catmull([(69, 52), (74, 59), (60, 62)], closed=True, n=4)), '#2f2a33', opacity=0.3)
    # ear: big
    ear = ellipse(-26, 10, 21, 36, rot=0.25)
    p.fill(T(ear), SKIN)
    p.shade(T(ellipse(-24, 12, 12, 24, rot=0.25)), SKIN_SH, opacity=0.45)
    p.outline(T(ear), w=W(1.9))
    p.line(T(catmull([(-30, -12), (-17, -14), (-15, 12), (-24, 32)], n=5)), w=W(1.1), alpha=0.7)
    # eye
    if eyes == 'closed':
        p.line(T(catmull([(36, -12), (47, -7), (59, -9)], n=6)), w=W(2.5), taper=0.5)
        p.line(T(catmull([(40, -3), (50, 0), (57, -3)], n=5)), w=W(1.0), alpha=0.5, taper=0.7)
        for k in range(4):
            x = 42 + k * 4.5
            p.line(T([(x, -8), (x + 1.5, -3)]), w=W(1.0), alpha=0.8)
    else:
        wide = eyes == 'wide'
        o = 11 if wide else 7
        eye = catmull([(39, -11), (50, -11 - o), (63, -12), (52, -2)], closed=True, n=5)
        p.fill(T(eye), '#c8bdab', wobble=0.3)
        p.fill(T(ellipse(56, -12, 4.2, 5.6)), '#3a2416', wobble=0.15)
        p.fill(T(ellipse(57, -12, 2.0, 2.8)), '#0b0806', wobble=0.1)
        if not wide:
            lid = catmull([(38, -11), (50, -18), (64, -12), (62, -22), (48, -26), (36, -18)], closed=True, n=5)
            p.fill(T(lid), SKIN, wobble=0.2)
            p.shade(T(lid), SKIN_SH, opacity=0.4)
        p.line(T(catmull([(37, -11), (50, -11 - o - 1), (64, -12)], n=5)), w=W(2.6), taper=0.5)
        p.line(T(catmull([(40, -1), (52, 0), (61, -5)], n=4)), w=W(1.1), alpha=0.7)
        p.line(T(catmull([(38, -20 - o * 0.6), (50, -26 - o * 0.6), (60, -21 - o * 0.5)], n=4)), w=W(1.1), alpha=0.6)
        p.line(T(catmull([(40, 6), (50, 9), (58, 5)], n=4)), w=W(0.9), alpha=0.5)
    by = -brow * 10
    p.fill(T(catmull([(28, -40 + by), (48, -49 + by * 1.3), (68, -41 + by * 0.6), (66, -34 + by * 0.6), (48, -40 + by * 1.3),
                      (30, -33 + by)], closed=True, n=5)), HAIR, wobble=0.5)
    # nose / mouth details
    p.line(T(catmull([(78, 43), (69, 41), (67, 47)], n=4)), w=W(1.7))
    if mouth == 'open':
        p.fill(T(catmull([(72, 64), (66, 62), (58, 66), (60, 80), (68, 84), (72, 78)], closed=True, n=5)), '#2a1210', wobble=0.2)
        p.line(T(catmull([(72, 64), (64, 62), (58, 66)], n=4)), w=W(1.7))
    else:
        p.line(T(catmull([(71, 68), (62, 69), (56, 67)], n=4)), w=W(1.9), taper=0.5)
    p.line(T(catmull([(54, 40), (52, 58), (56, 74)], n=5)), w=W(1.1), alpha=0.5, taper=0.7)
    # face contour ink (front), throat with the Adam's apple, back of the neck
    p.line(T(catmull(face_pts[:18], n=7)), w=W(2.4), taper=0.3, sketch=1)
    p.line(T(catmull([(26, 118), (38, 150), (34, 200)], n=5)), w=W(1.8))
    p.line(T(catmull([(-58, 104), (-50, 204)], n=3)), w=W(1.9))
    p.line(T(catmull([(-8, 130), (6, 162), (12, 198)], n=4)), w=W(1.0), alpha=0.45)
    # hair: thick and wavy, locks falling forward over the forehead, covering the top of the ear
    base = [(56, -100), (42, -152), (-20, -184), (-84, -162), (-112, -92), (-110, -16), (-94, 42), (-66, 80), (-54, 58),
            (-46, 28), (-42, -14), (-14, -20), (0, 2), (14, -6), (14, -46), (30, -80), (60, -88)]
    hair = scallop(catmull(base, closed=True, n=6), amp=9, every=26, rng=rng)
    p.fill(T(hair), HAIR, wobble=0.8)
    for spine, w0 in (([(30, -150), (58, -120), (70, -92), (66, -66)], 26), ([(0, -170), (36, -142), (52, -112), (50, -88)], 24),
                      ([(-34, -40), (-24, -12), (-30, 14)], 16), ([(-60, -170), (-20, -176), (14, -164)], 20),
                      ([(-96, -120), (-120, -96), (-122, -70)], 18), ([(-70, -176), (-104, -168), (-118, -140)], 18),
                      ([(-104, -20), (-118, 6), (-110, 30)], 16), ([(-20, -186), (8, -200), (30, -190)], 14)):
        p.fill(T(ribbon(catmull(spine, n=4), w0, 3)), HAIR, wobble=0.5)
    for k in range(20):
        x0 = rng.uniform(-100, 40)
        y0 = rng.uniform(-170, -20) if x0 < -40 else rng.uniform(-170, -100)
        spine = [(x0, y0), (x0 + 16, y0 + 14), (x0 + 22, y0 + 34)] if x0 > -30 else [(x0, y0), (x0 - 12, y0 + 18), (x0 - 16, y0 + 38)]
        p.wash(T(ribbon(spine, 4.2, 1.0)), HAIR_HI, opacity=0.5, wobble=0.3)
    p.line(T(catmull(base[:8], n=7)), w=W(2.3), sketch=1)
    return dict(face=T(face), hair=T(hair))


# ======================================================================= limbs and hands
def limb(p, T, a, b, w0, w1, color, sh=SKIN_SH, sh_side=1, ink=2.0, bend=0.0, sh_op=0.55, outline=True):
    """Capsule limb from a to b (local coords); bend pushes the middle sideways (muscle / cloth)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    L = np.linalg.norm(d) + 1e-6
    nv = np.array([-d[1], d[0]]) / L
    mid = (a + b) / 2 + nv * bend * L
    spine = [tuple(a), tuple(mid), tuple(b)]
    body = ribbon(spine, w0, w1)
    caps = [ellipse(a[0], a[1], w0 / 2, w0 / 2, n=24), ellipse(b[0], b[1], w1 / 2, w1 / 2, n=24)]
    p.fill([T(caps[0]), T(caps[1]), T(body)], color, wobble=0.8)
    # shadow side
    off = [tuple(np.asarray(q) + nv * sh_side * (w0 + w1) / 8) for q in spine]
    p.shade(T(ribbon(off, w0 * 0.55, w1 * 0.55)), sh, opacity=sh_op)
    if outline:
        n = len(body) // 2
        p.line(T(body[:n]), w=T.w(ink), taper=0.3)
        p.line(T(body[n:]), w=T.w(ink), taper=0.3)
    return body


def hand_relaxed(p, T, wrist, ang, size=1.0, color=SKIN, flip=False):
    """Loose, slightly curled hand hanging from the wrist; ang = direction (deg) the hand points."""
    H = T.sub(wrist[0], wrist[1], size, ang - 90)
    sgn = -1 if flip else 1
    palm = catmull([(-16, 0), (16, 0), (20, 34), (14, 56), (-12, 58), (-20, 30)], closed=True, n=6)
    p.fill(H(palm), color)
    for k, x in enumerate((-12, -4, 4, 12)):
        L = (26, 32, 30, 22)[k]
        spine = [(x, 50), (x + sgn * 2, 50 + L * 0.6), (x + sgn * 6, 50 + L)]
        f = ribbon(spine, 9, 7)
        p.fill(H(f), color, wobble=0.4)
        p.line(H(f[:len(f) // 2]), w=H.w(1.3), taper=0.4)
    thumb = ribbon([(sgn * 16, 16), (sgn * 26, 34), (sgn * 24, 52)], 11, 8)
    p.fill(H(thumb), color, wobble=0.4)
    p.shade(H(catmull([(0, 0), (16, 0), (20, 34), (14, 56), (0, 58)], closed=True, n=5)), SKIN_SH, opacity=0.45)
    p.outline(H(palm), w=H.w(1.8))
    p.line(H(thumb[:len(thumb) // 2]), w=H.w(1.4))
    return H


# ======================================================================= ROHAN: asleep on the sofa
def rohan_lying(p, T, rng=None):
    """Asleep on his back, head on the left armrest, feet to the right, one arm hanging to the floor,
    the other hand on the phone on his chest. Frame: head centre (0,0), -y is up. Returns phone point."""
    rng = rng or np.random.default_rng(6)
    W = T.w
    # far leg (knee up), drawn first and darker
    limb(p, T, (900, -40), (1330, -330), 150, 108, PANTS, sh='#20222a', sh_side=-1, sh_op=0.6, bend=0.03)
    limb(p, T, (1330, -330), (1720, -70), 108, 66, PANTS, sh='#20222a', sh_side=-1, sh_op=0.6, bend=-0.02)
    foot_f = catmull([(1700, -110), (1760, -95), (1850, -40), (1860, -10), (1720, -10), (1690, -60)], closed=True, n=5)
    p.fill(T(foot_f), SKIN)
    p.shade(T(foot_f), SKIN_SH, opacity=0.5)
    p.outline(T(foot_f), w=W(2.0))
    # far arm (forearm across the belly, hand on the phone)
    limb(p, T, (600, -20), (430, -150), 58, 46, SKIN, sh_side=1)
    # torso in the t-shirt
    top = [(140, -40), (230, -100), (380, -114), (560, -86), (720, -66), (840, -70)]
    bot = [(860, 92), (500, 96), (150, 74)]
    shirt = catmull(top + bot, closed=True, n=7)
    p.fill(T(shirt), SHIRT)
    p.shade(T(catmull([(150, 20), (500, 40), (860, 40), (860, 92), (500, 96), (150, 74)], closed=True, n=5)), SHIRT_SH, opacity=0.6)
    for spine in ([(300, -90), (360, -30), (380, 40)], [(520, -70), (560, 0), (600, 60)], [(700, -60), (720, 20)]):
        p.line(T(catmull(spine, n=5)), w=W(2.0), taper=0.6, alpha=0.8)
    p.line(T(catmull(top, n=7)), w=W(3.0), sketch=1)
    p.line(T(catmull(bot, n=7)), w=W(2.6))
    # pants / hips
    hips = catmull([(800, -66), (940, -70), (980, 10), (950, 96), (820, 96)], closed=True, n=6)
    p.fill(T(hips), PANTS)
    p.outline(T(hips), w=W(2.4))
    p.line(T([(808, -60), (812, 92)]), w=W(2.4))
    # near leg, straight
    limb(p, T, (920, 20), (1400, 10), 156, 104, PANTS, sh='#20222a', sh_side=-1, sh_op=0.55, bend=0.02)
    limb(p, T, (1400, 10), (1880, 10), 104, 64, PANTS, sh='#20222a', sh_side=-1, sh_op=0.55, bend=-0.015)
    for x in (1080, 1250, 1560, 1720):
        p.line(T(catmull([(x, -30), (x + 30, 0), (x + 20, 36)], n=4)), w=W(1.4), alpha=0.6)
    foot = catmull([(1870, -30), (1910, -40), (1960, -120), (1990, -130), (2000, -100), (1950, 30), (1880, 40)], closed=True, n=5)
    p.fill(T(foot), SKIN)
    p.shade(T(catmull([(1900, 0), (1960, -100), (1990, -110), (1950, 30), (1880, 40)], closed=True, n=5)), SKIN_SH, opacity=0.5)
    p.outline(T(foot), w=W(2.0))
    # phone on the chest and the hand on it
    phone = [(300, -126), (450, -132), (452, -118), (302, -112)]
    p.fill(T(phone), '#15171c')
    p.outline(T(phone), w=W(1.6))
    hand = catmull([(410, -150), (470, -160), (500, -130), (470, -110), (420, -112)], closed=True, n=5)
    p.fill(T(hand), SKIN)
    p.shade(T(hand), SKIN_SH, opacity=0.4)
    p.outline(T(hand), w=W(1.8))
    for k in range(3):
        p.line(T([(440 + k * 14, -150), (446 + k * 14, -122)]), w=W(1.0), alpha=0.6)
    # head (profile, face up)
    rohan_head_profile(p, T.sub(0, 0, 1.0, -90), eyes='closed', rng=rng)
    # near arm hanging over the edge of the sofa
    limb(p, T, (250, 40), (290, 330), 78, 64, SKIN, sh_side=-1, bend=0.02)
    slv = catmull([(196, 0), (312, 14), (318, 150), (214, 156)], closed=True, n=5)
    p.fill(T(slv), SHIRT)
    p.shade(T(slv), SHIRT_SH, opacity=0.4)
    p.outline(T(slv), w=W(2.2))
    limb(p, T, (290, 330), (300, 600), 64, 52, SKIN, sh_side=-1, bend=-0.02)
    hand_relaxed(p, T, (300, 596), 92, size=1.5)
    return dict(phone=T.pt(375, -122), face=T.pt(-30, -60))


# ======================================================================= OLD WOMAN
def woman_head_front(p, T, rng=None, hollow=0.95, tilt_shadow=0.6, body=True):
    body_on = body
    """Gaunt old woman, front view. Eyes are dark hollows. Same local frame idea as Rohan (chin y~118)."""
    rng = rng or np.random.default_rng(21)
    W = T.w
    bun = ellipse(10, -112, 36, 22)
    p.fill(T(bun), GREY_HAIR)
    p.shade(T(ellipse(14, -106, 30, 16)), '#3c3a40', opacity=0.5)
    p.outline(T(bun), w=W(1.8))
    # saree pallu over the shoulders + blouse
    body = pallu = None
    if body_on:
        # frail sloping shoulders: blouse on her right, saree pallu over her left shoulder
        body = catmull([(-30, 110), (-90, 150), (-142, 190), (-160, 260), (-168, 420), (168, 420), (160, 260), (142, 190), (90, 150), (30, 110)], closed=True, n=7)
        p.fill(T(body), '#b9b4a6')
        p.shade(T(catmull([(-160, 240), (-110, 230), (-100, 420), (-168, 420)], closed=True, n=5)), SAREE_SH, opacity=0.5)
        pallu = catmull([(20, 112), (90, 148), (146, 188), (166, 270), (170, 420), (-40, 420), (-60, 330), (-20, 220), (10, 150)], closed=True, n=7)
        p.fill(T(pallu), SAREE)
        p.shade(T(catmull([(-40, 420), (-60, 330), (-20, 220), (20, 250), (10, 420)], closed=True, n=5)), SAREE_SH, opacity=0.5)
        for spine in ([(30, 160), (40, 280), (30, 420)], [(80, 170), (96, 300), (90, 420)], [(130, 200), (146, 320), (140, 420)],
                      [(-10, 220), (-30, 320), (-36, 420)]):
            p.line(T(catmull(spine, n=6)), w=W(1.5), taper=0.6, alpha=0.75)
        p.wash(T(ribbon([(-58, 420), (-58, 330), (-20, 220), (10, 152)], 14, 10)), '#6e3f32', opacity=0.75)
        p.outline(T(pallu), w=W(2.0))
        p.line(T(catmull([(-30, 110), (-90, 150), (-142, 190), (-160, 260), (-168, 420)], n=6)), w=W(2.2))
    # neck with tendons
    neck = catmull([(-30, 70), (-32, 150), (32, 150), (30, 70)], n=6)
    p.fill(T(neck), OLD_SKIN)
    p.shade(T(neck), SKIN_SH, opacity=0.45)
    for x in (-14, 14):
        p.line(T(catmull([(x * 0.8, 96), (x, 120), (x * 1.3, 150)], n=4)), w=W(1.2), alpha=0.7)
    # face
    face_r = [(0, -100), (40, -96), (58, -66), (63, -20), (60, 10), (50, 44), (46, 76), (32, 104), (12, 118), (0, 120)]
    face = catmull(sym(face_r), closed=True, n=8)
    p.fill(T(face), OLD_SKIN)
    # sunken cheeks, temples, hollow eyes
    for sx in (-1, 1):
        M = (lambda q: q) if sx > 0 else mir
        p.shade(T(M(catmull([(36, 10), (58, 12), (48, 70), (34, 56)], closed=True, n=5))), SKIN_SH, opacity=0.55)
        p.shade(T(M(catmull([(40, -90), (58, -66), (60, -36), (46, -50)], closed=True, n=5))), SKIN_SH, opacity=0.4)
        hollow_p = catmull(M([(6, -32), (30, -42), (54, -30), (56, 0), (32, 10), (8, 2)]), closed=True, n=6)
        p.shade(T(hollow_p), '#120c0c', opacity=hollow * 0.6, bleed=W(5), wobble=W(3))
        core = catmull(M([(16, -24), (30, -30), (46, -22), (44, -6), (30, -2), (18, -8)]), closed=True, n=6)
        p.shade(T(core), '#080505', opacity=hollow, bleed=W(3), wobble=W(2))
        p.line(T(catmull(M([(10, -32), (32, -40), (54, -28)]), n=5)), w=W(1.6), alpha=0.8)
        p.line(T(catmull(M([(14, 8), (32, 14), (50, 6)]), n=5)), w=W(1.2), alpha=0.6, taper=0.6)
        for k in range(3):
            p.line(T(M([(56, -16 + k * 7), (64, -20 + k * 9)])), w=W(0.9), alpha=0.55)
        p.line(T(catmull(M([(12, -48), (32, -52), (50, -44)]), n=5)), w=W(1.4), alpha=0.6)
    if tilt_shadow:
        p.shade(T(catmull([(-60, -100), (60, -100), (62, -30), (0, -10), (-62, -30)], closed=True, n=5)), '#1a1418', opacity=tilt_shadow)
    # nose (long, bony), mouth (thin, turned down), wrinkles
    p.line(T(catmull([(-6, -24), (-8, 10), (-12, 34)], n=5)), w=W(1.3), alpha=0.7)
    p.line(T(catmull([(-13, 36), (-8, 44), (0, 46), (8, 44), (13, 36)], n=5)), w=W(1.8))
    for sx in (-1, 1):
        p.fill(T(ellipse(sx * 6, 42, 3.6, 2.0)), '#1a100c', wobble=0.1)
    p.line(T(catmull([(-20, 70), (-8, 68), (0, 70), (8, 68), (20, 70)], n=6)), w=W(2.0))
    p.line(T(catmull([(-20, 70), (-26, 80)], n=3)), w=W(1.4), alpha=0.8)
    p.line(T(catmull([(20, 70), (26, 80)], n=3)), w=W(1.4), alpha=0.8)
    for sx in (-1, 1):
        M = (lambda q: q) if sx > 0 else mir
        p.line(T(M(catmull([(16, 40), (28, 62), (30, 90)], n=5))), w=W(1.6), alpha=0.8, taper=0.6)
        p.line(T(M(catmull([(10, 80), (14, 98)], n=3))), w=W(1.0), alpha=0.6)
    for y in (-70, -60):
        p.line(T(catmull([(-30, y + 3), (0, y), (30, y + 3)], n=5)), w=W(1.0), alpha=0.5, taper=0.7)
    for sx in (-1, 1):
        M = (lambda q: q) if sx > 0 else mir
        p.line(T(M(catmull([(40, -96), (58, -66), (63, -20), (60, 10), (50, 44), (46, 76), (32, 104), (12, 118), (0, 120)], n=8))),
               w=W(2.4), taper=0.3, sketch=1)
    # grey hair: centre parting, pulled tight, bun peeking at the top
    for sx in (-1, 1):
        M = (lambda q: q) if sx > 0 else mir
        side = catmull(M([(0, -112), (30, -110), (56, -90), (66, -56), (64, -20), (58, -30), (52, -64), (34, -90), (2, -98)]), closed=True, n=6)
        p.fill(T(side), GREY_HAIR)
        p.shade(T(M(catmull([(40, -100), (62, -70), (64, -30), (54, -50)], closed=True, n=5))), '#3c3a40', opacity=0.5)
        for k in range(6):
            a = 0.12 + k * 0.14
            p.line(T(M(catmull([(2, -104), (30 + k * 3, -100 + k * 2), (50 + k * 2, -80 + k * 6), (58, -50 + k * 4)], n=5))),
                   w=W(0.9), alpha=0.55, taper=0.5)
        p.line(T(side), w=W(1.8), closed=True)
    p.line(T([(0, -112), (0, -98)]), w=W(1.6))
    for k in range(10):                                  # loose wispy strands falling by the temples
        sx = -1 if k % 2 else 1
        x0 = sx * rng.uniform(44, 62)
        y0 = rng.uniform(-104, -60)
        p.line(T(catmull([(x0, y0), (x0 + sx * rng.uniform(6, 12), y0 + rng.uniform(24, 34)),
                          (x0 + sx * rng.uniform(2, 10), y0 + rng.uniform(50, 70))], n=4)), w=W(0.8), alpha=0.7, taper=0.6)
    for k in range(4):                                   # a few from the bun
        x0 = rng.uniform(-20, 36)
        p.line(T(catmull([(x0, -124), (x0 + rng.uniform(-10, 10), -136), (x0 + rng.uniform(-18, 18), -140)], n=3)), w=W(0.7),
               alpha=0.6, taper=0.6)
    for y in (-82, -74):
        p.line(T(catmull([(-24, y + 2), (0, y), (24, y + 2)], n=5)), w=W(0.9), alpha=0.45, taper=0.7)
    return dict(face=T(face), drape=T(pallu) if pallu is not None else None, body=T(body) if body is not None else None)


# ======================================================================= ROHAN: back of the head (over-the-shoulder)
def rohan_head_back(p, T, rng=None):
    """Seen from behind and a little to his right: back of the head, right ear, a sliver of cheek,
    neck and the shoulders in the t-shirt. Local frame like the front head (crown ~-170, nape ~70)."""
    rng = rng or np.random.default_rng(8)
    W = T.w
    # shoulders / back in the t-shirt
    back = catmull([(-40, 110), (-150, 150), (-300, 200), (-360, 320), (-380, 700), (420, 700), (400, 320), (330, 200),
                    (170, 150), (50, 110)], closed=True, n=7)
    p.fill(T(back), SHIRT)
    p.stains(T(back), GRIME, cover=0.3, scale='M', opacity=0.3)
    p.shade(T(catmull([(-380, 700), (-360, 320), (-300, 220), (-160, 240), (-60, 420), (-40, 700)], closed=True, n=6)), SHIRT_SH, opacity=0.6)
    for spine in ([(-200, 240), (-150, 360), (-160, 500)], [(240, 240), (200, 360), (210, 520)], [(60, 260), (80, 420)]):
        p.line(T(catmull(spine, n=5)), w=W(2.0), taper=0.6, alpha=0.8)
    p.line(T(catmull([(-40, 110), (-150, 150), (-300, 200), (-360, 320), (-380, 700)], n=7)), w=W(3.2), sketch=1)
    p.line(T(catmull([(50, 110), (170, 150), (330, 200), (400, 320), (420, 700)], n=7)), w=W(3.0), sketch=1)
    collar = catmull([(-46, 110), (0, 124), (50, 112), (54, 134), (0, 146), (-50, 132)], closed=True, n=5)
    p.fill(T(collar), '#9c7630')
    p.outline(T(collar), w=W(1.8))
    # neck
    neck = catmull([(-40, 40), (-44, 120), (46, 120), (44, 40)], n=6)
    p.fill(T(neck + [(0, 20)]), SKIN)
    p.shade(T(catmull([(-40, 40), (-6, 40), (-10, 120), (-44, 120)], closed=True, n=5)), SKIN_SH, opacity=0.65)
    p.line(T([(-40, 50), (-44, 118)]), w=W(2.2))
    p.line(T([(44, 50), (46, 118)]), w=W(2.0))
    # cheek sliver + jaw on his right side
    cheek = catmull([(60, -30), (78, -10), (80, 40), (64, 92), (40, 104), (50, 60), (56, 10)], closed=True, n=6)
    p.fill(T(cheek), SKIN)
    p.line(T(catmull([(78, -10), (80, 40), (64, 92), (40, 104)], n=6)), w=W(2.2))
    p.dots(T(catmull([(66, 50), (74, 60), (60, 92), (46, 98)], closed=True, n=4)), n=30, r=(W(0.35), W(0.6)), alpha=0.4)
    # skull / hair: thick, wavy, a little long at the nape
    skull = catmull([(-90, -56), (-84, -136), (-36, -186), (26, -188), (78, -146), (92, -56), (82, 22), (60, 72), (0, 86),
                     (-58, 72), (-86, 22)], closed=True, n=7)
    hair = scallop(skull, amp=7, every=30, rng=rng)
    p.fill(T(hair), HAIR, wobble=0.9)
    p.fill(T(catmull([(-36, 62), (-18, 74), (0, 70), (18, 76), (36, 62), (42, 84), (-42, 84)], closed=True, n=5)), SKIN)
    p.shade(T(catmull([(-38, 64), (38, 64), (42, 84), (-42, 84)], closed=True, n=4)), SKIN_SH, opacity=0.5)
    for k in range(30):
        x0 = rng.uniform(-70, 70)
        y0 = rng.uniform(-170, 40)
        d = np.sign(x0 + 1e-3)
        spine = [(x0, y0), (x0 + 8 * d, y0 + 18), (x0 + 4 * d, y0 + 36)]
        p.wash(T(ribbon(spine, 4.2, 1.0)), HAIR_HI, opacity=0.5, wobble=0.3)
    for k in range(14):
        x0 = rng.uniform(-66, 66)
        y0 = rng.uniform(-160, 30)
        d = np.sign(x0 + 1e-3)
        p.line(T(catmull([(x0, y0), (x0 + 7 * d, y0 + 20), (x0 + 3 * d, y0 + 40)], n=4)), w=W(1.0), alpha=0.55, taper=0.8)
    p.line(T(catmull([(-90, -56), (-84, -136), (-36, -186), (26, -188), (78, -146), (92, -56)], n=7)), w=W(2.5), sketch=1)
    # right ear (back of the ear)
    ear = catmull([(66, -30), (80, -36), (88, -18), (85, 10), (76, 30), (66, 26)], closed=True, n=6)
    p.fill(T(ear), SKIN)
    p.shade(T(catmull([(68, -30), (80, -34), (86, 0), (76, 26), (68, 22)], closed=True, n=5)), SKIN_SH, opacity=0.5)
    p.outline(T(ear), w=W(2.0))
    return dict(head=T(hair), ear=T(ear), cheek=T(cheek), neck=T(neck), back=T(back))



# ======================================================================= OLD WOMAN standing (3/4, facing left, head bowed)
def woman_standing(p, T, rng=None, head_rot=0.0, reach=0.0, face='profile'):
    """Very thin old woman in a white saree, standing and looking down to her left (viewer's left).
    Local frame: head centre (0, 0), head ~300 tall, feet near y=1900. Returns silhouette shapes."""
    rng = rng or np.random.default_rng(31)
    W = T.w
    shapes = []
    T0 = T                                      # head and neck keep their size; the body is fuller than a stick
    T = T.about(0, 900, 0, 1.2, 1.0)
    # pallu end hanging down her back from her left shoulder (behind everything)
    back_pallu = catmull([(80, 180), (146, 230), (176, 480), (182, 900), (126, 940), (100, 620), (70, 300)], closed=True, n=7)
    p.fill(T(back_pallu), SAREE)
    p.shade(T(back_pallu), SAREE_SH, opacity=0.5)
    for fold in ([(110, 260), (140, 560), (150, 900)], [(90, 320), (112, 620), (120, 920)]):
        p.line(T(catmull(fold, n=5)), w=W(1.2), taper=0.6, alpha=0.6)
    p.outline(T(back_pallu), w=W(2.0))
    shapes.append(T(back_pallu))
    # far arm (her left), mostly hidden
    limb_chain(p, T, mid5((46, 236), (36, 560), (0, 820)), [50, 52, 40, 40, 30], OLD_SKIN, sh=SKIN_SH, sh_side=1)
    # frail body: sloping shoulders, thin chest, the saree wrapped round the hips and falling to the floor
    R_out = [(46, 150), (96, 186), (114, 236), (110, 420), (98, 620), (122, 820), (138, 1200), (154, 1600), (166, 1900)]
    L_out = [(-158, 1900), (-146, 1600), (-130, 1200), (-116, 820), (-94, 620), (-102, 420), (-98, 236), (-80, 186), (-40, 150)]
    body = catmull(R_out + L_out, closed=True, n=7)
    p.fill(T(body), SAREE)
    p.stains(T(body), '#8f8574', cover=0.26, scale='M', opacity=0.26)
    p.stains(T(body), '#8f8574', cover=0.14, scale='S', opacity=0.22)
    # blouse on her right side of the chest (under the pallu)
    blouse = catmull([(-40, 150), (-80, 186), (-98, 236), (-102, 420), (-96, 470), (-20, 470), (0, 300), (-10, 180)], closed=True, n=6)
    p.fill(T(blouse), '#c9c2b2')
    p.shade(T(blouse), SAREE_SH, opacity=0.35)
    p.line(T(catmull([(-100, 466), (-60, 476), (-20, 470)], n=4)), w=W(1.4), alpha=0.8)
    # shadow side of the body and the waist
    p.shade(T(catmull([(30, 240), (114, 236), (110, 420), (98, 620), (122, 820), (138, 1200), (154, 1600), (166, 1900), (60, 1900),
                       (50, 1300), (40, 800), (30, 500)], closed=True, n=6)), SAREE_SH, opacity=0.45)
    p.shade(T(catmull([(-96, 600), (98, 600), (110, 700), (-104, 700)], closed=True, n=4)), SAREE_SH, opacity=0.25)
    # pleats fanning out from the waist, soft shadows between them
    for x0, x1 in ((-60, -132), (-34, -86), (-8, -40), (18, 6), (44, 54), (70, 104)):
        spine = [(x0 * 0.8, 700), ((x0 + x1) / 2, 1300), (x1, 1888)]
        p.shade(T(ribbon([(x + 9, y) for x, y in spine], 8, 30)), SAREE_SH, opacity=0.3)
        p.line(T(catmull(spine, n=6)), w=W(1.3), taper=0.5, alpha=0.75)
    for fold in ([(-110, 760), (-30, 820), (80, 790)], [(-120, 900), (0, 960), (120, 930)]):       # wrap round the hips
        p.line(T(catmull(fold, n=5)), w=W(1.1), taper=0.6, alpha=0.55)
    hem = catmull([(-158, 1872), (0, 1882), (166, 1868), (166, 1900), (0, 1912), (-158, 1900)], closed=True, n=5)
    p.wash(T(hem), '#7d7466', opacity=0.5)
    p.line(T(catmull(L_out[::-1], n=7)), w=W(2.4), sketch=1)
    # the pallu crossing the chest from her right hip up over her left shoulder
    cross = catmull([(-104, 612), (-56, 650), (34, 440), (108, 240), (96, 186), (48, 168), (-14, 320), (-92, 540)], closed=True, n=6)
    p.fill(T(cross), '#e6e1d4')
    p.stains(T(cross), '#8f8574', cover=0.2, scale='S', opacity=0.22)
    p.shade(T(catmull([(-104, 612), (-56, 650), (34, 440), (60, 380), (0, 420), (-70, 580)], closed=True, n=5)), SAREE_SH,
            opacity=0.4)
    for fold in ([(-80, 590), (0, 420), (70, 250)], [(-60, 630), (20, 470), (90, 280)], [(-40, 560), (30, 390)]):
        p.line(T(catmull(fold, n=5)), w=W(1.2), taper=0.6, alpha=0.65)
    p.outline(T(cross), w=W(1.8))
    p.line(T(catmull([(-40, 150), (-80, 186), (-98, 236), (-102, 420), (-94, 620), (-116, 820), (-130, 1200), (-146, 1600), (-158, 1900)], n=7)),
           w=W(2.4), sketch=1)
    p.line(T(catmull(R_out, n=7)), w=W(2.2), sketch=1)
    # bare feet with toes under the hem
    for fx in (-112, -50):
        foot = catmull([(fx - 30, 1898), (fx - 20, 1888), (fx + 24, 1890), (fx + 34, 1902), (fx + 26, 1916), (fx - 28, 1916)],
                       closed=True, n=5)
        p.fill(T(foot), OLD_SKIN)
        p.shade(T(foot), SKIN_SH, opacity=0.35)
        p.outline(T(foot), w=W(1.3))
        for k in range(4):
            tx_ = fx - 20 + k * 12
            p.line(T([(tx_, 1906), (tx_ + 1, 1915)]), w=W(0.9), alpha=0.6)
    shapes += [T(body), T(cross)]
    # near arm (her right), hanging, bony, the hand slightly curled; reach (0..1) lifts it towards him
    import math as _m
    shp = np.array([-86.0, 246.0])
    a_up = _m.radians(4 + 44 * reach)
    a_lo = _m.radians(4 + 44 * reach + 18 + 14 * reach)
    elb = shp + np.array([-_m.sin(a_up), _m.cos(a_up)]) * 362
    wri = elb + np.array([-_m.sin(a_lo), _m.cos(a_lo)]) * 282
    slv = catmull([(-100, 200), (-62, 214), tuple(shp + (elb - shp) * 0.3 + [22, 0]), tuple(shp + (elb - shp) * 0.3 - [24, 0])], closed=True, n=5)
    limb_chain(p, T, mid5(shp, elb, wri), [52, 54, 42, 42, 32], OLD_SKIN, sh=SKIN_SH, sh_side=-1)
    p.line(T(catmull([tuple(elb + [-12, -18]), tuple(elb + [-16, 0]), tuple(elb + [-10, 16])], n=3)), w=W(1.0), alpha=0.6)
    p.line(T(catmull([tuple(wri + (elb - wri) * 0.08 + [-8, 0]), tuple(wri + (elb - wri) * 0.05 + [8, 0])], n=3)), w=W(0.9), alpha=0.6)
    p.fill(T(slv), '#c9c2b2')
    p.shade(T(slv), SAREE_SH, opacity=0.4)
    sp_ = catmull([(-100, 200), (-62, 214), tuple(shp + (elb - shp) * 0.3 + [22, 0]), tuple(shp + (elb - shp) * 0.3 - [24, 0])], n=4)
    p.line(T(sp_[len(sp_) // 3:]), w=W(1.8))
    p.line(T(catmull([tuple(elb + [-6, -10]), tuple(elb + [4, 0]), tuple(elb + [8, 14])], n=3)), w=W(1.2), alpha=0.7)
    H = T.sub(wri[0], wri[1], 1.35, 8 + _m.degrees(a_lo) - 4)
    palm = catmull([(-14, 0), (14, 0), (16, 40), (6, 60), (-12, 58), (-16, 30)], closed=True, n=5)
    p.fill(H(palm), OLD_SKIN)
    fingers = []
    for k, x in enumerate((-10, -3, 4, 11)):
        L = (70, 82, 78, 60)[k]
        curl = 9 + 18 * reach
        f = ribbon([(x, 52), (x - 2, 52 + L * 0.5), (x - curl, 52 + L)], 7, 5)
        fingers.append(H(f))
        p.fill(H(f), OLD_SKIN, wobble=0.3)
        p.line(H(f[:len(f) // 2]), w=H.w(1.1))
        for j in (0.35, 0.7):
            px_, py_ = x - 2 * j, 52 + L * j
            p.line(H([(px_ - 3, py_), (px_ + 3, py_)]), w=H.w(0.8), alpha=0.6)
    thumb = ribbon([(12, 14), (22, 40), (20, 64)], 9, 6)
    p.fill(H(thumb), OLD_SKIN)
    p.outline(H(palm), w=H.w(1.6))
    p.line(H(thumb[:len(thumb) // 2]), w=H.w(1.2))
    shapes += [H(palm), H(thumb)] + fingers + [T(slv)]
    # neck leaning forward + head bowed (profile, face to the left, in shadow)
    neck = catmull([(-30, 60), (-40, 170), (30, 170), (30, 70)], n=5)
    p.fill(T0(neck), OLD_SKIN)
    p.shade(T0(neck), SKIN_SH, opacity=0.5)
    p.line(T0([(-34, 80), (-40, 168)]), w=W(1.8))
    if face == 'front':
        FT = T0.sub(-10, -10, 0.92, head_rot)
        r = woman_head_front(p, FT, rng=np.random.default_rng(31), hollow=1.0, tilt_shadow=0.35, body=False)
        shapes += [r['face'], T0(neck)]
        return dict(shapes=shapes, face=r['face'], head=r['face'], hand=H.pt(0, 90))
    HT = T0.sub(-14, 4, 1.0, -34 + head_rot)
    head = catmull([(-62, -84), (-70, -30), (-76, 0), (-92, 20), (-84, 34), (-74, 40), (-76, 56), (-68, 66), (-70, 84), (-52, 108),
                    (-20, 112), (30, 90), (60, 40), (70, -30), (48, -96), (0, -124), (-40, -112)], closed=True, n=6)
    p.fill(HT(head), OLD_SKIN)
    face_shadow = catmull([(-62, -70), (-70, -30), (-76, 0), (-92, 20), (-84, 34), (-74, 40), (-76, 56), (-68, 66), (-70, 84),
                           (-52, 108), (-20, 112), (0, 80), (-10, 20), (-30, -40)], closed=True, n=6)
    p.shade(HT(face_shadow), '#0e0a0c', opacity=0.85, bleed=W(2))
    p.shade(HT(catmull([(-56, -20), (-36, -24), (-30, -4), (-50, 2)], closed=True, n=4)), '#050304', opacity=0.9)
    p.line(HT(catmull([(-62, -84), (-70, -30), (-76, 0), (-92, 20), (-84, 34), (-74, 40), (-76, 56), (-68, 66), (-70, 84), (-52, 108), (-20, 112)], n=6)),
           w=W(2.2), sketch=1)
    # grey hair pulled back into a bun
    hair = catmull([(-60, -86), (-30, -118), (14, -126), (52, -100), (72, -40), (62, 30), (40, 40), (36, -20), (10, -60), (-30, -80)], closed=True, n=6)
    p.fill(HT(hair), GREY_HAIR)
    p.shade(HT(catmull([(-40, -100), (14, -120), (52, -96), (66, -40), (40, -30), (10, -70)], closed=True, n=5)), '#2e2c32', opacity=0.5)
    for k in range(7):
        p.line(HT(catmull([(-50 + k * 6, -96 + k * 2), (0 + k * 6, -112 + k * 6), (40 + k * 3, -80 + k * 10), (52, -30 + k * 8)], n=5)),
               w=W(0.9), alpha=0.6, taper=0.5)
    bun = ellipse(74, -30, 34, 30)
    p.fill(HT(bun), GREY_HAIR)
    p.shade(HT(ellipse(80, -24, 26, 22)), '#2e2c32', opacity=0.5)
    p.outline(HT(bun), w=W(1.8))
    p.line(HT(hair), w=W(1.8), closed=True)
    shapes += [HT(head), HT(hair), HT(bun), T(neck)]
    return dict(shapes=shapes, face=HT(face_shadow), head=HT(head), hand=H.pt(0, 90))


# ======================================================================= ROHAN asleep in bed
def rohan_in_bed(p, T, rng=None, blanket='#5a4a5e'):
    """Side view, head on the pillow (left), body under a blanket. Same lying frame as rohan_lying."""
    rng = rng or np.random.default_rng(9)
    W = T.w
    rohan_head_profile(p, T.sub(0, 0, 1.0, -90), eyes='closed', rng=rng)
    top = [(130, -30), (200, -96), (380, -120), (560, -92), (760, -80), (900, -84), (1080, -60), (1300, -70), (1500, -50),
           (1700, -64), (1880, -110), (1960, -90), (2000, -20)]
    bl = catmull(top + [(2010, 110), (110, 110)], closed=True, n=6)
    p.fill(T(bl), blanket)
    p.shade(T(catmull([(110, 30), (2010, 30), (2010, 110), (110, 110)], closed=True, n=4)), '#221a26', opacity=0.6)
    for x in (300, 520, 740, 980, 1240, 1520, 1760):
        p.line(T(catmull([(x, -90), (x + 30, -20), (x + 10, 60), (x + 40, 100)], n=5)), w=W(1.8), taper=0.6, alpha=0.8)
        p.shade(T(ribbon([(x + 8, -86), (x + 38, -18), (x + 18, 60)], 26, 6)), '#221a26', opacity=0.4)
    p.line(T(catmull(top, n=6)), w=W(2.8), sketch=1)
    # arm on top of the blanket
    limb(p, T, (230, -40), (520, -70), 70, 56, SKIN, sh_side=1)
    slv = catmull([(170, -90), (330, -96), (330, 10), (170, 20)], closed=True, n=5)
    p.fill(T(slv), SHIRT)
    p.outline(T(slv), w=W(2.0))
    hand_relaxed(p, T, (520, -70), 5, size=1.3)
    return T(bl)


# ======================================================================= rubber-hose limbs (one piece, no joints)
def mid5(a, b, c):
    """Shoulder-elbow-wrist (or hip-knee-ankle) plus a point inside each segment, so a limb can bulge (biceps,
    forearm, thigh, calf) instead of tapering evenly like a stick."""
    a, b, c = (np.asarray(v, float) for v in (a, b, c))
    return [tuple(a), tuple(a * 0.55 + b * 0.45), tuple(b), tuple(b * 0.5 + c * 0.5), tuple(c)]


def limb_chain(p, T, joints, widths, color, sh=SKIN_SH, sh_side=1, sh_op=0.5, ink=2.0, hide_root=True,
               outline=True, min_ink=1.3):
    """A whole arm / leg as ONE smooth tapered tube through its joints (shoulder-elbow-wrist), so it bends
    like a cartoon limb instead of showing separate pieces. The root end can stay un-inked (it is
    hidden in the sleeve or the hips)."""
    import cv2
    J = np.asarray(T(joints), float)
    Wd = np.asarray(widths, float) * T.s
    if len(J) == 2:
        C = np.linspace(J[0], J[1], 24)
        Wc = np.linspace(Wd[0], Wd[1], 24)
    else:
        n = 16
        C = np.array(catmull([tuple(j) for j in J], n=n))
        Wc = np.concatenate([np.linspace(Wd[i], Wd[i + 1], n, endpoint=False) for i in range(len(J) - 1)] + [[Wd[-1]]])
    d = np.sqrt(((C[1:] - C[:-1]) ** 2).sum(1))
    s = np.concatenate([[0.0], np.cumsum(d)])
    if s[-1] < 1:
        return None
    k = max(2, int(s[-1] / 1.2) + 1)
    ss = np.linspace(0, s[-1], k)
    Cx, Cy, Wr = np.interp(ss, s, C[:, 0]), np.interp(ss, s, C[:, 1]), np.interp(ss, s, Wc)
    pad = int(Wr.max()) + 6
    x0, y0 = int(max(0, Cx.min() - pad)), int(max(0, Cy.min() - pad))
    x1, y1 = int(min(p.w, Cx.max() + pad + 1)), int(min(p.h, Cy.max() + pad + 1))
    if x1 <= x0 or y1 <= y0:
        return None

    def tube(cx, cy, rr):
        m = np.zeros((y1 - y0, x1 - x0), np.uint8)
        for x, y, r in zip(cx, cy, rr):
            cv2.circle(m, (int((x - x0) * 16), int((y - y0) * 16)), max(1, int(r * 16)), 255, -1, cv2.LINE_AA, 4)
        return m

    m = tube(Cx, Cy, Wr / 2)
    full = np.zeros((p.h, p.w), np.float32)
    full[y0:y1, x0:x1] = m.astype(np.float32) / 255
    p.fill(full, color, wobble=0.7)
    if sh_op > 0:
        tx, ty = np.gradient(Cx), np.gradient(Cy)
        L = np.sqrt(tx * tx + ty * ty) + 1e-6
        nx, ny = -ty / L, tx / L
        o = sh_side * Wr * 0.24
        msh = tube(Cx + nx * o, Cy + ny * o, Wr * 0.3)
        fsh = np.zeros((p.h, p.w), np.float32)
        fsh[y0:y1, x0:x1] = (np.minimum(msh, m)).astype(np.float32) / 255
        p.shade(fsh, sh, opacity=sh_op, wobble=0.5)
    if outline:
        cs, _ = cv2.findContours((m > 127).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        if cs:
            cnt = max(cs, key=len)[:, 0, :].astype(float) + [x0, y0]
            if len(cnt) > 8:
                ker = np.ones(5) / 5
                cnt = np.stack([np.convolve(np.r_[cnt[-2:, i], cnt[:, i], cnt[:2, i]], ker, 'valid') for i in (0, 1)], 1)
                keep = np.ones(len(cnt), bool)
                if hide_root:
                    keep = np.hypot(cnt[:, 0] - J[0][0], cnt[:, 1] - J[0][1]) > Wd[0] * 0.62
                if keep.all():
                    p.line(list(map(tuple, cnt)), w=max(min_ink, T.w(ink)), closed=True, taper=0, jit=0.4)
                else:
                    start = int(np.argmin(keep))
                    order = np.roll(np.arange(len(cnt)), -start)
                    run = []
                    for i in order:
                        if keep[i]:
                            run.append(tuple(cnt[i]))
                        elif len(run) > 3:
                            p.line(run, w=max(min_ink, T.w(ink)), taper=0.25, jit=0.4)
                            run = []
                        else:
                            run = []
                    if len(run) > 3:
                        p.line(run, w=max(min_ink, T.w(ink)), taper=0.25, jit=0.4)
    return full
