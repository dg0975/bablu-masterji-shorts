"""The six trial frames of the story 'Raat 3 baje ki ghanti' (Rohan and the old woman)."""
import math
import numpy as np
import cv2

from gn.core import Painter, col, blur, smoothstep, F
from gn.geom import Cam, catmull, ellipse, rect, rrect, soft_poly, tf, bez, lerp
from gn import sets
from gn import people as pp

W, H = 1080, 1920


def fisheye(img, out_w, out_h, cx, cy, R, f_src, theta_max=math.radians(60), ca=0.012):
    """Map a rectilinear render into a round peephole / doorbell-camera fisheye."""
    S = img.shape[0]
    X, Y = np.meshgrid(np.arange(out_w, dtype=F), np.arange(out_h, dtype=F))
    dx, dy = X - cx, Y - cy
    r = np.sqrt(dx * dx + dy * dy) + 1e-3
    rn = r / R
    th = np.clip(rn, 0, 1.02) * theta_max
    sr = f_src * np.tan(th)
    ux, uy = dx / r, dy / r
    out = np.zeros((out_h, out_w, 3), F)
    for ch, k in enumerate((1.0, 1.0 + ca / 2, 1.0 + ca)):
        mx = (img.shape[1] / 2 + ux * sr * k).astype(F)
        my = (S / 2 + uy * sr * k).astype(F)
        out[..., ch] = cv2.remap(img[..., ch], mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return out, rn


# ------------------------------------------------------------------ 4. peephole
def peephole(seed=4):
    rng = np.random.default_rng(seed)
    S = 1600
    src = Painter(S, S, seed=seed, ambient=(0.07, 0.08, 0.11))
    f = 640
    cam = Cam(eye=(0.08, 1.55, 0), target=(0.0, 1.40, 10), f=f, cx=S / 2, cy=S / 2)
    sets.corridor(src, cam, rng)
    src.shadow_hatch(lo=0.12, hi=0.34, sp=6, angle=60, alpha=0.6, cross_below=0.1)
    img = src.lit()

    p = Painter(W, H, seed=seed + 1, ambient=(0.16, 0.15, 0.16))
    cx, cy, R = 540, 900, 455
    # inside of the wooden door around the peephole
    p.fill(rect(0, 0, W, H), '#5a3a22')
    p.stains(rect(0, 0, W, H), '#24150c', cover=0.5, scale='L', opacity=0.25, soft=0.9)
    for k in range(70):
        y = rng.uniform(-100, H + 100)
        pts = [(x, y + 18 * math.sin(x / rng.uniform(120, 260) + k) + rng.normal(0, 2)) for x in range(-20, W + 40, 30)]
        p.line(catmull(pts, n=4), w=rng.uniform(0.8, 1.8), alpha=0.45, taper=0.2, jit=1.0)
    # brass ring
    ring = ellipse(cx, cy, R + 52, R + 52)
    p.fill(ring, '#a8823e')
    p.shade(ellipse(cx + 14, cy + 18, R + 44, R + 44), '#3a2a14', opacity=0.55)
    p.outline(ring, w=3.2, sketch=1)
    p.outline(ellipse(cx, cy, R + 14, R + 14), w=2.4)
    for a0 in np.linspace(0, 2 * math.pi, 8, endpoint=False):
        p.line(catmull(ellipse(cx, cy, R + 34, R + 34, a0=a0 + 0.15, a1=a0 + 0.55, n=8)), w=1.2, alpha=0.6)
    p.lamp(cx, cy, 900, (0.45, 0.5, 0.45), k=0.45)
    p.light_add(ellipse(cx - 120, cy - 150, R + 60, R + 60, a0=math.pi * 1.05, a1=math.pi * 1.55, n=40) + [(cx - 60, cy - 60)],
                (0.6, 0.6, 0.5), k=0.35, soft=20)
    base = p.lit()

    fe, rn = fisheye(img, W, H, cx, cy, R, f, theta_max=math.radians(50))
    inside = smoothstep(1.0, 0.975, rn)[..., None]
    vig = (1 - 0.9 * smoothstep(0.62, 1.0, rn) ** 1.4)[..., None]
    # dust on the lens and a curved reflection
    dust = np.zeros((H, W), F)
    for _ in range(26):
        x, y = cx + rng.normal(0, R * 0.5), cy + rng.normal(0, R * 0.5)
        cv2.circle(dust, (int(x * 16), int(y * 16)), int(rng.uniform(1, 5) * 16), 1.0, -1, cv2.LINE_AA, 4)
    dust = blur(dust, 1.5) * 0.18
    refl = np.zeros((H, W), F)
    pts = np.round(np.array(ellipse(cx, cy, R * 0.86, R * 0.86, a0=math.pi * 1.08, a1=math.pi * 1.42, n=30)) * 16).astype(np.int32)
    cv2.polylines(refl, [pts], False, 1.0, 26, cv2.LINE_AA, 4)
    refl = blur(refl, 14) * 0.16
    fe = fe * vig + (dust + refl)[..., None] * np.array([0.8, 0.85, 0.9], F)
    comp = base * (1 - inside) + fe * inside
    return p.finish(comp, desat=0.18, vignette=0.55, bloom=0.3)


# ------------------------------------------------------------------ 1. 3 AM, asleep on the sofa
def sofa(seed=1):
    rng = np.random.default_rng(seed)
    p = Painter(W, H, seed=seed, ambient=(0.13, 0.15, 0.23))
    cam = Cam(eye=(-0.12, 1.32, 1.85), target=(-0.42, 1.12, 4.0), f=640, cx=W / 2, cy=H / 2)
    info = sets.living_room(p, cam, rng, clock_time=(3, 0), moon_k=0.7, fan=None)
    hp = np.array(cam((-1.40, 0.76, 3.62)))
    fp = np.array(cam((0.36, 0.60, 3.62)))
    d = fp - hp
    s = np.linalg.norm(d) / 1990
    rot = math.degrees(math.atan2(d[1], d[0]))
    T = pp.Tx(hp[0], hp[1], s, rot)
    r = pp.rohan_lying(p, T, rng)
    px, py = r['phone']
    # foreground: low wooden table with a steel glass and a plate, chappals on the floor
    fb = info['fbox']
    fs = sets.box_faces(cam, -1.05, -0.15, 0.36, 0.42, 2.6, 3.05)
    for k in ('left', 'right', 'front', 'top'):
        if k in fs:
            p.fill(fs[k], '#3e2c20' if k == 'top' else '#2a1d15')
            p.outline(fs[k], w=1.8)
    for lx, lz in ((-1.0, 2.65), (-0.2, 2.65), (-1.0, 3.0), (-0.2, 3.0)):
        lg = sets.quad(cam, (lx - 0.025, 0, lz), (lx + 0.025, 0, lz), (lx + 0.025, 0.36, lz), (lx - 0.025, 0.36, lz))
        p.fill(lg, '#22170f')
        p.outline(lg, w=1.4)
    for (gx, gz) in ((-0.8, 2.8),):
        c = np.array(cam((gx, 0.42, gz)))
        sc = cam.scale_at((gx, 0.42, gz))
        gl = [(c[0] - 0.04 * sc, c[1] - 0.12 * sc), (c[0] + 0.04 * sc, c[1] - 0.12 * sc), (c[0] + 0.032 * sc, c[1]), (c[0] - 0.032 * sc, c[1])]
        p.fill(gl, '#9aa3ad')
        p.shade([gl[1], gl[2], (c[0], c[1]), (c[0], c[1] - 0.12 * sc)], '#2c3038', opacity=0.6)
        p.outline(gl, w=2.0)
        p.line(ellipse(c[0], c[1] - 0.12 * sc, 0.04 * sc, 0.012 * sc), w=1.6, closed=True)
    pc = np.array(cam((-0.45, 0.425, 2.85)))
    sc = cam.scale_at((-0.45, 0.425, 2.85))
    plate = ellipse(pc[0], pc[1], 0.13 * sc, 0.035 * sc)
    p.fill(plate, '#a8a69c')
    p.outline(plate, w=1.6)
    p.line(ellipse(pc[0], pc[1], 0.09 * sc, 0.022 * sc), w=1.0, closed=True, alpha=0.6)
    for dx in (0.0, 0.12):
        q = [cam((0.05 + dx, 0.01, 3.2)), cam((0.14 + dx, 0.01, 3.2)), cam((0.14 + dx, 0.01, 3.42)), cam((0.05 + dx, 0.01, 3.42))]
        sh = soft_poly(q, 0.18)
        p.fill(sh, '#2e2420')
        p.outline(sh, w=1.6)
    # phone light: cold cyan on the chest, chin and the backrest
    p.lamp(px, py - 30, 520, (0.32, 0.68, 0.9), k=1.25, power=1.7)
    p.lamp(px, py - 40, 170, (0.5, 0.9, 1.0), k=0.9, power=1.2)
    p.glow(px, py - 6, 80, (0.5, 0.85, 1.0), k=0.8)
    p.glow(px, py - 30, 300, (0.25, 0.55, 0.8), k=0.22)
    p.shadow_hatch(lo=0.09, hi=0.22, sp=6.5, angle=58, alpha=0.38)
    return p.finish(desat=0.15, vignette=0.55, bloom=0.3)


# ------------------------------------------------------------------ 9. he spins round: nobody there
def spin(seed=9):
    rng = np.random.default_rng(seed)
    p = Painter(W, H, seed=seed, ambient=(0.12, 0.14, 0.22))
    cam = Cam(eye=(0.05, 1.5, 0.35), target=(0.25, 1.02, 4.0), f=820, cx=W / 2, cy=H / 2)
    info = sets.living_room(p, cam, rng, clock_time=(3, 7), sway=150, moon_k=1.0, fan=(-0.2, 2.3), rug=True)
    # motion lines next to the swaying curtain
    cx0, cy0 = np.min(np.asarray(info['curtain']), 0)
    cx1, cy1 = np.max(np.asarray(info['curtain']), 0)
    for k in range(7):
        y = cy0 + (cy1 - cy0) * (0.25 + 0.09 * k)
        x = cx0 - 20 - rng.uniform(0, 40)
        p.line([(x, y), (x - rng.uniform(60, 130), y + rng.uniform(-8, 8))], w=2.0, taper=0.8, alpha=0.75)
    p.defocus(1.6)
    # Rohan, medium shot, left of centre so the moving curtain stays visible
    T = pp.Tx(420, 740, 1.36)
    with p.collect() as fig:
        r = pp.rohan_torso_front(p, T, rng)
        head = pp.rohan_head_front(p, T, expr='scared', rng=rng, shade_side=-1, gaze=(5, -1))
    p.light_reset(fig.mask, (0.09, 0.10, 0.16))
    ph = r['phone']
    tx, ty = r['top']
    fx, fy = T.pt(0, 40)
    p.lamp(tx, ty - 140, 620, (0.30, 0.60, 0.82), k=1.15, power=1.5)
    p.lamp(fx, fy - 10, 270, (0.35, 0.72, 0.92), k=0.8, power=1.3)
    p.lamp(tx, ty + 60, 260, (0.30, 0.55, 0.8), k=0.5, power=1.4)
    # lower body falls off into darkness
    p.shadow(p.ramp(0, ty + 250, 0, H) * fig.mask, k=0.75, soft=0)
    phone_only = p.mask(ph) * (1 - p.mask(r['hands']))
    p.light_reset(phone_only, (0.10, 0.12, 0.17), soft=1)
    p.light_reset(r['hands'], (0.16, 0.2, 0.28), soft=1.5)
    ring = np.clip(p.mask(ph) - cv2.erode(p.mask(ph), np.ones((7, 7), np.uint8)), 0, 1)
    p.glow_shape(ring, (0.45, 0.8, 1.0), k=0.9, soft=3)
    p.glow_shape(ph, (0.25, 0.5, 0.8), k=0.18, soft=40)
    p.rim(fig.mask * (1 - p.ramp(0, ty, 0, ty + 300)), dx=-11, color=(0.5, 0.6, 0.92), k=1.3, soft=3)
    p.shadow_hatch(lo=0.07, hi=0.18, sp=6.5, angle=58, alpha=0.35)
    return p.finish(desat=0.12, vignette=0.6, bloom=0.3)


# ------------------------------------------------------------------ 7. the reflection in the phone
def doorbell_feed(w, h, seed=17):
    """Night doorbell-camera picture of the empty corridor (wide lens, cold, noisy) with app icons."""
    rng = np.random.default_rng(seed)
    S = 900
    src = Painter(S, S, seed=seed, ambient=(0.12, 0.13, 0.16))
    cam = Cam(eye=(-0.9, 1.75, 0.3), target=(0.1, 1.2, 8), f=300, cx=S / 2, cy=S / 2)
    sets.corridor(src, cam, rng)
    img = src.lit()
    X, Y = np.meshgrid(np.arange(w, dtype=F), np.arange(h, dtype=F))
    vh = h * 0.62
    nx, ny = (X - w / 2) / (w / 2), (Y - vh / 2) / (vh / 2)
    r2 = nx * nx * 0.6 + ny * ny * 0.25
    k = 1 + 0.22 * r2
    mx = (S / 2 + nx * k * S * 0.42).astype(F)
    my = (S / 2 + ny * k * S * 0.42 * (vh / w)).astype(F)
    feed = np.stack([cv2.remap(img[..., c], mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) for c in range(3)], -1)
    lum = feed @ np.array([0.3, 0.59, 0.11], F)
    feed = (lum[..., None] * np.array([0.78, 0.95, 1.0], F) * 1.25)
    feed = np.clip(feed + rng.normal(0, 0.035, (h, w, 1)).astype(F), 0, 1)
    screen = np.zeros((h, w, 3), F) + np.array([0.04, 0.05, 0.07], F)
    top = int(h * 0.12)
    screen[top:top + int(vh)] = feed[:int(vh)]
    # app icons (no text): REC dot, signal bars, battery, round buttons
    def disc(cx, cy, r, c):
        cv2.circle(screen, (int(cx * 16), int(cy * 16)), int(r * 16), c, -1, cv2.LINE_AA, 4)
    disc(w * 0.08, h * 0.06, w * 0.022, (0.9, 0.15, 0.12))
    for i in range(4):
        x = w * (0.78 + i * 0.03)
        cv2.rectangle(screen, (int(x), int(h * 0.07 - i * 5)), (int(x + w * 0.018), int(h * 0.075)), (0.8, 0.85, 0.9), -1)
    cv2.rectangle(screen, (int(w * 0.9), int(h * 0.055)), (int(w * 0.96), int(h * 0.075)), (0.8, 0.85, 0.9), 2)
    cv2.rectangle(screen, (int(w * 0.905), int(h * 0.06)), (int(w * 0.93), int(h * 0.07)), (0.8, 0.85, 0.9), -1)
    by = h * 0.86
    disc(w * 0.22, by, w * 0.08, (0.25, 0.28, 0.33))
    disc(w * 0.5, by, w * 0.1, (0.85, 0.18, 0.15))
    disc(w * 0.78, by, w * 0.08, (0.25, 0.28, 0.33))
    cv2.rectangle(screen, (int(w * 0.2), int(by - w * 0.035)), (int(w * 0.24), int(by + w * 0.02)), (0.85, 0.88, 0.92), -1)
    cv2.ellipse(screen, (int(w * 0.5), int(by)), (int(w * 0.05), int(w * 0.022)), 0, 180, 360, (0.95, 0.95, 0.95), 5)
    cv2.circle(screen, (int(w * 0.78), int(by)), int(w * 0.03), (0.85, 0.88, 0.92), 3)
    return screen


def reflection(w, h, seed=18):
    """What the dark glass reflects: Rohan's own face and the old woman right behind him."""
    rng = np.random.default_rng(seed)
    q = Painter(w, h, seed=seed, ambient=(0.04, 0.05, 0.07), paper='#2a2c33')
    q.fill(rect(0, 0, w, h), '#16181e', flat=True)
    Tr = pp.Tx(w * 0.26, h * 0.52, w / 640)
    Tw = pp.Tx(w * 0.58, h * 0.30, w / 400)
    with q.collect() as wom:
        pp.woman_head_front(q, Tw, rng=rng, hollow=1.0, tilt_shadow=0.25)
    with q.collect() as roh:
        pp.rohan_torso_front(q, Tr, rng=rng, hold_phone=False)
        pp.rohan_head_front(q, Tr, expr='scared', rng=rng, shade_side=1, wet=False, gaze=(3, 4))
    q.light_reset(wom.mask * (1 - roh.mask), (0.1, 0.12, 0.16))
    q.lamp(w * 0.58, h * 0.45, h * 0.5, (0.55, 0.85, 1.0), k=2.2, power=1.2)
    q.light_reset(roh.mask, (0.05, 0.06, 0.08))
    q.lamp(w * 0.30, h * 0.75, h * 0.5, (0.4, 0.75, 0.95), k=1.0, power=1.6)
    return q.lit()


def reflection_scene(seed=7):
    rng = np.random.default_rng(seed)
    p = Painter(W, H, seed=seed, ambient=(0.13, 0.14, 0.2))
    # background: dim hall wall and the main wooden door (soft focus)
    p.fill(rect(0, 0, W, H), '#4a5062')
    sets.wall_texture(p, rect(0, 0, W, H), '#4a5062', '#20232d', rng)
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
    # Rohan from behind, big in the left foreground
    T = pp.Tx(300, 560, 2.0)
    with p.collect() as fig:
        b = pp.rohan_head_back(p, T, rng)
    # phone in his right hand, screen towards him and us
    quad = [(500, 820), (890, 860), (862, 1600), (458, 1550)]
    sw, sh = 450, 900
    feed = doorbell_feed(sw, sh)
    refl = np.clip(reflection(sw, sh) * 2.4, 0, 1)
    dim = np.ones((sh, sw, 1), F)
    dim[: int(sh * 0.5)] = 0.55
    scr = 1 - (1 - feed * 0.85 * dim) * (1 - refl * 1.0)
    body = [(484, 800), (908, 842), (880, 1620), (442, 1568)]
    p.fill(body, '#15171c', wobble=0.3)
    p.outline(body, w=3.0, jit=0.3)
    p.paste(scr, quad, emissive=1.0)
    # glass sheen
    p.glow_shape([(520, 840), (600, 846), (500, 1150), (480, 1100)], (0.6, 0.7, 0.8), k=0.08, soft=10)
    # hand: thumb over the right edge, palm below, fingertips on the left edge
    hand = catmull([(820, 1330), (920, 1300), (985, 1420), (1000, 1640), (920, 1800), (780, 1820), (780, 1640), (840, 1540)], closed=True, n=6)
    thumb = pp.ribbon([(930, 1380), (890, 1300), (872, 1230), (880, 1180)], 54, 42)
    tips = [ellipse(452 + 4 * k, 1160 + k * 80, 15, 19, rot=0.2) for k in range(3)]
    with p.collect() as handg:
        for t_ in tips:
            p.fill(t_, pp.SKIN)
            p.outline(t_, w=2.0)
        p.fill(hand, pp.SKIN)
        p.shade(catmull([(920, 1300), (985, 1420), (1000, 1640), (920, 1800), (900, 1580), (920, 1420)], closed=True, n=5), pp.SKIN_SH, opacity=0.6)
        p.outline(hand, w=2.6)
        p.fill(thumb, pp.SKIN)
        p.shade(pp.ribbon([(942, 1380), (904, 1300), (886, 1230)], 26, 20), pp.SKIN_SH, opacity=0.5)
        p.outline(thumb, w=2.4)
        p.fill(ellipse(882, 1192, 17, 13, rot=-0.3), '#d9b9a0', wobble=0.2)
        for k in range(3):
            p.line([(900 + k * 18, 1600), (930 + k * 14, 1660)], w=1.4, alpha=0.6)
    # lighting: the screen is the main light; a cold back-light separates his head from the wall
    p.light_reset(fig.mask, (0.06, 0.07, 0.1))
    p.light_reset(handg.mask, (0.09, 0.1, 0.14))
    cx, cy = np.mean(np.asarray(quad), 0)
    p.lamp(cx - 60, cy - 160, 760, (0.30, 0.6, 0.85), k=0.9, power=1.8)
    p.lamp(cx + 80, cy + 260, 330, (0.35, 0.65, 0.9), k=0.7, power=1.3)
    p.rim(fig.mask, dx=10, color=(0.45, 0.55, 0.85), k=0.9, soft=3)
    p.rim(fig.mask, dx=-12, color=(0.4, 0.75, 1.0), k=1.1, soft=3)
    p.light_add(b['cheek'], (0.3, 0.55, 0.8), k=0.6, soft=6)
    p.light_add(b['ear'], (0.3, 0.55, 0.8), k=0.55, soft=6)
    p.glow_shape(quad, (0.35, 0.6, 0.9), k=0.2, soft=60)
    p.shadow_hatch(lo=0.07, hi=0.17, sp=6.5, angle=58, alpha=0.3)
    return p.finish(desat=0.12, vignette=0.6, bloom=0.35)


# ------------------------------------------------------------------ 12. she stands by his bed
def bedside(seed=12):
    rng = np.random.default_rng(seed)
    p = Painter(W, H, seed=seed, ambient=(0.10, 0.11, 0.18))
    cam = Cam(eye=(-1.05, 1.32, 1.75), target=(-1.95, 1.0, 3.9), f=700, cx=W / 2, cy=H / 2)
    X0, X1, Z1, Y1 = -2.8, 1.6, 4.4, 3.0
    q = sets.quad
    ceil = q(cam, (X0, Y1, 1.0), (X1, Y1, 1.0), (X1, Y1, Z1), (X0, Y1, Z1), 4)
    p.fill(ceil, '#4b4f5c')
    wall = q(cam, (X0, 0, Z1), (X1, 0, Z1), (X1, Y1, Z1), (X0, Y1, Z1))
    p.fill(wall, '#5d6472')
    sets.wall_texture(p, wall, '#5d6472', '#2a2e38', rng, peel=1)
    lw = q(cam, (X0, 0, 1.0), (X0, 0, Z1), (X0, Y1, Z1), (X0, Y1, 1.0), 4)
    p.fill(lw, '#4d5361')
    sets.wall_texture(p, lw, '#4d5361', '#23262f', rng)
    fl = q(cam, (X0, 0, 1.0), (X1, 0, 1.0), (X1, 0, Z1), (X0, 0, Z1), 4)
    p.fill(fl, '#6b5d4e')
    p.stains(fl, '#2e261f', cover=0.4, scale='M', opacity=0.3)
    for a_, b_ in (((X0, 0, Z1), (X1, 0, Z1)), ((X0, Y1, Z1), (X1, Y1, Z1)), ((X0, 0, Z1), (X0, Y1, Z1))):
        sets.edge(p, cam, a_, b_, w=2.4)
    # barred window above the head of the bed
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
                 cam((wx1 - 0.05, 0.3, Z1 - 0.05)), cam((wx1 + 0.4, 0.3, Z1 - 0.05)), rng, folds=4, color='#6f6478')
    # calendar (blank) and a shirt on a hook
    cal = q(cam, (0.0, 1.45, Z1 - 0.01), (0.35, 1.45, Z1 - 0.01), (0.35, 1.95, Z1 - 0.01), (0.0, 1.95, Z1 - 0.01))
    p.fill(cal, '#a49c88')
    p.outline(cal, w=1.6)
    for r_ in range(4):
        y_ = 1.5 + r_ * 0.08
        sets.edge(p, cam, (0.04, y_, Z1 - 0.012), (0.31, y_, Z1 - 0.012), w=0.9, sketch=0, alpha=0.6)
    # bed against the back wall, head under the window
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
        Tr = pp.Tx(hp2[0], hp2[1], np.linalg.norm(d) / 2010, math.degrees(math.atan2(d[1], d[0])))
        pp.rohan_in_bed(p, Tr, rng)
    # the old woman standing right next to the bed, between us and him, looking down at his face
    hpos = (-2.33, 1.45, 3.28)
    hp = np.array(cam(hpos))
    sc = cam.scale_at(hpos) * 0.25 / 300 * 1.3
    Tw = pp.Tx(hp[0], hp[1], sc, rot=-6, flip=True)
    with p.collect() as wom:
        wq = pp.woman_standing(p, Tw, rng)
    # lighting: moonlight from the window over the bed; she is a dark shape with a cold rim
    p.emissive(glass, (0.42, 0.5, 0.78), 0.8, soft=2)
    p.emissive(moon, (1, 1, 1), 1.2, soft=2)
    d3 = np.array([0.45, -0.6, -0.65]); d3 /= np.linalg.norm(d3)
    patch = [cam(v) for v in sets.moon_patch(cam, [(wx0, wy0, Z1), (wx1, wy0, Z1), (wx1, wy1, Z1), (wx0, wy1, Z1)], d3)]
    p.light_add(patch, (0.45, 0.52, 0.8), k=0.6, soft=30)
    p.light_add(bedall.mask, (0.22, 0.27, 0.42), k=0.45, soft=25)
    rx_, ry_ = cam((bx0 + 0.4, 0.8, bz0 + 0.45))
    p.lamp(rx_, ry_, 260, (0.35, 0.42, 0.65), k=0.8)
    p.glow(*np.mean(np.asarray(glass), 0), 420, (0.35, 0.45, 0.7), k=0.28)
    # her shadow falls across the blanket
    hx, hy = hp
    p.shadow(catmull([(hx + 40, hy + 140), (hx + 200, hy + 190), (hx + 460, hy + 330), (hx + 420, hy + 430), (hx + 80, hy + 400)],
                     closed=True, n=5), k=0.5, soft=30)
    p.light_reset(wom.mask, (0.06, 0.065, 0.1))
    p.light_add(wom.mask, (0.22, 0.25, 0.36), k=0.7, soft=40)
    p.light_reset(wq['face'], (0.03, 0.03, 0.05), soft=4)
    p.rim(wom.mask, dx=-12, color=(0.6, 0.68, 1.0), k=1.4, soft=2.5)
    p.rim(wom.mask, dx=10, color=(0.45, 0.5, 0.8), k=0.6, soft=2.5)
    p.rim(wom.mask, dx=0, dy=10, color=(0.5, 0.58, 0.9), k=0.8, soft=2.5)
    p.shadow_hatch(lo=0.07, hi=0.18, sp=6.5, angle=58, alpha=0.35)
    return p.finish(desat=0.15, vignette=0.6, bloom=0.3)


