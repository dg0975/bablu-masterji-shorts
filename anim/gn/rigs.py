"""Poseable characters for animation (cartoon style: walk cycles, takes, squash and stretch).

Every rig is drawn fresh for each frame from a small pose dict, with the same painter and look as the
still pictures. Units are the same as gn/people.py (a head is about 300 units tall).
"""
import bisect
import math
import numpy as np

from .geom import catmull, ellipse
from . import people as pp
from .people import (Tx, ribbon, limb, limb_chain, mid5, grime, fold, SKIN, SKIN_SH, SHIRT, SHIRT_SH, PANTS, PANTS_SH,
                     HAIR)

D = math.radians


def lerp(a, b, u):
    return a + (b - a) * u


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def ease_out(u):
    u = min(1.0, max(0.0, u))
    return 1 - (1 - u) ** 3


def ease_in(u):
    u = min(1.0, max(0.0, u))
    return u ** 3


def _mono(t, ts, vs):
    """Monotone cubic through the keys: the speed is continuous through every key (no stop at each key), there is
    no overshoot, and the motion eases in and out at the first and last key and wherever it turns round."""
    n = len(ts)
    i = max(0, min(n - 2, bisect.bisect_right(ts, t) - 1))
    h = [max(1e-9, ts[k + 1] - ts[k]) for k in range(n - 1)]
    d = [(vs[k + 1] - vs[k]) / h[k] for k in range(n - 1)]

    def m(k):
        if k == 0 or k == n - 1 or d[k - 1] * d[k] <= 0:
            return 0.0
        w1, w2 = 2 * h[k] + h[k - 1], h[k] + 2 * h[k - 1]
        return (w1 + w2) / (w1 / d[k - 1] + w2 / d[k])

    u = min(1.0, max(0.0, (t - ts[i]) / h[i]))
    u2, u3 = u * u, u * u * u
    return ((2 * u3 - 3 * u2 + 1) * vs[i] + (u3 - 2 * u2 + u) * h[i] * m(i) + (-2 * u3 + 3 * u2) * vs[i + 1]
            + (u3 - u2) * h[i] * m(i + 1))


def track(t, keys):
    """Keyframes of floats or pose dicts: keys = [(time, value), ...]. Numbers follow a smooth monotone cubic
    through all keys (continuous speed); text values (eyes, mouth, hands) switch halfway between keys."""
    if t <= keys[0][0]:
        return keys[0][1]
    if t >= keys[-1][0]:
        return keys[-1][1]
    ts = [k[0] for k in keys]
    v0 = keys[0][1]
    if not isinstance(v0, dict):
        return _mono(t, ts, [float(k[1]) for k in keys])
    i = max(0, min(len(ts) - 2, bisect.bisect_right(ts, t) - 1))
    half = (t - ts[i]) / max(1e-9, ts[i + 1] - ts[i]) >= 0.5
    out, last = {}, {}
    names = list(v0)
    for _, v in keys:
        for k in v:
            if k not in names:
                names.append(k)
    for k in names:
        series, cur = [], None
        for _, v in keys:
            cur = v.get(k, cur)
            series.append(cur)
        first = next((x for x in series if x is not None), None)
        series = [first if x is None else x for x in series]
        if isinstance(first, (int, float)) and not isinstance(first, bool):
            out[k] = _mono(t, ts, [float(x) for x in series])
        else:
            out[k] = series[i + 1] if half else series[i]
    return out


def wobble(t, amp, f=11.0, seed=0.0):
    """Small nervous tremble (two incommensurate sines)."""
    return amp * (math.sin(t * f * 6.283 + seed) * 0.6 + math.sin(t * f * 1.618 * 6.283 + 2 * seed) * 0.4)


# ======================================================================= Rohan, side view (facing right)
TH, SH, UA, FA = 470, 450, 320, 290       # thigh, shin, upper arm, forearm lengths


