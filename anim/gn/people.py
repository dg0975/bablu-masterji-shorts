"""Characters drawn with code: Rohan (25, slim, wavy black hair, stubble, mustard t-shirt) and the
old woman (very thin, white cotton saree, grey hair in a bun, eyes hidden in shadow).

Every part is designed in a local frame (pixels at scale 1, head ~300 px tall) and placed with Tx.
"""
import math
import numpy as np

from .geom import catmull, ellipse, bez, tf, lerp, rrect

SKIN = '#b98463'
SKIN_SH = '#5a3a35'
HAIR = '#16110f'
SHIRT = '#c0922e'
SHIRT_SH = '#4f3a2c'
PANTS = '#4c4f58'
SAREE = '#e4e0d4'
SAREE_SH = '#6b7186'
OLD_SKIN = '#c9b3a0'
GREY_HAIR = '#a9a7a2'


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
def rohan_head_front(p, T, expr='scared', rng=None, shade_side=-1, wet=True, gaze=(0, 0)):
    """Front view head, local frame: eyes at y=-8, chin at y=122, crown about y=-150."""
    rng = rng or np.random.default_rng(1)
    W = T.w
    side = shade_side
    # neck
    neck = catmull([(-40, 70), (-42, 140), (-50, 200), (50, 200), (43, 140), (41, 70)], n=8)
    p.fill(T(neck), SKIN)
    p.shade(T(catmull([(-44, 70), (44, 70), (46, 132), (0, 150), (-46, 132)], closed=True, n=6)), SKIN_SH, opacity=0.8)
    p.shade(T(neck), SKIN_SH, opacity=0.4)
    p.line(T([(-41, 95), (-43, 150), (-49, 198)]), w=W(2.8))
    p.line(T([(41, 95), (44, 150), (50, 198)]), w=W(2.2))
    # ears (small, close to the head)
    ear = catmull([(64, -22), (74, -32), (82, -20), (81, 6), (74, 30), (63, 34)], n=8)
    inner = catmull([(68, -14), (76, -18), (76, 4), (70, 22)], n=6)
    for M in (lambda q: q, mir):
        p.fill(T(M(ear)), SKIN)
        p.shade(T(M(catmull([(66, -16), (76, -20), (77, 6), (70, 26), (64, 22)], closed=True, n=6))), SKIN_SH, opacity=0.45)
        p.line(T(M(ear)), w=W(2.2), taper=0.3)
        p.line(T(M(inner)), w=W(1.2), alpha=0.75)
    # face
    face_r = [(0, -100), (42, -96), (64, -74), (70, -38), (71, -6), (67, 30), (58, 66), (40, 98), (18, 118), (0, 122)]
    face = catmull(sym(face_r), closed=True, n=8)
    p.fill(T(face), SKIN)
    # big shadow plane on one side (graphic-novel split lighting)
    sh_half = catmull([(side * 6, -100), (side * 40, -96), (side * 64, -74), (side * 70, -36), (side * 70, 0),
                       (side * 64, 36), (side * 52, 76), (side * 30, 108), (side * 10, 120),
                       (side * 22, 96), (side * 38, 62), (side * 44, 28), (side * 47, -4), (side * 40, -40),
                       (side * 24, -74)], closed=True, n=6)
    p.shade(T(sh_half), SKIN_SH, opacity=0.6)
    for sx in (-1, 1):
        sock = catmull([(sx * 12, -36), (sx * 34, -44), (sx * 60, -34), (sx * 58, -6), (sx * 36, -8), (sx * 13, -10)], closed=True, n=6)
        p.shade(T(sock), SKIN_SH, opacity=0.42)
        cheek = catmull([(sx * 44, 6), (sx * 64, 14), (sx * 60, 50), (sx * 46, 40)], closed=True, n=6)
        p.shade(T(cheek), SKIN_SH, opacity=0.25)
    p.shade(T(catmull([(-6, -44), (6, -44), (12, 16), (9, 44), (-3, 46), (-9, 16)], closed=True, n=6)), SKIN_SH, opacity=0.3)
    p.shade(T(catmull([(-56, 66), (-36, 100), (0, 124), (36, 100), (56, 66), (40, 90), (0, 110), (-40, 90)], closed=True, n=6)),
            SKIN_SH, opacity=0.3)
    # stubble
    stub = catmull([(-64, 30), (-56, 66), (-38, 98), (-16, 118), (0, 122), (16, 118), (38, 98), (56, 66), (64, 30),
                    (50, 50), (34, 80), (20, 92), (0, 96), (-20, 92), (-34, 80), (-50, 50)], closed=True, n=6)
    p.shade(T(stub), '#3a3440', opacity=0.38)
    lip_area = catmull([(-28, 58), (0, 53), (28, 58), (24, 68), (0, 66), (-24, 68)], closed=True, n=6)
    p.shade(T(lip_area), '#3a3440', opacity=0.32)
    p.dots(T(stub), n=240, r=(W(0.35), W(0.7)), alpha=0.45)
    p.dots(T(lip_area), n=50, r=(W(0.35), W(0.65)), alpha=0.4)

    # eyes
    wide = expr == 'scared'
    closed_eyes = expr == 'sleep'
    for sx in (-1, 1):
        M = (lambda q: q) if sx > 0 else mir
        ex, ey = 32, -10
        o = 15 if wide else 10
        up = [(ex - 19, ey + 2), (ex - 7, ey - o), (ex + 8, ey - o - 1), (ex + 20, ey - 1)]
        lo = [(ex + 20, ey - 1), (ex + 8, ey + (8 if wide else 5)), (ex - 8, ey + (8 if wide else 5)), (ex - 19, ey + 2)]
        if closed_eyes:
            p.line(T(catmull(M([(ex - 19, ey + 1), (ex, ey + 5), (ex + 20, ey)]), n=6)), w=W(2.6), taper=0.5)
            p.line(T(catmull(M([(ex - 14, ey + 9), (ex, ey + 13), (ex + 14, ey + 8)]), n=6)), w=W(1.1), taper=0.7, alpha=0.6)
            continue
        eye = catmull(M(up) + M(lo), closed=True, n=6)
        p.fill(T(eye), '#d6cfc2', wobble=0.5)
        p.shade(T(catmull(M(up) + M([(ex + 14, ey - 5), (ex - 14, ey - 5)]), closed=True, n=6)), '#7d7a80', opacity=0.35, wobble=0.4)
        ir = 7.5 if wide else 9.5
        ix = sx * (ex - 1) + gaze[0]
        iy = ey - 1 + gaze[1]
        p.fill(T(ellipse(ix, iy, ir, ir)), '#3a2618', wobble=0.3)
        p.fill(T(ellipse(ix, iy, ir * 0.45, ir * 0.45)), '#0d0907', wobble=0.2, edge=0.1)
        p.fill(T(ellipse(ix - 2, iy + 3, 2.0, 2.0)), '#fbf7ec', wobble=0.1, edge=0)
        p.line(T(catmull(M(up), n=6)), w=W(3.2), taper=0.5)
        p.line(T(catmull(M(lo), n=6)), w=W(1.5), taper=0.6, alpha=0.85)
        crease = [(ex - 17, ey - 13), (ex, ey - (25 if wide else 19)), (ex + 19, ey - 11)]
        p.line(T(catmull(M(crease), n=6)), w=W(1.4), taper=0.6, alpha=0.8)
        bag = [(ex - 13, ey + 14), (ex, ey + 18), (ex + 15, ey + 12)]
        p.line(T(catmull(M(bag), n=6)), w=W(1.1), taper=0.7, alpha=0.6)
    # brows
    for sx in (-1, 1):
        M = (lambda q: q) if sx > 0 else mir
        if wide:
            b = [(9, -44), (26, -52), (46, -47), (62, -34), (60, -30), (44, -39), (26, -43), (10, -38)]
        else:
            b = [(10, -36), (28, -43), (48, -41), (63, -31), (61, -27), (47, -34), (28, -35), (11, -31)]
        p.fill(T(catmull(M(b), closed=True, n=5)), HAIR, wobble=0.7)
        for k in range(5):
            t = 0.15 + 0.17 * k
            x0, y0 = lerp(b[0], b[3], t)
            p.line(T(M([(x0, y0 + 3), (x0 + 6, y0 - 3)])), w=W(1.0), alpha=0.5)
    if wide:
        p.line(T(catmull([(-7, -52), (0, -48), (7, -52)], n=5)), w=W(1.2), alpha=0.6)
        for y in (-66, -76):
            p.line(T(catmull([(-28, y + 4), (0, y), (28, y + 4)], n=6)), w=W(1.1), alpha=0.45, taper=0.8)
    # nose
    p.line(T(catmull([(-8, -12), (-10, 12), (-12, 30)], n=6)), w=W(1.2), alpha=0.55, taper=0.8)
    p.line(T(catmull([(-15, 32), (-21, 42), (-13, 50), (-4, 48)], n=6)), w=W(2.3), taper=0.4)
    p.line(T(catmull([(15, 32), (21, 42), (13, 50), (4, 48)], n=6)), w=W(1.9), taper=0.4)
    for sx in (-1, 1):
        p.fill(T(ellipse(sx * 8, 47, 4.6, 2.4, rot=sx * 0.3)), '#1a100c', wobble=0.2)
    p.line(T(catmull([(-21, 46), (-28, 64), (-31, 78)], n=6)), w=W(1.4), alpha=0.6, taper=0.7)
    p.line(T(catmull([(21, 46), (28, 64), (31, 78)], n=6)), w=W(1.4), alpha=0.6, taper=0.7)
    # mouth
    if wide:
        mouth = catmull([(-20, 74), (-9, 70), (0, 72), (9, 70), (20, 74), (13, 88), (0, 93), (-13, 88)], closed=True, n=6)
        p.fill(T(mouth), '#2a1210')
        p.fill(T(catmull([(-14, 75), (0, 74), (14, 75), (11, 79), (0, 80), (-11, 79)], closed=True, n=5)), '#d6cebd', wobble=0.3)
        p.line(T(catmull([(-22, 74), (-9, 68), (0, 71), (9, 68), (22, 74)], n=6)), w=W(2.4))
        p.line(T(catmull([(-14, 92), (0, 97), (14, 92)], n=6)), w=W(1.6), taper=0.6)
        p.shade(T(catmull([(-16, 96), (0, 101), (16, 96), (0, 106)], closed=True, n=5)), SKIN_SH, opacity=0.4)
    else:
        p.line(T(catmull([(-20, 78), (-7, 76), (0, 78), (7, 76), (20, 78)], n=6)), w=W(2.2))
        p.line(T(catmull([(-11, 89), (0, 92), (11, 89)], n=6)), w=W(1.5), taper=0.6, alpha=0.8)
    # face outline, heavier on the shadow side
    for sx in (-1, 1):
        M = (lambda q: q) if sx > 0 else mir
        p.line(T(M(catmull([(42, -96), (64, -74), (70, -38), (71, -6), (67, 30), (58, 66), (40, 98), (18, 118), (0, 122)], n=8))),
               w=W(3.0 if sx == side else 2.0), taper=0.3, sketch=1)
    hair_poly = rohan_hair_front(p, T, rng)
    if wet:
        for x, y, s in ((54, -62, 1.0), (-50, -56, 0.8), (22, -66, 0.7)):
            drop = catmull([(x, y - 9 * s), (x + 5 * s, y + 3 * s), (x, y + 8 * s), (x - 5 * s, y + 3 * s)], closed=True, n=5)
            p.fill(T(drop), '#c9d6dc', wobble=0.2)
            p.line(T(drop), w=W(1.2), closed=True)
            p.fill(T(ellipse(x - 1.5 * s, y + 1 * s, 1.4 * s, 2.0 * s)), '#ffffff', wobble=0, edge=0)
    return dict(face=T(face), hair=hair_poly, neck=T(neck))


