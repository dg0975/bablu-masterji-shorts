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
PANTS = '#7b7872'
SAREE = '#ddd7c9'
SAREE_SH = '#7f7a6e'
OLD_SKIN = '#ad8c74'
GREY_HAIR = '#bdbab2'
PANTS_SH = '#3c3b38'
GRIME = '#6b5524'
HAIR_HI = '#1f2333'
INKY = dict(var=0.03, gran=0.0)          # solid black hair, like brushed ink (no watercolour mottling)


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
    p.fill(T(hair), HAIR, wobble=1.2, edge=0.15, **INKY)
    # locks over the forehead, each ending in a small curl
    locks = (([(50, -140), (30, -112), (10, -94), (0, -76), (8, -62)], 34),
             ([(14, -152), (-12, -126), (-30, -104), (-38, -82), (-30, -70)], 34),
             ([(-24, -156), (-54, -128), (-70, -98), (-72, -70), (-64, -58)], 28),
             ([(74, -132), (66, -104), (62, -80), (68, -64)], 24),
             ([(34, -166), (60, -140), (66, -112)], 22))
    for spine, w0 in locks:
        p.fill(T(ribbon(catmull(spine, n=4), w0, 3)), HAIR, wobble=0.6, edge=0.1, **INKY)
    for sx in (-1, 1):
        M = (lambda q: q) if sx > 0 else mir
        p.fill(T(M(catmull([(62, -74), (84, -70), (92, -40), (84, -12), (70, -18), (66, -44)], closed=True, n=5))), HAIR, wobble=0.6,
               edge=0.1, **INKY)
        p.fill(T(M(ribbon([(84, -104), (98, -80), (94, -52)], 18, 3))), HAIR, wobble=0.6, edge=0.1, **INKY)
    # a few loose waves breaking the outline on top
    for k in range(5):
        a = math.radians(-150 + 120 * (k + rng.uniform(-0.3, 0.3)) / 4)
        cx, cy = 4 + 78 * math.cos(a), -112 + 82 * math.sin(a)
        d = 1 if math.cos(a) > 0 else -1
        p.fill(T(ribbon(catmull([(cx - d * 6, cy + 6), (cx + d * 12, cy - 8), (cx + d * 26, cy - 4), (cx + d * 30, cy + 8)], n=3),
                        14, 2)), HAIR, wobble=0.4, edge=0.1, **INKY)
    # highlights along the flow and dark inner strands
    for k in range(13):
        x0 = -60 + 126 * (k + rng.uniform(0.1, 0.9)) / 13
        y0 = -180 + abs(x0) * 0.35 + rng.uniform(0, 64)
        d = -1 if x0 > 10 else 1
        spine = [(x0, y0), (x0 + d * (12 + rng.uniform(0, 8)), y0 + 16), (x0 + d * (16 + rng.uniform(0, 10)), y0 + 34)]
        p.fill(T(ribbon(spine, 2.8, 0.8)), HAIR_HI, wobble=0.3, edge=0.0, **INKY)       # blue-grey sheen on a strand
    for k in range(14):
        x0 = rng.uniform(-60, 64)
        y0 = -170 + abs(x0) * 0.3 + rng.uniform(0, 40)
        d = -1 if x0 > 10 else 1
        p.line(T(catmull([(x0, y0), (x0 + d * 12, y0 + 16), (x0 + d * 18, y0 + 36)], n=5)), w=W(1.0), alpha=0.6, taper=0.8)
    p.line(T(catmull(base[:9], n=8)), w=W(2.3), sketch=1)
    return T(hair)


