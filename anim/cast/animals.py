"""Animal characters for the Mon-Fri "Bedtime Kahani" moral stories (MORAL_RUN.md), in the flat cartoon look of
anim/gn/toon.py: solid colours, clean dark outlines, big friendly eyes. Made 14 Dec 2026 for Panchatantra's
"Bandar aur Magarmachh"; reuse them unchanged in later stories and add new animals here (and to README.md).

    from cast import animals as an
    an.monkey(c, x, y, s=0.9, t=t, mood='happy', mouth=m, flip=False, pose='sit')
    an.croc(c, x, y, s=1.0, t=t, mouth=m, lady=False, legs=False)

Every function draws the animal facing right (flip=True: left), notes itself for anim/tools/film_check.py like a
Villager does (so the talk and distance rules count it), and returns where its face, hands and back are.
Sizes: s=1 monkey sitting is about 430 units tall; s=1 crocodile is about 1100 units long and 230 tall.
"""
import math

from gn.toon import mixc, INK

FUR, FUR_SH, FACE = '#8b5a33', '#6c4325', '#f2d3a4'
CROC, CROC_SH, CROC_BELLY = '#4f9a48', '#3b7a37', '#cfe39a'
LADY, LADY_SH, LADY_BELLY = '#5fae8a', '#468a6c', '#dcefc4'
EYE_INK = '#1d1b24'


def _note(c, x, s, facing, mouth):
    c.stats['people'] += 1
    c.stats['size'] = max(c.stats['size'], s * c.z)
    c.stats['cast'].append([round(x, 1), round(s, 3), round(facing, 3), round(mouth, 2)])


def _rot(p, o, a):
    ca, sa = math.cos(a), math.sin(a)
    dx, dy = p[0] - o[0], p[1] - o[1]
    return (o[0] + dx * ca - dy * sa, o[1] + dx * sa + dy * ca)


