"""Animated shots for 'Raat 3 baje ki ghanti'. Each shot paints its static set once (plate), then for
every animation frame redraws the moving characters / props on a copy and lights them.

    shot = SofaShot(ev);  img = shot.draw(t)     # t = seconds from the shot start, uint8 RGB 1080x1920
"""
import math
import numpy as np
import cv2

from gn.core import Painter, col, blur, smoothstep, F
from gn.geom import Cam, catmull, ellipse, rect, rrect, soft_poly, lerp
from gn import sets, rigs
from gn import people as pp
from gn.people import Tx
from gn.rigs import track, ease, ease_out, ease_in, wobble, lerp

W, H = 1080, 1920
FINISH = dict(desat=0.15, vignette=0.58, bloom=0.3)


class Base:
    seed = 1

    def finish(self, p, **kw):
        k = dict(FINISH)
        k.update(kw)
        return p.finish(**k)


# ======================================================================= 1. sofa: asleep -> doorbell -> sits up
class SofaShot(Base):
    """ev: ding (bell), up (start sitting up), look (start looking around), end."""

    def __init__(self, ev):
        self.ev = ev
        rng = np.random.default_rng(1)
        p = self.p = Painter(W, H, seed=1, ambient=(0.13, 0.15, 0.23))
        self.cam = cam = Cam(eye=(-0.12, 1.32, 1.85), target=(-0.42, 1.12, 4.0), f=640, cx=W / 2, cy=H / 2)
        self.info = sets.living_room(p, cam, rng, clock_time=(3, 0), moon_k=0.7, fan=None)
        p.shadow_hatch(lo=0.09, hi=0.22, sp=6.5, angle=58, alpha=0.38)
        hp = np.array(cam((-1.40, 0.76, 3.62)))
        fp = np.array(cam((0.36, 0.60, 3.62)))
        d = fp - hp
        self.T = Tx(hp[0], hp[1], np.linalg.norm(d) / 1990, math.degrees(math.atan2(d[1], d[0])))
        self.snap = p.snapshot()

    def pose(self, t):
        """Wakes with a jolt at the bell, then sits up like a person: chin tucks, the hand finds the seat, the back
        curls up while the hand pushes, the hips hinge, the back unrolls with a little overshoot, the knees come up
        and the hand settles on the knee. All keys are smooth (rigs.track keeps the speed continuous)."""
        ev = self.ev
        breath = 0.5 + 0.5 * math.sin(2 * math.pi * t / 3.3)
        q = dict(sit=0.0, lift=0.0, knees=0.0, push=0.0, hug=0.0, look=0.0, hop=0.0)
        eyes, mouth = 'closed', 'closed'
        if t >= ev['ding']:
            u = t - ev['ding']
            q['lift'] = 0.40 * ease_out(min(1.0, u / 0.13)) - 0.14 * ease((u - 0.13) / 0.5)
            q['knees'] = 0.22 * ease_out(min(1.0, u / 0.15)) - 0.06 * ease((u - 0.15) / 0.5)
            q['hop'] = -20 * math.sin(math.pi * min(1.0, u / 0.24)) if u < 0.24 else 0.0
            eyes, mouth = 'wide', ('open' if u < 1.4 else 'closed')
            breath = 0.5 + 0.5 * math.sin(2 * math.pi * t / 0.9)
        if t >= ev['up']:
            u = t - ev['up']
            K = [(0.0, dict(sit=0.0, lift=0.26, knees=0.16, push=0.0, hug=0.0)),
                 (0.24, dict(sit=2.0, lift=0.46, knees=0.24, push=0.8, hug=0.0)),
                 (0.72, dict(sit=44.0, lift=0.80, knees=0.60, push=1.0, hug=0.0)),
                 (1.08, dict(sit=84.0, lift=0.32, knees=0.84, push=1.0, hug=0.3)),
                 (1.42, dict(sit=78.0, lift=0.16, knees=0.80, push=1.0, hug=1.0)),
                 (2.10, dict(sit=79.0, lift=0.20, knees=0.80, push=1.0, hug=1.0))]
            q.update(track(u, K))
        if t >= ev['look']:
            u = t - ev['look']
            q['look'] = track(u, [(0, 0), (0.45, -18), (1.1, -18), (1.6, 16), (2.3, 16), (2.8, 0)])
        return q, eyes, mouth, breath

    def draw(self, t):
        p, cam = self.p, self.cam
        p.restore(self.snap, seed=11)
        pz, eyes, mouth, breath = self.pose(t)
        T = self.T.sub(0, pz['hop'] / self.T.s)
        with p.figure(light=(0.6, -0.8), anchor=T.pt(880, 20)) as fig:
            r = rigs.rohan_lying_anim(p, T, sit=pz['sit'], breath=breath, eyes=eyes, mouth=mouth, look=pz['look'],
                                      lift=pz['lift'], knees=pz['knees'], push=pz['push'], hug=pz['hug'])
        # foreground: low table with a steel glass and plate, chappals
        fs = sets.box_faces(cam, -1.05, -0.15, 0.36, 0.42, 2.6, 3.05)
        for k in ('left', 'right', 'front', 'top'):
            if k in fs:
                p.fill(fs[k], '#3e2c20' if k == 'top' else '#2a1d15')
                p.outline(fs[k], w=1.8)
        for lx, lz in ((-1.0, 2.65), (-0.2, 2.65), (-1.0, 3.0), (-0.2, 3.0)):
            lg = sets.quad(cam, (lx - 0.025, 0, lz), (lx + 0.025, 0, lz), (lx + 0.025, 0.36, lz), (lx - 0.025, 0.36, lz))
            p.fill(lg, '#22170f')
            p.outline(lg, w=1.4)
        c = np.array(cam((-0.8, 0.42, 2.8)))
        sc = cam.scale_at((-0.8, 0.42, 2.8))
        gl = [(c[0] - 0.04 * sc, c[1] - 0.12 * sc), (c[0] + 0.04 * sc, c[1] - 0.12 * sc), (c[0] + 0.032 * sc, c[1]), (c[0] - 0.032 * sc, c[1])]
        p.fill(gl, '#9aa3ad')
        p.outline(gl, w=2.0)
        pc = np.array(cam((-0.45, 0.425, 2.85)))
        sc = cam.scale_at((-0.45, 0.425, 2.85))
        plate = ellipse(pc[0], pc[1], 0.13 * sc, 0.035 * sc)
        p.fill(plate, '#a8a69c')
        p.outline(plate, w=1.6)
        for dx in (0.0, 0.12):
            q = [cam((0.05 + dx, 0.01, 3.2)), cam((0.14 + dx, 0.01, 3.2)), cam((0.14 + dx, 0.01, 3.42)), cam((0.05 + dx, 0.01, 3.42))]
            sh = soft_poly(q, 0.18)
            p.fill(sh, '#2e2420')
            p.outline(sh, w=1.6)
        px, py = r['phone']
        k = 1.0 if t < self.ev['ding'] else 1.25
        up = min(1.0, pz['sit'] / 70.0)             # sitting up: the phone light stays small, on him, not a halo
        p.lamp(px, py - 30, 520 - 200 * up, (0.32, 0.68, 0.9), k=(1.2 - 0.5 * up) * k, power=1.7)
        p.lamp(px, py - 40, 170, (0.5, 0.9, 1.0), k=0.9 - 0.3 * up, power=1.2)
        p.glow(px, py - 6, 80 - 40 * up, (0.5, 0.85, 1.0), k=0.8 - 0.4 * up)
        fx, fy = r['face']
        p.lamp(fx, fy, 230, (0.45, 0.75, 1.0), k=0.55 * up, power=1.4)
        p.rim(fig.mask, dx=-8, color=(0.4, 0.5, 0.85), k=0.7, soft=2.5)
        return self.finish(p)