# ======================================================================= ROHAN: torso, front
def rohan_torso_front(p, T, rng=None, hold_phone=True):
    """Lean young man, front view: sloping shoulders that round into loose t-shirt sleeves, a mustard t-shirt with
    dirt patches and folds, both hands wrapped round a phone at the chest. Same local frame as rohan_head_front
    (attach both with the same Tx). Returns phone geometry."""
    rng = rng or np.random.default_rng(2)
    W = T.w
    O = T.pt(0, 400)
    R = [(40, 146), (88, 160), (136, 178), (172, 204), (184, 250), (180, 304), (170, 356), (160, 450), (152, 580), (158, 900)]
    torso = catmull(R + [(-x, y) for x, y in reversed(R)], closed=True, n=8)
    p.fill(T(torso), SHIRT)
    grime(p, T, T(torso), GRIME, 1.0, O)
    for sx, op in ((-1, 0.42), (1, 0.26)):
        M = (lambda q: q) if sx > 0 else mir
        p.shade(T(M(catmull([(178, 290), (136, 330), (118, 520), (128, 900), (158, 900), (152, 580), (170, 356)], closed=True, n=6))),
                SHIRT_SH, opacity=op)
    p.shade(T(catmull([(-44, 160), (44, 160), (64, 214), (0, 232), (-64, 214)], closed=True, n=6)), SHIRT_SH, opacity=0.2)
    if hold_phone:
        p.shade(T(catmull([(-80, 452), (80, 452), (66, 520), (0, 536), (-66, 520)], closed=True, n=6)), SHIRT_SH, opacity=0.18)   # under the hands
    collar = catmull([(-46, 148), (-24, 166), (0, 172), (24, 166), (46, 148), (54, 156), (26, 181), (0, 189), (-26, 181), (-54, 156)],
                     closed=True, n=6)
    p.fill(T(collar), '#9c7630')
    p.outline(T(collar), w=W(1.7))
    p.line(T(catmull([(-48, 154), (-24, 174), (0, 180), (24, 174), (48, 154)], n=6)), w=W(0.9), alpha=0.5)
    for pts, sd in (([(-150, 306), (-112, 332), (-70, 334)], -1), ([(152, 308), (114, 334), (74, 338)], 1),
                    ([(-146, 380), (-116, 400), (-92, 398)], -1), ([(148, 384), (120, 404), (96, 402)], 1),
                    ([(-104, 566), (-80, 650), (-88, 770)], -1), ([(104, 566), (86, 660), (94, 790)], 1),
                    ([(-24, 520), (-8, 610), (-14, 700)], -1), ([(40, 500), (30, 580)], 1),
                    ([(-60, 232), (-40, 262), (-10, 270)], -1), ([(66, 236), (44, 266)], 1)):
        fold(p, T, pts, w=1.6, color=SHIRT_SH, op=0.26, side=sd, width=15)
    p.line(T(catmull([(-x, y) for x, y in R[4:]], n=8)), w=W(2.6), sketch=1)
    p.line(T(catmull(R[4:], n=8)), w=W(2.2), sketch=1)
    PT = T.sub(0, 360, 1.0, -3)
    for sx in (-1, 1):
        M = (lambda q: q) if sx > 0 else mir
        # the arm: one tube from the shoulder (hidden in the sleeve) to the wrist (at the phone, or hanging by the side)
        if hold_phone:
            S, E, Wr = np.array([170.0, 240.0]), np.array([198.0, 470.0]), np.array([72.0, 420.0])
        else:
            S, E, Wr = np.array([170.0, 240.0]), np.array([206.0, 494.0]), np.array([212.0, 736.0])
        limb_chain(p, T, M(mid5(S, E, Wr)), [98, 104, 84, 86, 64], SKIN, sh_side=sx, sh_op=0.36)
        if hold_phone:
            p.line(T(M(catmull([(214, 452), (226, 474), (216, 494)], n=4))), w=W(1.1), alpha=0.5, taper=0.6)  # elbow
            p.line(T(M(catmull([(176, 400), (184, 436)], n=3))), w=W(1.0), alpha=0.35, taper=0.8)            # biceps edge
        else:
            p.line(T(M(catmull([(246, 476), (254, 496), (246, 516)], n=4))), w=W(1.1), alpha=0.5, taper=0.6)  # elbow
            hand_side(p, T.sub(sx * 212, 730, 1.3, sx * -3, sx=-float(sx)), 'relaxed')
        # the sleeve is part of the shirt: the shoulder slope rounds into it and the arm comes out of its loose hem
        slv = catmull([(120, 174), (176, 190), (212, 214), (231, 262), (241, 332), (184, 354), (114, 338), (116, 292), (114, 232)],
                      closed=True, n=6)
        p.fill(T(M(slv)), SHIRT, edge=0.0)
        grime(p, T, T(M(slv)), GRIME, 0.9, O)
        p.shade(T(M(catmull([(231, 262), (241, 332), (184, 354), (196, 300), (206, 240)], closed=True, n=5))), SHIRT_SH,
                opacity=0.4 if sx < 0 else 0.26)
        p.shade(T(M(ribbon([(238, 346), (184, 368), (124, 352)], 20, 16))), SKIN_SH, opacity=0.4)             # hem shadow on the arm
        for pts, al in (([(196, 214), (212, 270), (204, 332)], 0.6), ([(150, 262), (160, 304), (150, 338)], 0.45)):
            fold(p, T, M(pts), w=1.3, color=SHIRT_SH, op=0.16, alpha=al, side=sx, width=12)
        p.line(T(M(catmull([(88, 160), (124, 174), (176, 190), (212, 214), (231, 262), (241, 332)], n=6))), w=W(2.5), sketch=1)
        p.line(T(M(catmull([(241, 332), (184, 354), (118, 338)], n=5))), w=W(2.0))
        p.line(T(M(catmull([(238, 320), (184, 341), (122, 326)], n=5))), w=W(0.9), alpha=0.5)                # hem stitch
        p.line(T(M(catmull([(118, 338), (132, 300), (140, 262)], n=4))), w=W(1.3), alpha=0.6, taper=0.7)      # armpit crease
    if not hold_phone:
        return None
    # phone, back towards the viewer
    phone = rrect(-48, -100, 48, 100, 12)
    p.fill(PT(phone), '#1c1f26')
    p.shade(PT(rrect(-42, -94, 42, 94, 10)), '#05070a', opacity=0.4)
    p.fill(PT(rrect(-36, -88, -4, -56, 7)), '#2d313a')
    for cx, cy in ((-26, -78), (-13, -78), (-26, -65)):
        p.fill(PT(ellipse(cx, cy, 5, 5)), '#0a0b0e', wobble=0.2)
        p.fill(PT(ellipse(cx - 1.2, cy - 1.2, 1.3, 1.3)), '#9aa4b8', wobble=0, edge=0)
    p.outline(PT(phone), w=W(2.4))
    # hands: the back of each hand beside the phone, four fingers wrapped over its back, joined to the forearm
    hands = []
    for sx in (-1, 1):
        M = (lambda q: q) if sx > 0 else mir
        palm = catmull(M([(50, -62), (76, -58), (92, -20), (94, 30), (86, 78), (70, 104), (50, 100), (46, 40), (46, -30)]),
                       closed=True, n=6)
        p.fill(PT(palm), SKIN)
        p.shade(PT(M(catmull([(76, -58), (92, -20), (94, 30), (86, 78), (70, 104), (72, 40), (74, -20)], closed=True, n=5))),
                SKIN_SH, opacity=0.4)
        hand_shapes = [PT(palm)]
        for k, fy in enumerate((-44, -17, 10, 36)):
            tipx = (18, 13, 15, 22)[k]
            f = ribbon(M([(80, fy + 3), (52, fy - 1), (tipx + 8, fy)]), 25, 20)
            tip = ellipse(sx * (tipx + 8), fy, 9.5, 10.0, n=16)
            p.fill([PT(f), PT(tip)], SKIN, wobble=0.3)
            p.shade(PT(ribbon(M([(80, fy + 11), (52, fy + 7), (tipx + 8, fy + 8)]), 7, 5)), SKIN_SH, opacity=0.4, wobble=0.3)
            h = len(f) // 2
            p.line(PT(f[:h]), w=W(1.5), taper=0.25)
            p.line(PT(f[h:]), w=W(1.5), taper=0.25)
            a0, a1 = (math.pi * 0.5, math.pi * 1.5) if sx > 0 else (-math.pi * 0.5, math.pi * 0.5)
            p.line(PT(ellipse(sx * (tipx + 8), fy, 9.5, 10.0, n=10, a0=a0, a1=a1)), w=W(1.5))
            nail = ellipse(sx * (tipx + 9), fy - 1, 5.2, 5.6, n=12)
            p.fill(PT(nail), '#c9a58a', wobble=0.2)
            p.line(PT(M(catmull([(57, fy - 9), (55, fy), (57, fy + 9)], n=4))), w=W(0.9), alpha=0.5)          # knuckle crease
            hand_shapes += [PT(f), PT(tip)]
        p.line(PT(catmull(M([(50, -62), (76, -58), (92, -20), (94, 30), (86, 78), (70, 104)]), n=6)), w=W(1.9))
        for ky in (-40, -14, 12):
            p.line(PT(M(catmull([(78, ky + 4), (86, ky + 13), (79, ky + 22)], n=4))), w=W(1.0), alpha=0.55)   # knuckles
        hands += hand_shapes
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
    p.shade(T(catmull([(-58, 96), (-10, 104), (30, 118), (36, 152), (-10, 146), (-56, 138)], closed=True, n=5)), SKIN_SH, opacity=0.5)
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
    base = [(54, -110), (42, -152), (-20, -184), (-84, -162), (-112, -92), (-110, -16), (-94, 42), (-66, 80), (-54, 58),
            (-46, 28), (-42, -14), (-14, -20), (0, 2), (12, -8), (10, -50), (24, -90), (52, -100)]
    hair = scallop(catmull(base, closed=True, n=6), amp=9, every=26, rng=rng)
    p.fill(T(hair), HAIR, wobble=0.8, **INKY)
    for spine, w0 in (([(30, -150), (56, -126), (66, -104), (60, -84)], 24), ([(0, -170), (34, -144), (46, -120), (40, -98)], 22),
                      ([(-34, -40), (-24, -12), (-30, 14)], 16), ([(-60, -170), (-20, -176), (14, -164)], 20),
                      ([(-96, -120), (-120, -96), (-122, -70)], 18), ([(-70, -176), (-104, -168), (-118, -140)], 18),
                      ([(-104, -20), (-118, 6), (-110, 30)], 16), ([(-20, -186), (8, -200), (30, -190)], 14)):
        p.fill(T(ribbon(catmull(spine, n=4), w0, 3)), HAIR, wobble=0.5, edge=0.1, **INKY)
    for k in range(11):
        x0 = -100 + 140 * (k + rng.uniform(0.1, 0.9)) / 11
        y0 = rng.uniform(-170, -20) if x0 < -40 else rng.uniform(-170, -100)
        spine = [(x0, y0), (x0 + 16, y0 + 14), (x0 + 22, y0 + 34)] if x0 > -30 else [(x0, y0), (x0 - 12, y0 + 18), (x0 - 16, y0 + 38)]
        p.fill(T(ribbon(spine, 2.8, 0.8)), HAIR_HI, wobble=0.3, edge=0.0, **INKY)
    p.line(T(catmull(base[:8], n=7)), w=W(2.3), sketch=1)
    return dict(face=T(face), hair=T(hair))