# ============================================================================ the monkey
def monkey(c, x, y, s=0.9, t=0.0, flip=False, mood='happy', mouth=0.0, blink=0.0, look=0.0, pose='sit', arm=0.0,
           wave=0.0, hold=None, bob=None, lean=0.0, jump=0.0, tail=1.0):
    """Chintu the monkey. (x, y) is where he sits (pose 'sit') or stands (pose 'stand'); s his size.
    mood: 'happy', 'laugh' (eyes shut, big grin), 'shock' (eyes huge), 'sly' (half lids, smirk), 'calm'.
    mouth 0..1 opens it (from the voice). arm 0..1 swings his front arm up (a throw or a point); wave 0..1 waves the
    other arm. hold='jamun' puts a jamun in his front hand. jump 0..1 stretches him into a leap (legs out, arms up).
    lean tilts him (degrees). Returns dict(face, hand, top)."""
    f = -1.0 if flip else 1.0
    _note(c, x, s, 0.6 * f, mouth)
    bb = 6 * math.sin(2 * math.pi * t / 1.7) if bob is None else bob
    stretch = 1 + 0.25 * jump
    la = math.radians(lean * f)

    def P(px, py):
        q = (px, py * stretch)
        q = _rot(q, (0, 0), la)
        return (x + f * q[0] * s, y + (q[1] - (0 if pose == 'sit' else 0)) * s + (bb * s if py < -60 else 0))

    M = lambda pts: [P(*p) for p in pts]
    # tail: a long curl behind him, swaying
    sw = 18 * math.sin(2 * math.pi * t / 2.3) * tail
    c.stroke(M([(-60, -40), (-150, -30), (-215, -90 + sw * 0.3), (-210, -190 + sw), (-165, -225 + sw), (-130, -200 + sw)]), 20 * s,
             INK, n=8)
    c.stroke(M([(-60, -40), (-150, -30), (-215, -90 + sw * 0.3), (-210, -190 + sw), (-165, -225 + sw), (-130, -200 + sw)]), 13 * s,
             FUR, n=8)
    # legs
    if pose == 'sit':
        for sg, col in ((-1, FUR_SH), (1, FUR)):
            hip = (sg * 38 + 10, -40)
            knee = (sg * 30 + 75 + 30 * jump, -78 + 60 * jump)
            foot = (sg * 22 + 92 + 50 * jump, -4 + 40 * jump)
            c.tube(M([hip, knee, foot]), 34 * s, col, 3)
            c.oval(*P(foot[0] + 14, foot[1] + 2), 30 * s, 15 * s, FACE, 3)
    else:
        for sg, col in ((-1, FUR_SH), (1, FUR)):
            ph = math.sin(2 * math.pi * t * 1.1 + (0 if sg < 0 else math.pi)) * 6
            c.tube(M([(sg * 30, -110), (sg * 36 + 8, -55), (sg * 30 + ph, -6)]), 32 * s, col, 3)
            c.oval(*P(sg * 30 + ph + 14, -4), 30 * s, 14 * s, FACE, 3)
    # body
    body = [(-70, -30), (-80, -120), (-62, -200), (-20, -238), (30, -236), (66, -196), (76, -110), (62, -34), (0, -18)]
    c.blob(M(body), FUR, 3.5, n=6)
    c.blob(M([(-30, -60), (-40, -130), (-10, -190), (30, -186), (44, -120), (30, -56)]), FACE, 0, n=6)
    # back arm (waves)
    w_ = math.radians(-30 - 110 * wave + 25 * wave * math.sin(t * 12))
    sh_b = (-46, -196)
    el_b = (sh_b[0] - 40 * math.cos(w_ * 0.5), sh_b[1] + 70 + 40 * math.sin(w_ * 0.5) - 90 * wave)
    hd_b = (el_b[0] - 10 - 20 * wave, el_b[1] + 60 - 150 * wave)
    c.tube(M([sh_b, el_b, hd_b]), 26 * s, FUR_SH, 3)
    c.oval(*P(*hd_b), 18 * s, 16 * s, FACE, 3)
    # head
    hx, hy = 8, -318
    fx = 10 + 8 * look
    for sg in (-1, 1):                                # ears
        c.oval(*P(hx + sg * 96, hy - 4), 36 * s, 38 * s, FUR, 3.5)
        c.oval(*P(hx + sg * 96, hy - 4), 20 * s, 23 * s, FACE, 0)
    c.oval(*P(hx, hy), 98 * s, 92 * s, FUR, 3.5)
    c.stroke(M([(hx - 30, hy - 88), (hx - 8, hy - 118), (hx + 2, hy - 96), (hx + 22, hy - 120), (hx + 30, hy - 88)]), 6, FUR_SH)
    mask = [(hx + fx - 78, hy - 22), (hx + fx - 60, hy - 58), (hx + fx - 22, hy - 62), (hx + fx, hy - 44), (hx + fx + 22, hy - 62),
            (hx + fx + 60, hy - 58), (hx + fx + 78, hy - 22), (hx + fx + 66, hy + 40), (hx + fx + 30, hy + 74), (hx + fx - 30, hy + 74),
            (hx + fx - 66, hy + 40)]
    c.blob(M(mask), FACE, 3, n=6)
    # eyes
    ey = hy - 18
    for sg in (-1, 1):
        ex = hx + fx + sg * 34
        if mood == 'laugh':
            c.stroke(M([(ex - 18, ey + 6), (ex, ey - 12), (ex + 18, ey + 6)]), 7, EYE_INK)
            continue
        rx, ry = {'shock': (24, 30), 'sly': (20, 10), 'calm': (19, 21)}.get(mood, (20, 23))
        ry *= (1 - 0.9 * blink)
        c.oval(*P(ex, ey), rx * s, max(1.5, ry * s), '#ffffff', 3)
        if ry > 4:
            pr = (9 if mood == 'shock' else 12) * s
            c.oval(*P(ex + 6 + 6 * look, ey + 2), pr, min(pr, ry * s * 0.85), EYE_INK, 0)
            c.oval(*P(ex + 9 + 6 * look, ey - 3), 3.5 * s, 3.5 * s, '#ffffff', 0)
        lift_, arch = {'shock': (16, 10), 'sly': (-6, -2), 'calm': (2, 5), 'laugh': (6, 8)}.get(mood, (6, 8))
        inner = 4 if mood == 'sly' else 0             # sly: the inner end a little lower
        c.stroke(M([(ex - sg * 18, ey - 36 - lift_ + (inner if sg > 0 else 0)), (ex, ey - 36 - lift_ - arch),
                    (ex + sg * 18, ey - 36 - lift_ + (inner if sg < 0 else 0))]), 6, FUR_SH)
    # nose and mouth
    c.oval(*P(hx + fx + 4, hy + 18), 13 * s, 8 * s, '#5a3a2a', 0)
    m = max(0.0, min(1.0, mouth))
    my = hy + 48
    if mood in ('happy', 'laugh', 'sly') and m < 0.2:
        pts = [(hx + fx - 34, my - 6), (hx + fx, my + 14), (hx + fx + 34, my - 6)] if mood != 'sly' else \
              [(hx + fx - 22, my + 2), (hx + fx + 8, my + 8), (hx + fx + 36, my - 10)]
        c.stroke(M(pts), 6, EYE_INK)
    else:
        w_m = (30 if mood in ('happy', 'laugh') else 20 if mood == 'shock' else 24) * s
        h_m = (7 + 26 * m + (14 if mood == 'shock' else 0)) * s
        c.oval(*P(hx + fx + 2, my + 2), w_m, h_m, '#6b2230', 3)
        if h_m > 14 * s:
            c.oval(*P(hx + fx + 2, my + 2 + h_m / s * 0.5), w_m * 0.55, h_m * 0.32, '#e0707e', 0)
    c.oval(*P(hx + fx - 52, hy + 30), 13 * s, 8 * s, '#f0a99a', 0)
    c.oval(*P(hx + fx + 56, hy + 30), 13 * s, 8 * s, '#f0a99a', 0)
    # front arm (throws, points)
    a = math.radians(-20 - 140 * arm)
    sh = (52, -196)
    el = (sh[0] + 58 * math.cos(a * 0.55 + 0.9), sh[1] + 64 * math.sin(a * 0.55 + 0.9))
    hd = (el[0] + 62 * math.cos(a), el[1] + 62 * math.sin(a) - 20 * jump)
    c.tube(M([sh, el, hd]), 26 * s, FUR, 3)
    c.oval(*P(*hd), 18 * s, 16 * s, FACE, 3)
    if hold == 'jamun':
        c.oval(*P(hd[0] + 6, hd[1] - 18), 16 * s, 19 * s, '#3c1f4f', 3)
        c.oval(*P(hd[0] + 1, hd[1] - 24), 4 * s, 5 * s, '#8a6fa8', 0)
    return dict(face=P(hx + fx, hy), hand=P(*hd), top=P(hx, hy - 100), mouth=P(hx + fx, my))