def _step(t, t0, t1, a, b, lift):
    """A foot stepping from world x a to b during [t0, t1]: eased, with a lift arc. Returns (x, h, u)."""
    if t <= t0:
        return a, 0.0, 0.0
    if t >= t1:
        return b, 0.0, 1.0
    u = (t - t0) / (t1 - t0)
    return a + (b - a) * ease(u), lift * math.sin(math.pi * u), u


# ======================================================================= 2/4. hallway: walks to the door, peeps; jumps back
def hall_set(p, cam, rng):
    X1, Z1, Y1 = 1.2, 2.6, 2.9
    q = sets.quad
    ceil = q(cam, (-4, Y1, -1), (X1, Y1, -1), (X1, Y1, Z1), (-4, Y1, Z1), 4)
    p.fill(ceil, sets.CEILING)
    back = q(cam, (-4, 0, Z1), (X1, 0, Z1), (X1, Y1, Z1), (-4, Y1, Z1), 4)
    p.fill(back, sets.WALL)
    sets.wall_texture(p, back, sets.WALL, sets.WALL_DARK, rng, peel=1, cracks=4)
    right = q(cam, (X1, 0, -1), (X1, 0, Z1), (X1, Y1, Z1), (X1, Y1, -1), 4)
    p.fill(right, sets.WALL_SIDE)
    sets.wall_texture(p, right, sets.WALL_SIDE, '#3d3529', rng, cracks=2)
    fl = q(cam, (-4, 0, -1), (X1, 0, -1), (X1, 0, Z1), (-4, 0, Z1), 4)
    p.fill(fl, '#6a5a48')
    p.stains(fl, '#2c241d', cover=0.3, scale='L', opacity=0.16, soft=0.35)
    for i in range(-9, 4):
        sets.edge(p, cam, (i * 0.45, 0, -0.5), (i * 0.45, 0, Z1), w=1.0, alpha=0.35, sketch=0, over=0)
    z = -0.4
    while z < Z1:
        sets.edge(p, cam, (-4, 0, z), (X1, 0, z), w=1.0, alpha=0.35, sketch=0, over=0)
        z += 0.45
    sets.edge(p, cam, (X1, 0, -1), (X1, 0, Z1), w=2.4)
    sets.edge(p, cam, (-4, 0, Z1), (X1, 0, Z1), w=2.4)
    sets.edge(p, cam, (X1, 0, Z1), (X1, Y1, Z1), w=2.4)
    # skirting
    sk = q(cam, (-4, 0, Z1 - 0.01), (X1, 0, Z1 - 0.01), (X1, 0.1, Z1 - 0.01), (-4, 0.1, Z1 - 0.01))
    p.fill(sk, '#33302f')
    # main door on the right wall (faces -x), peephole at eye height
    za, zb = 1.25, 2.15
    frame = q(cam, (X1 - 0.005, 0, za - 0.1), (X1 - 0.005, 0, zb + 0.1), (X1 - 0.005, 2.22, zb + 0.1), (X1 - 0.005, 2.22, za - 0.1), 2)
    p.fill(frame, '#6b5238')
    door = q(cam, (X1 - 0.01, 0.01, za), (X1 - 0.01, 0.01, zb), (X1 - 0.01, 2.12, zb), (X1 - 0.01, 2.12, za), 2)
    p.fill(door, '#5a3d27')
    p.stains(door, '#2a1a10', cover=0.4, scale='S', opacity=0.3, soft=0.8)
    for (y0, y1) in ((0.22, 0.95), (1.15, 1.92)):
        pr = q(cam, (X1 - 0.012, y0, za + 0.12), (X1 - 0.012, y0, zb - 0.12), (X1 - 0.012, y1, zb - 0.12), (X1 - 0.012, y1, za + 0.12))
        p.shade(pr, '#2a1b12', opacity=0.45)
        p.outline(pr, w=1.4, alpha=0.85)
    p.outline(frame, w=2.4, sketch=1)
    p.outline(door, w=2.0)
    hx, hy = cam((X1 - 0.04, 1.0, za + 0.1))
    p.line([(hx, hy), cam((X1 - 0.04, 1.0, za + 0.22))], w=4.0)
    ph = cam((X1 - 0.013, 1.55, (za + zb) / 2))
    s = cam.scale_at((X1, 1.55, (za + zb) / 2))
    pe = ellipse(ph[0], ph[1], 0.016 * s, 0.022 * s)
    p.fill(pe, '#a8823e')
    p.outline(pe, w=1.6)
    # latch chain
    c0 = cam((X1 - 0.02, 1.25, za + 0.05)); c1 = cam((X1 - 0.02, 1.18, za + 0.3))
    p.line(catmull([c0, ((c0[0] + c1[0]) / 2, max(c0[1], c1[1]) + 18), c1], n=6), w=2.0)
    # light under the door
    gap = q(cam, (X1 - 0.012, 0.0, za), (X1 - 0.012, 0.0, zb), (X1 - 0.012, 0.018, zb), (X1 - 0.012, 0.018, za))
    p.fill(gap, '#f4efdc', wobble=0.3)
    # shoe rack + chappals, switchboard, framed photo on the back wall
    fs = sets.box_faces(cam, -2.6, -1.8, 0, 0.55, Z1 - 0.32, Z1 - 0.02)
    for k in ('front', 'top', 'right'):
        if k in fs:
            p.fill(fs[k], '#4a3524' if k != 'top' else '#5a4230')
            p.outline(fs[k], w=1.8)
    sets.edge(p, cam, (-2.6, 0.28, Z1 - 0.32), (-1.8, 0.28, Z1 - 0.32), w=1.6, sketch=0)
    for dx in (0.0, 0.14, 0.4):
        cx_, cy_ = cam((-2.45 + dx, 0.31, Z1 - 0.18))
        sc_ = cam.scale_at((-2.45 + dx, 0.31, Z1 - 0.18))
        sh = ellipse(cx_, cy_, 0.06 * sc_, 0.02 * sc_)
        p.fill(sh, '#2a2220')
        p.outline(sh, w=1.2)
    sb = q(cam, (0.6, 1.25, Z1 - 0.01), (0.78, 1.25, Z1 - 0.01), (0.78, 1.45, Z1 - 0.01), (0.6, 1.45, Z1 - 0.01))
    p.fill(sb, '#aca590')
    p.outline(sb, w=1.4)
    phf = q(cam, (-1.2, 1.5, Z1 - 0.01), (-0.75, 1.5, Z1 - 0.01), (-0.75, 2.0, Z1 - 0.01), (-1.2, 2.0, Z1 - 0.01))
    p.fill(phf, '#3b2a1e')
    phi = q(cam, (-1.15, 1.55, Z1 - 0.012), (-0.8, 1.55, Z1 - 0.012), (-0.8, 1.95, Z1 - 0.012), (-1.15, 1.95, Z1 - 0.012))
    p.fill(phi, '#7f7a6c')
    p.outline(phf, w=2.0)
    return dict(door=door, gap=gap, peep=ph, peep_s=s, X1=X1, za=za, zb=zb)