# ======================================================================= worn cloth, hands
def grime(p, T, shape, color=GRIME, k=1.0, origin=None):
    """Worn, dirty cloth like the reference art: a few large soft dirt patches, never a spotted pattern. The patch
    size follows the figure's size on screen, and the patches are fixed to the figure (origin, by default T's own
    origin), so they travel with the character instead of sliding over it."""
    o = T.pt(0, 0) if origin is None else origin
    big, small = ('L', 'M') if T.s > 0.5 else ('M', 'S')
    p.stains(shape, color, cover=0.30, scale=big, opacity=0.36 * k, soft=0.3, origin=o)
    p.stains(shape, color, cover=0.10, scale=small, opacity=0.16 * k, soft=0.45, origin=o)


def fold(p, F, pts, w=1.6, color=SHIRT_SH, op=0.3, alpha=0.8, side=1, width=14.0):
    """One cloth fold: a tapered ink crease with a soft shadow along one side of it. F maps local points to the
    canvas (a Tx or any function)."""
    q = catmull(pts, n=6) if len(pts) > 2 else list(pts)
    sp = F(q)
    s = math.sqrt(abs((sp[-1][0] - sp[0][0]) ** 2 + (sp[-1][1] - sp[0][1]) ** 2)) / (
        math.hypot(q[-1][0] - q[0][0], q[-1][1] - q[0][1]) + 1e-6)
    if op:
        sh_pts = ribbon([(x + side * width * 0.4, y + width * 0.3) for x, y in pts], width, width * 0.15)
        p.shade(F(sh_pts), color, opacity=op, wobble=0.6)
    p.line(sp, w=max(1.0, w * s), taper=0.7, alpha=alpha)


