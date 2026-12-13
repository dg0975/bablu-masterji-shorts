"""The places of 'Flat 404 ki mehmaan: Poori Kahani', drawn for 16:9 (1920x1080).

The sets of the three Shorts (anim/stories/flat-404-p1..p3) were drawn for a 1080x1920 world. Here every set is the
same place, widened: the sky, streets, walls and floors run from about x -1100 to 2200 and new things stand on both
sides (more houses across the street, a second lamp, a notice board, a bicycle and bins inside the wall, the
neighbouring blocks beside the building, more scaffolding at the site...), so a wide 16:9 shot is full.
New places for the film: the gate at dusk, the cat on the wall, the courtyard by day, the roof by day with the water
tank and the old 404 plate, Kaka's room at night.
"""
import math

import cv2
import numpy as np

from gn import toon
from gn.toon import mixc, SS
from gn.rigs import ease, ease_out

L0, R0 = -1300, 2400                     # how far the wide sets reach


def scr(c, x, y):
    return ((x - c.cx) * c.z + c.w / 2, (y - c.cy) * c.z + c.h / 2)


def text(c, s, x, y, size, color, thick=2.0, face=cv2.FONT_HERSHEY_DUPLEX):
    sc = size * c.z * SS / 30.0
    px = int(((x - c.cx) * c.z + c.w / 2) * SS)
    py = int(((y - c.cy) * c.z + c.h / 2) * SS)
    cv2.putText(c.im, s, (px, py), face, sc, toon.rgb(color), max(1, int(thick * c.z * SS)), cv2.LINE_AA)


# ================================================================== the gate (seen from inside the society)
GROUND = 1200
SKIES = dict(night=('#0d1530', '#2b3a68'), day=('#7fb4de', '#e9eef0'), dawn=('#5d6aa2', '#f4b98c'), dusk=('#33305e', '#ee8a5a'))