def rohan_hair_front(p, T, rng):
    """Short wavy black hair, swept to the viewer's left, with soft highlight strands."""
    W = T.w
    base = [(-70, -44), (-78, -94), (-68, -140), (-40, -172), (0, -182), (40, -176), (68, -148), (78, -100), (71, -44),
            (62, -74), (44, -94), (6, -104), (-36, -98), (-60, -76)]
    hair = scallop(catmull(base, closed=True, n=6), amp=4, every=30, rng=rng)
    p.fill(T(hair), HAIR, wobble=1.0, edge=0.15)
    # fringe: broad wavy locks falling to the left over the forehead
    for spine, w0 in (([(52, -128), (30, -104), (6, -92), (-6, -74)], 30),
                      ([(20, -134), (-8, -110), (-34, -96), (-42, -76)], 30),
                      ([(-14, -138), (-44, -114), (-62, -92), (-64, -66)], 28),
                      ([(70, -110), (62, -90), (66, -66)], 18)):
        p.fill(T(ribbon(spine, w0, 4)), HAIR, wobble=0.6)
    for sx in (-1, 1):
        M = (lambda q: q) if sx > 0 else mir
        p.fill(T(M(catmull([(62, -62), (73, -58), (71, -22), (65, -14), (63, -36)], closed=True, n=5))), HAIR, wobble=0.6)
    # highlight strands following the flow
    for k in range(22):
        t = rng.uniform(0, 1)
        x0 = rng.uniform(-50, 60)
        y0 = -170 + abs(x0) * 0.3 + rng.uniform(-6, 30)
        spine = [(x0, y0), (x0 - 16 - 10 * t, y0 + 14), (x0 - 30 - 12 * t, y0 + 34 + 10 * t)]
        p.wash(T(ribbon(spine, 4.5, 1.0)), '#67646c', opacity=0.55, wobble=0.3)
    for k in range(10):
        x0 = rng.uniform(-50, 60)
        y0 = -168 + abs(x0) * 0.3 + rng.uniform(0, 40)
        p.line(T(catmull([(x0, y0), (x0 - 14, y0 + 16), (x0 - 24, y0 + 36)], n=5)), w=W(1.0), alpha=0.6, taper=0.8)
    p.line(T(catmull(base[:9], n=8)), w=W(2.4), sketch=1)
    return T(hair)