def hand_side(p, H, kind='relaxed', color=SKIN, sh=SKIN_SH, dark=False):
    """A hand seen from the side / back, with real fingers. Hand frame H: wrist at (0, 0), fingers towards +y, thumb
    on the +x side; about 125 units long. kind: relaxed (loosely curled), flat (pressed on a door), fist."""
    W = H.w

    def finger(x0, y0, L, w, curl, lean=0.0):
        spn = [(x0, y0), (x0 + lean * 0.5 + curl * 0.3, y0 + L * 0.55), (x0 + lean + curl, y0 + L)]
        f = ribbon(spn, w, w * 0.8)
        tx, ty = spn[-1]
        tip = ellipse(tx, ty, w * 0.4, w * 0.44, n=16)
        p.fill([H(f), H(tip)], color, wobble=0.3)
        h = len(f) // 2
        p.line(H(f[:h]), w=max(1.0, W(1.2)), taper=0.3)
        p.line(H(f[h:]), w=max(1.0, W(1.2)), taper=0.3)
        p.line(H(ellipse(tx, ty, w * 0.4, w * 0.44, n=10, a0=-0.2, a1=math.pi + 0.2)), w=max(1.0, W(1.2)), taper=0.2)
        p.line(H([(spn[1][0] - w * 0.3, spn[1][1]), (spn[1][0] + w * 0.3, spn[1][1] + 1)]), w=max(0.8, W(0.8)), alpha=0.5)

    if kind == 'fist':
        palm = catmull([(-19, 0), (19, 0), (28, 34), (25, 60), (4, 72), (-18, 66), (-26, 36)], closed=True, n=6)
        p.fill(H(palm), color)
        p.shade(H(catmull([(-19, 0), (0, 0), (0, 70), (-18, 66), (-26, 36)], closed=True, n=5)), sh, opacity=0.6 if dark else 0.35)
        for kx, ky in ((-15, 62), (-4, 68), (8, 68), (19, 61)):
            k_ = ellipse(kx, ky, 7.5, 7.0, n=14)
            p.fill(H(k_), color, wobble=0.2)
            p.line(H(ellipse(kx, ky, 7.5, 7.0, n=10, a0=-0.3, a1=math.pi + 0.3)), w=max(1.0, W(1.2)))
            p.line(H([(kx - 5, 60), (kx - 5.5, 42)]), w=max(0.8, W(0.9)), alpha=0.6, taper=0.6)
        p.outline(H(palm), w=max(1.1, W(1.6)))
        th = ribbon([(19, 12), (31, 32), (24, 52), (9, 57)], 17, 12)
        p.fill(H(th), color, wobble=0.3)
        p.line(H(th), w=max(1.0, W(1.3)), closed=True, taper=0)
        return H(palm)
    flat = kind == 'flat'
    palm = catmull([(-17, 0), (17, 0), (23, 32), (24, 60), (10, 70), (-10, 69), (-22, 60), (-22, 30)], closed=True, n=6)
    spec = (((-15, 58, 52, 11.5, 0, -7), (-6, 62, 64, 12.5, 0, -3), (4, 64, 68, 13, 0, 1), (14, 60, 60, 13, 0, 6)) if flat else
            ((-15, 58, 42, 11.5, 5, -2), (-6, 62, 52, 12.5, 7, -1), (4, 64, 56, 13, 9, 0), (14, 60, 50, 13, 11, 1)))
    for x0, y0, L, w, curl, lean in spec:
        finger(x0, y0, L, w, curl, lean)
    p.fill(H(palm), color)
    p.shade(H(catmull([(-17, 0), (0, 0), (-2, 69), (-22, 60), (-22, 30)], closed=True, n=5)), sh, opacity=0.6 if dark else 0.34)
    p.line(H(catmull([(-17, 0), (-22, 30), (-22, 60)], n=5)), w=max(1.1, W(1.6)))
    p.line(H(catmull([(17, 0), (23, 32), (24, 60)], n=5)), w=max(1.1, W(1.6)))
    for kx in (-10, -1, 9):                                    # knuckle dips between the fingers
        p.line(H(catmull([(kx - 3, 63), (kx, 68), (kx + 3, 63)], n=4)), w=max(0.8, W(0.9)), alpha=0.6)
    for kx, ky in ((-12, 36), (0, 38), (11, 36)):              # tendons on the back of the hand
        p.line(H([(kx * 0.7, 14), (kx, ky + 18)]), w=max(0.8, W(0.8)), alpha=0.3, taper=0.8)
    tsp = [(16, 10), (36, 30), (47, 54)] if flat else [(15, 8), (30, 34), (33, 62)]
    th = ribbon(tsp, 18, 13)
    tip = ellipse(tsp[-1][0], tsp[-1][1], 6.5, 7.0, n=14)
    p.fill([H(th), H(tip)], color, wobble=0.3)
    h = len(th) // 2
    p.line(H(th[:h]), w=max(1.0, W(1.3)), taper=0.3)
    p.line(H(th[h:]), w=max(1.0, W(1.3)), taper=0.3)
    p.line(H(ellipse(tsp[-1][0], tsp[-1][1], 6.5, 7.0, n=10, a0=-0.4, a1=math.pi + 0.2)), w=max(1.0, W(1.2)))
    if dark:
        p.shade(H(catmull([(-24, 0), (36, 0), (40, 130), (-24, 130)], closed=True, n=4)), sh, opacity=0.3, wobble=0)
    return H(palm)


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
    H = T.sub(wrist[0], wrist[1], size * 0.72, ang - 90, sx=-1.0 if flip else 1.0)
    hand_side(p, H, 'relaxed', color=color)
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
    grime(p, T, T(back), GRIME, 1.0, T.pt(0, 400))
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
    p.fill(T(hair), HAIR, wobble=0.9, **INKY)
    p.fill(T(catmull([(-36, 62), (-18, 74), (0, 70), (18, 76), (36, 62), (42, 84), (-42, 84)], closed=True, n=5)), SKIN)
    p.shade(T(catmull([(-38, 64), (38, 64), (42, 84), (-42, 84)], closed=True, n=4)), SKIN_SH, opacity=0.5)
    for k in range(15):
        x0 = -70 + 140 * (k + rng.uniform(0.1, 0.9)) / 15
        y0 = rng.uniform(-170, 40)
        d = np.sign(x0 + 1e-3)
        spine = [(x0, y0), (x0 + 8 * d, y0 + 18), (x0 + 4 * d, y0 + 36)]
        p.fill(T(ribbon(spine, 2.8, 0.8)), HAIR_HI, wobble=0.3, edge=0.0, **INKY)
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