# ------------------------------------------------------------------ 11. the CCTV monitor
def _cctv_man(q, x, y, s):
    """Small figure walking away from the camera (back view, mid-stride). (x, y) = feet."""
    T = pp.Tx(x, y, s)
    for leg, dx in ((-1, -14), (1, 16)):
        lg = pp.ribbon([(dx * 0.6, -330), (dx, -170), (dx * 1.4 + leg * 10, 0)], 46, 34)
        q.fill(T(lg), '#2a2a2a')
        q.outline(T(lg), w=T.w(2.0))
    torso = catmull([(-60, -560), (60, -560), (66, -420), (58, -320), (-58, -320), (-66, -420)], closed=True, n=5)
    q.fill(T(torso), '#9a9a9a')
    q.shade(T(catmull([(10, -560), (60, -560), (66, -420), (58, -320), (10, -320)], closed=True, n=4)), '#333333', opacity=0.5)
    q.outline(T(torso), w=T.w(2.2))
    for sx in (-1, 1):
        arm = pp.ribbon([(sx * 62, -540), (sx * 76, -440), (sx * 70 + sx * 10, -330)], 26, 20)
        q.fill(T(arm), '#7a6a60')
        q.outline(T(arm), w=T.w(1.6))
    head = ellipse(0, -620, 40, 48)
    q.fill(T(head), '#151515')
    q.outline(T(head), w=T.w(2.0))
    q.fill(T(ellipse(0, -2, 70, 14)), '#111111', opacity=0.6)