class HallShot(Base):
    """mode 'approach': walks in from the left and peeps (ev: stop, peep);  mode 'jump': at the door,
    the bell rings again (ev: ding) and he leaps back."""

    def __init__(self, ev, mode):
        self.ev, self.mode = ev, mode
        rng = np.random.default_rng(2)
        p = self.p = Painter(W, H, seed=2, ambient=(0.14, 0.15, 0.22))
        self.cam = cam = Cam(eye=(-0.55, 1.22, 0.35), target=(0.75, 1.0, 1.85), f=640, cx=W / 2, cy=H / 2)
        self.info = hall_set(p, cam, rng)
        gx, gy = np.mean(np.asarray(self.info['gap']), 0)
        self.gap_c = (gx, gy)
        p.emissive(self.info['gap'], (1.0, 0.95, 0.82), 1.4, soft=1)
        p.light_add(sets.quad(cam, (1.19, 0.002, 1.2), (1.19, 0.002, 2.2), (0.2, 0.002, 2.4), (0.2, 0.002, 1.0)),
                    (0.55, 0.48, 0.36), k=0.7, soft=30)
        p.lamp(gx, gy, 260, (0.6, 0.5, 0.35), k=0.6)
        p.light_add(catmull([(0, 200), (620, 120), (420, 1500), (0, 1400)], closed=True, n=4), (0.26, 0.3, 0.48), k=0.6, soft=80)
        p.shadow_hatch(lo=0.08, hi=0.2, sp=6.5, angle=58, alpha=0.36)
        self.snap = p.snapshot()
        self.z = (self.info['za'] + self.info['zb']) / 2

    def place(self, x, ylift=0.0):
        """Tx for the rig with its feet on the floor at world x (z in front of the door)."""
        cam = self.cam
        foot = np.array(cam((x, 0.0, self.z)))
        s = cam.scale_at((x, 0.95, self.z)) / 1150 * 1.02
        hip_y = foot[1] - (rigs.TH + rigs.SH + 62) * s
        return Tx(foot[0], hip_y - ylift * s * 1150, s)

    BF = 0.61                                   # where he ends up standing at the door

    def foot(self, T, wx, h=0.0):
        """Ankle target in the rig frame for a foot on the floor at world x (lifted h rig units)."""
        q = np.array(self.cam((wx, 0.0, self.z)), float)
        lx, ly = np.linalg.solve(T.M[:, :2], q - T.M[:, 2])
        return float(lx), float(ly) - 32.0 - h

    PEEP = rigs.side_pose(y=22, lean=24, head=6, eyes='open', brow=0.4, sh_n=82, el_n=-8, hand_n='flat', sh_f=70, el_f=6,
                          hand_f='flat')
    STAND = rigs.side_pose(y=14, lean=4, eyes='open')

    @staticmethod
    def walk_body(phi):
        """Body, arms and head for the walk at gait phase phi (near foot planted ahead at whole phi)."""
        c = math.cos(2 * math.pi * phi - 0.5)                 # arms swing against the legs, a little late
        return rigs.side_pose(y=36 + 16 * (0.5 + 0.5 * math.cos(4 * math.pi * phi)),
                              lean=7 + 1.5 * math.sin(4 * math.pi * phi + 0.6),
                              sh_n=-22 * c, el_n=16 + 10 * (0.5 + 0.5 * c), sh_f=22 * c, el_f=16 + 10 * (0.5 - 0.5 * c),
                              head=2.0 * math.sin(4 * math.pi * phi - 1.0), eyes='open')

    def approach(self, t):
        ev = self.ev
        sw, BF = 0.378, self.BF
        XS = BF + 0.06 - sw / 2                   # body x when the 4th step lands
        X0 = XS - 4 * sw
        t_end = ev['stop'] + 0.15
        D = 0.9
        td = t_end - D
        v0 = (BF - X0) / (t_end - D / 2)

        def bx_at(tt):
            if tt <= td:
                return X0 + v0 * tt
            tau = min(tt, t_end) - td
            return X0 + v0 * td + v0 * (tau - tau * tau / (2 * D))

        bx = bx_at(t)
        if bx < XS:
            phi = (bx - X0) / (2 * sw)
            feet = []
            for o in (0.0, 0.5):
                psi = phi - o
                k = math.floor(psi)
                r = psi - k
                plant = X0 + 2 * sw * (k + o) + sw / 2
                if r < 0.5:
                    feet.append((plant, 0.0, 0.0))
                else:
                    v = (r - 0.5) / 0.5
                    feet.append((plant + 2 * sw * ease(v), 90 * math.sin(math.pi * v), lerp(-24, 14, v)))
            (nx, nh, na), (fx, fh, fa) = feet
            P = self.walk_body(phi)
        else:
            lo, hi = 0.0, t_end                   # when did the body reach XS?
            for _ in range(40):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if bx_at(mid) < XS else (lo, mid)
            t_xs = hi
            u = min(1.0, (t - t_xs) / max(1e-3, t_end - t_xs))
            nx, nh, na = XS + sw / 2, 0.0, 0.0
            fx, fh, uu = _step(t, t_xs, t_end - 0.05, XS - sw / 2, BF - 0.05, 70)
            fa = lerp(-24, 10, uu) if 0 < uu < 1 else 0.0
            P = track(u, [(0, self.walk_body(2.0)), (1, self.STAND)])
        if t >= ev['peep']:
            P = track(t, [(ev['peep'], P), (ev['peep'] + 0.5, self.PEEP)])
        feet = lambda T: (*self.foot(T, nx, nh), *self.foot(T, fx, fh), na, fa)
        return bx, 0.0, P, feet

    def jump(self, t):
        d = self.ev['ding']
        BF = self.BF
        nF, fF = BF + 0.06, BF - 0.05             # feet at the door
        nL, fL = 0.10, -0.18                      # feet after landing
        peep = self.PEEP
        antic = dict(peep, y=110, lean=30, sy=0.93, sx=1.05, eyes='wide', brow=1.0, sh_n=58, el_n=24, sh_f=48, el_f=30, head=4)
        air = dict(peep, y=24, lean=-16, sy=1.1, sx=0.93, eyes='wide', mouth='open', brow=1.0, head=-8,
                   sh_n=155, el_n=30, sh_f=145, el_f=40, hand_n='relaxed', hand_f='relaxed')
        land = dict(peep, y=250, lean=-8, sy=0.88, sx=1.08, eyes='wide', mouth='open', brow=1.0, head=-6,
                    sh_n=112, el_n=70, hand_n='fist', sh_f=102, el_f=80, hand_f='fist')
        crouch = dict(land, y=150, sy=0.98, sx=1.01, lean=-6, sh_n=60, el_n=100, sh_f=52, el_f=104)
        settle = dict(crouch, y=112, lean=-4, sx=1.0, sy=1.0, mouth='closed')
        P = track(t, [(0, peep), (d, peep), (d + 0.12, antic), (d + 0.36, air), (d + 0.52, land), (d + 0.85, crouch),
                      (d + 2.3, settle)])
        t0, t1 = d + 0.12, d + 0.52               # in the air
        if t < t0:
            bx, lift = BF + 0.02 * ease((t - d) / 0.12), 0.0
            feet = lambda T: (*self.foot(T, nF), *self.foot(T, fF), 0.0, 0.0)
        elif t < t1:
            u = (t - t0) / (t1 - t0)
            bx = lerp(BF + 0.02, -0.02, u * (1.15 - 0.15 * u))
            lift = 0.3 * 4 * u * (1 - u)
            w = ease(u / 0.3) * (1 - ease((u - 0.65) / 0.35))

            def feet(T, u=u, w=w):
                g = np.array([*self.foot(T, nF), *self.foot(T, fF)]) if u < 0.5 else \
                    np.array([*self.foot(T, nL), *self.foot(T, fL)])
                v = g * (1 - w) + np.array([80.0, 720.0, -40.0, 700.0]) * w
                return (*v, 20 * w, 12 * w)
        else:
            bx, lift = track(t, [(t1, -0.02), (d + 0.85, -0.04), (d + 1.3, -0.12), (d + 2.1, -0.22)]), 0.0
            fx, fh, _ = _step(t, d + 1.1, d + 1.45, fL, fL - 0.16, 60)
            nx, nh, _ = _step(t, d + 1.6, d + 1.95, nL, nL - 0.18, 60)
            feet = lambda T: (*self.foot(T, nx, nh), *self.foot(T, fx, fh), 0.0, 0.0)
        if t > d + 0.6:
            tr = wobble(t, 1.0, 9.0)
            P = dict(P, lean=P['lean'] + tr * 1.5, head=P['head'] + tr * 2, sh_n=P['sh_n'] + tr * 4, sh_f=P['sh_f'] + tr * 4)
        return bx, lift, P, feet

    def pose(self, t):
        return self.approach(t) if self.mode == 'approach' else self.jump(t)

    def draw(self, t):
        p = self.p
        p.restore(self.snap, seed=12)
        x, lift, P, feet = self.pose(t)
        T = self.place(x, lift)
        P = dict(P)
        P['fnx'], P['fny'], P['ffx'], P['ffy'], P['foot_n'], P['foot_f'] = feet(T)
        with p.figure(light=(0.5, -0.85), anchor=T.pt(P['x'], P['y'])) as fig:
            r = rigs.rohan_side(p, T, P)
        gx, gy = self.gap_c
        p.light_reset(fig.mask, (0.17, 0.17, 0.24))
        p.lamp(gx, gy, 420, (0.6, 0.5, 0.35), k=0.9, power=1.3)
        p.rim(fig.mask, dx=10, color=(0.5, 0.58, 0.9), k=1.3, soft=2.5)
        p.rim(fig.mask, dx=-8, color=(0.55, 0.45, 0.3), k=0.5, soft=2.5)
        if self.mode == 'approach' and t >= self.ev['peep'] + 0.3:
            hx, hy = r['head']
            p.glow(hx + 10, hy, 26, (1.0, 0.95, 0.8), k=0.6)
        return self.finish(p)