# ======================================================================= ROHAN: torso, front
def rohan_torso_front(p, T, rng=None, hold_phone=True):
    """Shoulders hunched in fear, mustard t-shirt, both hands holding a phone at the chest.
    Same local frame as rohan_head_front (attach both with the same Tx). Returns phone geometry."""
    rng = rng or np.random.default_rng(2)
    W = T.w
    R = [(40, 128), (92, 150), (146, 178), (172, 216), (180, 290), (168, 360), (160, 520), (166, 900)]
    torso = catmull(R + [(-x, y) for x, y in reversed(R)], closed=True, n=8)
    p.fill(T(torso), SHIRT)
    for sx, op in ((-1, 0.55), (1, 0.4)):
        M = (lambda q: q) if sx > 0 else mir
        p.shade(T(M(catmull([(176, 280), (126, 320), (104, 520), (120, 900), (166, 900), (162, 520)], closed=True, n=6))), SHIRT_SH, opacity=op)
    collar = catmull([(-44, 130), (-26, 158), (0, 166), (26, 158), (44, 130), (52, 140), (30, 176), (0, 186), (-30, 176), (-52, 140)], closed=True, n=6)
    p.fill(T(collar), '#a77c25')
    p.outline(T(collar), w=W(1.8))
    p.line(T(catmull([(-40, 144), (-22, 168), (0, 174), (22, 168), (40, 144)], n=6)), w=W(1.0), alpha=0.6)
    for spine in ([(-120, 250), (-86, 300), (-70, 360)], [(122, 250), (90, 300), (76, 360)],
                  [(-100, 560), (-74, 640), (-80, 760)], [(100, 560), (80, 650), (86, 780)], [(-20, 520), (0, 600)]):
        p.line(T(catmull(spine, n=6)), w=W(1.7), taper=0.6, alpha=0.8)
        p.shade(T(ribbon([(x + 6, y + 4) for x, y in spine], 14, 2)), SHIRT_SH, opacity=0.35)
    p.line(T(catmull([(-x, y) for x, y in R], n=8)), w=W(2.8), sketch=1)
    p.line(T(catmull(R, n=8)), w=W(2.4), sketch=1)
    if not hold_phone:
        return None
    PT = T.sub(0, 360, 1.0, -3)
    for sx in (-1, 1):
        M = (lambda q: q) if sx > 0 else mir
        # the arm: one tube from the shoulder (hidden in the sleeve) to the wrist at the phone
        limb_chain(p, T, M([(174, 246), (198, 468), (86, 412)]), [70, 58, 46], SKIN, sh_side=sx, sh_op=0.55)
        # the short sleeve is part of the shirt: it sits on the shoulder and covers the top of the arm
        out_edge = [(118, 172), (172, 196), (204, 244), (218, 326), (214, 352)]
        hem = [(214, 352), (180, 360), (148, 346)]
        slv = catmull(out_edge + hem[1:] + [(144, 280), (128, 210)], closed=True, n=6)
        p.fill(T(M(slv)), SHIRT)
        p.shade(T(M(catmull([(204, 244), (218, 326), (214, 352), (184, 356), (190, 300)], closed=True, n=5))), SHIRT_SH,
                opacity=0.45)
        p.line(T(M(catmull(out_edge, n=6))), w=W(2.4), sketch=1)
        p.line(T(M(catmull(hem, n=5))), w=W(2.0))
        p.line(T(M(catmull([(148, 346), (144, 290)], n=4))), w=W(1.4), alpha=0.6)
    # phone, back towards the viewer
    phone = rrect(-48, -100, 48, 100, 12)
    p.fill(PT(phone), '#1c1f26')
    p.shade(PT(rrect(-42, -94, 42, 94, 10)), '#05070a', opacity=0.4)
    p.fill(PT(rrect(-36, -88, -4, -56, 7)), '#2d313a')
    for cx, cy in ((-26, -78), (-13, -78), (-26, -65)):
        p.fill(PT(ellipse(cx, cy, 5, 5)), '#0a0b0e', wobble=0.2)
        p.fill(PT(ellipse(cx - 1.2, cy - 1.2, 1.3, 1.3)), '#9aa4b8', wobble=0, edge=0)
    p.outline(PT(phone), w=W(2.4))
    # hands: palm on each side, fingers curling over the back of the phone
    hands = []
    for sx in (-1, 1):
        palm = catmull([(sx * 46, -50), (sx * 70, -36), (sx * 78, 30), (sx * 66, 70), (sx * 48, 66)], closed=True, n=6)
        hands.append(PT(palm))
        p.fill(PT(palm), SKIN)
        p.shade(PT(palm), SKIN_SH, opacity=0.45)
        p.outline(PT(palm), w=W(1.8))
        for k, fy in enumerate((-30, -6, 18, 42)):
            L = 30 - abs(k - 1.5) * 4
            spine = [(sx * 54, fy), (sx * 44, fy - 1), (sx * (46 - L), fy + 2)]
            fing = ribbon(spine, 21, 17)
            hands.append(PT(fing))
            p.fill(PT(fing), SKIN)
            p.shade(PT(ribbon([(x, y + 4) for x, y in spine], 6, 4)), SKIN_SH, opacity=0.5)
            p.outline(PT(fing), w=W(1.4))
            p.fill(PT(ellipse(sx * (46 - L) + sx * 4, fy + 1, 3.6, 3.0)), '#d9b9a0', wobble=0.2)
    return dict(phone=PT(phone), center=PT.pt(0, 0), top=PT.pt(0, -100), hands=hands)