def _cctv_woman(q, x, y, s):
    """Small pale figure in a white saree, facing the camera's direction of travel (behind him)."""
    T = pp.Tx(x, y, s)
    q.fill(T(ellipse(0, -2, 60, 12)), '#111111', opacity=0.5)
    body = catmull([(-44, -520), (44, -520), (56, -300), (70, 0), (-70, 0), (-56, -300)], closed=True, n=6)
    q.fill(T(body), '#e8e8e8')
    q.shade(T(catmull([(10, -520), (44, -520), (56, -300), (70, 0), (20, 0)], closed=True, n=4)), '#555555', opacity=0.4)
    for k in (-30, 0, 30):
        q.line(T([(k * 0.6, -300), (k, -10)]), w=T.w(1.4), alpha=0.7)
    q.outline(T(body), w=T.w(2.0))
    for sx in (-1, 1):
        arm = pp.ribbon([(sx * 46, -500), (sx * 54, -380), (sx * 52, -270)], 18, 14)
        q.fill(T(arm), '#bdbdbd')
        q.outline(T(arm), w=T.w(1.4))
    head = ellipse(0, -580, 34, 42)
    q.fill(T(head), '#a8a8a8')
    q.fill(T(ellipse(0, -606, 30, 18)), '#d0d0d0')
    q.fill(T(ellipse(0, -628, 16, 12)), '#d0d0d0')
    q.fill(T(ellipse(-12, -580, 8, 6)), '#050505')
    q.fill(T(ellipse(12, -580, 8, 6)), '#050505')
    q.outline(T(head), w=T.w(1.8))