# ======================================================================= 5. phone over the shoulder + reflection
class PhoneShot(Base):
    """ev: open (camera app opens), refl0 (reflection starts to appear), reveal (fully there, punch)."""

    def __init__(self, ev):
        import scenes
        self.ev = ev
        rng = np.random.default_rng(7)
        p = self.p = Painter(W, H, seed=7, ambient=(0.13, 0.14, 0.2))
        p.fill(rect(0, 0, W, H), sets.WALL_SIDE)
        sets.wall_texture(p, rect(0, 0, W, H), sets.WALL_SIDE, '#3d3529', rng, cracks=3)
        door = rect(600, -40, 1120, 1500)
        p.fill(door, '#5a3d27')
        p.stains(door, '#20140c', cover=0.4, scale='M', opacity=0.3, soft=0.8)
        for (x0, y0, x1, y1) in ((660, 40, 1060, 640), (660, 740, 1060, 1400)):
            p.shade(rect(x0, y0, x1, y1), '#1e130b', opacity=0.4)
            p.outline(rect(x0, y0, x1, y1), w=2.4)
        p.outline(door, w=3.4, sketch=1)
        p.fill(ellipse(860, 560, 18, 18), '#8c6a32')
        p.outline(ellipse(860, 560, 18, 18), w=2.0)
        p.defocus(3.5)
        p.lamp(860, 300, 900, (0.25, 0.28, 0.4), k=0.5)
        self.snap = p.snapshot()
        self.sw, self.sh = 450, 900
        self.feed = scenes.doorbell_feed(self.sw, self.sh)
        self.refl = np.clip(scenes.reflection(self.sw, self.sh) * 2.4, 0, 1)

    def draw(self, t):
        p, ev = self.p, self.ev
        p.restore(self.snap, seed=13)
        rise = 1 - ease_out(t / 0.55)
        dy = 760 * rise + 18 * math.sin(math.pi * min(1, max(0, (t - 0.55) / 0.25))) * (t > 0.55)
        shiver = wobble(t, 3.0, 8.0) if t > ev['reveal'] else wobble(t, 0.8, 3.0)
        tilt = track(t, [(0, 0), (0.6, 3.5), (ev['reveal'], 4.5), (ev['reveal'] + 0.15, 1.0)])
        T = Tx(300, 560, 2.0)
        with p.figure(light=(0.6, -0.6), anchor=T.pt(0, 110)) as fig:
            b = pp.rohan_head_back(p, T.about(0, 110, tilt), np.random.default_rng(8))
        G = Tx(shiver, dy + shiver * 0.6)            # phone + hand group
        quad = G([(500, 820), (890, 860), (862, 1600), (458, 1550)])
        body = G([(484, 800), (908, 842), (880, 1620), (442, 1568)])
        p.fill(body, '#15171c', wobble=0.3)
        p.outline(body, w=3.0, jit=0.3)
        # screen content
        if t < ev['open']:
            scr = np.zeros((self.sh, self.sw, 3), F) + np.array([0.03, 0.035, 0.05], F)
        else:
            on = min(1.0, (t - ev['open']) / 0.15)
            n = np.random.default_rng(int(t * 30)).normal(0, 0.03, (self.sh, self.sw, 1)).astype(F)
            fl = 0.92 + 0.08 * math.sin(t * 37)
            scr = np.clip(self.feed * fl + n, 0, 1) * on + (1 - on) * 0.9
            a = 0.0
            if t >= ev['refl0']:
                a = ease((t - ev['refl0']) / max(0.3, ev['reveal'] - ev['refl0']))
            if a > 0:
                zz = 1.0 + 0.1 * ease((t - ev['refl0']) / 3.0)
                M = cv2.getRotationMatrix2D((self.sw * 0.6, self.sh * 0.3), wobble(t, 1.2, 0.6), zz)
                rr = cv2.warpAffine(self.refl, M, (self.sw, self.sh), borderMode=cv2.BORDER_CONSTANT)
                dim = np.ones((self.sh, self.sw, 1), F)
                dim[: int(self.sh * 0.5)] = 1 - 0.45 * a
                scr = 1 - (1 - scr * 0.88 * dim) * (1 - rr * a)
        p.paste(scr.astype(F), quad, emissive=1.0)
        p.glow_shape(G([(520, 840), (600, 846), (500, 1150), (480, 1100)]), (0.6, 0.7, 0.8), k=0.08, soft=10)
        # hand: thumb taps the screen when the app opens
        tap = 0.0
        if ev['open'] - 0.35 < t < ev['open'] + 0.2:
            tap = math.sin(math.pi * (t - ev['open'] + 0.35) / 0.55)
        hand = G(catmull([(820, 1330), (920, 1300), (985, 1420), (1000, 1640), (920, 1800), (780, 1820), (780, 1640), (840, 1540)], closed=True, n=6))
        TH_ = G.sub(930, 1380, 1.0, -26 * tap)
        thumb = TH_(pp.ribbon([(0, 0), (-40, -80), (-58, -150), (-50, -200)], 54, 42))
        tips = [G(ellipse(452 + 4 * k, 1160 + k * 80, 15, 19, rot=0.2)) for k in range(3)]
        with p.figure(light=(-0.6, -0.6), anchor=G.pt(900, 1500), hatch=0.3) as handg:
            for t_ in tips:
                p.fill(t_, pp.SKIN)
                p.outline(t_, w=2.0)
            p.fill(hand, pp.SKIN)
            p.shade(G(catmull([(920, 1300), (985, 1420), (1000, 1640), (920, 1800), (900, 1580), (920, 1420)], closed=True, n=5)), pp.SKIN_SH, opacity=0.6)
            p.outline(hand, w=2.6)
            p.fill(thumb, pp.SKIN)
            p.outline(thumb, w=2.4)
            nail = TH_(ellipse(-48, -188, 17, 13, rot=-0.3))
            p.fill(nail, '#d9b9a0', wobble=0.2)
        p.light_reset(fig.mask, (0.06, 0.07, 0.1))
        p.light_reset(handg.mask, (0.09, 0.1, 0.14))
        cx, cy = np.mean(np.asarray(quad), 0)
        lit = 0.25 if t < ev['open'] else 1.0
        p.lamp(cx - 60, cy - 160, 760, (0.30, 0.6, 0.85), k=0.9 * lit, power=1.8)
        p.lamp(cx + 80, cy + 260, 330, (0.35, 0.65, 0.9), k=0.7 * lit, power=1.3)
        p.rim(fig.mask, dx=10, color=(0.45, 0.55, 0.85), k=0.9, soft=3)
        p.rim(fig.mask, dx=-12, color=(0.4, 0.75, 1.0), k=1.1 * lit, soft=3)
        p.light_add(b['cheek'], (0.3, 0.55, 0.8), k=0.35 * lit, soft=6)
        p.light_reset(b['ear'], (0.12, 0.16, 0.24), soft=3)
        p.light_add(b['head'], (0.12, 0.2, 0.3), k=0.6, soft=40)
        p.glow_shape(quad, (0.35, 0.6, 0.9), k=0.2 * lit, soft=60)
        return self.finish(p, bloom=0.35)