# ======================================================================= OLD WOMAN: head in profile
def woman_head_profile(p, T, rng=None, dark=0.34):
    """Old woman's head in profile, facing +x (mirror the Tx to face left): gaunt, hooked nose, sunken mouth, the eye
    a dark hollow, thin grey hair pulled back into a bun. Eye at about (48, -14), chin (62, 116), neck towards +y."""
    rng = rng or np.random.default_rng(22)
    W = T.w
    fp = [(36, -124), (56, -92), (64, -54), (58, -30), (66, -12), (84, 14), (99, 36), (88, 50), (72, 50), (74, 60), (66, 66),
          (71, 75), (63, 85), (70, 100), (60, 116), (32, 122), (-6, 104), (-26, 82), (-58, 80), (-90, 28), (-98, -40), (-72, -120),
          (-12, -150)]
    face = catmull(fp, closed=True, n=7)
    p.fill(T(face), OLD_SKIN)
    p.shade(T(catmull([(10, 24), (48, 30), (54, 60), (40, 92), (10, 80), (0, 50)], closed=True, n=6)), SKIN_SH, opacity=0.3)
    p.shade(T(catmull([(-28, 86), (-6, 104), (32, 122), (58, 116), (36, 104), (8, 92), (-14, 74)], closed=True, n=5)), SKIN_SH,
            opacity=0.45)
    p.shade(T(catmull([(20, -78), (50, -72), (44, -42), (16, -46)], closed=True, n=5)), SKIN_SH, opacity=0.3)
    front = catmull(fp[:15] + [(32, 122), (8, 88), (-2, 20), (8, -60)], closed=True, n=6)
    if dark:
        p.shade(T(face), '#1a1418', opacity=dark, wobble=0.5)
    p.shade(T(catmull([(28, -32), (46, -38), (62, -30), (60, -8), (42, -2), (28, -10)], closed=True, n=6)), '#120c0c', opacity=0.7,
            bleed=W(2.5), wobble=W(1.5))
    p.shade(T(catmull([(38, -26), (48, -29), (56, -23), (54, -11), (44, -8), (38, -14)], closed=True, n=6)), '#080505', opacity=0.9,
            bleed=W(1.5))
    p.hatch(T(catmull([(-4, 14), (46, 22), (50, 62), (34, 96), (2, 86)], closed=True, n=5)), angle=62, sp=max(3.0, W(7)),
            w=max(1, W(0.8)), alpha=0.2, seg=(W(20), W(60)))
    for pts, w_, al in (([(28, -46), (50, -52), (68, -40)], 1.8, 0.9), ([(80, 46), (70, 42), (68, 50)], 1.6, 0.9),
                        ([(56, 38), (52, 58), (58, 80)], 1.3, 0.7), ([(72, 67), (61, 69), (52, 64)], 1.9, 1.0),
                        ([(52, 64), (48, 72)], 1.2, 0.7), ([(58, 92), (52, 100), (56, 108)], 1.0, 0.6),
                        ([(28, -106), (48, -100)], 1.0, 0.55), ([(32, -90), (54, -84)], 1.0, 0.55), ([(36, -74), (56, -70)], 1.0, 0.5),
                        ([(22, -18), (10, -22)], 0.9, 0.6), ([(22, -10), (8, -8)], 0.9, 0.6), ([(24, -2), (12, 4)], 0.9, 0.5),
                        ([(30, 30), (22, 56), (28, 84)], 1.1, 0.6), ([(40, 10), (48, 16), (58, 12)], 1.0, 0.6)):
        p.line(T(catmull(pts, n=5) if len(pts) > 2 else pts), w=W(w_), alpha=al, taper=0.6)
    ear = ellipse(-24, 8, 17, 30, rot=0.22)
    p.fill(T(ear), OLD_SKIN)
    p.shade(T(ear), '#1a1418', opacity=dark * 0.8, wobble=0.3)
    p.shade(T(ellipse(-22, 10, 9, 20, rot=0.22)), SKIN_SH, opacity=0.55)
    p.outline(T(ear), w=W(1.7))
    p.line(T(catmull(fp[:16], n=7)), w=W(2.3), taper=0.3, sketch=1)
    # thin grey hair dragged back from the forehead to a bun low on the back of the head
    hair = catmull([(46, -116), (16, -148), (-40, -160), (-96, -122), (-114, -44), (-98, 30), (-66, 70), (-50, 44), (-44, 4), (-36, -26),
                    (-4, -58), (26, -88)], closed=True, n=6)
    p.fill(T(hair), GREY_HAIR)
    p.shade(T(hair), '#4a4850', opacity=0.42, wobble=0.5)
    p.shade(T(catmull([(-40, -150), (-96, -116), (-110, -44), (-96, 26), (-66, 62), (-70, 0), (-60, -80)], closed=True, n=5)),
            '#34323a', opacity=0.45)
    for k in range(7):                                          # strands swept back towards the bun
        f = k / 6.0
        a0 = (36 - 60 * f, -112 + 86 * f * f)
        a1 = (-40 - 30 * f, -138 + 150 * f)
        p.line(T(catmull([a0, ((a0[0] + a1[0]) / 2, (a0[1] + a1[1]) / 2 - 14 + 10 * f), a1, (-100, -70 + 40 * f)], n=6)),
               w=W(0.8), alpha=0.45, taper=0.6)
    bun = ellipse(-114, -62, 38, 34)
    p.fill(T(bun), GREY_HAIR)
    p.shade(T(bun), '#4a4850', opacity=0.42, wobble=0.4)
    p.shade(T(ellipse(-120, -54, 28, 24)), '#34323a', opacity=0.5)
    p.outline(T(bun), w=W(1.9))
    for r_ in (24, 12):
        p.line(T(ellipse(-114, -62, r_, r_ * 0.9, n=20, a0=0.6, a1=5.2)), w=W(0.9), alpha=0.6)
    p.line(T(hair), w=W(1.8), closed=True)
    for k in range(5):                                         # loose wisps standing off the crown
        x0 = -90 + 26 * k + rng.uniform(-6, 6)
        y0 = -150 + abs(x0 + 30) * 0.22
        p.line(T(catmull([(x0, y0 + 6), (x0 + rng.uniform(-8, 8), y0 - 10), (x0 + rng.uniform(-16, 16), y0 - 20)], n=3)),
               w=W(0.7), alpha=0.55, taper=0.6)
    for k in range(4):
        x0, y0 = rng.uniform(-70, -40), rng.uniform(30, 60)
        p.line(T(catmull([(x0, y0), (x0 - 4, y0 + 24), (x0 + rng.uniform(-8, 8), y0 + 46)], n=3)), w=W(0.7), alpha=0.6, taper=0.6)
    return dict(face=T(front), head=T(face), hair=T(hair), bun=T(bun))