def cctv_footage(w=640, h=480, seed=33):
    """Grainy black-and-white night footage of the building entrance: Rohan walks in, she follows."""
    rng = np.random.default_rng(seed)
    q = Painter(w, h, seed=seed, ambient=(0.55, 0.55, 0.55))
    cam = Cam(eye=(0.9, 2.8, 0.7), target=(-0.1, 0.3, 4.2), f=470, cx=w / 2, cy=h / 2)
    Q = sets.quad
    ce = Q(cam, (-2.5, 3, 0.5), (2.5, 3, 0.5), (2.5, 3, 6), (-2.5, 3, 6), 3)
    q.fill(ce, '#3a3a3a')
    fl = Q(cam, (-2.5, 0, 0.5), (2.5, 0, 0.5), (2.5, 0, 6), (-2.5, 0, 6), 3)
    q.fill(fl, '#8a8a8a')
    for i in range(-6, 7):
        sets.edge(q, cam, (i * 0.4, 0, 0.5), (i * 0.4, 0, 6), w=1.0, sketch=0, over=0, alpha=0.6)
    z = 0.6
    while z < 6:
        sets.edge(q, cam, (-2.5, 0, z), (2.5, 0, z), w=1.0, sketch=0, over=0, alpha=0.6)
        z += 0.4
    bw = Q(cam, (-2.5, 0, 6), (2.5, 0, 6), (2.5, 3, 6), (-2.5, 3, 6))
    q.fill(bw, '#6a6a6a')
    lw = Q(cam, (-2.5, 0, 0.5), (-2.5, 0, 6), (-2.5, 3, 6), (-2.5, 3, 0.5), 3)
    q.fill(lw, '#5a5a5a')
    rw = Q(cam, (2.5, 0, 0.5), (2.5, 0, 6), (2.5, 3, 6), (2.5, 3, 0.5), 3)
    q.fill(rw, '#4a4a4a')
    sets.edge(q, cam, (2.5, 0, 0.5), (2.5, 0, 6), w=1.8, sketch=0)
    sets.edge(q, cam, (-2.5, 0, 0.5), (-2.5, 0, 6), w=1.8, sketch=0)
    sets.edge(q, cam, (-2.5, 0, 6), (2.5, 0, 6), w=1.8, sketch=0)
    door = Q(cam, (-0.7, 0, 5.98), (0.7, 0, 5.98), (0.7, 2.3, 5.98), (-0.7, 2.3, 5.98))
    q.fill(door, '#202020')
    for k in range(1, 8):
        x = -0.7 + 1.4 * k / 8
        sets.edge(q, cam, (x, 0.05, 5.95), (x, 2.25, 5.95), w=1.6, sketch=0)
    q.outline(door, w=2.4)
    lamp = Q(cam, (0.9, 2.2, 5.97), (1.15, 2.2, 5.97), (1.15, 2.4, 5.97), (0.9, 2.4, 5.97))
    q.fill(lamp, '#ffffff')
    plant = cam((-1.9, 0, 5.2))
    sc0 = cam.scale_at((-1.9, 0, 5.2))
    q.fill(ellipse(plant[0], plant[1] - 0.3 * sc0, 0.3 * sc0, 0.35 * sc0), '#3a3a3a')
    q.fill(sets.quad(cam, (-2.05, 0, 5.2), (-1.75, 0, 5.2), (-1.8, 0.3, 5.2), (-2.0, 0.3, 5.2)), '#4a4a4a')
    # the two people: he walks to the door, she is right behind him
    for (xx, zz, fn) in ((0.15, 3.3, _cctv_man), (0.05, 2.45, _cctv_woman)):
        fx, fy = cam((xx, 0, zz))
        sc = cam.scale_at((xx, 0, zz)) * 1.75 / 700
        fn(q, fx, fy, sc)
    lx, ly = cam((1.02, 2.3, 5.95))
    q.lamp(lx, ly, 420, (0.8, 0.8, 0.8), k=0.6)
    q.glow(lx, ly, 50, (1, 1, 1), k=0.6)
    img = q.lit()
    g = img @ np.array([0.3, 0.59, 0.11], F)
    g = cv2.GaussianBlur(g, (0, 0), 1.1)
    g = np.clip((g - 0.08) * 1.35, 0, 1)
    g = g + rng.normal(0, 0.06, g.shape).astype(F)
    g = g * (0.9 + 0.1 * (np.arange(h)[:, None] % 3 == 0))
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    g = g * (1 - 0.45 * np.clip(r - 0.6, 0, 1))
    band = (np.abs(yy - h * 0.62) < 10)
    g = np.where(band, g * 1.15 + 0.04, g)
    out = np.stack([g * 0.92, g * 1.0, g * 0.95], -1).astype(F)
    cv2.circle(out, (int(w * 0.92), int(h * 0.08)), 7, (0.95, 0.1, 0.1), -1, cv2.LINE_AA)
    for k in range(5):
        cv2.rectangle(out, (int(w * 0.05 + k * 22), int(h * 0.92)), (int(w * 0.05 + k * 22 + 14), int(h * 0.95)), (0.85, 0.85, 0.85), -1)
    return np.clip(out, 0, 1)


