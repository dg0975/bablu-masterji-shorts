"""The places outside the chowk (owner, 9 Dec 2026: one location the whole video "achha nhi lgta").
Each function draws its place (and the people in it) on the canvas in world units, with the camera already set,
and returns the colour grade for toon.night as (k, tint, vignette, glows) or None.
World: x about -700..1800, y about 450..1900 (the 16:9 camera sees x -580..1680, y 545..1815 at zoom 0.85)."""
import math

from gn import toon
from gn.toon import mixc

WOMAN1 = toon.Villager(skin='#b07048', kurta='#2a9d8f', lower='#264653', lower_kind='saree', hair='#1a1214', hair_style='bun',
                       scarf='#e9c46a', face='long', eye=0.95)
WOMAN2 = toon.Villager(skin='#c68a5e', kurta='#e76f51', lower='#9b2226', lower_kind='saree', hair='#1a1214', hair_style='bun',
                       scarf='#f4a261', face='round', eye=1.1)


def sky(c, top, bot, y1=800):
    c.vgrad(-200, y1, top, bot)


def hills(c, y, col, k=0):
    pts = [(-900, y + 60)]
    for i in range(14):
        x = -900 + i * 210
        pts.append((x, y - 40 - 50 * ((i * 7 + k) % 3)))
    pts.append((2100, y + 60))
    c.blob(pts, col, 0)


def house(c, x, y, w, h, wall, roof, door='#5a3d25', win='#3d2c22', lit=False, tiled=True):
    c.poly([(x, y - h), (x + w, y - h), (x + w, y), (x, y)], wall, 3)
    c.poly([(x - 0.08 * w, y - h + 6), (x + w / 2, y - h - 0.45 * h), (x + 1.08 * w, y - h + 6)], roof, 3)
    if tiled:
        for k in range(6):
            c.stroke([(x - 0.05 * w + k * w * 0.22, y - h), (x + w / 2 + (k - 2.5) * w * 0.06, y - h - 0.4 * h)], 2, mixc(roof, '#000000', 0.3))
    c.poly([(x + 0.4 * w, y - 0.55 * h), (x + 0.6 * w, y - 0.55 * h), (x + 0.6 * w, y), (x + 0.4 * w, y)], door, 2.5)
    c.poly([(x + 0.1 * w, y - 0.75 * h), (x + 0.28 * w, y - 0.75 * h), (x + 0.28 * w, y - 0.5 * h), (x + 0.1 * w, y - 0.5 * h)],
           '#ffd98a' if lit else win, 2.5)


def birds(c, t, n=4, y0=300, speed=90, col='#3a3a44', span=2600, x0=-700, flee=1.0):
    for k in range(n):
        bx = (speed * flee * t + 260 * k) % span + x0
        by = y0 + 40 * math.sin(t * 0.7 + k) + 35 * k
        fl = 12 * math.sin(t * 9 * flee + k)
        c.stroke([(bx - 20, by - fl), (bx, by), (bx + 20, by - fl)], 4, col)