def gate_set(c, t, open_=0.0, power=1.0, mode='night', things=(), lamp_on=1.0, cat=None):
    """Sky, houses and street lamps across the street, the boundary wall with the board, the iron gate (open_ 0..1:
    the right leaf swings in), the guard booth with its tube light, the desk with the register, the neem tree, and on
    the wide sides a notice board, a bicycle, bins, potted plants and a parked scooter. things = draw functions called
    between the gate and the compound floor (someone at the gate). cat(c) draws whatever sits on the wall."""
    day = mode != 'night'
    c.vgrad(0, 1000, *SKIES[mode])
    if mode == 'night':
        c.oval(860, 260, 120, 120, '#3c5088', 0)
        c.oval(860, 260, 62, 62, '#e6ebf6', 0)
    elif mode == 'dawn':
        c.oval(860, 700, 80, 80, '#ffd49a', 0)
    elif mode == 'dusk':
        c.oval(1500, 740, 110, 110, '#ffb070', 0)
        c.oval(1500, 740, 70, 70, '#ffd9a0', 0)
    else:
        c.oval(1400, 240, 70, 70, '#fff3c4', 0)
    ccol = {'night': '#1a2650', 'day': '#f6f8fa', 'dawn': '#f2c6b4', 'dusk': '#c97a78'}[mode]
    for k, (cx, cy, r) in enumerate(((700, 300, 180), (980, 200, 150), (280, 170, 220), (80, 360, 160), (560, 80, 190),
                                    (-500, 220, 220), (1500, 180, 200), (1900, 330, 160), (-900, 380, 180))):
        c.oval(cx + (7 * t + 37 * k) % 60 - 30, cy, r * 1.3, r * 0.34, ccol, 0)
    if mode == 'dusk':                                  # birds going home
        for k in range(5):
            bx = 1700 - (70 * t + 190 * k) % 2600
            by = 420 + 50 * k + 10 * math.sin(t * 3 + k)
            fl = 10 * math.sin(t * 10 + k)
            c.stroke([(bx - 16, by - fl), (bx, by), (bx + 16, by - fl)], 3.5, '#2a2030')
    hc = {'night': '#141c30', 'day': None, 'dawn': None, 'dusk': '#4a3a52'}[mode]
    blocks = ((-1300, -1000, 780), (-1020, -700, 720), (-720, -420, 800), (-440, -40, 760), (-40, 260, 760), (240, 470, 820),
              (460, 720, 740), (700, 980, 800), (960, 1120, 770), (1100, 1400, 730), (1380, 1700, 800), (1680, 2000, 760),
              (1980, 2400, 790))
    dayc = ('#c9a98a', '#d8c7a4', '#b79a86', '#cdb28c', '#bfa486')
    for k, (x0, x1, top) in enumerate(blocks):
        col = hc or dayc[k % 5]
        c.poly([(x0, 1010), (x1, 1010), (x1, top), (x0, top)], col, 0)
        c.poly([(x0 - 10, top), (x1 + 10, top), (x1 + 10, top + 16), (x0 - 10, top + 16)],
               mixc(col, '#000000', 0.25), 0)
        if day:
            for wx in range(x0 + 40, x1 - 40, 90):
                c.poly([(wx, top + 60), (wx + 44, top + 60), (wx + 44, top + 120), (wx, top + 120)],
                       '#e8b86a' if mode == 'dusk' and (wx // 90) % 3 == 0 else '#5d7088', 2)
        elif k in (3, 7, 10):
            c.poly([(x0 + 60, top + 60), (x0 + 110, top + 60), (x0 + 110, top + 110), (x0 + 60, top + 110)], '#e9c46e', 0)
    road = '#2c2f3a' if mode == 'night' else ('#8c8a84' if mode != 'dusk' else '#5a5260')
    c.poly([(L0, 1010), (R0, 1010), (R0, GROUND), (L0, GROUND)], road, 0)
    for k in range(-6, 12):
        c.poly([(80 + k * 190, 1100), (180 + k * 190, 1100), (178 + k * 190, 1108), (82 + k * 190, 1108)], '#6c6c66', 0)
    for lx in (760, -560, 1840):                        # street lamps
        sg = 1 if lx != 1840 else -1
        c.tube([(lx, 1120), (lx, 600), (lx - 30 * sg, 560), (lx - 80 * sg, 556)], 14, '#3a3d46', 3)
        on = lamp_on if mode == 'night' else (0.7 if mode == 'dusk' else 0.0)
        c.oval(lx - 92 * sg, 566, 34, 15, mixc('#9a9a90' if day else '#4a4a44', '#ffd88a', on), 3)
    if mode == 'night':
        for k in range(8):
            fx = (40 * t * (0.6 + 0.15 * k) + 300 * k) % 3600 - 1300
            c.oval(fx, 1040 + 18 * (k % 5), 320, 40, '#44506e', 0)
    elif mode == 'day':
        sx = (260 * t) % 3400 - 1200                    # a scooter goes by on the street
        c.blob([(sx, 1150), (sx + 30, 1100), (sx + 110, 1095), (sx + 140, 1150)], '#c43c3c', 3, n=4)
        for xx in (sx + 20, sx + 125):
            c.oval(xx, 1158, 18, 18, '#202024', 3)
    WALL, WALL_SH, CAPC = '#cdb990', '#a8946c', '#e2d3b0'
    for x0, x1 in ((L0, 360), (880, R0)):
        c.poly([(x0, 900), (x1, 900), (x1, GROUND), (x0, GROUND)], WALL, 3)
        c.poly([(x0, 886), (x1, 886), (x1, 906), (x0, 906)], CAPC, 3)
        c.poly([(x0, 1150), (x1, 1150), (x1, GROUND), (x0, GROUND)], WALL_SH, 0)
    if cat:
        cat(c)
    c.poly([(900, 950), (1072, 950), (1072, 1030), (900, 1030)], '#1f4d7a', 3)
    text(c, 'SHANTI', 918, 984, 24, '#f2ead2', 2)
    text(c, 'VIHAR', 930, 1018, 24, '#f2ead2', 2)
    for x0 in (340, 860):
        c.poly([(x0, 760), (x0 + 56, 760), (x0 + 56, GROUND + 10), (x0, GROUND + 10)], WALL, 3)
        c.poly([(x0 - 10, 744), (x0 + 66, 744), (x0 + 66, 764), (x0 - 10, 764)], CAPC, 3)
        c.oval(x0 + 28, 724, 22, 22, '#9aa2a8', 3)
    IRON = '#2f3a38'
    lw_ = 250.0
    for side in (0, 1):
        hinge = 396 if side == 0 else 860
        k = 1.0 if side == 0 else 1.0 - 0.75 * ease(open_)
        x0, x1 = (hinge, hinge + lw_ * k) if side == 0 else (hinge - lw_ * k, hinge)
        drop = 0 if side == 0 else 60 * ease(open_)
        top = lambda x: 880 + (drop * (1 - (x - x0) / (x1 - x0 + 1e-6)) if side == 1 else 0)
        bot = lambda x: GROUND - 6 + (drop * 1.2 * (1 - (x - x0) / (x1 - x0 + 1e-6)) if side == 1 else 0)
        for q in range(11):
            x = x0 + (x1 - x0) * q / 10
            c.stroke([(x, top(x)), (x, bot(x))], 7, IRON)
            c.oval(x, top(x) - 10, 6, 14, IRON, 0)
        for yy in (0.12, 0.55, 0.92):
            c.stroke([(x0, top(x0) + (bot(x0) - top(x0)) * yy), (x1, top(x1) + (bot(x1) - top(x1)) * yy)], 9, IRON)
    for fn in things:
        fn(c)
    floor = '#8a8072' if day else '#7a7064'
    c.poly([(L0, GROUND), (R0, GROUND), (R0, 2300), (L0, 2300)], floor, 0)
    for k in range(-14, 22):
        c.stroke([(540 + (k * 120 - 540) * 0.55, GROUND), (k * 210 - 600, 2300)], 2.5, '#6e6558')
    for y in (1260, 1350, 1480, 1660, 1900, 2200):
        c.stroke([(L0, y), (R0, y)], 2.5, '#6e6558')
    # the neem inside the wall on the right, and a second smaller tree further on
    for bx, sc in ((990, 1.0), (1700, 0.8)):
        c.poly([(bx - 22 * sc, 1260), (bx + 20 * sc, 1260), (bx + 10 * sc, 700 + 300 * (1 - sc)), (bx - 10 * sc, 700 + 300 * (1 - sc))],
               '#4a3626', 3)
        for k, (cx, cy, r) in enumerate(((0, 560, 160), (-110, 640, 110), (80, 660, 120), (-40, 450, 120))):
            sw = 8 * math.sin(t * 1.3 + k + bx)
            cols = ('#3d7a3a', '#47883f', '#47883f', '#529a48') if day else ('#24452a', '#2b5230', '#2b5230', '#33603a')
            if mode == 'dusk':
                cols = ('#3a5a3a', '#44653f', '#44653f', '#4d7046')
            c.oval(bx + cx * sc + sw, cy + 300 * (1 - sc) + (1 - sc) * (cy - 560), r * sc, r * 0.8 * sc, cols[k], 3)
    # right side: a parked scooter and potted plants
    c.blob([(1260, 1420), (1300, 1330), (1440, 1320), (1490, 1420)], '#2f6fa8', 3, n=4)
    c.tube([(1300, 1340), (1280, 1260)], 10, '#3a3d46', 2.5)
    c.stroke([(1250, 1260), (1310, 1255)], 8, '#2a2a2e')
    for xx in (1290, 1460):
        c.oval(xx, 1430, 34, 34, '#202024', 3)
        c.oval(xx, 1430, 12, 12, '#8a8a90', 0)
    for k, px in enumerate((1980, 2140)):
        c.poly([(px - 50, 1300), (px + 50, 1300), (px + 38, 1390), (px - 38, 1390)], '#9a4f2c', 3)
        for q in range(5):
            c.oval(px - 50 + q * 25, 1270 - 14 * (q % 2) + 4 * math.sin(t * 1.4 + q + k), 26, 40, '#2f5a32', 2.5)
    # left side: the notice board, a bicycle against the wall, two bins
    c.poly([(-620, 960), (-300, 960), (-300, 1150), (-620, 1150)], '#5a3c26', 3)
    c.poly([(-604, 976), (-316, 976), (-316, 1134), (-604, 1134)], '#efe6cf', 2)
    text(c, 'NOTICE', -560, 1020, 26, '#7a2318', 2)
    text(c, 'GATE BAND: 11 PM', -596, 1068, 17, '#2a2a2a', 1.6)
    text(c, 'MAINTENANCE DUE', -596, 1108, 17, '#2a2a2a', 1.6)
    for xx in (-860, -680):
        c.oval(xx, 1330, 62, 62, None, 6, '#2a2a2e')
        c.oval(xx, 1330, 8, 8, '#2a2a2e', 0)
    c.stroke([(-860, 1330), (-780, 1240), (-680, 1330)], 7, '#a83232')
    c.stroke([(-780, 1240), (-800, 1200), (-830, 1200)], 6, '#a83232')
    c.stroke([(-700, 1250), (-690, 1210), (-660, 1205)], 6, '#2a2a2e')
    for k, (bx, col) in enumerate(((-1080, '#2f7a3a'), (-970, '#2f5fa8'))):
        c.poly([(bx - 44, 1240), (bx + 44, 1240), (bx + 38, 1360), (bx - 38, 1360)], col, 3)
        c.poly([(bx - 50, 1226), (bx + 50, 1226), (bx + 50, 1244), (bx - 50, 1244)], mixc(col, '#000000', 0.3), 3)
    # the guard booth on the left: window, the tube light under its roof, the SECURITY board
    bc = '#6d8aa0' if day else '#5b7486'
    c.poly([(-30, 700), (300, 700), (300, 1330), (-30, 1330)], bc, 3)
    c.poly([(220, 700), (300, 700), (300, 1330), (220, 1330)], mixc(bc, '#000000', 0.2), 0)
    c.poly([(-30, 700), (300, 700), (300, 1330), (-30, 1330)], None, 3)
    c.poly([(-50, 660), (330, 660), (330, 708), (-50, 708)], '#3c4b58', 3)
    c.poly([(30, 820), (200, 820), (200, 980), (30, 980)], '#3a4a5c' if day else '#18202c', 3)
    c.stroke([(115, 820), (115, 980)], 3)
    c.poly([(20, 740), (200, 740), (200, 790), (20, 790)], '#d8cfb4', 3)
    text(c, 'SECURITY', 32, 777, 22, '#7a2318', 2)
    c.poly([(80, 714), (290, 714), (290, 732), (80, 732)], mixc('#59606a', '#f4fbff', power), 2.5)
    c.poly([(250, 1340), (640, 1340), (640, 1372), (250, 1372)], '#7a5236', 3)
    for x in (272, 610):
        c.tube([(x, 1372), (x, 1520)], 18, '#5e3e28', 3)
    c.poly([(330, 1318), (520, 1312), (524, 1340), (326, 1342)], '#6b1f1f', 3)
    c.poly([(338, 1306), (512, 1300), (516, 1316), (334, 1320)], '#efe6cf', 2)
    c.stroke([(540, 1332), (600, 1322)], 4, '#1e3a8a')


def tube_glow(c, pw, lamp=1.0):
    g = [(*scr(c, 185, 760), 900 * c.z, (0.78, 0.95, 1.0), 0.75 * pw), (*scr(c, 185, 723), 240 * c.z, (0.9, 1.0, 1.0), 0.5 * pw)]
    for lx in (760, -560):
        g.append((*scr(c, lx - 92, 566), 230 * c.z, (1.0, 0.82, 0.5), 0.8 * lamp))
    g.append((*scr(c, 1840 + 92, 566), 230 * c.z, (1.0, 0.82, 0.5), 0.8 * lamp))
    return g


def cat(c, x, y, s, t, look=0.0, eat=0.0, arch=0.0):
    """A thin grey street cat sitting on the wall: glowing eyes at night, the tail swinging; arch 0..1 = back up
    (startled); eat 0..1 = head down to a bit of paratha."""
    sw = math.sin(t * 2.3)
    body = '#6e6a72'
    dark = '#4a464e'
    c.tube([(x + 70 * s, y - 20 * s), (x + 150 * s, y - 60 * s + 30 * s * sw), (x + 170 * s + 40 * s * sw, y - 170 * s)], 18 * s, body, 3)
    by = y - 70 * s - 50 * s * arch
    c.blob([(x - 70 * s, y), (x - 80 * s, by), (x, by - 40 * s), (x + 80 * s, by), (x + 80 * s, y)], body, 3, n=5)
    for k in (-1, 1):
        c.oval(x + k * 38 * s, y - 4 * s, 20 * s, 12 * s, dark, 2.5)
    hx, hy = x - 60 * s + 40 * s * eat, by - 70 * s + 90 * s * eat
    c.poly([(hx - 50 * s, hy - 20 * s), (hx - 44 * s, hy - 86 * s), (hx - 12 * s, hy - 46 * s)], body, 3)
    c.poly([(hx + 50 * s, hy - 20 * s), (hx + 44 * s, hy - 86 * s), (hx + 12 * s, hy - 46 * s)], body, 3)
    c.oval(hx, hy, 58 * s, 50 * s, body, 3)
    for k in (-1, 1):
        ex = hx + k * 22 * s + 6 * s * look
        c.oval(ex, hy - 6 * s, 13 * s, 15 * s * (1 - 0.8 * eat), '#d8f070', 2)
        c.oval(ex + 2 * s * look, hy - 6 * s, 4 * s, 11 * s * (1 - 0.8 * eat), '#101010', 0)
    c.oval(hx, hy + 18 * s, 7 * s, 5 * s, '#d88a9a', 0)
    for k in (-1, 1):
        for q in (-1, 1):
            c.stroke([(hx + k * 20 * s, hy + 22 * s + q * 6 * s), (hx + k * 70 * s, hy + 18 * s + q * 14 * s)], 1.6, '#d8d8d8')


def tin_can(c, x, y, s, rot=0.0):
    a = rot
    R = lambda px, py: (x + (px * math.cos(a) - py * math.sin(a)) * s, y + (px * math.sin(a) + py * math.cos(a)) * s)
    c.poly([R(-30, -40), R(30, -40), R(30, 40), R(-30, 40)], '#b8bcc4', 3)
    c.poly([R(-30, -10), R(30, -10), R(30, 14), R(-30, 14)], '#c43c3c', 0)


# ================================================================== the building
BX0, BX1 = 120.0, 960.0


def _neighbour(c, x0, x1, top, day, k=0):
    col = '#c9b8a0' if day else '#1c2436'
    c.poly([(x0, top), (x1, top), (x1, 1750), (x0, 1750)], col, 3 if day else 0)
    c.poly([(x0 - 10, top - 20), (x1 + 10, top - 20), (x1 + 10, top), (x0 - 10, top)], mixc(col, '#000000', 0.2), 0)
    for fy in range(int(top) + 60, 1420, 300):
        for wx in range(int(x0) + 70, int(x1) - 60, 160):
            lit = (not day) and ((wx // 160 + fy // 300 + k) % 4 == 0)
            c.poly([(wx, fy), (wx + 80, fy), (wx + 80, fy + 130), (wx, fy + 130)],
                   '#5f7c98' if day else ('#c9a858' if lit else '#121828'), 2 if day else 0)


def building(c, t, fourth=False, lit4=0.0, her=None, day=False, wide=True):
    if day:
        c.vgrad(0, 1300, '#6fa8d8', '#e6eef2')
        c.oval(1500, 180, 70, 70, '#fff3c4', 0)
        for k, (cx, cy, r) in enumerate(((240, 140, 200), (760, 90, 230), (-500, 160, 220), (1600, 120, 200))):
            c.oval(cx + (6 * t + 41 * k) % 60 - 30, cy, r * 1.3, r * 0.34, '#f6f8fa', 0)
        for k in range(4):
            bx = (120 * t + 360 * k) % 2800 - 900
            by = 330 + 40 * k + 10 * math.sin(t * 3 + k)
            fl = 14 * math.sin(t * 11 + k)
            c.stroke([(bx - 22, by - fl), (bx, by), (bx + 22, by - fl)], 4, '#2a2a30')
    else:
        c.vgrad(0, 1300, '#0b1228', '#25335e')
        for k, (cx, cy, r) in enumerate(((240, 140, 200), (760, 90, 230), (980, 260, 150), (-600, 200, 220), (1700, 150, 200))):
            c.oval(cx + (6 * t + 41 * k) % 60 - 30, cy, r * 1.3, r * 0.34, '#182348', 0)
        c.oval(1560, 220, 58, 58, '#dfe5f2', 0)
    if wide:                                           # the neighbouring blocks, lower than ours
        _neighbour(c, -900, -60, 860, day, 0)
        _neighbour(c, 1140, 2000, 820, day, 1)
        for tx in (-40, 1080, 2100, -1000):            # trees between the blocks
            c.poly([(tx - 16, 1750), (tx + 16, 1750), (tx + 8, 1300), (tx - 8, 1300)], '#3a2a1e', 2)
            for k, (dx, dy, r) in enumerate(((0, 1240, 120), (-80, 1320, 90), (80, 1320, 90))):
                c.oval(tx + dx + 6 * math.sin(t * 1.2 + k + tx), dy, r, r * 0.85, '#2f6a36' if day else '#18301e', 2.5)
    top = 250 if fourth else 550
    WALLB, SIDE, LINE = '#d9c9a8', '#b8a684', '#8d7d60'
    c.poly([(BX0, top), (BX1, top), (BX1, 1750), (BX0, 1750)], WALLB, 3)
    c.poly([(BX1 - 60, top), (BX1, top), (BX1, 1750), (BX1 - 60, 1750)], SIDE, 0)
    if fourth:
        c.poly([(BX0, 250), (BX1, 250), (BX1, 550), (BX0, 550)], '#6f695e', 3)
        c.blob([(BX0, 250), (400, 300), (300, 450), (BX0, 520)], '#4d483f', 0, n=4)
        c.blob([(BX1, 260), (760, 330), (900, 500)], '#4d483f', 0, n=3)
        for pts in ([(200, 260), (240, 330), (226, 400)], [(880, 300), (850, 380), (870, 470)]):
            c.stroke(pts, 3, '#4e483e')
    c.poly([(BX0 - 14, top - 30), (BX1 + 14, top - 30), (BX1 + 14, top), (BX0 - 14, top)], '#c9b994', 3)
    c.poly([(700, top - 190), (860, top - 190), (860, top - 30), (700, top - 30)], '#2a2c30', 3)
    c.oval(780, top - 190, 80, 18, '#3a3d44', 3)
    floors = [(1150, '1'), (850, '2'), (550, '3')] + ([(250, '4')] if fourth else [])
    for fy, name in floors:
        c.stroke([(BX0, fy), (BX1, fy)], 6, LINE)
        for k, wx in enumerate((190, 330, 650, 790)):
            on = (name == '2' and k == 3) or (name == '1' and k == 0)
            col = '#5f7c98' if day else ('#c9a858' if on else '#1a2234')
            if name == '4':
                col = mixc('#06070b', '#e8f1ff', lit4) if k == 2 else '#06070b'
            c.poly([(wx - 50, fy + 70), (wx + 50, fy + 70), (wx + 50, fy + 210), (wx - 50, fy + 210)], col, 3)
            if name == '4' and k == 2 and her:
                her(c, wx, fy + 210)
            c.stroke([(wx, fy + 70), (wx, fy + 210)], 3)
            if name != '4':
                c.poly([(wx - 70, fy + 222), (wx + 70, fy + 222), (wx + 70, fy + 290), (wx - 70, fy + 290)], None, 3, LINE)
                for q in range(8):
                    c.stroke([(wx - 70 + q * 20, fy + 222), (wx - 70 + q * 20, fy + 290)], 2, LINE)
        if name != '4':
            text(c, f'{name}01', BX0 + 14, fy + 40, 20, '#6d5f48', 1.6)
    sw = 14 * math.sin(t * 1.6)
    c.blob([(740, 1072), (840, 1072), (836 + sw, 1130), (790 + sw * 1.2, 1150), (744 + sw, 1126)], '#a33c4c', 2.5, n=4)
    if day:
        for k, col in enumerate(('#e8d24a', '#4a8ad8', '#ffffff')):
            s2 = 10 * math.sin(t * 1.9 + k)
            c.poly([(260 + k * 60, 1372), (300 + k * 60, 1372), (302 + k * 60 + s2, 1430), (258 + k * 60 + s2, 1430)], col, 2.5)
    c.poly([(500, top), (580, top), (580, 1450), (500, 1450)], '#c7b691', 3)
    for fy, _ in floors:
        on = 0.0 if day else (0.6 + 0.4 * math.sin(t * 5 + fy)) if fy != 250 else 0.0
        c.poly([(515, fy + 90), (565, fy + 90), (565, fy + 200), (515, fy + 200)], mixc('#141a26' if not day else '#4a5a6a', '#d9c27a', on), 3)
        num = {1150: '1', 850: '2', 550: '3', 250: '4'}[fy]
        c.oval(540, fy + 246, 34, 34, '#efe6cf' if fy != 250 else '#9a9486', 3)
        text(c, num, 527, fy + 262, 36, '#7a2318' if fy != 250 else '#1a1014', 3)
    c.poly([(BX0, 1450), (BX1, 1450), (BX1, 1750), (BX0, 1750)], '#4a4e58' if day else '#262a33', 3)
    for x in (BX0, 360, 720, BX1 - 40):
        c.poly([(x, 1450), (x + 40, 1450), (x + 40, 1750), (x, 1750)], '#bfae8a', 3)
    c.poly([(470, 1510), (610, 1510), (610, 1750), (470, 1750)], '#1c1e26' if day else '#07080c', 3)
    for k in range(5):
        c.stroke([(476 + k * 6, 1730 - k * 44), (604 - k * 6, 1730 - k * 44)], 2.5, '#2a2d36')
    c.blob([(200, 1700), (230, 1640), (300, 1630), (330, 1700)], '#7d2b2b', 3, n=4)
    for x in (212, 318):
        c.oval(x, 1712, 26, 26, '#15161a', 3)
    c.poly([(L0, 1750), (R0, 1750), (R0, 2400), (L0, 2400)], '#7a7264' if day else '#5b5449', 0)
    c.stroke([(L0, 1750), (R0, 1750)], 4, '#3e3a34')
    for k in range(-8, 14):
        c.stroke([(k * 180, 1760), (k * 260 - 200, 2400)], 2, mixc('#7a7264' if day else '#5b5449', '#000000', 0.15))
    for x in (60, 1020, -400, 1500):
        c.poly([(x - 40, 1760), (x + 40, 1760), (x + 30, 1830), (x - 30, 1830)], '#9a4f2c', 3)
        for k in range(5):
            c.oval(x - 40 + k * 20, 1730 - 12 * (k % 2) + 4 * math.sin(t * 1.4 + k), 22, 34, '#2f5a32', 2.5)
    if wide:                                           # a street lamp in the courtyard
        c.tube([(1300, 1760), (1300, 1280), (1270, 1250), (1230, 1248)], 12, '#3a3d46', 3)
        c.oval(1222, 1256, 28, 12, '#9a9a90' if day else '#ffd88a', 3)


# ================================================================== her
SHAWL, SHAWL_SH, BORDER, SKIN_G = '#77726a', '#56524c', '#5a2b30', '#c3c9d2'


def shawl_woman(c, x, y, h, t, lift=0.0, hand=0.0, tilt=0.0):
    u = h / 1000.0
    a = math.radians(tilt)
    sway = 6 * math.sin(2 * math.pi * t / 3.7)

    def P(px, py):
        py2 = py - lift
        return (x + (px + sway * (-py / 1000.0)) * u, y + py2 * u)

    def Hd(px, py):
        dx, dy = px, py + 840
        return P(dx * math.cos(a) - dy * math.sin(a), dx * math.sin(a) + dy * math.cos(a) - 840)

    M = lambda F, pts: [F(px, py) for px, py in pts]
    hem = [(150 + 10 * math.sin(t * 2.1), -30), (90, -10 + 8 * math.sin(t * 2.7)), (20, -26), (-50, -8 + 8 * math.sin(t * 2.4 + 1)),
           (-120, -24), (-160 + 10 * math.sin(t * 1.9), -36)]
    body = [(-96, -840), (-120, -760), (-150, -500), (-170, -200)] + hem[::-1] + [(170, -200), (150, -500), (120, -760), (96, -840)]
    c.blob(M(P, body), SHAWL, 3, n=4)
    c.blob(M(P, [(30, -820), (120, -760), (150, -500), (170, -200), (150, -30), (80, -60), (60, -500)]), SHAWL_SH, 0, n=4)
    c.stroke(M(P, [(-150, -60), (-20, -40), (150, -50)]), 9 * u + 2, BORDER)
    for px in (-110, -40, 40, 110):
        c.stroke(M(P, [(px * 0.6, -760), (px * 0.85, -420), (px, -80)]), max(1.5, 3 * u), SHAWL_SH)
    if hand > 0.02:
        e = ease(min(1.0, hand))
        sx, sy = 70, -560
        wx, wy = 60 + 50 * e, -420 - 360 * e
        c.tube(M(P, [(sx, sy), ((sx + wx) / 2 + 30, (sy + wy) / 2 + 40 * (1 - e)), (wx, wy)]), 22 * u, SKIN_G, 2.5)
        for k in range(4):
            ang = -1.9 + k * 0.28 + 0.15 * math.sin(t * 3 + k)
            c.stroke(M(P, [(wx, wy), (wx + 58 * math.cos(ang), wy + 58 * math.sin(ang))]), max(1.5, 7 * u), SKIN_G)
        c.tube(M(P, [(sx - 20, sy), (sx + 40, sy + 10)]), 40 * u, SHAWL, 2.5)
    c.blob(M(Hd, [(-104, -820), (-110, -930), (-70, -1000), (0, -1018), (70, -1000), (110, -930), (104, -820), (60, -800), (-60, -800)]),
           SHAWL, 3, n=5)
    c.blob(M(Hd, [(-62, -830), (-68, -920), (-36, -966), (0, -972), (36, -966), (68, -920), (62, -830), (0, -812)]), '#08080c', 0, n=5)
    c.blob(M(Hd, [(-30, -836), (0, -822), (30, -836), (18, -812), (-18, -812)]), SKIN_G, 0, n=4)
    c.stroke(M(Hd, [(-104, -820), (-110, -930), (-70, -1000), (0, -1018), (70, -1000), (110, -930), (104, -820)]), 8 * u + 2, BORDER)


def shawl_face(c, cx, cy, s, t, open_=0.0, tilt=0.0, reveal=1.0):
    a = math.radians(tilt)

    def F(px, py):
        return (cx + (px * math.cos(a) - py * math.sin(a)) * s, cy + (px * math.sin(a) + py * math.cos(a)) * s)

    M = lambda pts: [F(px, py) for px, py in pts]
    c.blob(M([(0, -560), (300, -500), (470, -200), (520, 300), (480, 900), (-480, 900), (-520, 300), (-470, -200), (-300, -500)]), SHAWL, 5, n=6)
    c.stroke(M([(-470, 860), (-500, 300), (-450, -200), (-290, -480), (0, -540), (290, -480), (450, -200), (500, 300), (470, 860)]), 34 * s, BORDER)
    c.blob(M([(0, -430), (230, -380), (350, -120), (360, 300), (320, 900), (-320, 900), (-360, 300), (-350, -120), (-230, -380)]), '#050507', 0, n=6)
    if reveal <= 0.02:
        return
    sk = mixc('#050507', '#b4bcc8', reveal)
    sh = mixc('#050507', '#7f8898', reveal)
    face = [(0, -300), (140, -270), (200, -120), (196, 80), (150, 280), (70, 400), (0, 430), (-70, 400), (-150, 280), (-196, 80),
            (-200, -120), (-140, -270)]
    c.blob(M(face), sk, 4, n=6)
    for sg in (-1, 1):
        c.blob(M([(sg * 70, 100), (sg * 170, 60), (sg * 160, 250), (sg * 100, 300)]), sh, 0, n=4)
        c.blob(M([(sg * 20, -90), (sg * 90, -128), (sg * 168, -90), (sg * 160, -10), (sg * 90, 20), (sg * 30, -20)]), mixc('#050507', '#3a2a34', reveal), 0, n=5)
        jx = 2 * math.sin(t * 23 + sg)
        c.oval(*F(sg * 92 + jx, -56), 40 * s, 26 * s, mixc('#050507', '#f4f7fb', reveal), 0, rot=a - sg * 0.12)
        c.oval(*F(sg * 92 + jx, -56), 16 * s, 10 * s, mixc('#050507', '#ffffff', reveal), 0, rot=a - sg * 0.12)
        c.stroke(M([(sg * 30, -128), (sg * 90, -142), (sg * 150, -116)]), 8, mixc('#050507', '#2a2a30', reveal))
    c.stroke(M([(0, -10), (-18, 120), (8, 140)]), 4, sh)
    d = 220 * open_
    c.blob(M([(-90, 236), (0, 226), (90, 236), (70, 262 + d * 0.8), (20, 280 + d), (-30, 272 + d * 0.95), (-70, 258 + d * 0.8)]), '#020203', 4, n=5)
    c.stroke(M([(-84, 238), (0, 226), (84, 238)]), 5, mixc('#050507', '#5a4650', reveal))
    for pts, wd in (([(-120, -330), (-190, -60), (-160, 300), (-210, 700)], 34), ([(110, -320), (180, -40), (150, 320), (200, 700)], 30),
                    ([(-20, -330), (-40, -180), (-10, -60)], 12), ([(60, -320), (80, -150), (50, 20)], 10)):
        c.tube(M(pts), wd * s, '#0b0b10', 0)


def bhola_ghost(c, cx, cy, s, t, reveal=1.0, open_=0.0, tilt=0.0):
    """Bhola, after: his long face under the blue cap, grey and cold, the eyes two black hollows with a pin of light."""
    a = math.radians(tilt)

    def F(px, py):
        return (cx + (px * math.cos(a) - py * math.sin(a)) * s, cy + (px * math.sin(a) + py * math.cos(a)) * s)

    M = lambda pts: [F(px, py) for px, py in pts]
    D = '#050507'
    k = lambda col: mixc(D, col, reveal)
    c.blob(M([(-470, 980), (-430, 640), (-250, 540), (250, 540), (430, 640), (470, 980)]), k('#7d6c46'), 4, n=6)
    c.blob(M([(-100, 380), (100, 380), (110, 580), (-110, 580)]), k('#8a949e'), 3, n=4)
    c.poly(M([(-170, 540), (0, 720), (170, 540), (100, 520), (0, 620), (-100, 520)]), k('#5e5034'), 3)
    c.poly(M([(-380, 640), (-250, 600), (-240, 650), (-370, 690)]), k('#5e5034'), 2.5)
    c.poly(M([(380, 640), (250, 600), (240, 650), (370, 690)]), k('#5e5034'), 2.5)
    face = [(0, -330), (150, -300), (205, -120), (200, 100), (160, 300), (80, 430), (0, 460), (-80, 430), (-160, 300),
            (-200, 100), (-205, -120), (-150, -300)]
    for sg in (-1, 1):
        c.blob(M([(sg * 196, -40), (sg * 246, -70), (sg * 252, 40), (sg * 204, 80)]), k('#9aa4ae'), 3, n=4)
    c.blob(M(face), k('#a7b1bb'), 4, n=6)
    for sg in (-1, 1):
        c.blob(M([(sg * 70, 140), (sg * 180, 90), (sg * 170, 300), (sg * 100, 340)]), k('#7d8792'), 0, n=4)
    c.blob(M([(-200, -190), (200, -190), (196, -90), (-196, -90)]), mixc(D, '#59626c', reveal), 0, n=4)
    for sg in (-1, 1):
        c.blob(M([(sg * 20, -120), (sg * 80, -170), (sg * 160, -130), (sg * 150, -40), (sg * 80, -10), (sg * 30, -50)]), D, 0, n=5)
        jx = 2 * math.sin(t * 19 + sg)
        c.oval(*F(sg * 88 + jx, -86), 9 * s, 9 * s, k('#e8f4ff'), 0)
    c.stroke(M([(0, -30), (-22, 140), (10, 162)]), 5, k('#6a737e'))
    d = 200 * open_
    c.blob(M([(-80, 270), (0, 262), (80, 270), (60, 290 + d * 0.8), (0, 300 + d), (-60, 290 + d * 0.8)]), D, 3, n=5)
    c.blob(M([(-232, -250), (-252, -400), (-150, -520), (150, -520), (252, -400), (232, -250)]), k('#2f4f8a'), 4, n=6)
    c.poly(M([(-234, -284), (234, -284), (234, -244), (-234, -244)]), k('#1a2a4c'), 3)
    c.blob(M([(-244, -248), (244, -248), (276, -176), (-276, -176)]), k('#121a30'), 4, n=4)
    c.oval(*F(0, -390), 30 * s, 36 * s, k('#c9a23a'), 3)


# ================================================================== the stairwell, door 404, room 404
SN, SR0, SD0, SQ = 22, 70.0, 42.0, 0.9


def stair_y(k):
    f = (1 - SQ ** k) / (1 - SQ)
    return 1880 - (SR0 + SD0) * f, SQ ** k


def stairwell(c, t, upper=False, bulb=1.0, her_at=None, day=False):
    """A narrow concrete stairwell seen from the bottom of a flight. upper=False: the landing of the third floor with
    its plate "3" and a swinging bulb. upper=True: no landing, the steps go on into the dark. day=True: lit by the
    afternoon light through a window on the left wall."""
    c.vgrad(-400, 2300, '#6e6656' if not upper else '#4a4640', '#8b8170' if not upper else '#55504a')
    n = SN if not upper else 30
    edges = []
    for k in range(n + 1):
        y, s = stair_y(k)
        edges.append((y, 640 * s, s))
    ytop = edges[-1][0]
    lw, rw = ('#5d5648', '#544d40') if not upper else ('#3c3934', '#35322e')
    c.poly([(L0, 2400), (540 - edges[0][1] - 10, 2400), (540 - edges[0][1] - 10, 1920), (540 - edges[-1][1] - 30, ytop - 900), (L0, ytop - 900)], lw, 0)
    c.poly([(R0, 2400), (540 + edges[0][1] + 10, 2400), (540 + edges[0][1] + 10, 1920), (540 + edges[-1][1] + 30, ytop - 900), (R0, ytop - 900)], rw, 0)
    c.poly([(L0, ytop - 900), (R0, ytop - 900), (R0, -600), (L0, -600)], mixc(lw, '#000000', 0.2), 0)
    for pts in ([(80, 700), (130, 900), (100, 1100)], [(980, 520), (940, 760), (990, 980)], [(200, 300), (260, 420)],
                [(-300, 900), (-240, 1200), (-280, 1500)], [(1500, 800), (1440, 1100)]):
        c.stroke(pts, 3, '#3c362c')
    for x in (-500, 1620):                              # a pipe running up each wall
        c.stroke([(x, 2400), (x, -600)], 16, mixc(lw, '#000000', 0.35))
        for y in range(-400, 2400, 420):
            c.oval(x, y, 14, 8, mixc(lw, '#000000', 0.5), 0)
    if day:                                            # a window on the left wall with the afternoon sun
        c.poly([(-420, 500), (-120, 520), (-120, 900), (-420, 900)], '#bfe0f4', 4)
        c.stroke([(-270, 510), (-270, 900)], 5)
        c.stroke([(-420, 700), (-120, 710)], 5)
    if upper:
        for pts in ([(60, 420), (150, 560), (120, 720), (170, 860)], [(1000, 300), (930, 470), (960, 640)],
                    [(-400, 600), (-330, 800), (-380, 1000)], [(1450, 500), (1380, 700)]):
            c.stroke(pts, 4, '#1c1a18')
        for (cx, cy, sg) in ((-600, 120, 1), (1680, 160, -1)):
            for r in (80, 150, 220):
                c.stroke([(cx, cy + r), (cx + sg * r * 0.7, cy + r * 0.7), (cx + sg * r, cy)], 2, '#a9a49a')
            for a in (0.2, 0.7, 1.2):
                c.stroke([(cx, cy), (cx + sg * 240 * math.cos(a), cy + 240 * math.sin(a))], 2, '#a9a49a')
    else:
        c.poly([(540 - edges[-1][1] - 30, ytop - 900), (540 + edges[-1][1] + 30, ytop - 900), (540 + edges[-1][1] + 30, ytop),
                (540 - edges[-1][1] - 30, ytop)], '#a89c84', 3)
        c.oval(540, ytop - 300, 46, 46, '#efe6cf', 3)
        text(c, '3', 524, ytop - 282, 46, '#7a2318', 3)
        c.poly([(470, ytop - 560), (610, ytop - 560), (610, ytop - 470), (470, ytop - 470)], '#1c2030' if not day else '#9ac0d8', 3)
        for q in range(4):
            c.stroke([(474, ytop - 548 + q * 22), (606, ytop - 548 + q * 22)], 3, '#6e6656')
        c.poly([(540 + edges[-1][1] + 30, ytop - 700), (R0, ytop - 760), (R0, ytop + 40), (540 + edges[-1][1] + 30, ytop)], '#2a2620' if not day else '#7a7060', 0)
    for k in range(n - 1, -1, -1):
        y0, w0, s0 = edges[k]
        y1, w1, s1 = edges[k + 1]
        rise = SR0 * s0
        shade = 1.0 if not upper else max(0.0, 1 - k / n * 1.2)
        tread = mixc('#120f0c', '#b0a690', shade * (0.75 + 0.25 * (1 - k / n)))
        riser = mixc('#0a0908', '#7f7564', shade)
        c.poly([(540 - w0, y0 - rise), (540 + w0, y0 - rise), (540 + w1, y1), (540 - w1, y1)], tread, 2)
        c.poly([(540 - w0, y0), (540 + w0, y0), (540 + w0, y0 - rise), (540 - w0, y0 - rise)], riser, 2)
        if not upper or k < n * 0.6:
            c.stroke([(540 - w0, y0 - rise), (540 + w0, y0 - rise)], 3 * s0 + 1, mixc('#120f0c', '#d4cab2', shade))
    # the bottom step continues down out of the picture
    c.poly([(540 - edges[0][1], edges[0][0]), (540 + edges[0][1], edges[0][0]), (540 + edges[0][1] + 40, 2400), (540 - edges[0][1] - 40, 2400)], '#8c8270', 0)
    for k in range(0, n, 1):
        y0, w0, s0 = edges[k]
        x = 540 + w0 - 30 * s0
        if upper and k > n * 0.7:
            break
        c.stroke([(x, y0 - SR0 * s0), (x, y0 - SR0 * s0 - 330 * s0)], 6 * s0 + 1.5, '#2a2c2e')
    rail = [(540 + w - 30 * s, y - SR0 * s - 330 * s) for (y, w, s) in edges[:int(n * (0.7 if upper else 1.0))]]
    c.stroke(rail, 14, '#3a2a1e')
    if her_at is not None:
        her_at(c, edges)
    sw = 0.06 * math.sin(t * 1.7)
    bx, by = 540 + 330 * math.sin(sw), 250 + 330 * math.cos(sw) - 330 + 120
    c.stroke([(540, -600), (bx, by - 40)], 3, '#121212')
    c.oval(bx, by - 30, 16, 16, '#2a2a2a', 2)
    c.oval(bx, by, 26, 30, mixc('#3a3a36', '#fff2c0', bulb), 2.5)
    return (bx, by)


def door404(c, t, open_=0.0):
    c.vgrad(0, 1920, '#5a5446', '#4a4438')
    for pts in ([(80, 200), (140, 500), (110, 800)], [(950, 300), (900, 620)], [(860, 1300), (930, 1420)],
                [(-300, 400), (-200, 700), (-260, 1000)], [(1400, 300), (1460, 700), (1420, 1100)]):
        c.stroke(pts, 4, '#2e2a22')
    c.blob([(0, 900), (200, 980), (160, 1300), (0, 1360)], '#3e3a2e', 0, n=4)
    c.blob([(1080, 400), (900, 520), (980, 800), (1080, 760)], '#3e3a2e', 0, n=4)
    c.blob([(-500, 300), (-200, 380), (-300, 800), (-560, 700)], '#3e3a2e', 0, n=4)
    for x in (-420, 1500):                              # dead doors on both sides, no numbers
        c.poly([(x - 150, 640), (x + 150, 640), (x + 150, 1500), (x - 150, 1500)], '#3a2a1c', 3)
        c.poly([(x - 120, 680), (x + 120, 680), (x + 120, 1500), (x - 120, 1500)], '#2a1e14', 2)
        c.poly([(x - 60, 820), (x + 60, 820), (x + 60, 870), (x - 60, 870)], '#5a4a2a', 2)
    c.poly([(L0, 1500), (R0, 1500), (R0, 2300), (L0, 2300)], '#2e2a24', 0)
    for k in range(-6, 12):
        c.stroke([(540 + (k - 2.5) * 140, 1500), (540 + (k - 2.5) * 420, 2300)], 2.5, '#24201b')
    for k in range(14):
        dx = (17 * t * (1 + k % 3) + 137 * k) % 2400 - 650
        dy = 300 + (97 * k + 23 * t) % 1100
        c.oval(dx, dy, 3, 3, '#cfc6b0', 0)
    X0, X1, Y0, Y1 = 330, 750, 520, 1500
    c.poly([(X0 - 40, Y0 - 40), (X1 + 40, Y0 - 40), (X1 + 40, Y1), (X0 - 40, Y1)], '#3a2616', 3)
    c.poly([(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)], '#050507', 3)
    e = ease(open_)
    if e > 0.01:
        g = e
        c.poly([(X0 + 60, Y0 + 80), (X1 - 40, Y0 + 80), (X1 - 40, Y1), (X0 + 60, Y1)], mixc('#050507', '#2e3d48', g), 0)
        c.poly([(560, 1080), (660, 1080), (660, 1110), (560, 1110)], mixc('#050507', '#b8bec2', g), 2)
        for x in (566, 652):
            c.stroke([(x, 1110), (x, 1220)], 5, mixc('#050507', '#9aa0a4', g))
        c.poly([(566, 960), (654, 960), (660, 1080), (560, 1080)], mixc('#050507', '#c8ccd0', g), 2)
        c.poly([(500, 1150), (720, 1150), (720, 1175), (500, 1175)], mixc('#050507', '#5a3c26', g), 2)
    w = (X1 - X0) * (1 - 0.82 * e)
    drop = 70 * e
    door = [(X0, Y0), (X0 + w, Y0 - drop), (X0 + w, Y1 + drop * 1.3), (X0, Y1)]
    c.poly(door, '#6a4426', 3)
    if w > 80:
        for (a, b) in ((0.12, 0.42), (0.55, 0.88)):
            c.poly([(X0 + w * 0.15, Y0 + (Y1 - Y0) * a - drop * 0.15 * a), (X0 + w * 0.85, Y0 + (Y1 - Y0) * a - drop * 0.85 * a),
                    (X0 + w * 0.85, Y0 + (Y1 - Y0) * b + drop * 0.6 * b), (X0 + w * 0.15, Y0 + (Y1 - Y0) * b + drop * 0.1 * b)],
                   '#5a381f', 2.5)
        px, py = X0 + w * 0.5, Y0 + 230 - drop * 0.5
        c.poly([(px - 90 * w / 420, py - 46), (px + 90 * w / 420, py - 46), (px + 90 * w / 420, py + 34), (px - 90 * w / 420, py + 34)], '#b8913a', 3)
        if w > 300:
            text(c, '404', px - 66, py + 18, 46, '#2a1a0c', 3)
        c.oval(X0 + w * 0.88, Y0 + 520, 16, 16, '#b8913a', 2.5)
    return (X0, X1, Y0, Y1)


def room404(c, t, rock=1.0, power=0.5):
    c.vgrad(0, 1920, '#3a4a56', '#2c3842')
    c.poly([(L0, 1380), (R0, 1380), (R0, 2300), (L0, 2300)], '#2a2622', 0)
    c.stroke([(L0, 1380), (R0, 1380)], 4, '#1a1816')
    c.poly([(L0, 300), (R0, 300), (R0, 330), (L0, 330)], '#1c2228', 0)
    c.poly([(300, 340), (780, 340), (780, 362), (300, 362)], mixc('#4a5058', '#f4fbff', power), 2.5)
    c.poly([(60, 620), (300, 620), (300, 1380), (60, 1380)], '#4e5a52', 3)
    c.stroke([(180, 620), (180, 1380)], 3)
    c.poly([(760, 560), (940, 560), (940, 800), (760, 800)], '#d9d0b8', 3)
    c.poly([(760, 560), (940, 560), (940, 610), (760, 610)], '#7a2318', 0)
    text(c, '2006', 800, 600, 30, '#f2ead2', 2)
    for r in range(4):
        for q in range(5):
            c.oval(784 + q * 32, 650 + r * 38, 8, 8, '#5a5040', 0)
    c.stroke([(760, 560), (980, 420), (1080, 520)], 2, '#8f8a80')
    c.stroke([(860, 560), (980, 420)], 2, '#8f8a80')
    # wide sides: a barred dark window, a bench, a dead fan on the wall, a hook with a torn shawl
    c.poly([(-520, 520), (-180, 520), (-180, 980), (-520, 980)], '#0c1016', 3)
    for x in range(-500, -180, 56):
        c.stroke([(x, 530), (x, 970)], 8, '#2a2e30')
    c.poly([(-560, 1240), (-120, 1240), (-120, 1270), (-560, 1270)], '#4a3424', 3)
    for x in (-530, -150):
        c.stroke([(x, 1270), (x, 1380)], 9, '#3a2618')
    c.oval(1450, 600, 70, 70, '#3a4048', 3)
    for k in range(3):
        a = k * 2.094 + 0.4 * math.sin(t * 0.3)
        c.blob([(1450, 600), (1450 + 130 * math.cos(a - 0.2), 600 + 130 * math.sin(a - 0.2)),
                (1450 + 140 * math.cos(a + 0.15), 600 + 140 * math.sin(a + 0.15))], '#4a5058', 2.5, n=3)
    c.stroke([(1380, 820), (1400, 860)], 6, '#6a6a6a')
    c.blob([(1360, 860), (1440, 860), (1460 + 8 * math.sin(t * 1.4), 1160), (1340 + 6 * math.sin(t * 1.4), 1160)], SHAWL, 3, n=4)
    a = math.radians(4 * rock * math.sin(t * 3.1))
    cx, cy = 560, 1360

    def R(px, py):
        return (cx + px * math.cos(a) - py * math.sin(a), cy + px * math.sin(a) + py * math.cos(a))
    c.poly([R(-110, -420), R(110, -420), R(120, -230), R(-120, -230)], '#c8ccd0', 3)
    c.poly([R(-130, -230), R(130, -230), R(130, -200), R(-130, -200)], '#b8bcc0', 3)
    for px in (-120, 120):
        c.stroke([R(px, -200), R(px * 1.1, 20)], 8, '#9aa0a4')
    c.poly([(220, 1300), (860, 1300), (860, 1350), (220, 1350)], '#5a3c26', 3)
    for x in (250, 830):
        c.tube([(x, 1350), (x, 1560)], 22, '#47301e', 3)
    c.poly([(330, 1270), (620, 1262), (626, 1300), (326, 1304)], '#6b1f1f', 3)
    c.poly([(340, 1254), (612, 1246), (618, 1270), (336, 1276)], '#e6d9b4', 2)
    c.blob([(680, 1296), (690, 1250), (750, 1238), (800, 1252), (806, 1296)], '#262626', 3, n=5)
    c.poly([(660, 1290), (720, 1286), (720, 1300), (660, 1304)], '#141414', 2)


def register_page(c, t, rows, old=False, live=None, prog=0.0, hand=None):
    """The visitor register, close. rows = [(date, name, flat, time, font, colour)]. live = (date, name, flat, time):
    a row written by a pen that moves by itself (prog 0..1)."""
    c.vgrad(0, 1920, '#5e3e28', '#4a301f')
    for k in range(-2, 12):
        c.stroke([(L0, 200 + k * 220), (R0, 260 + k * 220)], 3, '#43291a')
    page = [(70, 380), (1010, 360), (1030, 1600), (60, 1620)]
    c.poly([(1010, 360), (1700, 380), (1690, 1610), (1030, 1600)], '#d8cfb0' if not old else '#d6c08c', 4)   # the facing page
    for k in range(10):
        c.stroke([(1030, 460 + k * 112), (1690, 480 + k * 112)], 2, '#a8b8c8' if not old else '#a89a74')
    c.poly(page, '#e2cf9c' if old else '#efe6cf', 4)
    c.stroke([(1012, 362), (1030, 1600)], 6, '#8a7a5a')
    if old:
        c.blob([(800, 1200), (980, 1180), (1000, 1500), (760, 1560)], '#cbb37a', 0, n=4)
        c.blob([(90, 400), (260, 420), (200, 600), (80, 640)], '#d1ba82', 0, n=4)
    c.poly([(70, 380), (1010, 360), (1012, 460), (72, 480)], '#d0bd8c' if old else '#d9cfb4', 0)
    for s_, x in (('DATE', 100), ('NAAM', 330), ('FLAT', 640), ('TIME', 850)):
        text(c, s_, x, 438, 30, '#5a4a3a', 2)
    for k in range(10):
        y0 = 480 + k * 112
        c.stroke([(70, y0), (1012, y0 - 20)], 2.5, '#9fb4c8' if not old else '#a89a74')
    for x in (300, 610, 820):
        c.stroke([(x, 370), (x + 4, 1610)], 3, '#c96a6a' if not old else '#b08a6a')
    for k, (dt, nm, fl, tm, fc, col) in enumerate(rows):
        y0 = 560 + k * 112
        for xx, s_, sz in ((90, dt, 30), (330, nm, 40), (650, fl, 40), (850, tm, 34)):
            text(c, s_, xx, y0, sz, col, 2, fc)
    if live:
        k = len(rows)
        y0 = 560 + k * 112
        dt, nm, fl, tm = live
        text(c, dt, 90, y0, 30, '#141018', 2, cv2.FONT_HERSHEY_SCRIPT_SIMPLEX)
        nch = int(round(min(1.0, prog) * len(nm)))
        text(c, nm[:nch], 330, y0, 56, '#141018', 3, cv2.FONT_HERSHEY_SCRIPT_SIMPLEX)
        if prog >= 1.0 and fl:
            text(c, fl, 650, y0, 46, '#141018', 3, cv2.FONT_HERSHEY_SCRIPT_SIMPLEX)
            text(c, tm, 850, y0, 36, '#141018', 2, cv2.FONT_HERSHEY_SCRIPT_SIMPLEX)
        (tw, _), _b = cv2.getTextSize(nm[:max(1, nch)], cv2.FONT_HERSHEY_SCRIPT_SIMPLEX, 56 / 30.0, 3)
        px = 330 + (tw if nch else 0) + 6
        py = y0 - 10 + 8 * math.sin(t * 19) + (0 if prog < 1 else -40 * min(1.0, (prog - 1) * 3))
        if hand is None:
            c.stroke([(px, py), (px + 90, py - 240)], 13, '#1e3a8a')
            c.stroke([(px + 70, py - 186), (px + 120, py - 316)], 15, '#14285e')
            c.stroke([(px, py), (px + 8, py - 22)], 5, '#d8d8d8')
        return px, py
    return None


def her_hand_writing(c, px, py):
    """Her thin grey hand with the pen and the edge of the shawl, coming in from the top right."""
    c.stroke([(px, py), (px + 120, py - 230)], 12, '#1e3a8a')
    wx, wy = px + 200, py - 300
    c.tube([(1700, -200), (1300, wy - 260), (wx + 40, wy - 40)], 150, SHAWL, 4)
    c.tube([(wx + 70, wy - 70), (wx + 20, wy - 10)], 64, SKIN_G, 3)
    c.blob([(wx + 20, wy - 40), (wx - 30, wy - 30), (wx - 70, wy + 30), (wx - 40, wy + 70), (wx + 10, wy + 40)], SKIN_G, 3, n=5)
    for k in range(3):
        c.tube([(wx - 40 + k * 18, wy + 20 + k * 14), (wx - 82 + k * 14, wy + 70 + k * 12), (px + 60 + k * 16, py - 100 + k * 18)], 15, SKIN_G, 2.5)
    c.stroke([(wx + 60, wy - 80), (wx + 110, wy - 20)], 16, BORDER)


# ================================================================== Part 3's places
def site(c, t):
    c.vgrad(0, 1300, '#8fbce0', '#eef0ea')
    for k, (cx, cy, r) in enumerate(((240, 160, 200), (780, 110, 230), (-500, 200, 220), (1600, 150, 200))):
        c.oval(cx + (6 * t + 41 * k) % 60 - 30, cy, r * 1.3, r * 0.34, '#f6f8fa', 0)
    CON, CON_SH = '#b4afa4', '#958f84'
    for x0, x1, top in ((-1100, -600, 1050), (1500, 2100, 1000)):           # far fields and a hut on the wide sides
        c.poly([(x0, 1450), (x1, 1450), (x1, top), (x0, top)], '#c9b48a', 3)
        c.poly([(x0 - 30, top), ((x0 + x1) / 2, top - 160), (x1 + 30, top)], '#8a6a4a', 3)
    c.poly([(BX0, 550), (BX1, 550), (BX1, 1450), (BX0, 1450)], CON, 3)
    c.poly([(BX1 - 60, 550), (BX1, 550), (BX1, 1450), (BX1 - 60, 1450)], CON_SH, 0)
    for fy in (550, 850, 1150):
        c.poly([(BX0 - 16, fy - 10), (BX1 + 16, fy - 10), (BX1 + 16, fy + 14), (BX0 - 16, fy + 14)], '#c8c3b6', 3)
        for wx in (190, 330, 650, 790):
            c.poly([(wx - 50, fy + 70), (wx + 50, fy + 70), (wx + 50, fy + 210), (wx - 50, fy + 210)], '#3a3a3e', 3)
    for x in (BX0, 420, 660, BX1 - 40):
        c.poly([(x, 300), (x + 40, 300), (x + 40, 550), (x, 550)], CON, 3)
        for q in range(3):
            c.stroke([(x + 8 + q * 12, 300), (x + 4 + q * 14, 230 + 10 * q)], 3, '#6a4a3a')
    for x in (900, 1000, -60, 40):
        c.stroke([(x, 1450), (x + 6, 260)], 9, '#9a7a44')
    for y in range(350, 1450, 160):
        c.stroke([(880, y), (1030, y + 20)], 7, '#9a7a44')
        c.stroke([(-80, y + 30), (60, y + 10)], 7, '#9a7a44')
    sw = 40 * math.sin(t * 1.6)
    c.stroke([(700, 230), (700 + sw, 700)], 3, '#2a2a2a')
    c.poly([(670 + sw, 700), (730 + sw, 700), (722 + sw, 760), (678 + sw, 760)], '#5a5a5e', 3)
    c.poly([(L0, 1450), (R0, 1450), (R0, 2300), (L0, 2300)], '#c9b48a', 0)
    c.stroke([(L0, 1450), (R0, 1450)], 4, '#8a7a5a')
    c.blob([(600, 1560), (740, 1470), (880, 1560)], '#b39c70', 3, n=3)
    c.blob([(1150, 1600), (1350, 1440), (1550, 1600)], '#b39c70', 3, n=3)
    for r in range(3):
        for q in range(4 - r):
            x0, y0 = 840 + q * 60 + r * 30, 1640 - r * 34
            c.poly([(x0, y0), (x0 + 56, y0), (x0 + 56, y0 + 32), (x0, y0 + 32)], '#a4503a', 2.5)
    # a cement mixer, turning
    c.oval(1300, 1380, 120, 90, '#e0a030', 3)
    a = t * 2.0
    c.stroke([(1300 + 80 * math.cos(a), 1380 + 60 * math.sin(a)), (1300 - 80 * math.cos(a), 1380 - 60 * math.sin(a))], 6, '#8a5a10')
    c.poly([(1220, 1460), (1380, 1460), (1400, 1500), (1200, 1500)], '#5a5a5e', 3)
    for xx in (1230, 1370):
        c.oval(xx, 1510, 26, 26, '#202024', 3)
    for x in (110, 470):
        c.stroke([(x, 1660), (x, 1100)], 14, '#5a3c26')
    c.poly([(60, 1100), (520, 1100), (520, 1400), (60, 1400)], '#f2ead2', 4)
    c.poly([(60, 1100), (520, 1100), (520, 1170), (60, 1170)], '#1f4d7a', 0)
    text(c, 'SHANTI VIHAR', 92, 1150, 30, '#f2ead2', 2.4)
    text(c, '4 MANZIL', 150, 1230, 36, '#2a2a2a', 2.4)
    text(c, 'FLAT 101 - 404', 90, 1295, 32, '#2a2a2a', 2.2)
    text(c, 'BOOKING OPEN', 100, 1365, 34, '#a32020', 2.6)


def cap_shape(c, cx, cy, s, col, a=0.0):
    def R(px, py):
        return (cx + (px * math.cos(a) - py * math.sin(a)) * s, cy + (px * math.sin(a) + py * math.cos(a)) * s)
    M = lambda pts: [R(px, py) for px, py in pts]
    c.blob(M([(-110, -10), (-130, -90), (-60, -140), (60, -140), (130, -90), (110, -10)]), col, 3, n=5)
    c.poly(M([(-112, -24), (112, -24), (112, 10), (-112, 10)]), '#111114', 2.5)
    c.blob(M([(-100, 10), (100, 10), (124, 52), (-124, 52)]), '#0c0c0e', 3, n=4)
    c.oval(*R(0, -70), 18 * s, 22 * s, '#c9a23a', 2)


def caps_wall(c, t):
    c.vgrad(0, 1920, '#56636a', '#3c474e')
    for pts in ([(90, 300), (150, 520), (120, 760)], [(960, 1200), (900, 1420)], [(600, 1300), (660, 1500)], [(-300, 400), (-250, 700)]):
        c.stroke(pts, 4, '#2e363c')
    c.poly([(-700, 640), (1800, 640), (1800, 700), (-700, 700)], '#5a3c26', 3)
    for x in (-600, 140, 520, 950, 1700):
        c.oval(x, 670, 8, 8, '#2a2a2a', 0)
    for x in (-160, 300, 760, 1220):
        c.stroke([(x, 700), (x, 770), (x + 24, 800), (x + 42, 778)], 9, '#8a8a84')
    cap_shape(c, 318, 850, 1.25, '#262626', 0.05 * math.sin(t * 1.3))
    c.poly([(200, 1000), (420, 996), (424, 1056), (202, 1060)], '#d8c690', 3)
    text(c, 'SHANKAR', 216, 1042, 28, '#3a2a1a', 2.2)
    sw = 0.02 * math.sin(t * 2.1)
    c.poly([(650 + 300 * sw, 1000), (880, 998 + 300 * sw), (882, 1058), (652, 1060)], '#f6f4ee', 3)
    text(c, 'BHOLA', 684, 1046, 34, '#1e3a8a', 2.6)
    for x in (-160, 1220):                              # older hooks, their labels faded to nothing
        c.poly([(x - 100, 1000), (x + 120, 996), (x + 124, 1056), (x - 98, 1060)], '#bfb08a', 3)


def booth_wall(c, t):
    c.vgrad(0, 1920, '#4e5e72', '#3a4656')
    for pts in ([(90, 300), (150, 520), (120, 760)], [(960, 1200), (900, 1420)], [(-260, 500), (-200, 800)], [(1350, 400), (1300, 700)]):
        c.stroke(pts, 4, '#2e3644')
    # a duty chart and a switchboard on the wide sides
    c.poly([(-420, 520), (-60, 520), (-60, 1000), (-420, 1000)], '#e6e0cc', 3)
    for k in range(7):
        c.stroke([(-400, 580 + k * 60), (-80, 580 + k * 60)], 2, '#9a9080')
    text(c, 'DUTY', -330, 565, 28, '#7a2318', 2)
    c.poly([(1180, 780), (1400, 780), (1400, 960), (1180, 960)], '#d8d4c8', 3)
    for k in range(3):
        c.poly([(1210 + k * 64, 830), (1250 + k * 64, 830), (1250 + k * 64, 900), (1210 + k * 64, 900)], '#f4f2ea', 2)


def calendar(c, t, flip=0.0):
    booth_wall(c, t)
    c.oval(540, 400, 12, 12, '#2a2a2a', 0)
    c.poly([(240, 430), (840, 430), (840, 1320), (240, 1320)], '#efe6cf', 4)
    c.poly([(240, 430), (840, 430), (840, 560), (240, 560)], '#1f4d7a', 0)
    text(c, 'JANUARY 2027', 300, 520, 44, '#f2ead2', 3)
    for r in range(5):
        for q in range(7):
            n = r * 7 + q - 3
            if 1 <= n <= 31:
                text(c, str(n), 270 + q * 80, 650 + r * 130, 30, '#7a2318' if q == 0 else '#2a2a2a', 2)
    e = ease(min(1.0, max(0.0, flip)))
    if e < 0.98:
        by = 1320 - 980 * e
        sk = 160 * e
        c.poly([(240, 430), (840, 430), (840 + sk, by), (240 + sk * 0.4, by + 40 * e)], '#e8dcc0', 4)
        if e < 0.45:
            c.poly([(240, 430), (840, 430), (840, 560 - 100 * e), (240, 560 - 100 * e)], '#7a2318', 0)
            text(c, 'DECEMBER 2026', 280, 520 - 60 * e, 42, '#f2ead2', 3)


def clock(c, t, hour=2.0):
    booth_wall(c, t)
    c.oval(540, 860, 300, 300, '#3a2a1e', 4)
    c.oval(540, 860, 262, 262, '#efe6cf', 3)
    for k in range(12):
        a = k * math.pi / 6
        r0 = 220 if k % 3 else 200
        c.stroke([(540 + r0 * math.sin(a), 860 - r0 * math.cos(a)), (540 + 245 * math.sin(a), 860 - 245 * math.cos(a))],
                 8 if k % 3 == 0 else 4, '#2a2a2a')
    ah = math.radians(30 * hour + 0.5 * (t % 60) / 60)
    c.stroke([(540, 860), (540 + 140 * math.sin(ah), 860 - 140 * math.cos(ah))], 16, '#1a1a1a')
    am = math.radians(6 * (t / 60.0))
    c.stroke([(540, 860), (540 + 210 * math.sin(am), 860 - 210 * math.cos(am))], 10, '#1a1a1a')
    sec = math.floor(t) + ease_out(min(1.0, (t % 1.0) / 0.12))
    asx = math.radians(6 * sec)
    c.stroke([(540 - 40 * math.sin(asx), 860 + 40 * math.cos(asx)), (540 + 230 * math.sin(asx), 860 - 230 * math.cos(asx))], 4, '#a32020')
    c.oval(540, 860, 16, 16, '#1a1a1a', 0)


def booth_night(c, t, pw=1.0):
    c.vgrad(0, 1920, '#2a3448', '#1a2030')
    c.poly([(560, 360), (1500, 360), (1500, 960), (560, 960)], '#0a0e16', 3)
    for x in range(600, 1500, 80):
        c.stroke([(x, 380), (x, 950)], 9, '#222a2c')
    c.stroke([(1030, 360), (1030, 960)], 4)
    c.poly([(60, 220), (520, 220), (520, 246), (60, 246)], mixc('#4a5058', '#f4fbff', pw), 2.5)
    c.poly([(L0, 400), (220, 400), (220, 2300), (L0, 2300)], '#3a4a5c', 3)
    c.poly([(-500, 620), (-140, 620), (-140, 900), (-500, 900)], '#e6e0cc', 3)
    text(c, 'DUTY', -420, 670, 28, '#7a2318', 2)


def street_fog(c, t, lamp=1.0, who=None):
    c.vgrad(0, 1100, '#0b1228', '#2a3862')
    for k, (cx, cy, r) in enumerate(((260, 200, 200), (760, 140, 240), (-500, 180, 200), (1600, 220, 220))):
        c.oval(cx + (8 * t + 51 * k) % 70 - 35, cy, r * 1.3, r * 0.34, '#1a2448', 0)
    c.oval(330, 300, 52, 52, '#d8deec', 0)
    for k, (x0, x1, top) in enumerate(((-1100, -760, 880), (-780, -420, 840), (-440, -40, 900), (-40, 250, 860), (240, 460, 900),
                                       (620, 860, 880), (850, 1120, 840), (1100, 1420, 890), (1400, 1800, 850), (1780, 2200, 880))):
        c.poly([(x0, 1070), (x1, 1070), (x1, top), (x0, top)], '#121a2e', 0)
    c.poly([(L0, 1060), (R0, 1060), (R0, 2300), (L0, 2300)], '#1e2230', 0)
    c.poly([(470, 1060), (610, 1060), (1500, 2300), (-420, 2300)], '#2a2d36', 0)
    for k in range(6):
        z0 = k / 6.0
        y0, y1 = 1060 + 860 * z0 ** 1.6, 1060 + 860 * (z0 + 0.07) ** 1.6
        c.poly([(538, y0), (542, y0), (544 + 8 * z0, y1), (536 - 8 * z0, y1)], '#8a8a80', 0)
    c.stroke([(840, 1640), (840, 690)], 14, '#2a2d34')
    c.stroke([(840, 700), (770, 690)], 8, '#2a2d34')
    c.oval(762, 700, 34, 15, mixc('#3a3a36', '#f2f0dc', lamp), 3)
    for k in range(8):
        fx = (50 * t * (0.5 + 0.12 * k) + 290 * k) % 3400 - 1300
        c.oval(fx, 1030 + 20 * (k % 5), 360, 46, '#3c4864', 0)
    if who:
        who(c)
    for k in range(7):
        fx = (70 * t * (0.6 + 0.15 * k) + 410 * k) % 3600 - 1300
        c.oval(fx, 1560 + 40 * (k % 4), 420, 40, '#4a5674', 0)
    for x in range(-1140, 2300, 140):
        c.stroke([(x, 300), (x, 2300)], 20, '#101412')
        c.oval(x, 286, 10, 26, '#101412', 0)
    for y in (520, 1250):
        c.stroke([(L0, y), (R0, y)], 22, '#101412')


def day_backdrop(c, t, side='left', mode='day'):
    """Behind a close-up at the gate: the booth wall, the gate bars, the street and the neem."""
    sky = {'day': ('#9cc6e6', '#e8eef0'), 'dawn': ('#7d7aa8', '#f4c09a'), 'dusk': ('#4a3a6a', '#ee9a6a')}[mode]
    c.vgrad(0, 1920, *sky)
    if side == 'left':                                  # the booth and its window, the desk edge
        c.poly([(L0, 0), (440, 0), (440, 2300), (L0, 2300)], '#6d8aa0', 0)
        c.poly([(60, 380), (360, 380), (360, 700), (60, 700)], '#3a4a5c', 3)
        c.stroke([(210, 380), (210, 700)], 3)
        c.poly([(40, 250), (380, 250), (380, 280), (40, 280)], '#8a9098', 3)
        c.poly([(-500, 420), (-180, 420), (-180, 880), (-500, 880)], '#e6e0cc', 3)
        text(c, 'DUTY', -420, 470, 28, '#7a2318', 2)
        for k in range(5):
            x = 560 + k * 110
            c.stroke([(x, 500), (x, 1500)], 10, '#2f3a38')
        c.stroke([(440, 760), (1100, 760)], 12, '#2f3a38')
        for k, (cx, cy, r) in enumerate(((1300, 300, 260), (1500, 520, 200))):
            c.oval(cx + 10 * math.sin(t * 1.2 + k), cy, r, r * 0.8, ('#3d7a3a', '#47883f')[k], 3)
    else:                                               # the gate, the street, the neem
        for k in range(-4, 9):
            x = 40 + k * 110
            c.stroke([(x, 500), (x, 1500)], 10, '#2f3a38')
        c.stroke([(-500, 760), (1000, 760)], 12, '#2f3a38')
        c.poly([(1000, 600), (2300, 600), (2300, 2300), (1000, 2300)], '#cdb990', 3)
        c.poly([(1000, 586), (2300, 586), (2300, 606), (1000, 606)], '#e2d3b0', 3)
        for k, (cx, cy, r) in enumerate(((1100, 300, 260), (1300, 520, 200), (1600, 280, 240))):
            c.oval(cx + 10 * math.sin(t * 1.2 + k), cy, r, r * 0.8, ('#3d7a3a', '#47883f', '#3d7a3a')[k], 3)
        if False:
            sx = (300 * t) % 2600 - 900
            c.blob([(sx, 1300), (sx + 40, 1230), (sx + 160, 1225), (sx + 200, 1300)], '#c43c3c', 3, n=4)


# ================================================================== new places for the film
def roof(c, t, tank_front=True):
    """The roof by day: the parapet, the water tank on its stand, a clothes line with sarees and a kurta swinging, a
    TV dish, the next roofs and the city beyond, pigeons. Nothing above it: no fourth floor."""
    c.vgrad(0, 1400, '#5fa0d8', '#e8f0f4')
    c.oval(1500, 260, 80, 80, '#fff3c4', 0)
    for k, (cx, cy, r) in enumerate(((200, 200, 220), (800, 140, 240), (-500, 260, 200), (1600, 160, 220))):
        c.oval(cx + (8 * t + 41 * k) % 70 - 35, cy, r * 1.3, r * 0.34, '#f6f8fa', 0)
    for k, (x0, x1, top) in enumerate(((-1300, -900, 980), (-920, -500, 920), (-520, -100, 1000), (-120, 300, 960), (280, 700, 1010),
                                       (680, 1100, 940), (1080, 1500, 990), (1480, 1900, 930), (1880, 2400, 980))):
        col = ('#c9b8a0', '#b8a890', '#d2c4aa', '#bfae96')[k % 4]
        c.poly([(x0, 1120), (x1, 1120), (x1, top), (x0, top)], col, 2)
        for wx in range(x0 + 40, x1 - 40, 100):
            c.poly([(wx, top + 40), (wx + 40, top + 40), (wx + 40, top + 90), (wx, top + 90)], '#7d90a4', 0)
    c.poly([(L0, 1120), (R0, 1120), (R0, 2300), (L0, 2300)], '#b8ad98', 0)           # the roof floor
    for k in range(-10, 16):
        c.stroke([(k * 200, 1120), (k * 320 - 300, 2300)], 2, '#a39882')
    c.poly([(L0, 1100), (R0, 1100), (R0, 1150), (L0, 1150)], '#d8ccb2', 3)         # far parapet
    # the stair-room door at the left, open
    c.poly([(-700, 700), (-300, 700), (-300, 1500), (-700, 1500)], '#d9c9a8', 3)
    c.poly([(-620, 880), (-400, 880), (-400, 1500), (-620, 1500)], '#2a2620', 3)
    c.poly([(-400, 880), (-330, 900), (-330, 1480), (-400, 1500)], '#6a4426', 3)
    # clothes line between two poles, swinging clothes
    c.stroke([(-200, 1500), (-200, 900)], 8, '#6a6a6a')
    c.stroke([(1500, 1500), (1500, 900)], 8, '#6a6a6a')
    c.stroke([(-200, 920), (650, 960), (1500, 920)], 3, '#3a3a3a')
    for k, (x, w, h, col) in enumerate(((-60, 220, 320, '#d9475a'), (220, 160, 220, '#3a7ac8'), (520, 240, 360, '#e0a030'),
                                        (900, 180, 240, '#2e9a6a'), (1200, 200, 300, '#b04ac8'))):
        sw = 16 * math.sin(t * 1.7 + k)
        y0 = 925 + 35 * math.sin(math.pi * (x + 200) / 1700)
        c.poly([(x, y0), (x + w, y0 + 4), (x + w + sw, y0 + h), (x + sw * 0.6, y0 + h - 10)], col, 3)
        c.stroke([(x + 12, y0 - 6), (x + 12, y0 + 10)], 4, '#c8a060')
        c.stroke([(x + w - 12, y0 - 6), (x + w - 12, y0 + 10)], 4, '#c8a060')
    # the water tank on its stand
    tx = 1000
    for x in (tx - 150, tx + 150):
        c.tube([(x, 1480), (x, 1220)], 24, '#8a8a84', 3)
    c.poly([(tx - 200, 1200), (tx + 200, 1200), (tx + 200, 1230), (tx - 200, 1230)], '#7a7a74', 3)
    c.blob([(tx - 220, 1200), (tx - 230, 900), (tx - 180, 840), (tx + 180, 840), (tx + 230, 900), (tx + 220, 1200)], '#2a2c30', 3, n=5)
    for y in (940, 1040, 1140):
        c.stroke([(tx - 226, y), (tx + 226, y)], 4, '#1a1c20')
    c.oval(tx, 840, 180, 30, '#3a3d44', 3)
    # a TV dish
    c.stroke([(1700, 1300), (1700, 1160)], 8, '#6a6a6a')
    c.oval(1700, 1120, 90, 70, '#d8d8d8', 3, rot=-0.4)
    # pigeons on the near parapet, pecking
    for k, px in enumerate((-900, -820, 1850)):
        hop = abs(math.sin(t * 2.6 + k)) * 6
        c.blob([(px - 34, 1540 - hop), (px, 1500 - hop), (px + 30, 1520 - hop), (px + 20, 1544 - hop)], '#7d8794', 2, n=4)
        c.oval(px + 26, 1500 - hop + 10 * (math.sin(t * 5 + k) > 0.6), 12, 12, '#5d6774', 2)
    # the near parapet
    c.poly([(L0, 1560), (R0, 1560), (R0, 2300), (L0, 2300)], '#cfc2a6', 3)
    c.poly([(L0, 1560), (R0, 1560), (R0, 1600), (L0, 1600)], '#e0d4ba', 3)


def plate(c, t, dust=1.0):
    """Behind the tank: dust and leaves on the roof floor, and an old brass plate, green with age: 404."""
    c.vgrad(0, 1920, '#9a8e78', '#8a7e68')
    for k in range(40):
        x = (k * 173) % 3000 - 900
        y = 500 + (k * 97) % 1400
        c.oval(x, y, 10 + k % 4 * 4, 6, '#7a6e58', 0)
    for k in range(9):
        lx = (260 * k + 30 * math.sin(t * 0.9 + k)) % 2600 - 700
        ly = 700 + (k * 131) % 700
        c.oval(lx, ly, 26, 12, ('#8a6a3a', '#6a7a3a', '#a07a40')[k % 3], 2, rot=k + 0.2 * math.sin(t + k))
    c.tube([(-900, 600), (2000, 560)], 90, '#5a5a56', 3)                 # the tank's foot along the top
    c.poly([(300, 760), (780, 740), (796, 1060), (316, 1080)], '#a8862e', 5)
    c.poly([(330, 790), (750, 772), (764, 1030), (344, 1048)], '#c4a040', 2)
    for (x, y) in ((356, 812), (726, 796), (738, 1008), (368, 1024)):
        c.oval(x, y, 10, 10, '#6a5a2a', 2)
    text(c, '404', 380, 980, 150, '#3a2a0c', 7)
    c.blob([(310, 980), (420, 1060), (330, 1070)], '#5f8a6a', 0, n=3)    # verdigris
    c.blob([(700, 760), (790, 750), (780, 850)], '#5f8a6a', 0, n=3)
    if dust > 0.02:                                                     # dust over it, blown away
        for k in range(14):
            dx = (k * 61) % 500 + 300 + 260 * (1 - dust)
            dy = 780 + (k * 37) % 280
            c.oval(dx, dy, 60 * dust + 10, 26 * dust + 4, '#9a8e78', 0)


def kaka_room(c, t, bulb=1.0):
    """Kaka's small room at night: a bare bulb, a window with the moon and the next building, a charpai with a
    blanket, a steel trunk, a calendar and his shawl on a nail."""
    c.vgrad(0, 1920, '#4a4038', '#2e2822')
    c.poly([(L0, 1500), (R0, 1500), (R0, 2300), (L0, 2300)], '#3a3028', 0)
    c.stroke([(L0, 1500), (R0, 1500)], 4, '#221c16')
    c.poly([(900, 520), (1420, 520), (1420, 1000), (900, 1000)], '#0c1428', 4)
    c.oval(1260, 640, 44, 44, '#dfe5f2', 0)
    c.poly([(940, 760), (1180, 760), (1180, 1000), (940, 1000)], '#141c30', 0)
    c.poly([(980, 800), (1020, 800), (1020, 840), (980, 840)], '#e9c46e', 0)
    c.stroke([(1160, 520), (1160, 1000)], 6, '#2a2018')
    c.stroke([(900, 760), (1420, 760)], 6, '#2a2018')
    c.poly([(-700, 1300), (100, 1300), (100, 1360), (-700, 1360)], '#7a5236', 3)       # the charpai
    for k in range(14):
        c.stroke([(-680 + k * 56, 1304), (-660 + k * 56, 1356)], 2, '#a88050')
    for x in (-690, 90):
        c.tube([(x, 1360), (x, 1500)], 18, '#5a3c26', 3)
    c.blob([(-600, 1300), (-560, 1250), (-200, 1240), (-60, 1270), (-40, 1300)], '#8a3a3a', 3, n=4)
    c.poly([(1500, 1300), (1900, 1300), (1900, 1500), (1500, 1500)], '#6a7a84', 3)    # steel trunk
    c.poly([(1500, 1300), (1900, 1300), (1900, 1330), (1500, 1330)], '#8a9aa4', 2)
    c.poly([(-300, 600), (-60, 600), (-60, 900), (-300, 900)], '#d9d0b8', 3)
    c.poly([(-300, 600), (-60, 600), (-60, 650), (-300, 650)], '#7a2318', 0)
    sw = 0.08 * math.sin(t * 1.3)
    bx, by = 400 + 400 * math.sin(sw), 400
    c.stroke([(400, -400), (bx, by - 30)], 3, '#121212')
    c.oval(bx, by, 26, 30, mixc('#3a3a36', '#fff2c0', bulb), 2.5)
    return bx, by


def phone_prop(c, hand, s, glow=1.0, skin='#b07a4e'):
    hx, hy = hand
    c.blob([(hx + 4 * s, hy - 78 * s), (hx + 34 * s, hy - 80 * s), (hx + 40 * s, hy + 34 * s), (hx + 12 * s, hy + 38 * s)], '#15161c', 3, n=4)
    c.oval(hx - 2 * s, hy, 26 * s, 30 * s, skin, 3)


def tiffin(c, hand, s, t, open_=1.0):
    """A steel tiffin in his hands; open, a paratha on the lid."""
    hx, hy = hand
    for k in range(2):
        y = hy - 10 * s - k * 60 * s
        c.poly([(hx - 70 * s, y), (hx + 70 * s, y), (hx + 70 * s, y - 56 * s), (hx - 70 * s, y - 56 * s)], '#c8ccd2', 3)
        c.stroke([(hx - 70 * s, y - 28 * s), (hx + 70 * s, y - 28 * s)], 2, '#9aa0a8')
    if open_ > 0.5:
        c.oval(hx, hy - 136 * s, 80 * s, 24 * s, '#d9a65a', 3)
        for k in range(3):
            c.oval(hx - 40 * s + k * 40 * s, hy - 140 * s, 10 * s, 4 * s, '#a8702a', 0)
        u = (t * 0.5) % 1.0
        c.stroke([(hx, hy - 160 * s), (hx + 10 * s * math.sin(t * 3), hy - (170 + 70 * u) * s)], 3, '#f0f0f0')
