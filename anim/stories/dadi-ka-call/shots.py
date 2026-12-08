"""Animated shots for 'Dadi ka call' (a 30 s one-off story). Each shot paints its static set once (plate),
then for every animation frame redraws the moving characters / props on a copy and lights them.

    shot = SofaShot(ev);  img = shot.draw(t)     # t = seconds from the shot start, uint8 RGB 1080x1920

SofaShot and HallShot are the example story's shots (anim/stories/raat-3-baje-ki-ghanti); here the sofa
"ding" is the phone starting to vibrate. CloseShot is new: Rohan from the front, she comes out of the dark
doorway behind his shoulder.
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
    """ev: ding (the phone starts to vibrate), up (start sitting up), look (start looking towards the door)."""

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
        k = 1.0
        if t >= self.ev['ding']:                    # the screen pulses with the vibration while it rings
            k = 1.25 + 0.22 * math.sin(2 * math.pi * (t - self.ev['ding']) / 0.9) * (1 - ease((t - self.ev['up'] - 1.6) / 0.6))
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
    """mode 'approach': walks in from the left and puts his hands on the door, reaching for the latch (ev: stop,
    peep = when he reaches);  mode 'jump': at the door, he remembers (ev: ding) and leaps back."""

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
        return self.finish(p)


# ======================================================================= 4 / teaser. close: the voice behind him
class CloseShot(Base):
    """Rohan from the front, his back to the dark inside of the flat. ev: whisper (her voice starts), appear (she
    starts to show in the doorway behind his shoulder), reveal (she is fully there: his take, the punch; half a
    second later her hand fades in on his shoulder)."""

    def __init__(self, ev):
        self.ev = ev
        rng = np.random.default_rng(21)
        p = self.p = Painter(W, H, seed=21, ambient=(0.12, 0.13, 0.2))
        wall = rect(0, 0, W, H)
        p.fill(wall, sets.WALL_SIDE)
        sets.wall_texture(p, wall, sets.WALL_SIDE, '#3d3529', rng, peel=1, cracks=4)
        # the doorway into the dark room behind him
        frame = rect(560, 60, 1076, 1760)
        p.fill(frame, '#5a3d27')
        p.stains(frame, '#20140c', cover=0.35, scale='L', opacity=0.25, soft=0.4)
        dark = rect(606, 108, 1080, 1760)
        p.fill(dark, '#1b1c22')
        p.gradient_wash(dark, '#07080b', (800, 300), (1000, 1500), opacity=0.7)
        p.outline(frame, w=3.2, sketch=1)
        p.line([(606, 108), (606, 1760)], w=2.6)
        p.line([(606, 108), (1080, 108)], w=2.6)
        # switchboard with a wire, a hanging calendar
        sb = rect(250, 560, 350, 690)
        p.fill(sb, '#aca590')
        p.outline(sb, w=2.0)
        for k in range(2):
            p.fill(rect(268 + k * 38, 596, 294 + k * 38, 650), '#7d7868', wobble=0.4)
        p.line(catmull([(300, 560), (296, 380), (330, 200), (322, 0)], n=6), w=2.2, taper=0)
        cal = rect(70, 420, 210, 640)
        p.fill(cal, '#b9ad8e')
        p.fill(rect(70, 420, 210, 470), '#7a3c32')
        p.outline(cal, w=2.0)
        sets.cobweb(p, 0, 0, 260, 5, 80, rng)
        p.defocus(3.0)
        p.lamp(820, 700, 700, (0.16, 0.19, 0.3), k=0.5)
        p.shadow(dark, k=0.45, soft=20)
        p.shadow_hatch(lo=0.08, hi=0.2, sp=6.5, angle=58, alpha=0.3)
        self.snap = p.snapshot()

    def draw(self, t):
        p, ev = self.p, self.ev
        p.restore(self.snap, seed=31)
        # she comes out of the dark doorway, slowly, and her hand starts to rise towards his shoulder
        a = ease((t - ev['appear']) / max(0.4, ev['reveal'] - ev['appear'] - 0.15))
        wom = None
        if a > 0:
            c0 = p.c.copy()
            drift = track(t, [(ev['appear'], 34.0), (ev['reveal'] + 1.2, 0.0)])
            reach = track(t, [(ev['appear'], 0.0), (ev['reveal'] - 0.3, 0.06), (ev['reveal'] + 1.3, 0.42)])
            tilt = track(t, [(ev['appear'], 0.0), (ev['reveal'] - 0.2, -3.0), (ev['reveal'] + 0.25, -9.0)])
            Tw = Tx(806 + drift, 690 + wobble(t, 1.0, 0.4), 0.95)
            with p.figure(light=(-0.6, -0.6), anchor=Tw.pt(0, 900), hatch=0.3) as wom:
                pp.woman_standing(p, Tw, np.random.default_rng(31), head_rot=tilt, reach=reach, face='front')
            p.flush()
            if a < 1:
                p.c = c0 * (1 - a) + p.c * a
        p.defocus(1.2)
        # Rohan: frozen and shaking; his eyes slide towards the voice; a take when she is there
        u = t - ev['reveal']
        if u < 0:
            sx, sy, lift = 1.0, 1.0, 0.0
        elif u < 0.12:
            sx, sy, lift = 1 + 0.08 * (u / 0.12), 1 - 0.10 * (u / 0.12), 0.0
        elif u < 0.32:
            v = ease_out((u - 0.12) / 0.2)
            sx, sy, lift = lerp(1.08, 0.92, v), lerp(0.90, 1.12, v), -40 * math.sin(math.pi * v * 0.9)
        elif u < 0.58:
            v = ease((u - 0.32) / 0.26)
            sx, sy, lift = lerp(0.92, 1.0, v), lerp(1.12, 1.0, v), lerp(-40 * math.sin(math.pi * 0.9), 0, v)
        else:
            sx, sy, lift = 1.0, 1.0, 0.0
        sy *= 1 + 0.008 * math.sin(2 * math.pi * t / 0.9)                 # fast, shallow breathing
        tr = wobble(t, 2.4 + 1.2 * ease(u / 0.3), 9.0)
        gx = track(t, [(ev['whisper'] + 0.6, 0.0), (ev['whisper'] + 1.1, 8.0), (ev['reveal'] - 0.25, 9.0), (ev['reveal'] + 0.1, 10.0)])
        lag = -4.0 * math.sin(math.pi * min(1.0, u / 0.6)) * (1 - ease((u - 0.3) / 0.4)) if 0 < u < 0.9 else 0.0
        hrot = lag + 0.4 * gx + 1.0 * math.sin(2 * math.pi * t / 2.6)
        T = Tx(400 + tr, 800 + lift + tr * 0.5, 1.36).about(0, 1050, 0, sx, sy)
        with p.figure(light=(-0.55, -0.83), anchor=T.pt(0, 400)) as fig:
            pp.rohan_torso_front(p, T, np.random.default_rng(2), hold_phone=False)
            pp.rohan_head_front(p, T.about(0, 130, hrot), expr='scared', rng=np.random.default_rng(1), shade_side=1,
                                gaze=(gx, 0))
        # her hand fades in over his shoulder (it rides on his body, so it shakes with him)
        ha = ease((u - 0.45) / 0.55)
        hnd = None
        if ha > 0:
            c1 = p.c.copy()
            Th = T.sub(200, 146, 1.22, 9, sx=-1.0)
            with p.figure(light=(-0.55, -0.83), anchor=Th.pt(0, 60), hatch=0.25, key=3) as hnd:
                pp.hand_side(p, Th, 'relaxed', color=pp.OLD_SKIN)
            p.flush()
            if ha < 1:
                p.c = c1 * (1 - ha) + p.c * ha
        # light: he is lit low and warm from the line under the door in front of him; she stays in the dark
        p.light_reset(fig.mask, (0.10, 0.11, 0.17))
        fx, fy = T.pt(0, 40)
        p.lamp(fx - 80, fy + 620, 980, (0.55, 0.45, 0.30), k=0.6, power=1.4)
        p.lamp(fx, fy - 10, 300, (0.30, 0.36, 0.52), k=0.4, power=1.3)
        p.rim(fig.mask, dx=-10, color=(0.5, 0.58, 0.9), k=1.0, soft=3)
        if hnd is not None:
            p.light_reset(hnd.mask, (0.09, 0.10, 0.15))
            p.light_add(hnd.mask, (0.24, 0.28, 0.42), k=0.6 * ha, soft=8)
        if wom is not None:
            wm = wom.mask * (1 - fig.mask)
            p.light_reset(wm, (0.07, 0.08, 0.12))
            p.light_add(wm, (0.2, 0.24, 0.36), k=0.55 * a, soft=30)
            p.rim(wm, dx=12, color=(0.55, 0.62, 0.95), k=1.1 * a, soft=2.5)
        return self.finish(p, desat=0.12, vignette=0.6)