# ======================================================================= ROHAN: profile head
def rohan_head_profile(p, T, eyes='closed', rng=None, stubble=True, mouth='closed', brow=0.0):
    """Profile facing +x (nose), neck towards +y. Eye at about (48, -12). Rotate T to lie down."""
    rng = rng or np.random.default_rng(4)
    W = T.w
    neck = catmull([(20, 116), (24, 190), (-44, 196), (-50, 100)], n=6)
    p.fill(T(neck + [(0, 60)]), SKIN)
    p.shade(T(catmull([(16, 120), (22, 190), (-6, 192), (-4, 130)], closed=True, n=5)), SKIN_SH, opacity=0.55)
    face = catmull([(40, -120), (58, -82), (66, -42), (60, -20), (70, -2), (90, 30), (94, 38), (80, 47), (68, 50),
                    (72, 60), (67, 68), (71, 77), (64, 87), (70, 103), (62, 119), (34, 126), (-4, 112), (-26, 94),
                    (-62, 90), (-92, 30), (-98, -40), (-70, -120), (-10, -150)], closed=True, n=7)
    p.fill(T(face), SKIN)
    # shading: back of jaw, under the cheekbone, eye socket
    p.shade(T(catmull([(-30, 96), (-4, 112), (34, 126), (60, 118), (40, 110), (10, 100), (-14, 82)], closed=True, n=5)), SKIN_SH, opacity=0.5)
    p.shade(T(catmull([(30, -34), (58, -30), (60, -6), (36, -2)], closed=True, n=5)), SKIN_SH, opacity=0.45)
    if stubble:
        stub = catmull([(70, 82), (70, 103), (62, 119), (34, 126), (-4, 112), (-20, 90), (10, 84), (40, 80)], closed=True, n=5)
        p.shade(T(stub), '#3a3440', opacity=0.22)
        p.dots(T(stub), n=120, r=(W(0.35), W(0.7)), alpha=0.4)
        p.shade(T(catmull([(68, 52), (73, 59), (60, 62)], closed=True, n=4)), '#3a3440', opacity=0.35)
    # ear
    ear = ellipse(-26, 12, 19, 33, rot=0.25)
    p.fill(T(ear), SKIN)
    p.shade(T(ellipse(-24, 14, 11, 22, rot=0.25)), SKIN_SH, opacity=0.5)
    p.outline(T(ear), w=W(2.0))
    p.line(T(catmull([(-30, -8), (-18, -10), (-16, 14), (-24, 30)], n=5)), w=W(1.2), alpha=0.7)
    # eye
    if eyes == 'closed':
        p.line(T(catmull([(36, -12), (46, -7), (58, -9)], n=6)), w=W(2.6), taper=0.5)
        p.line(T(catmull([(40, -4), (50, -1), (57, -4)], n=5)), w=W(1.0), alpha=0.5, taper=0.7)
        for k in range(4):
            x = 42 + k * 4.5
            p.line(T([(x, -8), (x + 1.5, -3)]), w=W(1.0), alpha=0.8)
    elif eyes == 'wide':
        eye = catmull([(38, -12), (50, -26), (62, -14), (52, -2)], closed=True, n=5)
        p.fill(T(eye), '#d8d1c4', wobble=0.3)
        p.fill(T(ellipse(55, -13, 3.6, 4.6)), '#1a100a', wobble=0.1)
        p.line(T(catmull([(36, -12), (50, -27), (63, -14)], n=5)), w=W(2.6), taper=0.5)
        p.line(T(catmull([(40, -2), (52, -1), (60, -6)], n=4)), w=W(1.2), alpha=0.7)
    else:
        eye = catmull([(40, -12), (50, -20), (60, -12), (50, -4)], closed=True, n=5)
        p.fill(T(eye), '#e6dfd1', wobble=0.3)
        p.fill(T(ellipse(54, -12, 5, 7)), '#2a1a10', wobble=0.2)
        p.line(T(catmull([(38, -12), (50, -21), (61, -12)], n=5)), w=W(2.6), taper=0.5)
    by = -brow * 10
    p.fill(T(catmull([(30, -40 + by), (50, -46 + by * 1.3), (66, -40 + by * 0.6), (64, -35 + by * 0.6), (48, -38 + by * 1.3), (32, -34 + by)],
                     closed=True, n=5)), HAIR, wobble=0.5)
    # nose / mouth details
    p.line(T(catmull([(76, 42), (68, 40), (66, 46)], n=4)), w=W(1.8))
    if mouth == 'open':
        p.fill(T(catmull([(72, 64), (66, 62), (58, 66), (60, 80), (68, 84), (72, 78)], closed=True, n=5)), '#2a1210', wobble=0.2)
        p.line(T(catmull([(72, 64), (64, 62), (58, 66)], n=4)), w=W(1.8))
    else:
        p.line(T(catmull([(71, 68), (62, 69), (56, 67)], n=4)), w=W(2.0), taper=0.5)
    p.line(T(catmull([(54, 40), (52, 58), (56, 74)], n=5)), w=W(1.2), alpha=0.55, taper=0.7)
    # face contour ink (front)
    p.line(T(catmull([(40, -120), (58, -82), (66, -42), (60, -20), (70, -2), (90, 30), (94, 38), (80, 47), (68, 50),
                      (72, 60), (67, 68), (71, 77), (64, 87), (70, 103), (62, 119), (34, 126), (-4, 112), (-26, 94)], n=7)),
           w=W(2.6), taper=0.3, sketch=1)
    p.line(T(catmull([(20, 124), (24, 190)], n=3)), w=W(2.0))
    p.line(T(catmull([(-50, 100), (-44, 196)], n=3)), w=W(2.0))
    # hair
    base = [(50, -104), (30, -146), (-24, -166), (-76, -142), (-100, -84), (-100, -16), (-86, 40), (-62, 76), (-52, 56),
            (-40, 30), (-36, -10), (-12, -16), (0, 6), (12, -2), (10, -44), (26, -84), (52, -94)]
    hair = scallop(catmull(base, closed=True, n=6), amp=5, every=24, rng=rng)
    p.fill(T(hair), HAIR, wobble=0.8)
    for spine in ([(30, -128), (52, -104), (62, -84)], [(0, -140), (30, -116), (40, -96)]):
        p.fill(T(ribbon(spine, 20, 3)), HAIR, wobble=0.5)
    for k in range(16):
        x0 = rng.uniform(-90, 30)
        y0 = rng.uniform(-150, -20) if x0 < -40 else rng.uniform(-150, -100)
        spine = [(x0, y0), (x0 - 14, y0 + 16), (x0 - 20, y0 + 36)]
        p.wash(T(ribbon(spine, 4.5, 1.0)), '#67646c', opacity=0.5, wobble=0.3)
    p.line(T(catmull(base[:8], n=7)), w=W(2.4), sketch=1)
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
    p.shade(T(catmull([(-380, 700), (-360, 320), (-300, 220), (-160, 240), (-60, 420), (-40, 700)], closed=True, n=6)), SHIRT_SH, opacity=0.6)
    for spine in ([(-200, 240), (-150, 360), (-160, 500)], [(240, 240), (200, 360), (210, 520)], [(60, 260), (80, 420)]):
        p.line(T(catmull(spine, n=5)), w=W(2.0), taper=0.6, alpha=0.8)
    p.line(T(catmull([(-40, 110), (-150, 150), (-300, 200), (-360, 320), (-380, 700)], n=7)), w=W(3.2), sketch=1)
    p.line(T(catmull([(50, 110), (170, 150), (330, 200), (400, 320), (420, 700)], n=7)), w=W(3.0), sketch=1)
    collar = catmull([(-46, 110), (0, 124), (50, 112), (54, 134), (0, 146), (-50, 132)], closed=True, n=5)
    p.fill(T(collar), '#a77c25')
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
    # skull / hair
    skull = catmull([(-78, -60), (-70, -130), (-30, -172), (24, -174), (66, -136), (78, -60), (70, 20), (52, 66), (0, 78), (-52, 66), (-74, 20)],
                    closed=True, n=7)
    hair = scallop(skull, amp=5, every=26, rng=rng)
    p.fill(T(hair), HAIR, wobble=0.9)
    # nape hairline (skin showing under short hair)
    p.fill(T(catmull([(-40, 52), (-20, 62), (0, 58), (20, 64), (40, 52), (44, 80), (-44, 80)], closed=True, n=5)), SKIN)
    p.shade(T(catmull([(-40, 56), (40, 56), (44, 80), (-44, 80)], closed=True, n=4)), SKIN_SH, opacity=0.5)
    for k in range(26):
        x0 = rng.uniform(-60, 60)
        y0 = rng.uniform(-160, 30)
        spine = [(x0, y0), (x0 + 6 * np.sign(x0 + 1e-3), y0 + 18), (x0 + 14 * np.sign(x0 + 1e-3), y0 + 34)]
        p.wash(T(ribbon(spine, 4.5, 1.0)), '#67646c', opacity=0.5, wobble=0.3)
    for k in range(12):
        x0 = rng.uniform(-60, 60)
        y0 = rng.uniform(-150, 20)
        p.line(T(catmull([(x0, y0), (x0 + 5 * np.sign(x0 + 1e-3), y0 + 20), (x0 + 12 * np.sign(x0 + 1e-3), y0 + 38)], n=4)),
               w=W(1.0), alpha=0.55, taper=0.8)
    p.line(T(catmull([(-78, -60), (-70, -130), (-30, -172), (24, -174), (66, -136), (78, -60)], n=7)), w=W(2.6), sketch=1)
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
    # pallu hanging down her back (behind everything)
    back_pallu = catmull([(70, 170), (150, 230), (190, 520), (200, 1100), (120, 1150), (90, 700), (60, 300)], closed=True, n=7)
    p.fill(T(back_pallu), SAREE)
    p.shade(T(back_pallu), SAREE_SH, opacity=0.45)
    p.wash(T(ribbon([(150, 230), (192, 520), (204, 1100)], 18, 18)), '#6e3f32', opacity=0.7)
    p.outline(T(back_pallu), w=W(2.2))
    shapes.append(T(back_pallu))
    # far arm (her left), mostly hidden
    limb_chain(p, T, [(40, 230), (30, 560), (-10, 830)], [46, 36, 28], OLD_SKIN, sh=SKIN_SH, sh_side=1)
    # body in the saree: thin chest, slightly hunched, the saree falling in an A-line to the floor
    R_out = [(50, 140), (112, 230), (124, 420), (112, 700), (130, 1000), (150, 1400), (172, 1900)]
    L_out = [(-160, 1900), (-150, 1400), (-128, 1000), (-112, 700), (-110, 420), (-90, 220), (-60, 150)]
    body = catmull(R_out + L_out, closed=True, n=7)
    p.fill(T(body), SAREE)
    p.shade(T(catmull([(10, 200), (112, 230), (124, 420), (112, 700), (130, 1000), (150, 1400), (172, 1900), (50, 1900),
                       (40, 1300), (30, 800), (20, 500)], closed=True, n=6)), SAREE_SH, opacity=0.55)
    # pleats fanning out from the waist, soft shadows between them
    for x0, x1 in ((-70, -140), (-40, -90), (-10, -40), (20, 10), (50, 60), (80, 120)):
        spine = [(x0 * 0.7, 720), ((x0 + x1) / 2, 1300), (x1, 1890)]
        p.shade(T(ribbon([(x + 10, y) for x, y in spine], 10, 34)), SAREE_SH, opacity=0.35)
        p.line(T(catmull(spine, n=6)), w=W(1.5), taper=0.5, alpha=0.8)
    # border stripe along the hem
    hem = catmull([(-160, 1868), (0, 1880), (172, 1866), (172, 1900), (0, 1912), (-160, 1900)], closed=True, n=5)
    p.wash(T(hem), '#6e3f32', opacity=0.8)
    for spine in ([(-60, 300), (-40, 480)], [(60, 260), (90, 420)]):
        p.line(T(catmull(spine, n=4)), w=W(1.4), taper=0.6, alpha=0.7)
    p.line(T(catmull(L_out[::-1], n=7)), w=W(2.6), sketch=1)
    # pleats at the front + the pallu crossing the chest
    cross = catmull([(-70, 200), (40, 160), (100, 230), (70, 360), (-80, 520), (-110, 470)], closed=True, n=6)
    p.fill(T(cross), '#ece8dc')
    p.shade(T(cross), SAREE_SH, opacity=0.35)
    p.wash(T(ribbon([(-108, 480), (-80, 516), (70, 356)], 14, 12)), '#6e3f32', opacity=0.7)
    p.outline(T(cross), w=W(1.8))
    p.line(T(catmull([(-60, 150), (-90, 220), (-110, 420), (-120, 700), (-150, 1100), (-170, 1500), (-160, 1900)], n=7)), w=W(2.6), sketch=1)
    p.line(T(catmull(R_out, n=7)), w=W(2.4), sketch=1)
    for tx_ in (-118, -74):
        toe = ellipse(tx_, 1914, 20, 11)
        p.fill(T(toe), OLD_SKIN)
        p.outline(T(toe), w=W(1.4))
    shapes += [T(body), T(cross)]
    # near arm (her right), hanging, bony, the hand slightly curled; reach (0..1) lifts it towards him
    import math as _m
    shp = np.array([-80.0, 240.0])
    a_up = _m.radians(4 + 44 * reach)
    a_lo = _m.radians(4 + 44 * reach + 18 + 14 * reach)
    elb = shp + np.array([-_m.sin(a_up), _m.cos(a_up)]) * 362
    wri = elb + np.array([-_m.sin(a_lo), _m.cos(a_lo)]) * 282
    slv = catmull([(-96, 200), (-60, 210), tuple(shp + (elb - shp) * 0.36 + [24, 0]), tuple(shp + (elb - shp) * 0.36 - [26, 0])], closed=True, n=5)
    limb_chain(p, T, [tuple(shp), tuple(elb), tuple(wri)], [50, 38, 28], OLD_SKIN, sh=SKIN_SH, sh_side=-1)
    p.fill(T(slv), '#d8d3c6')
    p.shade(T(slv), SAREE_SH, opacity=0.4)
    p.outline(T(slv), w=W(1.8))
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
    p.fill(T(neck), OLD_SKIN)
    p.shade(T(neck), SKIN_SH, opacity=0.5)
    p.line(T([(-34, 80), (-40, 168)]), w=W(1.8))
    if face == 'front':
        FT = T.sub(-10, -10, 0.92, head_rot)
        r = woman_head_front(p, FT, rng=np.random.default_rng(31), hollow=1.0, tilt_shadow=0.35, body=False)
        shapes += [r['face'], T(neck)]
        return dict(shapes=shapes, face=r['face'], head=r['face'], hand=H.pt(0, 90))
    HT = T.sub(-14, 4, 1.0, -34 + head_rot)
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