# ======================================================================= 6. he spins round: take, tremble, eyes dart, curtain moves
class TurnShot(Base):
    def __init__(self, ev):
        self.ev = ev
        rng = np.random.default_rng(9)
        p = self.p = Painter(W, H, seed=9, ambient=(0.12, 0.14, 0.22))
        self.cam = cam = Cam(eye=(0.05, 1.5, 0.35), target=(0.25, 1.02, 4.0), f=820, cx=W / 2, cy=H / 2)
        self.info = sets.living_room(p, cam, rng, clock_time=(3, 7), sway=0, moon_k=1.0, fan=(-0.2, 2.3), rug=True,
                                     right_curtain=False)
        p.shadow_hatch(lo=0.08, hi=0.2, sp=6.5, angle=58, alpha=0.32)
        self.snap = p.snapshot()

    def draw(self, t):
        p, cam, ev = self.p, self.cam, self.ev
        p.restore(self.snap, seed=14)
        rng = np.random.default_rng(3)
        Z1 = 4.2
        wx1, wy1 = 1.75, 2.25
        sway = 40 + 120 * (0.55 + 0.45 * math.sin(2 * math.pi * t / 1.7)) * (1 - 0.35 * min(1, t / 6))
        rtl = cam((wx1 - 0.35, wy1 + 0.2, Z1 - 0.05)); rtr = cam((wx1 + 0.3, wy1 + 0.2, Z1 - 0.05))
        rbl = cam((wx1 - 0.25, 0.25, Z1 - 0.05)); rbr = cam((wx1 + 0.3, 0.25, Z1 - 0.05))
        cur = sets.curtain(p, rtl, rtr, rbl, rbr, rng, folds=5, sway=sway, sway_dir=-1)
        rod = cam.line((0.55 - 0.4, wy1 + 0.22, Z1 - 0.05), (wx1 + 0.4, wy1 + 0.22, Z1 - 0.05))
        p.line(rod, w=4.0, taper=0)
        p.defocus(1.4)
        # Rohan's take: squash, stretch up, settle; then he trembles and his eyes dart around
        u = t
        if u < 0.14:
            sx, sy, lift = 1 + 0.1 * (u / 0.14), 1 - 0.12 * (u / 0.14), 0
        elif u < 0.36:
            v = ease_out((u - 0.14) / 0.22)
            sx, sy, lift = lerp(1.1, 0.9, v), lerp(0.88, 1.14, v), -46 * math.sin(math.pi * v * 0.9)
        elif u < 0.62:
            v = ease((u - 0.36) / 0.26)
            sx, sy, lift = lerp(0.9, 1.0, v), lerp(1.14, 0.98, v), lerp(-46 * math.sin(math.pi * 0.9), 0, v)
        else:
            sx, sy, lift = 1.0, 0.98 + 0.012 * math.sin(2 * math.pi * t / 0.7), 0
        tr = wobble(t, 3.2, 9.0) if t > 0.5 else 0.0
        gx = track(t, [(0, 0), (ev['l7'] + 0.9, 0), (ev['l7'] + 1.2, -7), (ev['l7'] + 1.8, -7), (ev['l7'] + 2.1, 7),
                       (ev['curtain'] - 0.1, 7), (ev['curtain'] + 0.15, 9)])
        rot = track(t, [(0, 0), (ev['curtain'], 0), (ev['curtain'] + 0.3, 5)])
        # the whole figure squashes / stretches about the hips (below the frame), so head, shoulders and arms move as one
        T = Tx(420 + tr, 740 + lift + tr * 0.5, 1.36, rot).about(0, 1050, 0, sx, sy)
        # head: follows the body a moment late (overlapping action) and turns a little with the eyes
        lag = 0.0
        if 0.14 < t < 0.9:
            lag = -5.0 * math.sin(math.pi * min(1.0, (t - 0.14) / 0.6)) * (1 - ease((t - 0.5) / 0.4))
        hrot = lag + 0.45 * gx + 1.2 * math.sin(2 * math.pi * t / 2.6)
        with p.figure(light=(-0.55, -0.83), anchor=T.pt(0, 400)) as fig:
            r = pp.rohan_torso_front(p, T, np.random.default_rng(2))
            head = pp.rohan_head_front(p, T.about(0, 130, hrot), expr='scared', rng=np.random.default_rng(1),
                                       shade_side=-1, gaze=(gx, -1))
        p.light_reset(fig.mask, (0.09, 0.10, 0.16))
        ph = r['phone']
        tx, ty = r['top']
        fx, fy = T.pt(0, 40)
        p.lamp(tx, ty - 140, 620, (0.30, 0.60, 0.82), k=1.15, power=1.5)
        p.lamp(fx, fy - 10, 270, (0.35, 0.72, 0.92), k=0.8, power=1.3)
        p.lamp(tx, ty + 60, 260, (0.30, 0.55, 0.8), k=0.5, power=1.4)
        p.shadow(p.ramp(0, ty + 250, 0, H) * fig.mask, k=0.75, soft=0)
        phone_only = p.mask(ph) * (1 - p.mask(r['hands']))
        p.light_reset(phone_only, (0.10, 0.12, 0.17), soft=1)
        # hands share the arm's light, so hand and forearm read as one
        ring = np.clip(p.mask(ph) - cv2.erode(p.mask(ph), np.ones((7, 7), np.uint8)), 0, 1) * (1 - p.mask(r['hands']))
        p.glow_shape(ring, (0.45, 0.8, 1.0), k=0.9, soft=3)
        p.glow_shape(ph, (0.25, 0.5, 0.8), k=0.18, soft=40)
        p.rim(fig.mask * (1 - p.ramp(0, ty, 0, ty + 300)), dx=-11, color=(0.5, 0.6, 0.92), k=1.3, soft=3)
        p.light_add(cur, (0.3, 0.35, 0.5), k=0.5, soft=12)
        return self.finish(p, desat=0.12, vignette=0.6)


