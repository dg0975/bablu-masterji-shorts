"""Poseable characters for animation (cartoon style: walk cycles, takes, squash and stretch).

Every rig is drawn fresh for each frame from a small pose dict, with the same painter and look as the
still pictures. Units are the same as gn/people.py (a head is about 300 units tall).
"""
import math
import numpy as np

from .geom import catmull, ellipse
from . import people as pp
from .people import Tx, ribbon, limb, limb_chain, SKIN, SKIN_SH, SHIRT, SHIRT_SH, PANTS, HAIR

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


def track(t, keys):
    """Piecewise eased interpolation of floats or dicts: keys = [(time, value), ...]."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            u = ease((t - t0) / max(1e-6, t1 - t0))
            if isinstance(v0, dict):
                return {k: lerp(v0[k], v1.get(k, v0[k]), u) if isinstance(v0[k], (int, float)) else (v0[k] if u < 0.5 else v1.get(k, v0[k]))
                        for k in v0}
            return lerp(v0, v1, u)
    return keys[-1][1]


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
    P = dict(x=0.0, y=14.0, lean=4.0, sx=1.0, sy=1.0,
             fnx=34.0, fny=ANK, ffx=-46.0, ffy=ANK, foot_n=0.0, foot_f=0.0,
             sh_n=-4.0, el_n=12.0, sh_f=4.0, el_f=12.0, head=0.0, eyes='open', mouth='closed', brow=0.0,
             hand_n='relaxed', hand_f='relaxed')
    P.update(kw)
    return P


def _ik(hip, tgt, L1=TH, L2=SH):
    """Two-bone IK: knee and ankle for a leg from the hip towards the target, knee pointing forward (+x)."""
    d = np.asarray(tgt, float) - hip
    dist = float(math.hypot(d[0], d[1]))
    u = d / max(dist, 1e-6)
    dc = min(max(dist, abs(L1 - L2) + 1.0), L1 + L2 - 0.5)
    a = (L1 * L1 - L2 * L2 + dc * dc) / (2 * dc)
    h = math.sqrt(max(0.0, L1 * L1 - a * a))
    perp = np.array([u[1], -u[0]])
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


def _foot(p, T, ankle, toe, heel, dark=False):
    c = SKIN
    f = catmull([tuple(heel + [0, -40]), tuple(ankle + [30, -30]), tuple(toe + [-10, -26]), tuple(toe + [12, -6]),
                 tuple(toe + [4, 10]), tuple(heel + [10, 14]), tuple(heel + [-16, 0])], closed=True, n=5)
    p.fill(T(f), c)
    p.shade(T(f), SKIN_SH, opacity=0.65 if dark else 0.35)
    p.outline(T(f), w=T.w(2.0))
    return f


def _hand_side(p, T, wrist, ang, kind='relaxed', dark=False):
    H = T.sub(wrist[0], wrist[1], 1.15, ang)
    if kind == 'flat':      # palm pressed forward (on a door)
        palm = catmull([(-18, 0), (18, 0), (22, 60), (14, 120), (-10, 124), (-20, 60)], closed=True, n=5)
    elif kind == 'fist':
        palm = catmull([(-20, 0), (20, 0), (26, 40), (16, 66), (-16, 66), (-24, 36)], closed=True, n=5)
    else:
        palm = catmull([(-18, 0), (18, 0), (22, 50), (16, 104), (-6, 112), (-20, 56)], closed=True, n=5)
    p.fill(H(palm), SKIN)
    p.shade(H(palm), SKIN_SH, opacity=0.6 if dark else 0.35)
    p.outline(H(palm), w=H.w(1.8))
    if kind != 'fist':
        for k in range(3):
            p.line(H([(-8 + k * 8, 60), (-6 + k * 8, 104)]), w=H.w(1.0), alpha=0.6)
    th = ribbon([(16, 14), (28, 40), (26, 66)], 14, 10)
    p.fill(H(th), SKIN)
    p.line(H(th[:len(th) // 2]), w=H.w(1.4))
    return H(palm)


def rohan_side(p, T, P, rng_seed=5):
    """Full body, side view, facing +x. T places the pelvis; P = side_pose(...)."""
    sx, sy = P['sx'], P['sy']
    c = np.array([0.0, FLOOR - P['y']])
    B = T.sub(P['x'], P['y']).about(c[0], c[1], 0, sx, sy)     # squash/stretch about the floor

    def tgt(x, y):                                               # rig-frame target -> B frame
        q = np.array([x - P['x'], y - P['y']])
        return (q - c) / np.array([sx, sy]) + c

    lean = P['lean']
    torso_T = B.sub(0, 0, 1.0, lean)
    hipj = np.array([0.0, 30.0])
    # far leg + far arm (darker, behind), each one continuous tube
    knee, ankle = _ik(hipj, tgt(P['ffx'], P['ffy']))
    toe, heel = _feet(ankle, P['foot_f'])
    limb_chain(p, B, [tuple(hipj), tuple(knee), tuple(ankle)], [150, 112, 74], PANTS, sh='#1c1e24', sh_side=-1, sh_op=0.75)
    _foot(p, B, ankle, toe, heel, dark=True)
    sh_local = np.array([540 * math.sin(D(lean)), -540 * math.cos(D(lean))])
    el, wr, fa = _arm(sh_local, P['sh_f'], P['el_f'])
    limb_chain(p, B, [tuple(sh_local), tuple(el), tuple(wr)], [80, 62, 48], SKIN, sh_side=1, sh_op=0.7)
    _hand_side(p, B, wr, -fa, P['hand_f'], dark=True)
    # torso (t-shirt) and hips (track pants)
    hips = catmull([(-104, -40), (118, -40), (126, 60), (70, 110), (-60, 110), (-110, 60)], closed=True, n=5)
    p.fill(torso_T(hips), PANTS)
    p.outline(torso_T(hips), w=T.w(2.2))
    shirt = catmull([(-96, 20), (-112, -200), (-104, -420), (-80, -560), (-26, -608), (56, -598), (124, -470), (126, -300),
                     (110, -120), (116, 24)], closed=True, n=6)
    p.fill(torso_T(shirt), SHIRT)
    p.shade(torso_T(catmull([(-96, 20), (-112, -200), (-104, -420), (-80, -560), (-30, -560), (-40, -300), (-30, 20)], closed=True, n=5)),
            SHIRT_SH, opacity=0.55)
    for spine in ([(70, -480), (40, -380), (60, -260)], [(90, -200), (60, -100), (80, 10)], [(-40, -200), (-20, -60)]):
        p.line(torso_T(catmull(spine, n=4)), w=T.w(1.6), taper=0.6, alpha=0.75)
    p.line(torso_T(catmull([(-96, 20), (-112, -200), (-104, -420), (-80, -560), (-26, -608)], n=6)), w=T.w(2.6), sketch=1)
    p.line(torso_T(catmull([(56, -598), (124, -470), (126, -300), (110, -120), (116, 24)], n=6)), w=T.w(2.4), sketch=1)
    p.line(torso_T([(-96, 22), (116, 26)]), w=T.w(1.8))
    # near leg, one tube from inside the hips
    knee, ankle = _ik(hipj, tgt(P['fnx'], P['fny']))
    toe, heel = _feet(ankle, P['foot_n'])
    limb_chain(p, B, [tuple(hipj + [0, -30]), tuple(knee), tuple(ankle)], [156, 116, 76], PANTS, sh='#1c1e24', sh_side=-1, sh_op=0.6)
    p.line(B([tuple(knee + [-30, -20]), tuple(knee + [10, 10])]), w=T.w(1.4), alpha=0.5)
    _foot(p, B, ankle, toe, heel)
    # head on the neck
    neck_base = np.array([560 * math.sin(D(lean)) + 20, -560 * math.cos(D(lean))])
    HT = B.sub(neck_base[0], neck_base[1], 1.0, lean * 0.6 + P['head']).sub(0, -190)
    pp.rohan_head_profile(p, HT, eyes=P['eyes'], rng=np.random.default_rng(rng_seed), mouth=P['mouth'], brow=P['brow'])
    # near arm: one tube, the sleeve grows out of the shirt over its root
    el, wr, fa = _arm(sh_local, P['sh_n'], P['el_n'])
    limb_chain(p, B, [tuple(sh_local), tuple(el), tuple(wr)], [84, 64, 50], SKIN, sh_side=-1, sh_op=0.55)
    sl_end = sh_local + (el - sh_local) * 0.42
    limb_chain(p, B, [tuple(sh_local + (sh_local - el) * 0.12), tuple(sl_end)], [112, 98], SHIRT, sh=SHIRT_SH, sh_side=-1,
               sh_op=0.35)
    _hand_side(p, B, wr, -fa, P['hand_n'])
    return dict(head=HT.pt(50, -10), hand=B.pt(*wr), top=B.pt(0, -1000))


# ======================================================================= Rohan lying -> sitting up
def rohan_lying_anim(p, T, sit=0.0, breath=0.0, eyes='closed', mouth='closed', look=0.0, seed=6):
    """The sofa pose from people.rohan_lying, with the upper body rotating up about the hip (sit, degrees)
    and the chest rising with the breath (0..1)."""
    W = T.w
    # legs stay on the sofa
    limb_chain(p, T, [(900, -40), (1330, -330), (1720, -70)], [150, 108, 66], PANTS, sh='#20222a', sh_side=-1, sh_op=0.6)
    foot_f = catmull([(1700, -110), (1760, -95), (1850, -40), (1860, -10), (1720, -10), (1690, -60)], closed=True, n=5)
    p.fill(T(foot_f), SKIN)
    p.shade(T(foot_f), SKIN_SH, opacity=0.5)
    p.outline(T(foot_f), w=W(2.0))
    U = T.about(880, 20, sit)                          # upper body frame (sits up)
    Br = U.about(500, 96, 0, 1.0, 1.0 + 0.035 * breath)  # chest rises
    limb_chain(p, U, [(640, 10), (600, -20), (430, -150)], [62, 58, 46], SKIN, sh_side=1)
    top = [(140, -40), (230, -100), (380, -114), (560, -86), (720, -66), (840, -70)]
    bot = [(860, 92), (500, 96), (150, 74)]
    shirt = catmull(top + bot, closed=True, n=7)
    p.fill(Br(shirt), SHIRT)
    p.shade(Br(catmull([(150, 20), (500, 40), (860, 40), (860, 92), (500, 96), (150, 74)], closed=True, n=5)), SHIRT_SH, opacity=0.6)
    for spine in ([(300, -90), (360, -30), (380, 40)], [(520, -70), (560, 0), (600, 60)], [(700, -60), (720, 20)]):
        p.line(Br(catmull(spine, n=5)), w=W(2.0), taper=0.6, alpha=0.8)
    p.line(Br(catmull(top, n=7)), w=W(3.0), sketch=1)
    p.line(Br(catmull(bot, n=7)), w=W(2.6))
    hips = catmull([(800, -66), (940, -70), (980, 10), (950, 96), (820, 96)], closed=True, n=6)
    p.fill(T(hips), PANTS)
    p.outline(T(hips), w=W(2.4))
    limb_chain(p, T, [(900, 20), (1400, 10), (1880, 10)], [156, 104, 64], PANTS, sh='#20222a', sh_side=-1, sh_op=0.55)
    foot = catmull([(1870, -30), (1910, -40), (1960, -120), (1990, -130), (2000, -100), (1950, 30), (1880, 40)], closed=True, n=5)
    p.fill(T(foot), SKIN)
    p.shade(T(foot), SKIN_SH, opacity=0.45)
    p.outline(T(foot), w=W(2.0))
    # phone in the hand on the chest (moves with the upper body)
    phone = [(300, -126), (450, -132), (452, -118), (302, -112)]
    p.fill(Br(phone), '#15171c')
    p.outline(Br(phone), w=W(1.6))
    hand = catmull([(410, -150), (470, -160), (500, -130), (470, -110), (420, -112)], closed=True, n=5)
    p.fill(Br(hand), SKIN)
    p.shade(Br(hand), SKIN_SH, opacity=0.4)
    p.outline(Br(hand), w=W(1.8))
    # head: rotates with the body, plus a look
    pp.rohan_head_profile(p, U.sub(0, 0, 1.0, -90 + look), eyes=eyes, rng=np.random.default_rng(seed), mouth=mouth,
                          brow=1.0 if eyes == 'wide' else 0.0)
    # near arm: shoulder moves with the body, the arm hangs / pushes on the seat (world down)
    shp = np.array(U.pt(250, 40))
    down = np.array(T.pt(0, 1)) - np.array(T.pt(0, 0))
    down = down / (np.linalg.norm(down) + 1e-6)
    side = np.array([down[1], -down[0]])
    k = min(1.0, sit / 60.0)
    el = shp + down * 290 * T.s + side * (40 + 60 * k) * T.s
    wr = el + down * (270 - 90 * k) * T.s + side * (20 + 120 * k) * T.s
    I = Tx(s=T.s)                             # canvas coords, widths scaled like the body
    j = [tuple(shp / T.s), tuple(el / T.s), tuple(wr / T.s)]
    limb_chain(p, I, j, [78, 64, 52], SKIN, sh_side=-1)
    limb_chain(p, I, [tuple((shp - down * 30 * T.s) / T.s), tuple((shp + (el - shp) * 0.4) / T.s)], [116, 104], SHIRT,
               sh=SHIRT_SH, sh_side=-1, sh_op=0.35)
    ang = math.degrees(math.atan2(down[1], down[0])) - 90
    pp.hand_relaxed(p, Tx(s=T.s), tuple(wr / T.s), ang + 90, size=1.5)
    return dict(phone=Br.pt(375, -122), face=U.pt(-30, -60))