def cctv(seed=11):
    rng = np.random.default_rng(seed)
    p = Painter(W, H, seed=seed, ambient=(0.12, 0.11, 0.12))
    # cabin wall, small window to the night, calendar, hanging bulb
    p.fill(rect(0, 0, W, 1430), '#7d7a62')
    sets.wall_texture(p, rect(0, 0, W, 1430), '#7d7a62', '#3a3828', rng, peel=1)
    p.fill(rect(0, 980, W, 1430), '#4f5f4a')
    sets.wall_texture(p, rect(0, 980, W, 1430), '#4f5f4a', '#252c22', rng)
    p.line([(0, 980), (W, 980)], w=2.4)
    win = rect(640, 300, 1000, 680)
    p.fill(win, '#1d2436')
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
    p.fill(bulb, '#fff3c8')
    p.outline(bulb, w=1.6)
    # lathi in the corner
    p.line([(60, 1440), (150, 700)], w=14, taper=0.1)
    # desk
    desk_top = [(0, 1430), (W, 1250), (W, 1420), (0, 1600)]
    p.fill(rect(0, 1430, W, H), '#4a3524')
    p.fill(desk_top, '#6b4c33')
    p.line([(0, 1430), (W, 1250)], w=3.0)
    p.line([(0, 1600), (W, 1420)], w=2.6)
    for k in range(9):
        y = 1450 + k * 17
        p.line([(0, y), (W, y + rng.uniform(-4, 4))], w=0.9, alpha=0.35, jit=1.5)
    p.shade(rect(0, 1600, W, H), '#140c08', opacity=0.6)
    p.line([(0, 1700), (W, 1700)], w=2.0, alpha=0.7)
    drawer = rect(380, 1730, 700, 1880)
    p.outline(drawer, w=2.2)
    p.fill(rect(500, 1790, 580, 1806), '#8c8a84')
    p.outline(rect(500, 1790, 580, 1806), w=1.4)
    # CRT monitor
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
    screen = [(250, 820), (830, 820), (848, 1210), (232, 1210)]
    foot = cctv_footage(640, 660)
    sh_, sw_ = foot.shape[:2]
    yy, xx = np.mgrid[0:sh_, 0:sw_]
    r = np.sqrt(((xx - sw_ / 2) / (sw_ / 2)) ** 4 + ((yy - sh_ / 2) / (sh_ / 2)) ** 4)
    alpha = np.clip((1.02 - r) * 30, 0, 1).astype(F)
    p.paste(foot, screen, emissive=1.0, alpha=alpha)
    # desk props: register, steel tea glass, keys, torch
    reg = [(60, 1470), (330, 1455), (360, 1560), (80, 1580)]
    p.fill(reg, '#5a2e2a')
    p.outline(reg, w=2.2)
    p.fill([(70, 1564), (352, 1546), (358, 1560), (80, 1580)], '#d8d0bc')
    gl = [(880, 1360), (960, 1360), (952, 1480), (888, 1480)]
    p.fill(gl, '#a0a6ac')
    p.fill([(886, 1412), (954, 1412), (952, 1480), (888, 1480)], '#8a5a2e')
    p.outline(gl, w=2.0)
    p.line(ellipse(920, 1360, 40, 9), w=1.6, closed=True)
    p.line(catmull([(640, 1480), (690, 1470), (720, 1500), (680, 1520), (650, 1510)], n=5), w=2.0)
    for k in range(3):
        kp = [(680 + k * 26, 1505), (720 + k * 26, 1535), (712 + k * 26, 1542), (674 + k * 26, 1514)]
        p.fill(kp, '#8c8a84')
        p.outline(kp, w=1.4)
    torch = [(420, 1510), (600, 1496), (604, 1530), (424, 1542)]
    p.fill(torch, '#2a2c30')
    p.outline(torch, w=2.0)
    # light: warm bulb, the cold glow of the screen
    p.lamp(470, 260, 1500, (0.95, 0.72, 0.4), k=0.75, power=1.5)
    p.glow(470, 260, 160, (1.0, 0.85, 0.5), k=0.7)
    p.emissive(bulb, (1, 0.95, 0.8), 1.6, soft=2)
    cx_, cy_ = np.mean(np.asarray(screen), 0)
    p.lamp(cx_, cy_ + 300, 700, (0.55, 0.65, 0.7), k=0.45, power=1.5)
    p.glow_shape(screen, (0.5, 0.6, 0.65), k=0.18, soft=40)
    p.light_add(win, (0.2, 0.25, 0.4), k=0.3, soft=4)
    p.shadow_hatch(lo=0.08, hi=0.2, sp=6.5, angle=58, alpha=0.32)
    return p.finish(desat=0.18, vignette=0.6, bloom=0.3)


SCENES = {
    'sofa': sofa,              # 01
    'peephole': peephole,      # 04
    'reflection': reflection_scene,  # 07
    'spin': spin,              # 09
    'cctv': cctv,              # 11
    'bedside': bedside,        # 12
}