# ======================================================================= 7. CCTV in the morning: the recording plays
def footage_frame(t, ev, w=640, h=480, cache={}):
    from scenes import _cctv_man, _cctv_woman
    key = (w, h)
    if key not in cache:
        q = Painter(w, h, seed=33, ambient=(0.55, 0.55, 0.55))
        cam = Cam(eye=(0.9, 2.8, 0.7), target=(-0.1, 0.3, 4.2), f=470, cx=w / 2, cy=h / 2)
        Q = sets.quad
        q.fill(Q(cam, (-2.5, 3, 0.5), (2.5, 3, 0.5), (2.5, 3, 6), (-2.5, 3, 6), 3), '#3a3a3a')
        q.fill(Q(cam, (-2.5, 0, 0.5), (2.5, 0, 0.5), (2.5, 0, 6), (-2.5, 0, 6), 3), '#8a8a8a')
        for i in range(-6, 7):
            sets.edge(q, cam, (i * 0.4, 0, 0.5), (i * 0.4, 0, 6), w=1.0, sketch=0, over=0, alpha=0.6)
        z = 0.6
        while z < 6:
            sets.edge(q, cam, (-2.5, 0, z), (2.5, 0, z), w=1.0, sketch=0, over=0, alpha=0.6)
            z += 0.4
        q.fill(Q(cam, (-2.5, 0, 6), (2.5, 0, 6), (2.5, 3, 6), (-2.5, 3, 6)), '#6a6a6a')
        q.fill(Q(cam, (-2.5, 0, 0.5), (-2.5, 0, 6), (-2.5, 3, 6), (-2.5, 3, 0.5), 3), '#5a5a5a')
        q.fill(Q(cam, (2.5, 0, 0.5), (2.5, 0, 6), (2.5, 3, 6), (2.5, 3, 0.5), 3), '#4a4a4a')
        door = Q(cam, (-0.7, 0, 5.98), (0.7, 0, 5.98), (0.7, 2.3, 5.98), (-0.7, 2.3, 5.98))
        q.fill(door, '#202020')
        for k in range(1, 8):
            x = -0.7 + 1.4 * k / 8
            sets.edge(q, cam, (x, 0.05, 5.95), (x, 2.25, 5.95), w=1.6, sketch=0)
        q.outline(door, w=2.4)
        lamp = Q(cam, (0.9, 2.2, 5.97), (1.15, 2.2, 5.97), (1.15, 2.4, 5.97), (0.9, 2.4, 5.97))
        q.fill(lamp, '#ffffff')
        lx, ly = cam((1.02, 2.3, 5.95))
        q.lamp(lx, ly, 420, (0.8, 0.8, 0.8), k=0.6)
        q.glow(lx, ly, 50, (1, 1, 1), k=0.6)
        cache[key] = (q, cam, q.snapshot())
    q, cam, snap = cache[key]
    q.restore(snap, seed=5)
    tt = t - ev['play']
    if tt >= 0:
        # he walks from the camera to the door; she follows a step behind, then stops and looks up
        zr = 1.2 + 0.62 * tt
        stop = ev['look'] - ev['play']
        zw = 0.55 + 0.62 * min(tt, stop)
        bob = abs(math.sin(tt * math.pi * 2.0)) * 6
        for xx, zz, fn, b in ((0.15, zr, _cctv_man, bob), (0.05, zw, _cctv_woman, 0.0)):
            if zz > 5.7:
                continue
            fx, fy = cam((xx, 0, zz))
            sc = cam.scale_at((xx, 0, zz)) * 1.75 / 700
            fn(q, fx, fy - b, sc)
        if tt > stop:
            fx, fy = cam((0.05, 0, zw))
            sc = cam.scale_at((0.05, 0, zw)) * 1.75 / 700
            k = min(1.0, (tt - stop) / 0.4)
            q.fill(ellipse(fx, fy - 600 * sc, 32 * sc, 40 * sc), '#cfcfcf')
            for sx_ in (-1, 1):
                q.fill(ellipse(fx + sx_ * 12 * sc, fy - 604 * sc, 8 * sc * k + 1, 9 * sc * k + 1), '#000000')
    img = q.lit()
    rng = np.random.default_rng(int(t * 30))
    g = img @ np.array([0.3, 0.59, 0.11], F)
    g = cv2.GaussianBlur(g, (0, 0), 1.1)
    g = np.clip((g - 0.08) * 1.35, 0, 1) + rng.normal(0, 0.06, g.shape).astype(F)
    g = g * (0.9 + 0.1 * (np.arange(h)[:, None] % 3 == 0))
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    g = g * (1 - 0.45 * np.clip(r - 0.6, 0, 1))
    by = (t * 140) % (h * 1.4) - h * 0.2
    g = g + np.exp(-((yy - by) / 12.0) ** 2) * 0.12
    out = np.stack([g * 0.92, g, g * 0.95], -1).astype(F)
    if tt >= 0 and int(t * 2) % 2 == 0:
        cv2.circle(out, (int(w * 0.92), int(h * 0.08)), 7, (0.95, 0.1, 0.1), -1, cv2.LINE_AA)
    for k in range(5):
        cv2.rectangle(out, (int(w * 0.05 + k * 22), int(h * 0.92)), (int(w * 0.05 + k * 22 + 14), int(h * 0.95)), (0.85, 0.85, 0.85), -1)
    return np.clip(out, 0, 1)


def watchman_hand(p, x, y, ang, point=1.0, s=0.72):
    """Old watchman's arm in a khaki uniform sleeve, index finger pointing (x, y = near the fingertip)."""
    T = Tx(x, y, s, ang).sub(230, 30)
    sleeve = catmull([(60, -62), (760, -84), (780, 96), (70, 72)], closed=True, n=5)
    cuff = catmull([(40, -64), (110, -74), (120, 78), (48, 70)], closed=True, n=4)
    p.fill(T(sleeve), '#7d6d44')
    p.shade(T(catmull([(60, 20), (700, 30), (720, 110), (70, 80)], closed=True, n=4)), '#2e2818', opacity=0.6)
    for k in range(4):
        p.line(T(catmull([(200 + k * 120, -90), (230 + k * 120, 0), (210 + k * 120, 90)], n=4)), w=1.6, alpha=0.6)
    p.outline(T(sleeve), w=2.6)
    hand = catmull([(-120, -40), (-20, -58), (50, -50), (60, 50), (-10, 66), (-110, 40)], closed=True, n=6)
    p.fill(T(hand), '#8a5a3e')
    p.shade(T(catmull([(-110, 10), (50, 10), (60, 50), (-10, 66), (-110, 40)], closed=True, n=4)), '#3a2218', opacity=0.6)
    p.outline(T(hand), w=2.2)
    fing = pp.ribbon([(-110, -26), (-170, -34), (-230, -30 + 10 * (1 - point))], 30, 22)
    p.fill(T(fing), '#8a5a3e')
    p.outline(T(fing), w=2.0)
    for k in range(3):
        kn = pp.ribbon([(-110, -6 + k * 22), (-150, 6 + k * 22), (-140, 30 + k * 22)], 26, 20)
        p.fill(T(kn), '#7e5238')
        p.outline(T(kn), w=1.6)
    p.fill(T(ellipse(-222, -30, 10, 8)), '#b88a6a', wobble=0.2)
    cf = T(cuff)
    p.fill(cf, '#6f6038')
    p.outline(cf, w=2.0)
    return T(hand)