# ------------------------------------------------------------------ 1. the village lane (noon or sunrise)
def gaon(c, t, morning=False, golu=None):
    if morning:
        sky(c, '#f6a96b', '#ffe7b8', 900)
        rise = min(1.0, max(0.0, t * 0.12))
        c.oval(560, 880 - 120 * rise, 230, 170, '#ffeec2', 0)
        c.oval(560, 880 - 120 * rise, 105, 105, '#ffbd4a', 0)
    else:
        sky(c, '#4fa3e3', '#d6efff', 900)
        c.oval(1450, 420, 110, 110, '#fff1b8', 0)
        c.oval(1450, 420, 70, 70, '#ffd84a', 0)
    for k, (cx, cy, r) in enumerate(((-300, 520, 120), (300, 470, 150), (900, 560, 130), (1500, 600, 110))):
        dx = (12 * t + 50 * k) % 140 - 70
        c.oval(cx + dx, cy, r * 1.3, r * 0.4, '#fff6e6' if morning else '#ffffff', 0)
    hills(c, 900, '#a7b08f' if morning else '#7f9a8c')
    c.poly([(-900, 900), (2100, 900), (2100, 1950), (-900, 1950)], '#b9c86a' if morning else '#9bc15a', 0)
    # the lane runs from the bottom to the chowk far away (the neem tree small on it)
    c.poly([(380, 960), (720, 960), (1500, 1950), (-400, 1950)], '#d8b47a', 0)
    c.stroke([(380, 960), (-400, 1950)], 3, '#b58e58')
    c.stroke([(720, 960), (1500, 1950)], 3, '#b58e58')
    c.tube([(555, 960), (560, 880)], 18, '#7a5536', 2)
    for cx, cy, r in ((560, 830, 70), (515, 855, 45), (605, 855, 48)):
        c.oval(cx, cy, r, r * 0.8, '#3f8f3a', 2.5, '#1f4a22')
    # houses down both sides, bigger as they come closer
    lit = morning
    for k, (x, y, w, h) in enumerate(((-120, 1060, 200, 120), (-480, 1240, 320, 200), (60, 1010, 150, 90))):
        house(c, x, y, w, h, ['#d9925b', '#c98f5b', '#e0b07a'][k], ['#a8462e', '#b5533a', '#8a3a2a'][k], lit=lit)
    for k, (x, y, w, h) in enumerate(((800, 1010, 150, 90), (960, 1080, 220, 130), (1300, 1260, 340, 210))):
        house(c, x, y, w, h, ['#e0b07a', '#d9a066', '#c98f5b'][k], ['#c99b3d', '#a8462e', '#b5533a'][k], lit=lit)
    # chimney smoke in the morning, laundry on a line, a bullock cart, a hand pump, hens
    if morning:
        for k in range(5):
            u = (t * 0.3 + k * 0.2) % 1.0
            c.oval(-330 + 40 * u, 1040 - 260 * u, 20 + 30 * u, 16 + 22 * u, mixc('#e8e8e8', '#ffffff', u), 0)
    c.stroke([(-560, 1360), (-160, 1330)], 2.5, '#5a3d25')
    for k, col in enumerate(('#e63946', '#f1c40f', '#2a9d8f', '#ffffff')):
        x = -520 + k * 95
        y = 1356 - k * 7
        sw = 8 * math.sin(t * 2.2 + k)
        c.poly([(x, y), (x + 70, y - 3), (x + 66 + sw, y + 80), (x + 4 + sw, y + 84)], col, 2)
    c.poly([(1150, 1560), (1500, 1560), (1480, 1610), (1170, 1610)], '#a8743f', 3)
    for x in (1210, 1440):
        c.oval(x, 1640, 50, 50, '#6b4a2e', 4, '#3d2a18')
        c.oval(x, 1640, 10, 10, '#3d2a18', 0)
    c.tube([(1150, 1585), (1010, 1620)], 10, '#7a5536', 2.5)
    for k in range(3):                                # hens pecking
        x = 60 + 120 * k + 20 * math.sin(t * 0.8 + k)
        y = 1720 + 20 * k
        peck = 8 * max(0.0, math.sin(t * 4 + k * 2))
        c.oval(x, y, 34, 24, ['#ffffff', '#c97a3a', '#e8e1c8'][k], 2.5)
        c.oval(x + 30, y - 22 + peck, 14, 13, ['#ffffff', '#c97a3a', '#e8e1c8'][k], 2.5)
        c.poly([(x + 42, y - 22 + peck), (x + 56, y - 18 + peck), (x + 42, y - 14 + peck)], '#f4a32a', 1.5)
        c.oval(x + 28, y - 36 + peck, 6, 6, '#e63946', 0)
    if morning:                                       # the rooster on the wall
        c.poly([(980, 1400), (1300, 1400), (1300, 1440), (980, 1440)], '#c98f5b', 3)
        crow = max(0.0, math.sin(t * 1.6)) > 0.7
        x, y = 1120, 1360
        c.blob([(x - 60, y), (x - 90, y - 70), (x - 40, y - 40), (x, y - 50), (x + 30, y - 20), (x + 10, y + 30), (x - 40, y + 30)], '#b5533a', 3, n=4)
        c.oval(x + 30, y - 60, 22, 22, '#d9822b', 2.5)
        c.oval(x + 30, y - 86, 12, 10, '#e63946', 0)
        c.poly([(x + 48, y - 62), (x + 72, y - 58 - (10 if crow else 0)), (x + 48, y - 52)], '#f4a32a', 1.5)
        c.oval(x + 36, y - 64, 4, 4, '#111111', 0)
        for k in range(3):
            c.stroke([(x - 70 - 10 * k, y - 20), (x - 110 - 14 * k, y - 80 - 20 * k)], 6, ['#2a6f4f', '#1f4a8a', '#b5533a'][k])
    if golu is not None:                              # Golu running down the lane
        golu()
    return (0.12, (1.0, 0.9, 0.78), 0.25, []) if morning else None