# ======================================================================= OLD WOMAN standing (3/4, facing left, head bowed)
def woman_standing(p, T, rng=None, head_rot=0.0, reach=0.0, face='profile'):
    """Thin, stooped old woman in a worn white cotton saree, standing and looking down to her left (viewer's left).
    Local frame: head centre (0, 0), head ~300 tall, feet near y=1900. reach (0..1) lifts her near arm towards
    whoever she is looking at. Returns silhouette shapes."""
    rng = rng or np.random.default_rng(31)
    W = T.w
    O = T.pt(0, 900)
    BLOUSE, DIRT = '#cbc4b3', '#8f8574'
    shapes = []
    # the end of the pallu hanging down her back from her left shoulder (behind everything)
    bp = [(96, 186), (152, 216), (190, 340), (206, 640), (218, 990), (162, 1016), (140, 700), (120, 420)]
    back_pallu = catmull(bp, closed=True, n=7)
    p.fill(T(back_pallu), SAREE)
    p.shade(T(back_pallu), SAREE_SH, opacity=0.42)
    for pts in ([(150, 250), (176, 600), (190, 980)], [(128, 320), (150, 640), (166, 1000)]):
        fold(p, T, pts, w=1.5, color=SAREE_SH, op=0.25, width=16)
    p.line(T(catmull(bp[:6], n=7)), w=W(2.0))
    p.line(T(catmull([(218, 990), (190, 1010), (162, 1016)], n=4)), w=W(1.8))
    shapes.append(T(back_pallu))
    # far arm (her left), hanging behind the body
    limb_chain(p, T, mid5((122, 240), (134, 560), (112, 836)), [54, 56, 42, 44, 32], OLD_SKIN, sh=SKIN_SH, sh_side=1, sh_op=0.4,
               dark=0.3)
    hand_side(p, T.sub(110, 830, 1.4, 6, sx=-0.84), 'relaxed', color=OLD_SKIN, dark=True)
    # bare feet under the hem
    for fx in (-152, -74):
        foot = catmull([(fx - 46, 1902), (fx - 36, 1884), (fx + 18, 1878), (fx + 38, 1890), (fx + 40, 1914), (fx - 42, 1918)],
                       closed=True, n=5)
        p.fill(T(foot), OLD_SKIN)
        p.shade(T(foot), SKIN_SH, opacity=0.4)
        p.outline(T(foot), w=W(1.5))
        for k in range(4):
            tx_ = fx - 38 + k * 9
            p.line(T([(tx_, 1900), (tx_ - 1, 1916)]), w=W(0.9), alpha=0.6)
        shapes.append(T(foot))
    # the body: stooped shoulders, hollow chest, the saree wrapped round the hips and falling to the floor
    Lf = [(-36, 150), (-112, 188), (-150, 216), (-146, 300), (-114, 420), (-98, 540), (-124, 700), (-140, 1000), (-158, 1300),
          (-202, 1866)]
    hem = [(-150, 1898), (-88, 1884), (-24, 1902), (44, 1888), (112, 1902)]
    Rb = [(198, 1878), (172, 1500), (154, 1100), (142, 720), (114, 540), (136, 400), (152, 290), (140, 216), (96, 186), (40, 150)]
    body = catmull(Lf + hem + Rb, closed=True, n=7)
    p.fill(T(body), SAREE)
    grime(p, T, T(body), DIRT, 0.75, O)
    blouse = catmull([(-36, 150), (-112, 188), (-150, 216), (-146, 300), (-114, 420), (-104, 480), (70, 486), (136, 400), (152, 290),
                      (140, 216), (96, 186), (40, 150)], closed=True, n=6)
    p.fill(T(blouse), BLOUSE)
    p.shade(T(blouse), SAREE_SH, opacity=0.28)
    # shadow side of the body (her back) and under the waist tuck
    p.shade(T(catmull([(60, 240), (152, 290), (136, 400), (114, 540), (142, 720), (154, 1100), (172, 1500), (198, 1878), (90, 1900),
                       (80, 1300), (70, 800), (56, 500)], closed=True, n=6)), SAREE_SH, opacity=0.38)
    p.shade(T(catmull([(-100, 520), (114, 536), (130, 640), (-118, 640)], closed=True, n=4)), SAREE_SH, opacity=0.22)
    p.wash(T(catmull([(-202, 1820), (0, 1840), (198, 1830), (198, 1878), (112, 1902), (44, 1888), (-24, 1902), (-88, 1884),
                      (-150, 1898), (-202, 1866)], closed=True, n=5)), DIRT, opacity=0.4)             # the dirty hem
    p.line(T(catmull([(-102, 506), (-40, 522), (40, 516), (116, 530)], n=6)), w=W(1.6), alpha=0.85)      # waist tuck
    # pleats falling from the waist and fanning out to the floor, long folds down her back side
    for x0, x1 in ((-84, -190), (-62, -144), (-40, -98), (-18, -54), (6, -10)):
        fold(p, T, [(x0, 548), ((x0 + x1) / 2 - 8, 1200), (x1, 1884)], w=1.9, color=SAREE_SH, op=0.28, width=26)
    for pts, al in (([(46, 600), (70, 1200), (104, 1892)], 0.75), ([(92, 640), (124, 1250), (162, 1884)], 0.7),
                    ([(-112, 640), (-20, 706), (96, 650)], 0.6), ([(-124, 790), (0, 860), (126, 800)], 0.55),
                    ([(-134, 1000), (-40, 1050), (60, 1010)], 0.4)):
        fold(p, T, pts, w=1.4, color=SAREE_SH, op=0.2, alpha=al, width=18)
    p.line(T(catmull([(-202, 1866)] + hem + [(198, 1878)], n=6)), w=W(1.9))
    # the pallu crossing the chest from her right hip up over her left shoulder
    cp = [(-126, 596), (-66, 672), (32, 470), (114, 300), (150, 224), (110, 188), (52, 170), (-10, 300), (-98, 520)]
    cross = catmull(cp, closed=True, n=6)
    p.fill(T(cross), '#e6e1d4')
    grime(p, T, T(cross), DIRT, 0.6, O)
    p.shade(T(catmull([(-126, 596), (-66, 672), (32, 470), (64, 400), (0, 440), (-76, 590)], closed=True, n=5)), SAREE_SH,
            opacity=0.38)
    for pts in ([(-98, 590), (-10, 420), (84, 240)], [(-76, 632), (20, 470), (112, 270)], [(-106, 548), (-30, 400), (56, 216)],
                [(-50, 560), (30, 400)]):
        fold(p, T, pts, w=1.5, color=SAREE_SH, op=0.2, width=14)
    p.line(T(catmull([(-126, 596), (-66, 672), (32, 470), (114, 300), (150, 224)], n=6)), w=W(2.0))
    p.line(T(catmull([(52, 170), (-10, 300), (-98, 520), (-126, 596)], n=6)), w=W(1.8))
    p.line(T(catmull(Lf, n=7)), w=W(2.4), sketch=1)
    p.line(T(catmull(Rb, n=7)), w=W(2.2), sketch=1)
    shapes += [T(body), T(cross)]
    # near arm (her right): thin and bony, hanging; reach lifts it forward
    shp = np.array([-126.0, 246.0])
    a_up = math.radians(2 + 46 * reach)
    a_lo = math.radians(2 + 46 * reach + 9 + 23 * reach)
    elb = shp + np.array([-math.sin(a_up), math.cos(a_up)]) * 340
    wri = elb + np.array([-math.sin(a_lo), math.cos(a_lo)]) * 280
    arm = limb_chain(p, T, mid5(shp, elb, wri), [58, 60, 44, 46, 34], OLD_SKIN, sh=SKIN_SH, sh_side=-1, sh_op=0.4)
    u = (elb - shp) / (np.linalg.norm(elb - shp) + 1e-6)
    nv = np.array([-u[1], u[0]])
    p.line(T(catmull([tuple(elb - u * 16 + nv * 20), tuple(elb + nv * 28), tuple(elb + u * 16 + nv * 18)], n=4)), w=W(1.1), alpha=0.6)
    p.line(T(catmull([tuple(shp + u * 150 - nv * 8), tuple(shp + u * 230 - nv * 12), tuple(elb - nv * 6)], n=4)), w=W(0.9), alpha=0.4,
           taper=0.8)
    slv = catmull([tuple(shp - u * 34 + nv * 44), tuple(shp + nv * 46), tuple(shp + u * 104 + nv * 42), tuple(shp + u * 112),
                   tuple(shp + u * 104 - nv * 42), tuple(shp - nv * 46), tuple(shp - u * 34 - nv * 44)], closed=True, n=5)
    p.fill(T(slv), BLOUSE)
    p.shade(T(slv), SAREE_SH, opacity=0.34)
    p.line(T(catmull([tuple(shp - u * 34 + nv * 44), tuple(shp + nv * 46), tuple(shp + u * 104 + nv * 42), tuple(shp + u * 112),
                      tuple(shp + u * 104 - nv * 42)], n=5)), w=W(1.8))
    p.line(T(catmull([tuple(shp + u * 30 + nv * 20), tuple(shp + u * 92 + nv * 10)], n=3)), w=W(1.0), alpha=0.5, taper=0.7)
    H = T.sub(wri[0], wri[1], 1.5, math.degrees(a_lo), sx=-0.84)
    hand_side(p, H, 'flat' if reach > 0.5 else 'relaxed', color=OLD_SKIN)
    hand_box = H(catmull([(-26, 0), (40, 0), (44, 130), (-26, 130)], closed=True, n=4))
    shapes += [hand_box, T(slv)] + ([arm] if arm is not None else [])
    # thin neck leaning forward + head bowed
    neck = catmull([(-34, 70), (-54, 178), (36, 182), (30, 76)], n=5)
    p.fill(T(neck), OLD_SKIN)
    p.shade(T(neck), SKIN_SH, opacity=0.5)
    p.line(T([(-36, 84), (-54, 176)]), w=W(1.8))
    p.line(T([(32, 90), (36, 180)]), w=W(1.6))
    for x in (-18, 4):
        p.line(T(catmull([(x, 96), (x - 6, 130), (x - 10, 172)], n=4)), w=W(1.0), alpha=0.6)
    if face == 'front':
        FT = T.sub(-10, -10, 0.92, head_rot)
        r = woman_head_front(p, FT, rng=np.random.default_rng(31), hollow=1.0, tilt_shadow=0.35, body=False)
        shapes += [r['face'], T(neck)]
        return dict(shapes=shapes, face=r['face'], head=r['face'], hand=H.pt(0, 90))
    HT = T.sub(-14, 4, 1.0, -30 + head_rot, sx=-1.0)
    r = woman_head_profile(p, HT, rng=np.random.default_rng(32))
    shapes += [r['head'], r['hair'], r['bun'], T(neck)]
    return dict(shapes=shapes, face=r['face'], head=r['head'], hand=H.pt(0, 90))