class CCTVShot(Base):
    """ev: play (recording starts), point (watchman points at the screen), look (she looks up)."""

    def __init__(self, ev):
        self.ev = ev
        rng = np.random.default_rng(11)
        p = self.p = Painter(W, H, seed=11, ambient=(0.2, 0.2, 0.22))
        p.fill(rect(0, 0, W, 1430), '#7d7a62')
        sets.wall_texture(p, rect(0, 0, W, 1430), '#7d7a62', '#3a3828', rng, peel=1)
        p.fill(rect(0, 980, W, 1430), '#4f5f4a')
        sets.wall_texture(p, rect(0, 980, W, 1430), '#4f5f4a', '#252c22', rng)
        p.line([(0, 980), (W, 980)], w=2.4)
        win = rect(640, 300, 1000, 680)
        p.fill(win, '#e9e4cf')
        for k in range(1, 5):
            x = 640 + 360 * k / 5
            p.line([(x, 300), (x, 680)], w=2.2, jit=0.3)
        p.outline(win, w=2.8, sketch=1)
        cal = rect(120, 380, 330, 680)
        p.fill(cal, '#b9ad8e')
        p.fill(rect(120, 380, 330, 450), '#7a3c32')
        for r_ in range(5):
            p.line([(140, 480 + r_ * 38), (310, 480 + r_ * 38)], w=1.0, alpha=0.6)
        for c_ in range(6):
            p.line([(140 + c_ * 34, 465), (140 + c_ * 34, 660)], w=1.0, alpha=0.6)
        p.outline(cal, w=2.0)
        p.line([(470, 0), (470, 230)], w=2.0, taper=0)
        bulb = ellipse(470, 260, 26, 34)
        p.fill(bulb, '#8f8a78')
        p.outline(bulb, w=1.6)
        p.line([(60, 1440), (150, 700)], w=14, taper=0.1)
        p.fill(rect(0, 1430, W, H), '#4a3524')
        p.fill([(0, 1430), (W, 1430), (W, 1600), (0, 1600)], '#6b4c33')
        p.line([(0, 1430), (W, 1430)], w=3.0)
        p.line([(0, 1600), (W, 1600)], w=2.6)
        for k in range(9):
            y = 1450 + k * 17
            p.line([(0, y), (W, y + rng.uniform(-4, 4))], w=0.9, alpha=0.35, jit=1.5)
        p.shade(rect(0, 1600, W, H), '#140c08', opacity=0.6)
        p.line([(0, 1700), (W, 1700)], w=2.0, alpha=0.7)
        p.outline(rect(380, 1730, 700, 1880), w=2.2)
        p.fill(rect(500, 1790, 580, 1806), '#8c8a84')
        body = [(170, 740), (910, 740), (950, 1410), (130, 1410)]
        p.fill(body, '#b8b2a0')
        p.shade([(130, 1260), (950, 1260), (950, 1410), (130, 1410)], '#3a3630', opacity=0.5)
        p.outline(body, w=3.2, sketch=1)
        bezel = [(220, 790), (860, 790), (880, 1240), (200, 1240)]
        p.fill(bezel, '#2a2a28')
        p.outline(bezel, w=2.4)
        for k in range(4):
            p.fill(ellipse(760 + k * 34, 1330, 9, 9), '#3a3a36')
            p.outline(ellipse(760 + k * 34, 1330, 9, 9), w=1.4)
        p.fill(ellipse(250, 1330, 7, 7), '#4fd06a')
        reg = [(60, 1470), (330, 1455), (360, 1560), (80, 1580)]
        p.fill(reg, '#5a2e2a')
        p.outline(reg, w=2.2)
        gl = [(880, 1360), (960, 1360), (952, 1480), (888, 1480)]
        p.fill(gl, '#a0a6ac')
        p.fill([(886, 1412), (954, 1412), (952, 1480), (888, 1480)], '#8a5a2e')
        p.outline(gl, w=2.0)
        # morning: daylight through the window, the bulb is off
        p.emissive(win, (1.0, 0.98, 0.9), 1.25, soft=2)
        p.light_add(catmull([(640, 300), (1000, 300), (1080, 900), (1080, 1700), (420, 1700), (560, 680)], closed=True, n=4),
                    (0.55, 0.55, 0.5), k=0.55, soft=70)
        p.lamp(820, 490, 1300, (0.6, 0.6, 0.55), k=0.55, power=1.4)
        p.glow(820, 490, 380, (0.9, 0.9, 0.8), k=0.25)
        p.shadow_hatch(lo=0.12, hi=0.26, sp=6.5, angle=58, alpha=0.3)
        self.screen = [(250, 820), (830, 820), (848, 1210), (232, 1210)]
        self.snap = p.snapshot()

    def draw(self, t):
        p, ev = self.p, self.ev
        p.restore(self.snap, seed=15)
        foot = footage_frame(t, ev)
        sh_, sw_ = foot.shape[:2]
        yy, xx = np.mgrid[0:sh_, 0:sw_]
        r = np.sqrt(((xx - sw_ / 2) / (sw_ / 2)) ** 4 + ((yy - sh_ / 2) / (sh_ / 2)) ** 4)
        alpha = np.clip((1.02 - r) * 30, 0, 1).astype(F)
        p.paste(foot, self.screen, emissive=1.0, alpha=alpha)
        # the watchman's hand: comes in, presses play, later points just under her on the screen
        tgt_btn = (795, 1330)
        Mq = cv2.getPerspectiveTransform(np.float32([[0, 0], [sw_, 0], [sw_, sh_], [0, sh_]]), np.float32(self.screen))
        fcam = Cam(eye=(0.9, 2.8, 0.7), target=(-0.1, 0.3, 4.2), f=470, cx=sw_ / 2, cy=sh_ / 2)
        zw = 0.55 + 0.62 * min(max(0.0, ev['point'] + 0.4 - ev['play']), ev['look'] - ev['play'])
        fx, fy = fcam((0.05, 0, zw))
        v = Mq @ np.array([fx, fy, 1.0])
        tgt_pt = (v[0] / v[2] + 8, v[1] / v[2] + 34)
        off = (1500, 1250)
        hx, hy = track(t, [(0, off[0]), (0.35, off[0]), (0.75, tgt_btn[0]), (ev['play'] + 0.35, tgt_btn[0] + 40),
                          (ev['point'] - 0.4, tgt_btn[0] + 160), (ev['point'] + 0.1, tgt_pt[0])]), \
            track(t, [(0, off[1]), (0.35, off[1]), (0.75, tgt_btn[1]), (ev['play'] + 0.35, tgt_btn[1] + 30),
                      (ev['point'] - 0.4, tgt_btn[1] - 60), (ev['point'] + 0.1, tgt_pt[1])])
        press = 8 * math.sin(math.pi * min(1, max(0, (t - ev['play'] + 0.15) / 0.3)))
        tap = 6 * abs(math.sin((t - ev['point']) * 9)) if ev['point'] < t < ev['point'] + 0.9 else 0
        ang = track(t, [(0, -18), (0.75, -16), (ev['point'] + 0.1, -32)])
        with p.figure(light=(-0.4, -0.9), anchor=(hx, hy), hatch=0.3) as hg:
            watchman_hand(p, hx - press, hy + tap, ang)
        p.light_reset(hg.mask, (0.32, 0.31, 0.3))
        p.rim(hg.mask, dx=-8, color=(0.7, 0.68, 0.6), k=0.6, soft=2.5)
        cx_, cy_ = np.mean(np.asarray(self.screen), 0)
        p.glow_shape(self.screen, (0.5, 0.6, 0.65), k=0.12, soft=40)
        return self.finish(p, desat=0.15, vignette=0.55)


# ======================================================================= 8 / teaser. bed: she was already inside
class BedShot(Base):
    """ev: appear (she starts to emerge), lean (starts leaning / reaching), snap (head turns to us)."""

    def __init__(self, ev):
        self.ev = ev
        rng = np.random.default_rng(12)
        p = self.p = Painter(W, H, seed=12, ambient=(0.10, 0.11, 0.18))
        build_bedroom(p, rng)
        self.cam = p._cam
        self.snap = p.snapshot()
        self.empty = None

    def woman(self, p, t):
        ev, cam = self.ev, self.cam
        hpos = (-2.33, 1.45, 3.28)
        hp = np.array(cam(hpos))
        sc = cam.scale_at(hpos) * 0.25 / 300 * 1.3
        lean = track(t, [(0, -6), (ev['lean'], -6), (ev['lean'] + 1.6, -13)])
        reach = track(t, [(0, 0), (ev['lean'] + 0.3, 0), (ev['lean'] + 2.2, 0.85)])
        head = track(t, [(0, 0), (ev['lean'], 0), (ev['lean'] + 1.2, -10)])
        face = 'profile'
        if t >= ev['snap']:
            face = 'front'
            head = 6 * math.sin((t - ev['snap']) * 40) * math.exp(-(t - ev['snap']) * 8)
        Tw = Tx(hp[0], hp[1] + wobble(t, 1.0, 0.5), sc, rot=lean, flip=True)
        return pp.woman_standing(p, Tw, np.random.default_rng(31), head_rot=head, reach=reach, face=face)

    def draw(self, t):
        p, ev = self.p, self.ev
        if self.empty is None:
            p.restore(self.snap, seed=16)
            self.empty = self.light_and_finish(p, None, t)
        if t < ev['appear']:
            return self.empty
        p.restore(self.snap, seed=16)
        with p.figure(light=(0.7, -0.6), anchor=tuple(self.cam((-2.33, 0.7, 3.28)))) as wom:
            wq = self.woman(p, t)
        img = self.light_and_finish(p, (wom, wq), t)
        a = ease((t - ev['appear']) / 1.4)
        if a >= 1:
            return img
        return (self.empty.astype(F) * (1 - a) + img.astype(F) * a).astype(np.uint8)

    def light_and_finish(self, p, w, t):
        if w is not None:
            wom, wq = w
            p.light_reset(wom.mask, (0.06, 0.065, 0.1))
            p.light_add(wom.mask, (0.22, 0.25, 0.36), k=0.7, soft=40)
            if t < self.ev['snap']:
                p.light_reset(wq['face'], (0.03, 0.03, 0.05), soft=4)
            p.rim(wom.mask, dx=-12, color=(0.6, 0.68, 1.0), k=1.4, soft=2.5)
            p.rim(wom.mask, dx=10, color=(0.45, 0.5, 0.8), k=0.6, soft=2.5)
            p.rim(wom.mask, dx=0, dy=10, color=(0.5, 0.58, 0.9), k=0.8, soft=2.5)
        return self.finish(p)