# ------------------------------------------------------------------ 2. Seth's room at night
def dream(c, t, seth, T, L):
    c.vgrad(-200, 1950, '#20294a', '#141a30')
    c.poly([(-900, 1500), (2100, 1500), (2100, 1950), (-900, 1950)], '#3a2e2a', 0)
    for k in range(-4, 12):                           # floor boards
        c.stroke([(-900, 1500 + 30 * (k % 3)), (2100, 1500 + 30 * (k % 3))], 1.5, '#2c221f')
    # window with the moon, a shelf with the lantern, the open money trunk
    c.poly([(1150, 700), (1500, 700), (1500, 1050), (1150, 1050)], '#0e1430', 4, '#6b4a2e')
    c.oval(1390, 800, 48, 48, '#eef1f7', 0)
    c.stroke([(1325, 700), (1325, 1050)], 6, '#6b4a2e')
    c.stroke([(1150, 875), (1500, 875)], 6, '#6b4a2e')
    c.poly([(930, 1450), (1060, 1450), (1060, 1620), (930, 1620)], '#6b4a2e', 2.5)      # a stool with the lantern
    lx, ly = 995, 1360
    c.poly([(lx - 30, ly - 50), (lx + 30, ly - 50), (lx + 24, ly + 70), (lx - 24, ly + 70)], '#ffe7a0', 3)
    c.blob([(lx - 6, ly + 30), (lx, ly - 2 - 6 * math.sin(t * 17)), (lx + 6, ly + 30)], '#f28a24', 0, n=4)
    c.poly([(-40, 1480), (300, 1480), (300, 1340), (-40, 1340)], '#5a3d25', 3)
    c.poly([(-50, 1340), (310, 1340), (300, 1240), (-40, 1240)], '#6b4a2e', 3)
    for k in range(12):
        c.oval(20 + (k * 47) % 260, 1330 - 8 * (k % 3), 18, 7, '#e8c24a', 2, '#a07a10')
    # the charpai he sits on
    st = seth
    info = st()                                       # Seth, eyes shut, counting, sitting on his charpai
    c.poly([(330, 1500), (930, 1500), (950, 1560), (310, 1560)], '#c99a5e', 3)
    for k in range(15):
        c.stroke([(340 + k * 40, 1506), (356 + k * 40, 1554)], 2, '#7a5530')
    c.poly([(310, 1560), (950, 1560), (950, 1640), (310, 1640)], '#8a5a2e', 3)
    for x in (322, 938):
        c.tube([(x, 1640), (x, 1760)], 18, '#6b4a2e', 2.5)
    for k in range(4):                                # coins on the charpai
        c.oval(500 + 70 * k, 1520, 18, 7, '#e8c24a', 2, '#a07a10')
    awake = t >= L(4)['start'] + L(4)['dur'] - 1.4
    if not awake:                                     # Zzz floating up
        for k in range(3):
            u = (t * 0.45 + k / 3) % 1.0
            x, y = 800 + 80 * u, 900 - 260 * u
            s = 0.6 + 0.6 * u
            c.stroke([(x - 18 * s, y - 18 * s), (x + 18 * s, y - 18 * s), (x - 18 * s, y + 18 * s), (x + 18 * s, y + 18 * s)], 5 * s,
                     mixc('#ffffff', '#20294a', u))
    return (0.85, (0.32, 0.36, 0.62), 0.7, [('lantern', lx, ly, 1000, (1.0, 0.82, 0.5), 1.0), ('lantern', lx, ly, 170, (1.0, 0.95, 0.8), 0.8),
                                            ('face', 640, 900, 520, (1.0, 0.85, 0.6), 0.5), ('coins', 130, 1300, 380, (1.0, 0.85, 0.4), 0.45)])