# ======================================================================= ROHAN asleep in bed
def rohan_in_bed(p, T, rng=None, blanket='#7a6f5e'):
    """Side view, head on the pillow (left), body under a blanket. Same lying frame as rohan_lying."""
    rng = rng or np.random.default_rng(9)
    W = T.w
    rohan_head_profile(p, T.sub(0, 0, 1.0, -90), eyes='closed', rng=rng)
    top = [(130, -30), (200, -96), (380, -120), (560, -92), (760, -80), (900, -84), (1080, -60), (1300, -70), (1500, -50),
           (1700, -64), (1880, -110), (1960, -90), (2000, -20)]
    bl = catmull(top + [(2010, 110), (110, 110)], closed=True, n=6)
    p.fill(T(bl), blanket)
    grime(p, T, T(bl), '#4d4034', 0.8, T.pt(1000, 0))
    p.shade(T(catmull([(110, 30), (2010, 30), (2010, 110), (110, 110)], closed=True, n=4)), '#2a2420', opacity=0.5)
    for x in (300, 520, 740, 980, 1240, 1520, 1760):
        p.line(T(catmull([(x, -90), (x + 30, -20), (x + 10, 60), (x + 40, 100)], n=5)), w=W(1.8), taper=0.6, alpha=0.8)
        p.shade(T(ribbon([(x + 8, -86), (x + 38, -18), (x + 18, 60)], 26, 6)), '#2a2420', opacity=0.36)
    p.line(T(catmull(top, n=6)), w=W(2.8), sketch=1)
    # arm on top of the blanket: one bending tube, the hand resting by the face
    S_, E_, W_ = np.array([236.0, -52.0]), np.array([430.0, -128.0]), np.array([560.0, -44.0])
    limb_chain(p, T, mid5(S_, E_, W_), [104, 108, 86, 88, 64], SKIN, sh_side=1, sh_op=0.36)
    u = (E_ - S_) / np.linalg.norm(E_ - S_)
    nv = np.array([-u[1], u[0]])
    hem_c = S_ + (E_ - S_) * 0.5
    slv = catmull([tuple(S_ - u * 70 + nv * 60), tuple(S_ + nv * 68), tuple(hem_c + nv * 70), tuple(hem_c + u * 8),
                   tuple(hem_c - nv * 68), tuple(S_ - nv * 66), tuple(S_ - u * 70 - nv * 60)], closed=True, n=5)
    p.fill(T(slv), SHIRT)
    grime(p, T, T(slv), GRIME, 0.9, T.pt(236, -52))
    p.shade(T(catmull([tuple(S_ + nv * 20), tuple(hem_c + nv * 70), tuple(hem_c + u * 8), tuple(S_ + nv * 66)], closed=True, n=4)),
            SHIRT_SH, opacity=0.34)
    p.line(T(catmull([tuple(S_ - u * 70 + nv * 60), tuple(S_ + nv * 68), tuple(hem_c + nv * 70), tuple(hem_c + u * 8),
                      tuple(hem_c - nv * 68), tuple(S_ - nv * 66)], n=5)), w=W(2.0))
    fa = W_ - E_
    hand_relaxed(p, T, tuple(W_), math.degrees(math.atan2(fa[1], fa[0])), size=1.9)
    return T(bl)