FLOOR = 982.0                  # floor line in the rig frame (HallShot.place puts the floor there)
ANK = FLOOR - 32.0             # ankle height when the foot is flat on the floor


def side_pose(**kw):
    """Pose for rohan_side. Legs are solved with IK from ankle targets (fnx, fny = near foot, ffx, ffy = far
    foot, in the rig frame), so a planted foot stays exactly where it is while the body moves over it."""
    P = dict(x=0.0, y=14.0, lean=4.0, curl=0.0, sx=1.0, sy=1.0,
             fnx=34.0, fny=ANK, ffx=-46.0, ffy=ANK, foot_n=0.0, foot_f=0.0,
             sh_n=-4.0, el_n=12.0, sh_f=4.0, el_f=12.0, head=0.0, eyes='open', mouth='closed', brow=0.0,
             hand_n='relaxed', hand_f='relaxed')
    P.update(kw)
    return P


def _sstep(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


class Spine:
    """A bendable body axis from the hips (s = 0) to the neck (s = 1) in a rig frame (x right, y down).
    theta(s) is its direction in degrees (0 = straight up, +90 = pointing +x). Torso shapes are written in torso
    coordinates (x = towards the chest, y = -s * L: hips at y = 0, neck at y = -L) and bent along the axis, so the
    back curls and arches like a real back instead of the torso turning as one stiff board."""

    def __init__(self, base, L, theta, n=48):
        self.L = float(L)
        s = np.linspace(0.0, 1.0, n + 1)
        th = np.radians([theta(v) for v in s])
        d = np.stack([np.sin(th), -np.cos(th)], 1)
        seg = (d[1:] + d[:-1]) * 0.5 * (self.L / n)
        b = np.asarray(base, float)
        self.s, self.th = s, np.asarray(th)
        self.pts = np.vstack([b, b + np.cumsum(seg, 0)])

    def angle(self, s):
        return math.degrees(float(np.interp(min(1.0, max(0.0, s)), self.s, self.th)))

    def map(self, pts):
        P = np.asarray(pts, float).reshape(-1, 2)
        s = -P[:, 1] / self.L
        sc = np.clip(s, 0.0, 1.0)
        x = np.interp(sc, self.s, self.pts[:, 0])
        y = np.interp(sc, self.s, self.pts[:, 1])
        th = np.interp(sc, self.s, self.th)
        ex = (s - sc) * self.L                        # beyond the ends: carry straight on
        return np.stack([x + np.sin(th) * ex + np.cos(th) * P[:, 0], y - np.cos(th) * ex + np.sin(th) * P[:, 0]], 1)

    def pt(self, x, y):
        return self.map([(x, y)])[0]

    def tup(self, pts):
        return [tuple(v) for v in self.map(pts)]


def _ik(hip, tgt, L1=TH, L2=SH, bend=1.0):
    """Two-bone IK: knee and ankle for a leg from the hip towards the target, knee pointing forward (+x);
    bend=-1 bends the other way (an elbow pointing back)."""
    d = np.asarray(tgt, float) - hip
    dist = float(math.hypot(d[0], d[1]))
    u = d / max(dist, 1e-6)
    dc = min(max(dist, abs(L1 - L2) + 1.0), L1 + L2 - 0.5)
    a = (L1 * L1 - L2 * L2 + dc * dc) / (2 * dc)
    h = math.sqrt(max(0.0, L1 * L1 - a * a))
    perp = np.array([u[1], -u[0]]) * bend
    return hip + u * a + perp * h, hip + u * dc


def _feet(ankle, foot):
    fa = D(foot)
    toe = ankle + np.array([math.cos(fa) * 190, -math.sin(fa) * 190 + 34])
    heel = ankle + np.array([-48, 30])
    return toe, heel


def _arm(sh, a, e):
    d1 = np.array([math.sin(D(a)), math.cos(D(a))])
    elbow = sh + d1 * UA
    b = a + e
    d2 = np.array([math.sin(D(b)), math.cos(D(b))])
    wrist = elbow + d2 * FA
    return elbow, wrist, b


def _joggers(p, T, knee, ankle, dark=False):
    """Track-pant details on a leg tube: a gathered elastic cuff above the ankle and soft folds at the knee."""
    knee, ankle = np.asarray(knee, float), np.asarray(ankle, float)
    d = ankle - knee
    L = float(np.linalg.norm(d)) + 1e-6
    u = d / L
    n = np.array([-u[1], u[0]])
    c0, c1 = ankle - u * 58, ankle - u * 14
    band = [tuple(c0 + n * 60), tuple(c0 - n * 60), tuple(c1 - n * 54), tuple(c1 + n * 54)]
    p.fill(T(band), PANTS)
    p.shade(T(band), PANTS_SH, opacity=0.55 if dark else 0.4)
    p.outline(T(band), w=T.w(1.6))
    for k in (-0.5, 0.0, 0.5):
        q0, q1 = c0 + n * 52 * k + u * 6, c1 + n * 46 * k - u * 6
        p.line(T([tuple(q0), tuple(q1)]), w=T.w(0.9), alpha=0.5)
    for k, off in enumerate((-30, 10)):
        a0 = knee + u * (off - 40) + n * 30
        p.line(T(catmull([tuple(a0), tuple(a0 + u * 30 - n * 22), tuple(a0 + u * 56 - n * 30)], n=4)), w=T.w(1.1), alpha=0.5, taper=0.6)


def _foot(p, T, ankle, toe, heel, dark=False):
    """Bare foot in profile: round heel, high instep, the ball of the foot and toes with small creases."""
    c = SKIN
    t = np.asarray(toe, float)
    h = np.asarray(heel, float)
    d = t - h
    L = float(np.linalg.norm(d)) + 1e-6
    d = d / L
    up = np.array([d[1], -d[0]])
    if up[1] > 0:
        up = -up
    q = lambda a, b: tuple(h + d * a + up * b)
    f = catmull([q(-14, 36), tuple(np.asarray(ankle, float) + up * 44 - d * 10), tuple(np.asarray(ankle, float) + up * 38 + d * 52),
                 q(L * 0.62, 38), q(L * 0.8, 32), q(L * 0.94, 24), q(L, 12), q(L - 6, -4), q(L * 0.72, -8),
                 q(L * 0.4, -4), q(L * 0.12, -12), q(-8, -4)], closed=True, n=5)
    p.fill(T(f), c)
    p.shade(T(f), SKIN_SH, opacity=0.55 if dark else 0.28)
    p.shade(T(catmull([q(L * 0.3, -4), q(L * 0.62, -8), q(L * 0.6, 4), q(L * 0.32, 6)], closed=True, n=4)), SKIN_SH, opacity=0.3)
    p.outline(T(f), w=T.w(1.8))
    for k, a in enumerate((L * 0.9, L * 0.8, L * 0.72)):       # toes
        p.line(T(catmull([q(a, 22 - 4 * k), q(a + 3, 10), q(a - 2, -4)], n=3)), w=T.w(1.0), alpha=0.65)
    p.line(T(catmull([q(L * 0.86, 28), q(L * 0.95, 26)], n=2)), w=T.w(0.9), alpha=0.6)     # toenail
    return f


def _hand_side(p, T, wrist, ang, kind='relaxed', dark=False):
    H = T.sub(wrist[0], wrist[1], 1.42, ang)
    return pp.hand_side(p, H, kind, dark=dark)


def rohan_side(p, T, P, rng_seed=5):
    """Full body, side view, facing +x. T places the pelvis; P = side_pose(...)."""
    sx, sy = P['sx'], P['sy']
    c = np.array([0.0, FLOOR - P['y']])
    B = T.sub(P['x'], P['y']).about(c[0], c[1], 0, sx, sy)     # squash/stretch about the floor

    def tgt(x, y):                                               # rig-frame target -> B frame
        q = np.array([x - P['x'], y - P['y']])
        return (q - c) / np.array([sx, sy]) + c

    lean, curl = P['lean'], P.get('curl', 0.0)
    # the back bends: the hips take a third of the lean, the rest grows up the back; curl rounds the upper back
    sp = Spine((0.0, 0.0), 560.0, lambda s: lean * (0.35 + 0.65 * _sstep((s - 0.1) / 0.75)) + curl * _sstep((s - 0.5) / 0.45))
    TB = lambda pts: B(sp.tup(pts))
    O = B.pt(0, 0)                                               # dirt patches ride on the hips
    hipj = np.array([0.0, 30.0])
    # far leg + far arm (darker, behind), each one continuous tube
    knee, ankle = _ik(hipj, tgt(P['ffx'], P['ffy']))
    toe, heel = _feet(ankle, P['foot_f'])
    limb_chain(p, B, mid5(hipj, knee, ankle), [210, 200, 152, 160, 110], PANTS, sh=PANTS_SH, sh_side=-1, sh_op=0.45, cloth=0.8,
               dark=0.4)
    _joggers(p, B, knee, ankle, dark=True)
    _foot(p, B, ankle, toe, heel, dark=True)
    sh_local = sp.pt(0, -540)
    el, wr, fa = _arm(sh_local, P['sh_f'], P['el_f'])
    limb_chain(p, B, mid5(sh_local, el, wr), [108, 112, 88, 92, 66], SKIN, sh_side=1, sh_op=0.4, dark=0.3)
    _hand_side(p, B, wr, -fa, P['hand_f'], dark=True)
    # hips (track pants), then the near leg as one tube from inside the hips
    hips = catmull([(-110, -50), (120, -50), (128, 60), (80, 128), (-70, 128), (-122, 70)], closed=True, n=5)
    p.fill(TB(hips), PANTS)
    grime(p, B, TB(hips), '#4d4034', 0.5, O)
    p.outline(TB(hips), w=T.w(2.2))
    knee, ankle = _ik(hipj, tgt(P['fnx'], P['fny']))
    toe, heel = _feet(ankle, P['foot_n'])
    leg = limb_chain(p, B, mid5(hipj + [0, -30], knee, ankle), [218, 206, 156, 166, 112], PANTS, sh=PANTS_SH, sh_side=-1,
                     sh_op=0.4, cloth=1.0)
    if leg is not None:
        grime(p, B, leg, '#4d4034', 0.5, O)
    _joggers(p, B, knee, ankle)
    _foot(p, B, ankle, toe, heel)
    # t-shirt: hangs loose over the top of the track pants (drawn after the leg, so its hem lies over the hip)
    back = [(-106, 80), (-124, 20), (-126, -110), (-116, -230), (-126, -350), (-124, -460), (-98, -545), (-40, -600)]
    front = [(52, -598), (112, -540), (150, -450), (152, -360), (138, -250), (128, -130), (134, -20), (142, 76)]
    hem = [(92, 94), (20, 84), (-52, 96)]
    shirt = catmull(back + front + hem, closed=True, n=6)
    p.fill(TB(shirt), SHIRT)
    grime(p, B, TB(shirt), pp.GRIME, 1.0, O)
    p.shade(TB(catmull([(-106, 80), (-124, 20), (-126, -110), (-116, -230), (-126, -350), (-70, -330), (-60, -100), (-50, 96)],
                       closed=True, n=5)), SHIRT_SH, opacity=0.3)                      # the back, away from the light
    p.shade(TB(catmull([(-52, -520), (-14, -330), (-22, -120), (-66, -90), (-84, -300)], closed=True, n=5)), SHIRT_SH,
            opacity=0.28)                                                              # under the arm
    p.fill(TB(catmull([(-34, -604), (20, -612), (58, -596), (52, -576), (18, -588), (-28, -584)], closed=True, n=4)), '#9c7630')
    p.line(TB(catmull([(-28, -584), (18, -588), (52, -576)], n=4)), w=T.w(1.4), alpha=0.8)
    for pts, sd in (([(-6, -474), (-46, -360), (-78, -236)], -1), ([(30, -462), (70, -384), (98, -300)], 1),
                    ([(128, -150), (82, -122), (40, -130)], 1), ([(136, -58), (86, -38), (32, -50)], 1),
                    ([(-118, -150), (-72, -126), (-30, -140)], -1), ([(-58, 72), (-40, 10), (-30, -62)], -1),
                    ([(62, 76), (72, 12), (66, -48)], 1), ([(120, -430), (96, -350), (104, -280)], 1)):
        fold(p, TB, pts, w=T.w(1.7), color=SHIRT_SH, op=0.26, side=sd, width=16)
    p.line(TB(catmull(back, n=6)), w=T.w(2.6), sketch=1)
    p.line(TB(catmull(front, n=6)), w=T.w(2.4), sketch=1)
    p.line(TB(catmull([(142, 76)] + hem + [(-106, 80)], n=6)), w=T.w(2.0))
    p.line(TB(catmull([(138, 60), (90, 78), (20, 68), (-52, 80), (-108, 64)], n=6)), w=T.w(0.9), alpha=0.45)   # hem stitch
    # head on the neck
    neck_base = sp.pt(20, -560)
    HT = B.sub(neck_base[0], neck_base[1], 1.0, sp.angle(1.0) * 0.6 + P['head']).sub(0, -190)
    pp.rohan_head_profile(p, HT, eyes=P['eyes'], rng=np.random.default_rng(rng_seed), mouth=P['mouth'], brow=P['brow'])
    # near arm: one tube, the sleeve grows out of the shirt over its root
    el, wr, fa = _arm(sh_local, P['sh_n'], P['el_n'])
    limb_chain(p, B, mid5(sh_local, el, wr), [112, 116, 90, 94, 68], SKIN, sh_side=-1, sh_op=0.36)
    # short sleeve: part of the shirt, loose at the hem; no ink where it joins the shirt
    u = (el - sh_local) / (np.linalg.norm(el - sh_local) + 1e-6)
    nv = np.array([-u[1], u[0]])
    sl_end = sh_local + (el - sh_local) * 0.46
    A, Bk = sh_local - u * 44 + nv * 68, sh_local - u * 44 - nv * 68
    C, Dh = sl_end - nv * 80, sl_end + nv * 78
    Mh = sl_end + u * 10
    slv = catmull([tuple(A), tuple(sh_local + nv * 74), tuple(Dh), tuple(Mh), tuple(C), tuple(sh_local - nv * 74), tuple(Bk)],
                  closed=True, n=4)
    p.fill(B(slv), SHIRT)
    grime(p, B, B(slv), pp.GRIME, 0.9, O)
    p.shade(B(catmull([tuple(sh_local - nv * 72), tuple(C), tuple(Mh), tuple(sh_local)], closed=True, n=3)), SHIRT_SH, opacity=0.34)
    for f0, f1 in ((0.10, 0.40), (0.02, 0.30)):                 # folds running down from the shoulder to the hem
        a0 = sh_local + u * 12 + nv * (70 * f0 - 20)
        a1 = sl_end - u * 14 + nv * (70 * f1 - 34)
        fold(p, B, [tuple(a0), tuple((a0 + a1) / 2 + nv * 10), tuple(a1)], w=T.w(1.4), color=SHIRT_SH, op=0.22, width=12)
    p.line(B(catmull([tuple(A), tuple(sh_local + nv * 74), tuple(Dh)], n=4)), w=T.w(2.0))
    p.line(B(catmull([tuple(Bk), tuple(sh_local - nv * 74), tuple(C)], n=4)), w=T.w(2.0))
    p.line(B(catmull([tuple(Dh), tuple(Mh), tuple(C)], n=4)), w=T.w(1.9))
    p.line(B(catmull([tuple(Dh - u * 14), tuple(Mh - u * 14), tuple(C - u * 14)], n=4)), w=T.w(0.9), alpha=0.5)
    _hand_side(p, B, wr, -fa, P['hand_n'])
    return dict(head=HT.pt(50, -10), hand=B.pt(*wr), top=B.pt(0, -1000))


# ======================================================================= Rohan lying -> sitting up
def rohan_lying_anim(p, T, sit=0.0, breath=0.0, eyes='closed', mouth='closed', look=0.0, seed=6,
                     lift=0.0, knees=0.0, push=0.0, hug=0.0):
    """Sofa: lying on the back (head to the left) -> sitting up, with a back that bends.
    sit = how far the hips hinge up (degrees), lift = how much the upper back curls up (0..1), knees = legs pulled
    in (0..1), push = near hand from hanging off the sofa to pushing on the seat (0..1), hug = that hand then moves
    to the knee (0..1), breath lifts the chest (0..1), look turns the head (degrees)."""
    W = T.w
    L = 740.0
    sp = Spine((880.0, 20.0), L, lambda s: -90.0 + sit + 70.0 * lift * _sstep((s - 0.42) / 0.45))

    def tor(pts):            # lying-pose points (x along the body, y down) -> bent with the back
        q = np.asarray(pts, float).reshape(-1, 2)
        off = 20.0 - q[:, 1]
        off = np.where(off > 0, off * (1 + 0.035 * breath), off)
        return sp.tup(np.stack([off, q[:, 0] - 880.0], 1))

    def move(shape, d):
        return [(x + d[0], y + d[1]) for x, y in shape]

    O = T.pt(880, 20)                                            # dirt patches ride on the hips
    # far leg (behind): knee up, the foot slides in as the knees come up
    hip_f = np.array([900.0, -40.0])
    kf, af = _ik(hip_f, (lerp(1720, 1380, knees), lerp(-70, -10, knees)))
    limb_chain(p, T, mid5(hip_f, kf, af), [204, 194, 148, 154, 106], PANTS, sh=PANTS_SH, sh_side=-1, sh_op=0.4, cloth=0.8, dark=0.36)
    foot_f = move(catmull([(1700, -110), (1760, -95), (1850, -40), (1860, -10), (1720, -10), (1690, -60)], closed=True, n=5),
                  af - (1720, -70))
    p.fill(T(foot_f), SKIN)
    p.shade(T(foot_f), SKIN_SH, opacity=0.5)
    p.outline(T(foot_f), w=W(2.0))
    # far arm across the belly to the phone (moves with the back)
    limb_chain(p, T, tor([(640, 10), (600, -30), (430, -172)]), [92, 86, 66], SKIN, sh_side=1, dark=0.2)
    top = [(140, -52), (230, -124), (380, -142), (560, -110), (720, -86), (840, -90)]
    bot = [(860, 104), (500, 110), (150, 86)]
    shirt = catmull(top + bot, closed=True, n=7)
    p.fill(T(tor(shirt)), SHIRT)
    grime(p, T, T(tor(shirt)), pp.GRIME, 1.0, O)
    p.shade(T(tor(catmull([(150, 30), (500, 50), (860, 50), (860, 100), (500, 106), (150, 82)], closed=True, n=5))), SHIRT_SH,
            opacity=0.45)
    TT = lambda pts: T(tor(pts))
    for pts, sd in (([(300, -100), (356, -36), (378, 44)], 1), ([(520, -80), (560, -6), (600, 62)], 1), ([(700, -66), (722, 16)], 1),
                    ([(430, 30), (520, 60), (640, 52)], -1), ([(760, -50), (800, 20), (830, 80)], 1)):
        fold(p, TT, pts, w=W(1.9), color=SHIRT_SH, op=0.24, side=sd, width=22)
    p.line(T(tor(catmull(top, n=7))), w=W(3.0), sketch=1)
    p.line(T(tor(catmull(bot, n=7))), w=W(2.6))
    hips = catmull([(796, -86), (946, -90), (996, 10), (962, 112), (816, 112)], closed=True, n=6)
    p.fill(T(hips), PANTS)
    p.shade(T(hips), PANTS_SH, opacity=0.3)
    p.outline(T(hips), w=W(2.4))
    # near leg: one tube, knee comes up
    hip_n = np.array([900.0, 20.0])
    kn, an = _ik(hip_n, (lerp(1880, 1440, knees), lerp(10, 40, knees)))
    leg = limb_chain(p, T, mid5(hip_n, kn, an), [212, 202, 152, 158, 108], PANTS, sh=PANTS_SH, sh_side=-1, sh_op=0.4, cloth=1.0)
    if leg is not None:
        grime(p, T, leg, '#4d4034', 0.5, O)
    foot = move(catmull([(1870, -30), (1910, -40), (1960, -120), (1990, -130), (2000, -100), (1950, 30), (1880, 40)],
                        closed=True, n=5), an - (1880, 10))
    p.fill(T(foot), SKIN)
    p.shade(T(foot), SKIN_SH, opacity=0.45)
    p.outline(T(foot), w=W(2.0))
    for k in range(4):                                           # toes
        f0 = np.array([1962.0 + 8 * k, -118.0 + 10 * k]) + (an - (1880, 10))
        p.line(T([tuple(f0), tuple(f0 + [-16, -8])]), w=W(1.1), alpha=0.6)
    # phone in the far hand on the chest
    phone = [(300, -150), (450, -156), (452, -142), (302, -136)]
    p.fill(T(tor(phone)), '#15171c')
    p.outline(T(tor(phone)), w=W(1.6))
    w0, w1 = np.array(tor([(446, -176)])[0]), np.array(tor([(360, -160)])[0])
    dv = w1 - w0
    HF = T.sub(w0[0], w0[1], 1.05, math.degrees(math.atan2(-dv[0], dv[1])))
    pp.hand_side(p, HF, 'relaxed')
    # head on the neck: follows the top of the back, plus the look
    nb = tor([(190, 0)])[0]
    H = T.sub(nb[0], nb[1], 1.0, sp.angle(0.93) + look).sub(0, -190)
    pp.rohan_head_profile(p, H, eyes=eyes, rng=np.random.default_rng(seed), mouth=mouth, brow=1.0 if eyes == 'wide' else 0.0)
    # near arm: hangs off the sofa, then the hand plants on the seat and pushes, then goes to the knee
    shp = np.array(tor([(250, 40)])[0])
    hang = shp + np.array([60.0, 520.0])
    seat = np.array([700.0, 90.0])
    tgt = hang + (seat - hang) * ease(push) + np.array([0.0, -90.0]) * math.sin(math.pi * min(1.0, push))
    tgt = tgt + (kn + np.array([-30.0, 40.0]) - tgt) * ease(hug)
    el, wr = _ik(shp, tgt, UA, FA, bend=-1.0)
    limb_chain(p, T, mid5(shp, el, wr), [108, 112, 90, 92, 66], SKIN, sh_side=-1, sh_op=0.36)
    inward = np.array(tor([(250, 0)])[0]) - shp
    inward = inward / (np.linalg.norm(inward) + 1e-6)
    limb_chain(p, T, [tuple(shp + inward * 26), tuple(shp + (el - shp) * 0.4)], [150, 134], SHIRT, sh=SHIRT_SH, sh_side=-1,
               sh_op=0.35)
    fa = wr - el
    pp.hand_relaxed(p, T, tuple(wr), math.degrees(math.atan2(fa[1], fa[0])), size=1.9)
    return dict(phone=T.pt(*tor([(375, -146)])[0]), face=H.pt(-30, -60))