# ------------------------------------------------------------------ 3. two women gossiping at the well
def kuan(c, t, mouthfn, blink):
    sky(c, '#5aa9e6', '#dff2ff', 950)
    hills(c, 950, '#86a090', 1)
    c.poly([(-900, 950), (2100, 950), (2100, 1950), (-900, 1950)], '#a6c86a', 0)
    c.poly([(-900, 1420), (2100, 1420), (2100, 1950), (-900, 1950)], '#d6b27a', 0)
    # a big peepal behind
    c.tube([(1250, 1430), (1240, 980)], 60, '#6b4a2e', 3)
    for k, (cx, cy, r) in enumerate(((1240, 800, 260), (1040, 900, 170), (1450, 900, 180), (1240, 650, 170))):
        d = 4 * math.sin(t * 1.3 + k)
        c.oval(cx + d, cy, r, r * 0.8, '#4f9a42' if k % 2 else '#3f8a38', 3, '#1f4a22')
    house(c, -560, 1420, 360, 260, '#d9a066', '#a8462e')
    # the well: brick ring, posts, pulley, rope and a bucket going up and down
    wx, wy = 520, 1560
    c.oval(wx, wy - 150, 190, 46, '#3d2c22', 4, '#5a3d25')
    c.poly([(wx - 190, wy - 150), (wx + 190, wy - 150), (wx + 190, wy), (wx - 190, wy)], '#b5533a', 4, '#6b2a18')
    c.oval(wx, wy, 190, 46, '#b5533a', 4, '#6b2a18')
    for row in range(3):
        for k in range(7):
            x = wx - 170 + k * 56 + (28 if row % 2 else 0)
            c.stroke([(x, wy - 140 + row * 45), (x, wy - 100 + row * 45)], 2, '#7a2f1e')
        c.stroke([(wx - 190, wy - 100 + row * 45), (wx + 190, wy - 100 + row * 45)], 2, '#7a2f1e')
    for x in (wx - 160, wx + 160):
        c.tube([(x, wy - 150), (x, wy - 470)], 18, '#6b4a2e', 2.5)
    c.tube([(wx - 175, wy - 460), (wx + 175, wy - 460)], 16, '#6b4a2e', 2.5)
    c.oval(wx, wy - 460, 28, 28, '#8a8f96', 3)
    by = wy - 300 + 90 * math.sin(t * 0.8)
    c.stroke([(wx, wy - 460), (wx, by)], 3, '#d9c39a')
    c.poly([(wx - 30, by), (wx + 30, by), (wx + 24, by + 50), (wx - 24, by + 50)], '#8a8f96', 3)
    # the two women, pots on their hips, chatting and laughing
    for who, x, ph, pot in ((WOMAN1, 150, 0.0, '#b5653a'), (WOMAN2, 900, 1.7, '#c9a24a')):
        m = mouthfn(t, ph)
        k = math.sin(2 * math.pi * 1.3 * t + ph)
        laugh = math.sin(t * 0.9 + ph) > 0.6
        P = dict(la1=30, la2=-100, ra1=40 + 30 * m, ra2=50 + 30 * k, brow=0.5 if not laugh else -0.3, smile=1.0 if laugh else 0.5,
                 look=0.8 if x < wx else -0.8, head=4 * k, bob=6 * abs(k) if laugh else 3 * m, mouth=m, blink=blink(t, ph))
        info = who.draw(c, x, 1760, 0.92, t=t, **P)
        hx, hy = info['hand_l']
        c.oval(hx - 10, hy - 20, 52, 46, pot, 3)
        c.oval(hx - 10, hy - 62, 22, 8, mixc(pot, '#000000', 0.3), 2)
    return None


# ------------------------------------------------------------------ 4. the burning field path at noon
def field(c, t, bhola_draw):
    sky(c, '#ffe9a8', '#fff8e0', 950)
    for k in range(12):                               # the sun, too bright
        a = k * math.pi / 6 + t * 0.4
        c.stroke([(560 + 150 * math.cos(a), 470 + 150 * math.sin(a)), (560 + 230 * math.cos(a), 470 + 230 * math.sin(a))], 12, '#ffcf3a')
    c.oval(560, 470, 120, 120, '#ffe066', 0)
    c.oval(560, 470, 90, 90, '#fff3b0', 0)
    hills(c, 950, '#c7b47a', 2)
    c.poly([(-900, 950), (2100, 950), (2100, 1950), (-900, 1950)], '#d9c27a', 0)
    for k in range(40):                               # cracks in the dry earth
        x = -600 + (k * 173) % 2300
        y = 1100 + (k * 97) % 800
        c.stroke([(x, y), (x + 30, y + 12), (x + 22, y + 40), (x + 50, y + 52)], 2, '#a88a48')
    c.poly([(520, 960), (600, 960), (1100, 1950), (0, 1950)], '#e8cf8f', 0)
    # the neem tree far away, where he is going
    c.tube([(1500, 990), (1505, 920)], 14, '#7a5536', 2)
    c.oval(1505, 880, 70, 54, '#3f8f3a', 2.5, '#1f4a22')
    for k in range(6):                                # heat shimmer
        y = 1000 + k * 60
        x0 = -500 + (t * 80 + k * 300) % 400
        c.stroke([(x0 + j * 60, y + 8 * math.sin(t * 6 + j + k)) for j in range(30)], 2, '#fff6d6')
    # a fence post with crows
    c.tube([(-300, 1500), (-300, 1300)], 18, '#7a5536', 2.5)
    c.tube([(-460, 1360), (-140, 1360)], 10, '#7a5536', 2)
    for k, x in enumerate((-400, -220)):
        hop = 10 * max(0.0, math.sin(t * 3 + k * 2))
        c.oval(x, 1330 - hop, 30, 22, '#1f1f26', 2)
        c.oval(x + 26, 1314 - hop, 14, 13, '#1f1f26', 2)
        c.poly([(x + 38, 1312 - hop), (x + 58, 1316 - hop), (x + 38, 1320 - hop)], '#555555', 1)
    bhola_draw()
    return (0.0, (1, 1, 1), 0.2, [])