# ============================================================================ the crocodile
def croc(c, x, y, s=1.0, t=0.0, flip=False, mouth=0.0, blink=0.0, mood='happy', lady=False, legs=False, swim=0.0,
         look=0.0, raise_head=0.0, gulp=0.0, colors=None):
    """Magru the crocodile (lady=True: his wife, lighter green, long lashes, a pink flower and a bead necklace).
    (x, y) is the middle of his belly line; s his size (s=1 about 1100 units long). He faces right (flip: left).
    mouth 0..1 opens the long jaw (from the voice); mood 'happy', 'greedy' (half lids, licking), 'nervous'
    (brows up, a sweat drop), 'shock', 'dumb' (eyes crossed a little). look -1..1 moves his eyes (-1: back over his
    shoulder, at someone riding on him or behind him). swim 0..1 waves the tail (in water); legs=True
    draws four stubby legs (on land). raise_head 0..1 lifts his head. gulp 0..1 puffs his throat (a nervous swallow).
    colors=(body, shade, belly) recolours him (e.g. a purple 'jamuni' crocodile in a daydream).
    Returns dict(face, back, snout)."""
    f = -1.0 if flip else 1.0
    # noted at his head (that is where he talks from); look < -0.5 means he looks back over his shoulder
    _note(c, x + f * 330 * s, s * 0.9, 0.6 * f * (-1.0 if look < -0.5 else 1.0), mouth)
    col, sh, belly = colors or ((LADY, LADY_SH, LADY_BELLY) if lady else (CROC, CROC_SH, CROC_BELLY))
    bob = 4 * math.sin(2 * math.pi * t / 2.1)

    def P(px, py):
        return (x + f * px * s, y + (py + (bob if py < -40 else 0)) * s)

    M = lambda pts: [P(*p) for p in pts]
    wv = lambda k: (22 * swim + 6) * math.sin(2 * math.pi * t * (0.9 + 0.6 * swim) - k)
    # legs (behind the body for the far side)
    if legs:
        for lx, k in ((-220, 0.5), (180, 0.0)):
            c.blob(M([(lx - 34, -60), (lx + 24, -64), (lx + 34, -6), (lx + 52, 6), (lx - 30, 6)]), sh, 3, n=4)
    # tail
    tail = [(-260, -60), (-420, -50 + wv(0.5) * 0.5), (-560, -30 + wv(1.2)), (-640, -14 + wv(1.8) * 1.2)]
    tb = [(-260, -120), (-420, -86 + wv(0.5) * 0.5), (-560, -52 + wv(1.2)), (-650, -18 + wv(1.8) * 1.2),
          (-560, -12 + wv(1.2)), (-420, -16 + wv(0.5) * 0.5), (-260, -10)]
    c.blob(M(tb), col, 3.5, n=5)
    for k, (px, py) in enumerate(tail[1:], 1):        # scutes on the tail
        c.poly(M([(px - 18, py - 34 + 10 * k), (px, py - 62 + 14 * k), (px + 18, py - 34 + 10 * k)]), sh, 2.5)
    # body
    body = [(-280, -124), (-120, -178), (60, -190), (200, -170), (280, -146), (290, -60), (200, -8), (0, 0), (-200, -6), (-290, -40)]
    c.blob(M(body), col, 3.5, n=6)
    c.blob(M([(-240, -30), (-60, -22), (140, -28), (260, -56), (230, -16), (40, -6), (-200, -10)]), belly, 0, n=5)
    for k in range(7):                                # back scutes
        px = -230 + k * 72
        py = -170 - 16 * math.sin((k + 1) / 8 * math.pi)
        c.poly(M([(px - 20, py + 18), (px, py - 18), (px + 20, py + 18)]), sh, 2.5)
    for k in range(4):                                # scale marks
        c.stroke(M([(-180 + k * 110, -130), (-160 + k * 110, -100)]), 3, sh)
    # near legs
    if legs:
        for lx in (-180, 220):
            c.blob(M([(lx - 34, -56), (lx + 28, -60), (lx + 36, -4), (lx + 60, 8), (lx - 30, 8)]), col, 3, n=4)
            for k in range(3):
                c.oval(*P(lx + 24 + k * 16, 8), 9 * s, 6 * s, belly, 2)
    if lady:                                          # a bead necklace
        for k in range(9):
            a = k / 8
            c.oval(*P(250 + 40 * a, -150 + 120 * math.sin(a * math.pi) * 0.9), 10 * s, 10 * s, ['#f4c542', '#e8607a', '#ffffff'][k % 3], 2)
    # head: the hinge is behind the eyes; the upper jaw opens up, the lower jaw drops a little
    hy = -150 - 60 * raise_head
    hinge = (300, hy + 40)
    op = math.radians(-30 * max(0.0, min(1.0, mouth)) - (8 if mood == 'shock' else 0))
    lo = math.radians(10 * max(0.0, min(1.0, mouth)))
    U = lambda px, py: P(*_rot((px, py), hinge, op))
    D = lambda px, py: P(*_rot((px, py), hinge, lo))
    # inside of the mouth (behind the jaws)
    if mouth > 0.05:
        c.poly([U(300, hy + 40), U(500, hy + 50), U(625, hy + 50), D(625, hy + 60), D(500, hy + 56), D(300, hy + 46)], '#a3324a', 0)
        c.poly([D(360, hy + 52), D(600, hy + 60), D(600, hy + 64), D(360, hy + 58)], '#e06b82', 0)
    # lower jaw
    gl = 24 * gulp
    c.blob([D(270, hy + 30), D(460, hy + 56), D(640, hy + 62), D(650, hy + 78), D(480, hy + 96 + gl * 0.3), D(300, hy + 96 + gl),
            D(250, hy + 70)], col, 3.5, n=5)
    for k in range(6):                                # lower teeth
        tx = 360 + k * 46
        c.poly([D(tx, hy + 58), D(tx + 10, hy + 42), D(tx + 20, hy + 58)], '#ffffff', 2)
    # upper jaw and skull
    sk = [(240, hy - 20), (300, hy - 70), (380, hy - 64), (520, hy - 30), (640, hy - 6), (668, hy + 22), (650, hy + 50), (480, hy + 52),
          (300, hy + 44), (240, hy + 30)]
    c.blob([U(*p) for p in sk], col, 3.5, n=5)
    for k in range(6):                                # upper teeth
        tx = 360 + k * 46
        c.poly([U(tx, hy + 48), U(tx + 10, hy + 64), U(tx + 20, hy + 48)], '#ffffff', 2)
    c.oval(*U(636, hy - 2), 9 * s, 6 * s, mixc(col, INK, 0.5), 0)          # nostril bump
    c.oval(*U(612, hy - 4), 6 * s, 4 * s, mixc(col, INK, 0.5), 0)
    # eyes on top bumps
    ex0 = 330
    for k, sg in enumerate((-1, 1)):
        ex = ex0 + sg * 26 + 8 * look
        eyy = hy - 70
        c.oval(*U(ex, eyy + 8), 34 * s, 30 * s, col, 3)
        if mood == 'happy' and mouth < 0.15 and blink < 0.5 and not lady and False:
            pass
        rx, ry = {'shock': (25, 30), 'greedy': (22, 12), 'dumb': (21, 23)}.get(mood, (21, 24))
        ry *= (1 - 0.92 * blink)
        c.oval(*U(ex, eyy), rx * s, max(1.5, ry * s), '#fffbe8', 3)
        if ry > 4:
            dx = (6 if sg < 0 else -6) if mood == 'dumb' else 7 + 10 * look
            pr = (8 if mood == 'shock' else 11) * s
            c.oval(*U(ex + dx, eyy + 3), pr, min(pr, ry * s * 0.85), EYE_INK, 0)
            c.oval(*U(ex + dx + 3, eyy - 2), 3.5 * s, 3.5 * s, '#ffffff', 0)
        if mood == 'greedy':                          # heavy lids
            c.stroke([U(ex - 22, eyy - 6), U(ex + 22, eyy - 6)], 5, EYE_INK)
        if lady:                                      # lashes
            for j in range(3):
                c.stroke([U(ex - 10 + j * 10, eyy - ry), U(ex - 14 + j * 12, eyy - ry - 16)], 3, EYE_INK)
        tilt = {'nervous': -10, 'shock': -8, 'greedy': 8}.get(mood, 0)
        c.stroke([U(ex - 18, eyy - 40 - tilt * sg * 0.5), U(ex + 18, eyy - 40 + tilt * sg * 0.5)], 6, mixc(col, INK, 0.55), n=1)
    if lady:                                          # a pink flower behind the eye, pink lips
        fx_, fy_ = U(270, hy - 70)
        for k in range(5):
            a = k * 2 * math.pi / 5 + t * 0.4
            c.oval(fx_ + 16 * s * math.cos(a), fy_ + 16 * s * math.sin(a), 13 * s, 13 * s, '#f08bb4', 2)
        c.oval(fx_, fy_, 9 * s, 9 * s, '#f9d64a', 2)
        c.stroke([U(560, hy + 40), U(650, hy + 30)], 5, '#e8607a')
    if mood == 'nervous':                             # a sweat drop
        dx_, dy_ = U(390, hy - 110)
        c.blob([(dx_, dy_ - 22 * s), (dx_ + 12 * s, dy_), (dx_, dy_ + 12 * s), (dx_ - 12 * s, dy_)], '#bfe6ff', 2, n=4)
    if mood == 'greedy' and mouth < 0.3:              # licking the lips
        tx_, ty_ = D(560, hy + 70)
        c.blob([(tx_ - 20 * s, ty_), (tx_ + 20 * s, ty_), (tx_ + 26 * s, ty_ + 22 * s), (tx_ - 4 * s, ty_ + 28 * s)], '#e8607a', 2.5, n=4)
    return dict(face=U(ex0, hy - 70), back=P(-20, -190), snout=U(650, hy + 20))