def build_bedroom(p, rng):
    """The bedroom of scene 12 without the woman (bed, Rohan asleep, moonlit window)."""
    cam = Cam(eye=(-1.05, 1.32, 1.75), target=(-1.95, 1.0, 3.9), f=700, cx=W / 2, cy=H / 2)
    p._cam = cam
    X0, X1, Z1, Y1 = -2.8, 1.6, 4.4, 3.0
    q = sets.quad
    p.fill(q(cam, (X0, Y1, 1.0), (X1, Y1, 1.0), (X1, Y1, Z1), (X0, Y1, Z1), 4), sets.CEILING)
    wall = q(cam, (X0, 0, Z1), (X1, 0, Z1), (X1, Y1, Z1), (X0, Y1, Z1))
    p.fill(wall, sets.WALL)
    sets.wall_texture(p, wall, sets.WALL, sets.WALL_DARK, rng, peel=1, cracks=4)
    lw = q(cam, (X0, 0, 1.0), (X0, 0, Z1), (X0, Y1, Z1), (X0, Y1, 1.0), 4)
    p.fill(lw, sets.WALL_SIDE)
    sets.wall_texture(p, lw, sets.WALL_SIDE, '#3d3529', rng, cracks=2)
    fl = q(cam, (X0, 0, 1.0), (X1, 0, 1.0), (X1, 0, Z1), (X0, 0, Z1), 4)
    p.fill(fl, '#6b5d4e')
    p.stains(fl, '#2e261f', cover=0.3, scale='L', opacity=0.16, soft=0.35)
    for a_, b_ in (((X0, 0, Z1), (X1, 0, Z1)), ((X0, Y1, Z1), (X1, Y1, Z1)), ((X0, 0, Z1), (X0, Y1, Z1))):
        sets.edge(p, cam, a_, b_, w=2.4)
    wx0, wx1, wy0, wy1 = -2.0, -0.7, 1.0, 2.25
    frame = q(cam, (wx0 - 0.08, wy0 - 0.08, Z1), (wx1 + 0.08, wy0 - 0.08, Z1), (wx1 + 0.08, wy1 + 0.08, Z1), (wx0 - 0.08, wy1 + 0.08, Z1))
    p.fill(frame, '#4e4034')
    glass = q(cam, (wx0, wy0, Z1), (wx1, wy0, Z1), (wx1, wy1, Z1), (wx0, wy1, Z1))
    p.fill(glass, '#4a5f8c')
    gx0, gy0 = cam((wx0, wy1, Z1)); gx1, gy1 = cam((wx1, wy0, Z1))
    ww_, hh_ = gx1 - gx0, gy1 - gy0
    sil = [(gx0, gy1), (gx0, gy0 + hh_ * 0.62), (gx0 + ww_ * 0.18, gy0 + hh_ * 0.62), (gx0 + ww_ * 0.18, gy0 + hh_ * 0.5),
           (gx0 + ww_ * 0.4, gy0 + hh_ * 0.5), (gx0 + ww_ * 0.4, gy0 + hh_ * 0.7), (gx0 + ww_ * 0.62, gy0 + hh_ * 0.7),
           (gx0 + ww_ * 0.62, gy0 + hh_ * 0.42), (gx0 + ww_ * 0.8, gy0 + hh_ * 0.42), (gx0 + ww_ * 0.8, gy0 + hh_ * 0.58),
           (gx1, gy0 + hh_ * 0.58), (gx1, gy1)]
    p.fill(sil, '#1a2030')
    moon = ellipse(gx0 + ww_ * 0.3, gy0 + hh_ * 0.22, ww_ * 0.1, ww_ * 0.1)
    p.fill(moon, '#e6eaf0')
    for k in range(1, 6):
        x = wx0 + (wx1 - wx0) * k / 6
        sets.edge(p, cam, (x, wy0, Z1 - 0.02), (x, wy1, Z1 - 0.02), w=2.6, sketch=0)
    p.outline(glass, w=2.4)
    p.outline(frame, w=2.8, sketch=1)
    sets.curtain(p, cam((wx1 - 0.1, wy1 + 0.2, Z1 - 0.05)), cam((wx1 + 0.4, wy1 + 0.2, Z1 - 0.05)),
                 cam((wx1 - 0.05, 0.3, Z1 - 0.05)), cam((wx1 + 0.4, 0.3, Z1 - 0.05)), rng, folds=4)
    cal = q(cam, (0.0, 1.45, Z1 - 0.01), (0.35, 1.45, Z1 - 0.01), (0.35, 1.95, Z1 - 0.01), (0.0, 1.95, Z1 - 0.01))
    p.fill(cal, '#a49c88')
    p.outline(cal, w=1.6)
    bx0, bx1, bz0, bz1 = -2.15, 0.15, 3.0, 3.95
    with p.collect() as bedall:
        bf = sets.box_faces(cam, bx0, bx1, 0.05, 0.42, bz0, bz1)
        for k_ in ('top', 'front', 'right'):
            if k_ in bf:
                p.fill(bf[k_], '#4a3322' if k_ != 'top' else '#5a4030')
                p.outline(bf[k_], w=2.2)
        mf = sets.box_faces(cam, bx0, bx1, 0.42, 0.6, bz0 + 0.02, bz1 - 0.02)
        for k_ in ('front', 'right', 'top'):
            if k_ in mf:
                p.fill(soft_poly(mf[k_], 0.02), '#a7a090' if k_ == 'top' else '#7f786a')
                p.outline(soft_poly(mf[k_], 0.02), w=2.0)
        pil = soft_poly([cam((bx0 + 0.08, 0.6, bz0 + 0.12)), cam((bx0 + 0.6, 0.6, bz0 + 0.12)), cam((bx0 + 0.6, 0.74, bz1 - 0.12)),
                         cam((bx0 + 0.08, 0.72, bz1 - 0.12))], 0.1)
        p.fill(pil, '#a9a497')
        p.shade(pil, '#3a3e4c', opacity=0.5)
        p.outline(pil, w=2.0)
        hp2 = np.array(cam((bx0 + 0.36, 0.84, bz0 + 0.45)))
        fp2 = np.array(cam((bx1 - 0.05, 0.72, bz0 + 0.45)))
        d = fp2 - hp2
        Tr = Tx(hp2[0], hp2[1], np.linalg.norm(d) / 2010, math.degrees(math.atan2(d[1], d[0])))
        pp.rohan_in_bed(p, Tr, rng)
    p.emissive(glass, (0.42, 0.5, 0.78), 0.8, soft=2)
    p.emissive(moon, (1, 1, 1), 1.2, soft=2)
    d3 = np.array([0.45, -0.6, -0.65]); d3 /= np.linalg.norm(d3)
    patch = [cam(v) for v in sets.moon_patch(cam, [(wx0, wy0, Z1), (wx1, wy0, Z1), (wx1, wy1, Z1), (wx0, wy1, Z1)], d3)]
    p.light_add(patch, (0.45, 0.52, 0.8), k=0.6, soft=30)
    p.light_add(bedall.mask, (0.22, 0.27, 0.42), k=0.45, soft=25)
    rx_, ry_ = cam((bx0 + 0.4, 0.8, bz0 + 0.45))
    p.lamp(rx_, ry_, 260, (0.35, 0.42, 0.65), k=0.8)
    p.glow(*np.mean(np.asarray(glass), 0), 420, (0.35, 0.45, 0.7), k=0.28)
    p.shadow_hatch(lo=0.07, hi=0.18, sp=6.5, angle=58, alpha=0.35)


# ======================================================================= peephole: the still picture (flicker is added later)
class PeepShot(Base):
    def __init__(self, ev, path):
        self.img = cv2.cvtColor(cv2.imread(str(path)), cv2.COLOR_BGR2RGB)

    def draw(self, t):
        return self.img