# ------------------------------------------------------------------ 5. the storm rolling over the fields
def stormfield(c, t, t0):
    u = min(1.0, max(0.0, (t - t0) / 3.5))
    c.vgrad(-200, 1000, mixc('#e8a46b', '#2c3346', u), mixc('#ffd9a8', '#5a6378', u))
    for k in range(6):                                # black clouds rolling in from the left
        x = -1400 + 1500 * u + k * 380
        y = 380 + 90 * math.sin(k * 1.7) + 15 * math.sin(t * 1.5 + k)
        r = 260 + 40 * (k % 3)
        c.oval(x, y, r * 1.4, r * 0.6, '#262b38', 0)
        c.oval(x + r * 0.5, y - r * 0.3, r * 0.8, r * 0.5, '#323848', 0)
    hills(c, 1000, mixc('#7f9a8c', '#3c4656', u), 1)
    c.poly([(-900, 1000), (2100, 1000), (2100, 1950), (-900, 1950)], mixc('#9bc15a', '#4f5f3e', u), 0)
    wind = 0.3 + 0.9 * u
    for row in range(5):                              # the crops bending in waves
        y = 1080 + row * 170
        for k in range(40):
            x = -800 + k * 70 + (row % 2) * 35
            bend = wind * (40 + 30 * math.sin(t * 3 - k * 0.4 + row))
            h = 70 + 30 * row
            c.stroke([(x, y), (x + bend * 0.4, y - h * 0.6), (x + bend, y - h)], 3 + row, mixc('#6f9a3a', '#3e5a2a', u))
    # a hut with its cloth flapping, the tree bending
    house(c, 1250, 1250, 300, 200, mixc('#c98f5b', '#6f5238', u), mixc('#a8462e', '#5a2a20', u), tiled=False)
    fl = 30 * math.sin(t * 9)
    c.poly([(1560, 1120), (1720, 1100 + fl), (1700, 1160 + fl), (1560, 1170)], '#e63946', 2)
    c.tube([(-200, 1300), (-190 + 40 * wind, 1000)], 40, '#6b4a2e', 3)
    for k, (dx, dy, r) in enumerate(((0, -60, 150), (-110, 0, 100), (120, 10, 110))):
        c.oval(-190 + 60 * wind + dx + 20 * math.sin(t * 5 + k), 960 + dy, r, r * 0.75, mixc('#3f8f3a', '#2d5136', u), 3, '#1f4a22')
    for k in range(int(10 * u)):                      # dust and leaves flying
        p = (t * 0.7 + k * 0.1) % 1.0
        x = -700 + 2600 * p
        y = 1000 + (k * 131) % 700 + 60 * math.sin(t * 4 + k)
        c.oval(x, y, 60, 20, mixc('#c9a46a', '#6a5a44', u), 0)
        c.oval(x + 80, y - 40, 12, 6, '#4f7d3a', 1, '#1f4a22', rot=t * 6 + k)
    birds(c, t, n=5, y0=620, speed=260, col='#14161c', flee=1.0)
    if t > t0 + 3.0:
        toon.rain(c, t, n=int(220 * min(1.0, (t - t0 - 3.0) / 1.0)), seed=5, wind=0.5, length=80, color='#c9d6e8',
                  box=(-900, 200, 2100, 1950))
    bolt = t0 + 3.2 <= t < t0 + 3.45
    if bolt:
        toon.bolt(c, 700, 300, 650, seed=4, width=9)
    return (0.55 * u, (0.55, 0.6, 0.8), 0.5, [])