# ======================================================================= rubber-hose limbs (one piece, no joints)
def mid5(a, b, c):
    """Shoulder-elbow-wrist (or hip-knee-ankle) plus a point inside each segment, so a limb can bulge (biceps,
    forearm, thigh, calf) instead of tapering evenly like a stick."""
    a, b, c = (np.asarray(v, float) for v in (a, b, c))
    return [tuple(a), tuple(a * 0.55 + b * 0.45), tuple(b), tuple(b * 0.5 + c * 0.5), tuple(c)]


def limb_chain(p, T, joints, widths, color, sh=SKIN_SH, sh_side=1, sh_op=0.5, ink=2.0, hide_root=True,
               outline=True, min_ink=1.3, cloth=0.0, dark=0.0):
    """A whole arm / leg as ONE smooth tapered tube through its joints (shoulder-elbow-wrist), so it bends
    like a cartoon limb instead of showing separate pieces. The root end can stay un-inked (it is
    hidden in the sleeve or the hips). cloth > 0 draws cloth creases at the bend (knee, elbow) and stacked
    wrinkles above the cuff (trousers, long sleeves); dark > 0 darkens the whole limb (the far arm and leg)."""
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
    if dark > 0:
        p.shade(full, sh, opacity=dark, wobble=0, bleed=0, flat=True)
    if sh_op > 0:
        # a soft core shadow hugging one edge (round form), not a hard stripe down the limb
        tx, ty = np.gradient(Cx), np.gradient(Cy)
        L = np.sqrt(tx * tx + ty * ty) + 1e-6
        nx, ny = -ty / L, tx / L
        o = sh_side * Wr * 0.31
        msh = tube(Cx + nx * o, Cy + ny * o, Wr * 0.22)
        fsh = np.zeros((p.h, p.w), np.float32)
        fsh[y0:y1, x0:x1] = (np.minimum(msh, m)).astype(np.float32) / 255
        p.shade(fsh, sh, opacity=sh_op, wobble=0.5, bleed=max(0.9, float(Wr.mean()) * 0.07), edge=0.1)
    if cloth > 0 and len(J) >= 3:
        j = len(J) // 2
        a_, b_ = J[j] - J[j - 1], J[j + 1] - J[j]
        a_, b_ = a_ / (np.linalg.norm(a_) + 1e-6), b_ / (np.linalg.norm(b_) + 1e-6)
        t = a_ + b_
        t = t / (np.linalg.norm(t) + 1e-6)
        nrm = np.array([-t[1], t[0]])
        turn = float(np.dot(b_ - a_, nrm))
        bend = math.acos(float(np.clip(np.dot(a_, b_), -1.0, 1.0)))
        inner = nrm * (1.0 if turn > 0 else -1.0) if abs(turn) > 0.04 else nrm * (-sh_side)
        Wj = float(Wd[j])
        amt = min(1.0, 0.3 + bend / 1.1)
        lw = max(1.0, T.w(1.5))
        for q, off in enumerate((-0.26, 0.0, 0.24)):          # short creases on the inside of the bend, closing on it
            p0 = J[j] + inner * Wj * 0.47 + t * off * Wj
            Lc = Wj * (0.24 + 0.34 * amt) * (1.0 if off == 0 else 0.75)
            p1 = p0 - inner * Lc - t * off * Wj * 0.45
            c1 = (p0 + p1) / 2 + t * (0.05 if off >= 0 else -0.05) * Wj
            p.line(catmull([tuple(p0), tuple(c1), tuple(p1)], n=5), w=lw, taper=0.7, alpha=(0.4 + 0.45 * amt) * cloth)
        if bend > 0.5:                                        # a sharp bend pulls the cloth tight round the outside
            po = J[j] - inner * Wj * 0.46
            for sgn in (-1.0, 1.0):
                q0 = po + t * sgn * Wj * 0.34
                q1 = q0 + inner * Wj * 0.2 + t * sgn * Wj * 0.2
                p.line([tuple(q0), tuple(q1)], w=lw * 0.8, taper=0.8, alpha=0.4 * cloth)
        e0, e1 = J[-2], J[-1]                                 # cloth stacking above the cuff
        u = (e1 - e0) / (np.linalg.norm(e1 - e0) + 1e-6)
        nc = np.array([-u[1], u[0]])
        We = float(Wd[-1])
        for q, (f, sd) in enumerate(((0.42, 1.0), (0.62, -1.0), (0.78, 1.0))):
            c0 = e0 + (e1 - e0) * f
            p0 = c0 + nc * sd * We * 0.5
            p1 = c0 - nc * sd * We * 0.12 + u * We * 0.16
            p.line(catmull([tuple(p0), tuple((p0 + p1) / 2 + u * We * 0.12), tuple(p1)], n=4), w=lw * 0.9, taper=0.7,
                   alpha=0.5 * cloth)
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
