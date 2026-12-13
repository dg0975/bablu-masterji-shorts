"""'Flat 404 ki mehmaan: Poori Kahani' (Raat ki Kahani, Sunday 13 Dec 2026): the full horror story of the three Shorts
flat-404-p1..p3, retold as one ~5 minute 16:9 (1920x1080) film in the flat cartoon look (anim/gn/toon.py), with new
material (script.py says what is new). The places are in places.py (the three parts' sets, widened for 16:9, and the
new ones).

    python3 film.py plan                  # the timeline and build.variety
    python3 film.py stills 3.2,9.5        # check frames -> stills16x9/
    python3 film.py video                 # draw, mix, mux -> out/
    python3 film.py chunk K N             # draw only the K-th of N slices of the frames (run N at once), then
    python3 film.py join N                # join the slices, mix and mux -> out/

Story: Shanti Vihar has three floors, yet for twenty years someone goes to flat 404 every night at two. Bhola, the new
night watchman, jokes with old Kaka at the handover; at two a woman in a grey shawl writes only "Flat 404" and drifts
up the stairs; there is no fourth floor, yet he sees one, and her in a window. Next morning three floors again; the
register has 404 every night for twenty years; Shankar, the watchman before, followed her up and never came back; on
the roof Bhola finds an old brass 404 plate. The next night the stairs go on above the third floor, door 404 opens,
the register writes "Bhola" by itself. He runs, the stairs end at his gate; at dawn Kaka tells the truth: the
builder sold her flat 404, never built; she waited at the gate for years; now she takes a watchman to keep her gate.
A month later a new watchman: out of the fog a man in khaki and a blue cap, "404, mujhe upar jaana hai". The register
says Bhola. Two people stand in the fourth-floor window now.
Rules from 10 Dec: everyone walks with toon.Walker, talkers are turned to each other, many places, a tune under it.
"""
import json
import math
import os
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).parent
ANIM = HERE.parents[1]
for _p in (ANIM / 'video', ANIM, HERE):
    sys.path.insert(0, str(_p))
import sfx  # noqa: E402
import script as SC  # noqa: E402
import places as PL  # noqa: E402
from places import scr  # noqa: E402
from build import (font, layout_words, render_text_block, blit, pill, plain, write_wav, smooth, EndText, variety,  # noqa: E402
                   KALAM, POP_B, POP_M, RED, FPS, SR)
from gn import toon  # noqa: E402
from gn.toon import mixc  # noqa: E402
from gn.rigs import track, ease, ease_out  # noqa: E402

FW, FH = 1920, 1080                                    # 16:9 only (owner, 9 Dec 2026: the long YouTube video is 16:9)


class WideCanvas(toon.Canvas):
    """16:9 canvas over the same world: the camera is free (no clamping to a 1080x1920 world)."""
    def cam(self, z, cx, cy):
        self.z, self.cx, self.cy = z, cx, cy


def new_canvas():
    return WideCanvas(FW, FH)


VOICE = HERE / 'voice' / 'lines.json'
if VOICE.exists():
    LINES = json.loads(VOICE.read_text())
else:                                                   # before the voice exists: estimated lengths, for stills only
    LINES = []
    for k, x in enumerate(SC.LINES):
        ws = x[2].split()
        LINES.append(dict(key=f'L{k + 1}', text=x[2], dur=0.42 * len(ws) + 0.3,
                          words=[dict(w=w, t=0.42 * i, d=0.38) for i, w in enumerate(ws)]))

# ---------------------------------------------------------------- the people (the same looks as the three Shorts)
BHOLA = toon.Villager(skin='#b07a4e', kurta='#b39a63', lower='#8f7a4c', lower_kind='pants', hair='#1a1412', sleeves='full',
                      face='long', eye=0.72, collar='#6f5d36', cap='#2f4f8a')
KAKA = toon.Villager(skin='#9a6844', kurta='#7d7f86', lower='#3b3a40', lower_kind='pants', hair='#e4e0d8', sleeves='full',
                     face='round', eye=0.85, old=True, glasses=True, stubble=True, moustache='#ece8e0', scarf='#7a4b2a',
                     belly=0.8)
SHANKAR = toon.Villager(skin='#8e5c3a', kurta='#8c8a7a', lower='#5a584c', lower_kind='pants', hair='#141010', sleeves='full',
                        face='round', eye=0.9, moustache='#141010', cap='#262626')
NEWG = toon.Villager(skin='#c08a5c', kurta='#2e3b5c', lower='#8f7a4c', lower_kind='pants', hair='#2a1a10', sleeves='full',
                     face='round', eye=1.0, belly=0.6, moustache='#2a1a10', scarf='#a83232', collar='#b39a63')
SHADE = toon.Villager(skin='#15171c', kurta='#1c1f24', lower='#17191d', lower_kind='pants', hair='#08080a', sleeves='full',
                      face='long', eye=0.72, collar='#141619', cap='#141a26')
# Sharma aunty (new): short and round, an orange saree over a teal blouse, a grey bun, big glasses, milk packets.
AUNTY = toon.Villager(skin='#c48a5c', kurta='#2e8b7a', lower='#e07a2e', lower_kind='saree', hair='#6a625e', hair_style='bun',
                      scarf='#e07a2e', face='round', eye=1.05, glasses=True, belly=0.7)

DARK = (0.18, 0.23, 0.46)
TUBE = (0.78, 0.95, 1.0)
PALE = (0.75, 0.85, 1.0)
TORCH = (1.0, 0.9, 0.62)
B0 = dict(la1=10, la2=8, ra1=10, ra2=8, lean=0, head=0, brow=0.1, smile=0.1, look=0.0)


def read_wav(path):
    o = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'],
                       capture_output=True, check=True).stdout
    return np.frombuffer(o, np.int16).astype(np.float64) / 32768


# ================================================================== timeline
# a cut inside a line: line n -> [(word index, shot)]
SPLIT = {35: [(2, "flash")], 43: [(0, 'up'), (2, 'panic')], 48: [(3, 'gaten')], 51: [(4, 'site')], 53: [(4, 'hooks')],
         55: [(3, 'newg')], 56: [(4, 'fog')], 33: [(0, 'pages'), (5, 'kakac0')], 2: [(4, 'look4')], 22: [(2, 'up0')]}
PLACE = dict(street='building at night', look4='fourth floor', tease='her face', dusk='gate at dusk', out='gate at dusk',
             kakad='booth at dusk', bholad='gate close at dusk', night='gate at night', pov='gate at night', two='gate at night',
             tiffin='booth at night', think='booth at night', phone='booth at night', dark='booth at night', up0='booth at night',
             cat='wall with the cat', clock='clock', clock2='clock', reg='register', regend='register', drift='building at night',
             look='fourth floor', jump1='her face', jump2='her face', cling='gate at night', count='building at night',
             morn='building by day', court='courtyard by day', aunty='courtyard close', desk='gate by day', laugh='gate by day',
             pages='register by day', old='old register', write='register (404)', kakac0='booth by day', bholac='booth by day',
             kakac='booth by day', flash='stairwell (memory)', climbday='stairwell by day', roof='roof', roofc='roof close',
             plate='old plate', nightwalk='building at night', stairs='stairwell', up='stairs above 3', panic='stairs above 3',
             run='stairs above 3', door='door 404', room='room 404', gaten='gate at night', dawn='gate at dawn', bholaw='booth at dawn',
             kakaw='booth at dawn', kakaw2='booth at dawn', site='building site (memory)', wait='gate (memory)',
             hooks='caps on the wall', month='calendar', newg='gate at night (a month later)', fog='street in fog',
             guard='booth at night (new man)', face='his face', newphone='booth at night (new man)', kakahome="Kaka's room",
             final='fourth floor', street2='building at night', jumpend='his face')


def plan():
    t, T, lines, shots, n = 0.0, {}, [], [], 0
    for kind, who, txt, mood, shot, pre, post in SC.S:
        t += pre
        if kind == 'beat':
            T[who] = t
            shots.append(dict(id=shot, start=t))
            t += post
        else:
            n += 1
            Lr = LINES[n - 1]
            T[f'l{n}'] = t
            lines.append(dict(n=n, who=who, start=t, shot=shot, **Lr))
            shots.append(dict(id=shot, start=t))
            for wi, sid in SPLIT.get(n, []):
                ws = Lr['words']
                tt = t + (ws[min(wi, len(ws) - 1)]['t'] - 0.08 if wi > 0 else 0.0)
                shots.append(dict(id=sid, start=tt))
            t += Lr['dur'] + post
    T['card'] = t + 0.2
    T['end'] = T['card'] + EndText.LEN + 0.3
    shots.sort(key=lambda s: s['start'])
    merged = []
    for s in shots:                                   # one shot per run of the same view
        if merged and merged[-1]['id'] == s['id']:
            continue
        if merged and abs(merged[-1]['start'] - s['start']) < 1e-6:
            merged[-1] = s
            continue
        merged.append(s)
    for i, s in enumerate(merged):
        s['end'] = merged[i + 1]['start'] if i + 1 < len(merged) else T['end']
        s['place'] = PLACE[s['id']]
    return merged, lines, T


SHOTS, VLINES, T = plan()
TOTAL = T['end']
TALK = {}


def L(n):
    return VLINES[n - 1]


def ls(n):
    return VLINES[n - 1]['start']


def le(n):
    return VLINES[n - 1]['start'] + VLINES[n - 1]['dur']


def wt(n, k):
    ws = L(n)['words']
    return ls(n) + ws[min(k, len(ws) - 1)]['t']


def shot_of(sid):
    return next(s for s in SHOTS if s['id'] == sid)


def mouth(who, t):
    for Lr in VLINES:
        if Lr['who'] == who and Lr['start'] <= t < Lr['start'] + Lr['dur']:
            if Lr['n'] not in TALK:
                wav = HERE / 'voice' / f"{Lr['key']}.wav"
                TALK[Lr['n']] = toon.talk_curve(read_wav(wav), SR, FPS) if wav.exists() else \
                    np.abs(np.sin(np.arange(int(Lr['dur'] * FPS) + 1) * 0.9)) * 0.8
            cur = TALK[Lr['n']]
            return float(cur[min(len(cur) - 1, int((t - Lr['start']) * FPS))])
    return 0.0


def alive(P, t, ph=0.3, who='bhola'):
    m = mouth(who, t)
    P = dict(P)
    P['bob'] = P.get('bob', 0) + 4 * math.sin(2 * math.pi * t / 3.1 + ph) + 6 * m
    P['lean'] = P.get('lean', 0) + 0.8 * math.sin(2 * math.pi * t / 4.3 + ph)
    P['head'] = P.get('head', 0) + 1.5 * math.sin(2 * math.pi * t / 3.7 + ph) + 2.5 * m * math.sin(2 * math.pi * 2.2 * t)
    P['blink'] = max(P.get('blink', 0), toon.blink_at(t, ph))
    P['mouth'] = max(P.get('mouth', 0), m)
    return P


def talking_hand(P, who, t, n, side='ra', amp=1.0, ph=0.0):
    """While line n is spoken, the free hand talks."""
    if ls(n) <= t < le(n):
        k = min(1.0, (t - ls(n)) / 0.25) * min(1.0, (le(n) - t) / 0.25)
        P = dict(P)
        P[side + '1'] = P.get(side + '1', 10) + 40 * k * amp
        P[side + '2'] = P.get(side + '2', 8) + (40 + 26 * math.sin(2 * math.pi * 1.3 * t + ph)) * k * amp
    return P


def torch(c, hand, s, ang=-1.2, power=1.0):
    hx, hy = hand
    dx, dy = math.cos(ang), math.sin(ang)
    tip = (hx + dx * 70 * s, hy + dy * 70 * s)
    c.tube([(hx - dx * 30 * s, hy - dy * 30 * s), tip], 26 * s, '#3a3a40', 2.5)
    c.oval(tip[0], tip[1], 16 * s, 16 * s, mixc('#5a5a50', '#fff6d0', power), 2)
    return tip


def tube_power(t):
    """The gate's tube light: flickering from two o'clock while she comes, steady while she is at the desk, then
    dying in the 'dies' beat; a month later it flickers again."""
    if T['dies'] <= t < T['jump1'] + 2:
        return 0.0
    if T['dies'] - 0.5 <= t < T['dies']:
        return 1.0 if math.sin(t * 53.0) > 0.1 else 0.08
    if ls(14) + 1.2 <= t < T['pov'] + 2.1:
        for a, b in ((ls(14) + 1.6, ls(14) + 1.7), (T['pov'] + 0.1, T['pov'] + 0.28), (T['pov'] + 0.8, T['pov'] + 1.0),
                     (T['pov'] + 1.6, T['pov'] + 2.1)):
            if a <= t < b:
                return 0.06
        return 0.85 + 0.15 * (math.sin(t * 61.0) > 0)
    return 1.0 if (math.sin(t * 2.3) + math.sin(t * 7.1)) < 1.75 else 0.4


# ================================================================== walks (toon.Walker: one body that faces where it goes)
# dusk: Bhola comes in through the open gate with his bag and stops at the desk, turned to Kaka
DUSK_IN = toon.Walker([(T['dusk'] + 0.2, 640, 1250, 0.56), (T['dusk'] + 2.6, 720, 1610, 0.84, -0.3)], rest=-0.3)
# Kaka walks out through the gate after the joke, stops in the gateway and looks up
KAKA_GO = toon.Walker([(ls(9) + 0.2, 330, 1610, 0.84, 0.3), (ls(9) + 2.4, 640, 1260, 0.58), (le(9) + 0.6, 640, 1260, 0.58)])
# the night: Bhola walks from the booth door to his desk
NIGHT_WALK = toon.Walker([(T['night'] + 0.1, 140, 1560, 0.8), (T['night'] + 2.0, 400, 1600, 0.84, 0.15)], rest=0.15)
# 'cling': he backs along the wall to the booth corner with the torch, then crouches there
CLING = toon.Walker([(ls(25) - 0.1, 620, 1620, 0.84, 0.4), (ls(25) + 2.2, 260, 1600, 0.84, 0.3)], rest=0.3)
# morning: Bhola comes out from the stilts into the courtyard; Sharma aunty comes in from the right with the milk
MORN_WALK = toon.Walker([(T['morn'] + 0.1, 980, 1890, 0.5), (T['morn'] + 2.4, 700, 1890, 0.5, 0.0)])
AUNTY_IN = toon.Walker([(ls(28) - 1.2, 1650, 1960, 0.66), (ls(28) + 0.9, 1020, 1960, 0.66, -0.35)], rest=-0.35)
AUNTY_OUT = toon.Walker([(ls(31) + 0.3, 900, 2620, 1.85, -0.3), (le(31) + 0.5, 1900, 2620, 1.85)])
# the gate by day: Kaka comes in and stops at the desk, turned to Bhola
KAKA_IN = toon.Walker([(T['l32'] - 0.4 if False else ls(32) - 0.6, 640, 1250, 0.56), (ls(32) + 1.6, 760, 1600, 0.86, -0.3)], rest=-0.3)
# the stairwell by day: Bhola climbs, counting
_ys = [PL.stair_y(k) for k in (0.6, 4.5, 9.0, 13.0)]
CLIMB_DAY = toon.Walker([(ls(37), 540, _ys[0][0] + 60, 1.05), (le(37) + 0.3, 530, _ys[2][0], 1.05 * _ys[2][1] + 0.05)])
# the roof: out of the stair room door, across the roof to the tank
ROOF_WALK = toon.Walker([(ls(38) - 0.3, -500, 1500, 0.7), (ls(38) + 2.0, 560, 1640, 0.78, 0.3)], rest=0.3)
# night two: Bhola walks to the dark stair door, his back to us
NIGHT2 = toon.Walker([(ls(41) + 0.2, 860, 1900, 0.62), (ls(41) + 2.0, 560, 1820, 0.5), (le(41) + 0.1, 540, 1745, 0.36)])
CLIMB = toon.Walker([(ls(42), 540, _ys[0][0] + 60, 1.05), (ls(42) + 1.6, 520, _ys[1][0], 1.05 * _ys[1][1] + 0.05),
                     (le(42) + 0.3, 545, _ys[2][0], 1.05 * _ys[2][1] + 0.05)])
_y2, _y11 = PL.stair_y(2.5), PL.stair_y(11.0)
_fl = shot_of('flash')
SHANK = toon.Walker([(_fl['start'] + 0.1, 470, _y2[0], 0.74), (_fl['end'] - 0.1, 500, _y11[0], 0.74 * _y11[1] / _y2[1] + 0.04)])
# down the endless stairs, running towards us
_yr = PL.stair_y(13.0)
_rn = shot_of('run')
RUN = toon.Walker([(_rn['start'] + 0.05, 545, _yr[0], 1.05 * _yr[1] + 0.05), (_rn['end'] - 0.05, 520, 2350, 1.5)])
_gn = shot_of('gaten')
GATE_RUN = toon.Walker([(_gn['start'], 1500, 1680, 0.88), (_gn['start'] + 1.8, 420, 1610, 0.84, -0.2)], rest=-0.2)
# dawn: Kaka comes in through the open gate and stops beside the sleeping Bhola
KAKA_DAWN = toon.Walker([(T['dawn'] + 0.15, 660, 1250, 0.56), (ls(49) - 0.15, 640, 1610, 0.86, -0.3)], rest=-0.3)
KAKA_OUT = toon.Walker([(ls(54) + L(54)['dur'] * 0.55, 760, 1600, 0.86, -0.3), (shot_of('laugh')['end'] - 0.05, 640, 1260, 0.56)], rest=-0.3)
_ng = shot_of('newg')
NEWG_WALK = toon.Walker([(_ng['start'], 160, 1570, 0.8), (_ng['start'] + 0.9, 360, 1610, 0.84, 0.15)], rest=0.15)
_fg = shot_of('fog')
FOG_WALK = toon.Walker([(_fg['start'] + 0.2, 560, 1090, 0.2), (_fg['end'] - 0.05, 520, 1560, 0.66)])


# ================================================================== poses
def kaka_dusk(t):
    """At the desk at dusk: welcomes Bhola, taps the register, then laughs at the ghost joke."""
    P = dict(B0, smile=0.4, brow=0.0, look=0.4)
    P = track(t, [(T['dusk'], P), (ls(5), dict(P, smile=0.2)), (ls(5) + 0.4, dict(P, smile=0.0, brow=0.3, rf=40, ra2=-30)),
                  (le(5), dict(P, smile=0.0, brow=0.3, rf=30, ra2=-20)), (ls(7), dict(P, smile=1.0, brow=-0.2)),
                  (le(7), dict(P, smile=1.0, brow=-0.2, head=-8, la1=30, la2=-100)), (le(8) + 0.4, dict(P, smile=0.6))])
    P = alive(P, t, 1.1, 'kaka')
    if ls(7) <= t < le(8):                            # belly laugh
        P['bob'] += 7 * abs(math.sin(2 * math.pi * 3.0 * t))
        P['lean'] -= 4
    P = talking_hand(P, 'kaka', t, 4, 'la', 0.8)
    return P


def bhola_dusk(t):
    P = dict(B0, smile=0.5, brow=0.2)
    P = track(t, [(T['dusk'], P), (ls(6) - 0.1, P), (ls(6) + 0.3, dict(P, smile=0.6, brow=0.7, head=6, la1=30, la2=-90)),
                  (le(6), dict(P, smile=0.5, brow=0.8, head=6, la1=30, la2=-90)), (ls(8), dict(P, smile=-0.2, brow=1.0)),
                  (ls(8) + 0.4, dict(P, smile=-0.1, brow=1.0, ra1=150, ra2=110, head=-6)),       # scratching his head
                  (le(8), dict(P, smile=0.3, brow=0.8, ra1=150, ra2=110, head=-6)), (le(8) + 0.6, dict(P, smile=0.3))])
    P = alive(P, t)
    if ls(8) + 0.4 <= t < le(8):
        P['ra2'] += 10 * math.sin(2 * math.pi * 4 * t)
    return P


def bhola_desk_night(t):
    P = dict(B0, smile=0.2, look=-0.2)
    return alive(P, t)


def bhola_tiffin(t):
    """Close at the booth: opens his tiffin happily; on the clang he jumps (a take), torch up, then laughs."""
    clang = T['cat'] + 0.5
    hold = dict(B0, la1=30, la2=-100, ra1=30, ra2=-100, smile=0.8, brow=-0.2, look=-0.2, head=4)
    take = dict(B0, la1=120, la2=40, ra1=120, ra2=40, smile=-0.7, brow=1.0, bob=60, lean=-6, mouth=0.8, look=0.9)
    scared = dict(B0, la1=40, la2=-80, ra1=60, ra2=-20, smile=-0.6, brow=1.0, look=0.9, lean=-4, head=6)
    P = track(t, [(shot_of('tiffin')['start'], hold), (clang - 0.05, hold), (clang + 0.12, take), (clang + 0.4, dict(scared, bob=-12)),
                  (clang + 0.7, scared), (le(12), scared)])
    P = alive(P, t)
    if clang + 0.7 < t < le(12):
        P['bob'] += 2.5 * math.sin(2 * math.pi * 9 * t)
    return P


def bhola_think(t):
    P = track(t, [(ls(19), dict(B0, brow=0.6, smile=-0.2, look=0.6)), (ls(19) + 0.5, dict(B0, brow=0.8, smile=-0.3, la1=30, la2=-120, ra1=40, ra2=-130, head=8, look=0.3)),
                  (le(19), dict(B0, brow=0.9, smile=-0.4, la1=30, la2=-120, ra1=40, ra2=-130, head=10, look=0.7))])
    return alive(P, t)


def bhola_phone(t):
    ph = dict(B0, ra1=120, ra2=125, la1=14, la2=10, brow=0.5, smile=-0.1, look=-0.3, head=-4)
    shock = dict(ph, brow=1.0, smile=-0.7, look=0.0, head=2, lean=-5, mouth=0.35)
    up = dict(shock, head=-14, look=0.0, lean=-8, mouth=0.25, la1=24, la2=-20)
    P = track(t, [(ls(20), ph), (ls(21) + 0.6, ph), (ls(21) + 0.9, dict(shock, bob=16)), (ls(21) + 1.2, dict(shock, bob=-6)),
                  (ls(22), shock), (ls(22) + 1.2, up), (T['four'], up)])
    P = alive(P, t)
    if t > ls(21) + 0.9:
        P['bob'] += 2.2 * math.sin(2 * math.pi * 9 * t)
    return P


def bhola_two(t):
    take = T['pov'] + 2.35
    rest = dict(B0, la1=14, la2=10, ra1=14, ra2=10, brow=0.9, smile=-0.5, look=1.0, head=4)
    P = track(t, [(shot_of('two')['start'], dict(B0, look=0.0)), (take - 0.08, dict(B0, look=0.6, bob=-8)),
                  (take + 0.12, dict(rest, la1=120, la2=40, ra1=120, ra2=40, bob=60, lean=-6, mouth=0.8, brow=1.0)),
                  (take + 0.35, dict(rest, la1=60, la2=-60, ra1=60, ra2=-60, bob=-14, lean=-4, mouth=0.5)),
                  (take + 0.6, dict(rest, la1=40, la2=-80, ra1=40, ra2=-80, bob=0)), (ls(16) - 0.1, dict(rest, la1=40, la2=-80, ra1=40, ra2=-80)),
                  (ls(16) + 0.3, dict(rest, la1=20, la2=10, ra1=70, ra2=-10, look=0.4, head=-3, smile=0.0)),
                  (shot_of('two')['end'], dict(rest, la1=20, la2=10, ra1=70, ra2=-10, look=0.4, head=-3, smile=0.0))])
    P = alive(P, t)
    P['bob'] += 2.5 * math.sin(2 * math.pi * 9 * t) * (t > take + 0.6)
    return P


def bhola_dark(t):
    look = track(t, [(T['dies'], 0.0), (ls(24) - 0.3, 0.0), (ls(24) + 0.8, 0.95), (T['jump1'], 1.0)])
    return dict(B0, ra1=120, ra2=125, la1=14, la2=10, brow=1.0, smile=-0.7, look=look, blink=0.0,
                lean=-3 + 1.3 * math.sin(2 * math.pi * 9.0 * t), mouth=0.25 + 0.08 * math.sin(2 * math.pi * 2.6 * t),
                head=track(t, [(T['dies'], -6.0), (T['dies'] + 0.6, -2.0), (T['jump1'] - 0.5, 0.0), (T['jump1'], 8.0)]) + 1.2 * math.sin(2 * math.pi * 8.5 * t),
                bob=5 * math.sin(2 * math.pi * 2.6 * t))


def bhola_cling(t):
    a = ls(25) + 2.2
    P = track(t, [(ls(25), dict(B0, rf=60, ra2=-10, brow=1.0, smile=-0.6, look=0.6)), (a, dict(B0, rf=60, ra2=-10, brow=1.0, smile=-0.6, look=0.6)),
                  (a + 0.5, dict(B0, rf=70, ra2=-20, la1=40, la2=-110, brow=1.0, smile=-0.6, look=0.4, bob=-90, lean=-4))])
    P = alive(P, t)
    P['bob'] += 2.2 * math.sin(2 * math.pi * 8.5 * t)
    return P


def bhola_morn(t):
    P = dict(B0, look=0.0, head=track(t, [(T['morn'] + 2.4, 0.0), (T['morn'] + 2.9, -14.0), (ls(28), -16.0), (ls(28) + 0.6, 0.0)]),
             brow=0.7, smile=-0.2)
    return alive(P, t)


def bhola_court(t):
    P = track(t, [(ls(28) - 1.0, dict(B0, brow=0.6, smile=-0.2, head=-12)), (ls(28) + 0.4, dict(B0, brow=0.8, smile=-0.2, look=0.6, la1=20)),
                  (ls(29) + 0.3, dict(B0, brow=0.9, smile=-0.3, look=0.6, rf=40, ra2=-20, head=-8)), (le(29), dict(B0, brow=0.9, smile=-0.3, look=0.6, rf=50, ra2=-10, head=-12))])
    return alive(P, t)


def aunty_pose(t):
    P = dict(B0, la1=24, la2=-100, smile=0.4, brow=-0.2, look=-0.5)
    P = track(t, [(ls(28) - 1.5, P), (ls(28) + 0.2, dict(P, ra1=60, ra2=-60, brow=-0.5, smile=0.2)),
                  (ls(30), dict(P, ra1=60, ra2=-60, brow=0.6, smile=0.1, head=8)), (ls(30) + 0.6, dict(P, ra1=120, ra2=60, brow=0.8, smile=0.9, head=-6)),
                  (le(30), dict(P, ra1=110, ra2=70, brow=0.6, smile=1.0, head=-8)), (ls(31) + 0.3, dict(P, ra1=70, ra2=-90, brow=-0.6, smile=0.3)),
                  (le(31), dict(P, ra1=40, ra2=-60, smile=0.4))])
    P = alive(P, t, 0.8, 'aunty')
    if ls(30) + 0.6 <= t < le(30):                    # laughing, the hand waving
        P['bob'] += 6 * abs(math.sin(2 * math.pi * 3.2 * t))
        P['ra2'] += 18 * math.sin(2 * math.pi * 2.5 * t)
    P = talking_hand(P, 'aunty', t, 28, 'ra', 0.6, 0.4)
    return P


def bhola_desk_day(t):
    a = ls(32)
    P = track(t, [(a - 0.8, dict(B0, brow=0.7, smile=-0.3, look=0.3)), (a + 0.4, dict(B0, rf=70, ra2=-10, la1=18, brow=0.9, smile=-0.4, lean=4, look=0.6)),
                  (a + 1.2, dict(B0, rf=40, ra2=-30, la1=18, brow=0.9, smile=-0.4, lean=6, head=6, look=0.2)),
                  (le(32), dict(B0, rf=55, ra2=-20, la1=60, la2=-40, brow=1.0, smile=-0.5, lean=3, look=0.6))])
    return alive(P, t)


def kaka_desk_day(t):
    P = track(t, [(ls(32) - 0.6, dict(B0, smile=0.2, brow=0.0)), (ls(32) + 1.6, dict(B0, smile=0.0, brow=0.3, head=-4)),
                  (le(32), dict(B0, smile=-0.2, brow=0.6, head=-8, lf=20, look=-0.3))])
    return alive(P, t, 1.1, 'kaka')


def kaka_close(t, hard=False):
    rest = dict(B0, brow=0.6, smile=-0.3, look=-0.4, head=-3)
    P = track(t, [(t - 1, rest), (t + 1, rest)])
    P = dict(rest)
    for n in (33, 35, 51, 53):
        if ls(n) - 0.3 <= t < le(n) + 0.5:
            u = (t - ls(n)) / max(0.1, L(n)['dur'])
            P.update(la1=40 + 15 * math.sin(u * 3), la2=-70, head=-6 + 4 * math.sin(u * 5))
    if hard:
        P.update(brow=-0.4, smile=-0.6, look=0.0, head=-8, lean=9, la1=30, la2=-80)
    P = alive(P, t, 1.1, 'kaka')
    return P


def bhola_close(t, n, mood='afraid'):
    if mood == 'afraid':
        P = track(t, [(ls(n) - 0.2, dict(B0, brow=0.7, smile=-0.3, look=0.5)), (ls(n) + 0.3, dict(B0, brow=1.0, smile=-0.5, lean=4, look=0.6, la1=35, la2=-100)),
                      (le(n), dict(B0, brow=1.0, smile=-0.5, lean=5, look=0.7, la1=34, la2=-110, head=5))])
    else:                                              # firm
        P = track(t, [(ls(n) - 0.2, dict(B0, brow=0.9, smile=-0.4, look=0.5)), (ls(n) + 0.3, dict(B0, brow=1.0, smile=-0.5, lean=4, look=0.6, la1=35, la2=-90)),
                      (le(n), dict(B0, brow=0.7, smile=-0.6, lean=6, look=0.7, la1=60, la2=-40, head=4))])
    return alive(P, t)


def climb_pose(t, who='bhola', torch_=True):
    P = dict(B0, lean=6, head=4 * math.sin(t * 1.3), brow=0.8)
    if torch_:
        P.update(rf=60, ra2=-10)
    return alive(P, t, 0.7, who)


def panic_pose(t):
    a = shot_of('panic')['start']
    up = dict(B0, rf=80, ra2=-20, la1=24, la2=-40, head=-14, brow=1.0, smile=-0.6, look=0.0, lean=-4, mouth=0.3)
    P = track(t, [(a, dict(up, head=-6)), (a + 0.5, up), (a + 1.1, dict(up, look=0.7, head=-10)), (a + 1.7, dict(up, look=-0.6, head=-12)),
                  (shot_of('panic')['end'], dict(up, look=0.0, head=-16))])
    P = alive(P, t)
    P['bob'] += 2.4 * math.sin(2 * math.pi * 8.5 * t)
    return P


def bhola_roof(t):
    P = track(t, [(ls(38) - 0.3, dict(B0, brow=0.4, smile=0.0)), (ls(38) + 2.0, dict(B0, brow=0.5, smile=0.1, look=0.3)),
                  (ls(38) + 2.6, dict(B0, brow=0.4, smile=0.3, la1=70, la2=40, ra1=70, ra2=40, look=-0.3)),
                  (le(38), dict(B0, brow=0.6, smile=0.2, la1=60, la2=30, ra1=60, ra2=30, look=0.4))])
    return alive(P, t)


def bhola_roofc(t):
    P = track(t, [(ls(40) - 0.2, dict(B0, brow=0.9, smile=-0.4, la1=40, la2=-125, ra1=40, ra2=-125, head=8)),
                  (le(40), dict(B0, brow=1.0, smile=-0.6, la1=40, la2=-125, ra1=40, ra2=-125, head=12, look=0.3))])
    P = alive(P, t)
    P['bob'] += 1.6 * math.sin(2 * math.pi * 8 * t)
    return P


def bhola_run_pose(t):
    return alive(dict(B0, brow=1.0, smile=-0.7, lean=6, head=3 * math.sin(t * 7)), t)


def bhola_gate_pose(t):
    a = _gn['start'] + 1.8
    run = dict(B0, brow=1.0, smile=-0.6, lean=4, headturn=0.0)
    bent = dict(B0, brow=1.0, smile=-0.6, lean=14, head=8, la1=22, ra1=22, la2=-10, ra2=-10, mouth=0.4, headturn=0.0)
    P = track(t, [(_gn['start'], run), (a, run), (a + 0.35, bent), (a + 1.2, dict(bent, lean=9)),
                  (a + 1.6, dict(bent, lean=4, head=-4, headturn=0.8, brow=1.0)), (_gn['end'], dict(bent, lean=4, head=-4, headturn=0.8))])
    P = alive(P, t)
    if t > a:
        P['bob'] += 7 * math.sin(2 * math.pi * 2.2 * t)
    return P


def bhola_sleep_pose(t):
    sl = dict(B0, lean=-6, head=16, blink=1.0, smile=0.0, brow=0.0, la1=28, la2=-115, ra1=28, ra2=-115, mouth=0.2)
    a = ls(49) + 0.45
    up = dict(B0, bob=-60, head=-6, blink=0.0, brow=1.0, smile=-0.4, la1=70, ra1=70, la2=20, ra2=20, mouth=0.5)
    P = track(t, [(T['dawn'], sl), (a, sl), (a + 0.12, up), (a + 0.4, dict(up, bob=10, head=-2, la1=40, ra1=40, mouth=0.2)),
                  (a + 0.8, dict(B0, brow=0.8, smile=-0.3, look=0.5, la1=20, ra1=20)), (le(49) + 1, dict(B0, brow=0.8, smile=-0.3, look=0.5, la1=20, ra1=20))])
    P = alive(P, t)
    if t < a:
        P['bob'] += 5 * math.sin(2 * math.pi * 0.4 * t)
        P['blink'] = 1.0
    return P


def kaka_dawn_pose(t):
    a = ls(49)
    P = track(t, [(T['dawn'], dict(B0, smile=0.1)), (a - 0.2, dict(B0, smile=0.0, brow=0.3)),
                  (a + 0.2, dict(B0, lf=50, lean=5, brow=0.4)), (a + 0.6, dict(B0, lf=45, lean=5, brow=0.4, head=4)),
                  (le(49) + 1, dict(B0, lf=10, brow=0.5, smile=-0.1))])
    return alive(P, t, 1.1, 'kaka')


def laugh_pose_b(t):
    a = ls(54)
    P = track(t, [(a - 0.3, dict(B0, smile=0.4, brow=0.2)), (a + 0.2, dict(B0, smile=1.0, brow=-0.1, head=-10, lean=-6, ra1=90, ra2=40)),
                  (a + 0.8, dict(B0, smile=1.0, head=-4, lean=-2, ra1=70, ra2=60, la1=30, la2=-90)),
                  (le(54), dict(B0, smile=0.8, head=-2, la1=40, la2=-110, ra1=60, ra2=30)), (le(54) + 1, dict(B0, smile=0.3, brow=0.5, la1=20, ra1=20))])
    P = alive(P, t)
    if a < t < a + 1.3:
        P['bob'] += 6 * math.sin(2 * math.pi * 5 * t)
    return P


def laugh_pose_k(t):
    P = alive(dict(B0, smile=-0.3, brow=0.7, look=-0.4, head=-4), t, 1.1, 'kaka')
    if ls(54) < t < le(54):
        P['head'] += 5 * math.sin(2 * math.pi * 0.9 * (t - ls(54)))
    return P


def newg_pose(t):
    a = _ng['start'] + 0.7
    yawn = dict(B0, la1=150, la2=40, ra1=150, ra2=40, head=-10, mouth=1.0, blink=1.0, lean=-4)
    P = track(t, [(_ng['start'], dict(B0, smile=0.1)), (a, dict(B0)), (a + 0.4, yawn), (a + 1.1, dict(yawn, head=-12)),
                  (a + 1.5, dict(B0, la1=20, ra1=20, smile=0.2)), (_ng['end'], dict(B0, la1=20, ra1=20, smile=0.2))])
    return alive(P, t, 0.5, 'newg')


def guard_pose(t):
    a = shot_of('guard')['start']
    fr = dict(B0, brow=1.0, smile=-0.6, look=-0.6, lean=-6, la1=30, la2=-100, mouth=0.5, head=-4)
    P = track(t, [(a, dict(B0, brow=0.6, look=-0.5, smile=0.0)), (a + 0.3, fr), (shot_of('guard')['end'], dict(fr, look=-0.7))])
    P = alive(P, t, 0.5, 'newg')
    P['bob'] += 2.4 * math.sin(2 * math.pi * 8.5 * t)
    return P


def newphone_pose(t):
    P = dict(B0, ra1=120, ra2=125, la1=30, la2=-100, brow=1.0, smile=-0.6, look=-0.5, head=-3)
    P = alive(P, t, 0.5, 'newg')
    P['bob'] += 2.0 * math.sin(2 * math.pi * 8.5 * t)
    return P


def kaka_home_pose(t):
    P = track(t, [(ls(60) - 0.6, dict(B0, ra1=120, ra2=125, brow=0.5, smile=-0.2, look=0.3, head=6)),
                  (ls(60) + 0.4, dict(B0, ra1=120, ra2=125, brow=1.0, smile=-0.6, look=0.0, head=-2, la1=30, la2=-90)),
                  (le(60) + 1, dict(B0, ra1=120, ra2=125, brow=1.0, smile=-0.7, look=0.0, head=-4, la1=30, la2=-100))])
    return alive(P, t, 1.1, 'kaka')


# ================================================================== frames
def grade_night(img, c, glows=(), k=1.0, tint=DARK, vignette=0.6):
    return toon.night(img, k, tint=tint, vignette=vignette, glows=list(glows))


def day_grade(img):
    return toon.night(img, 0.12, tint=(1.0, 0.96, 0.86), vignette=0.5)


def dawn_grade(img):
    return toon.night(img, 0.3, tint=(1.0, 0.78, 0.62), vignette=0.6)


def dusk_grade(img):
    return toon.night(img, 0.4, tint=(1.0, 0.72, 0.66), vignette=0.55)


def sepia(img, t):
    x = img.astype(np.float32).mean(axis=2, keepdims=True)
    x = x * np.array((1.08, 0.9, 0.66), np.float32) * (0.92 + 0.05 * math.sin(t * 37) + 0.03 * math.sin(t * 91))
    h, w = img.shape[:2]
    X, Y = np.meshgrid(np.linspace(-1, 1, w, dtype=np.float32), np.linspace(-1, 1, h, dtype=np.float32))
    v = 1 - 0.55 * np.clip(np.sqrt(X * X + Y * Y * 0.7) - 0.35, 0, 1)
    return np.clip(x * v[..., None] + 14, 0, 255).astype(np.uint8)


def face_jump(c, lt, t, who='her'):
    c.vgrad(0, 1920, '#0a0c14', '#05060a')
    uu = ease_out(min(1.0, lt / 0.16))
    shake = math.exp(-lt * 3)
    c.cam(1.0, 540, 960)
    if who == 'her':
        sc = 0.42 + 0.3 * uu + 0.03 * min(lt, 1.2)
        PL.shawl_face(c, 540 + 10 * math.sin(lt * 70) * shake, 960 + 40 * (1 - uu), sc, t, open_=0.2 + 0.8 * uu,
                      tilt=-6 + 5 * math.sin(lt * 37) * shake, reveal=0.4 + 0.6 * uu)
    else:
        sc = 0.5 + 0.36 * uu + 0.03 * min(lt, 1.2)
        PL.bhola_ghost(c, 540 + 10 * math.sin(lt * 70) * shake, 900 + 60 * (1 - uu), sc, t, reveal=0.4 + 0.6 * uu,
                       open_=0.2 + 0.8 * uu, tilt=-6 + 5 * math.sin(lt * 37) * shake)
    return toon.night(c.out(), 0.45, tint=(0.62, 0.7, 0.95), vignette=0.9), 0.8 * math.exp(-lt / 0.07)


def scene(t):
    s = next((x for x in SHOTS if x['start'] <= t < x['end']), SHOTS[-1])
    sid, lt = s['id'], t - s['start']
    d = max(0.1, s['end'] - s['start'])
    u = ease(min(1.0, lt / d))
    c = new_canvas()
    flash = 0.0
    pw = tube_power(t)

    if sid in ('street', 'street2'):                    # cold open: the block at night, the camera rising
        c.cam(0.62 + 0.06 * u, 540, 1350 - 260 * u)
        PL.building(c, t)
        img = grade_night(c.out(), c, [(*scr(c, 540, 1300), 700 * c.z, (1.0, 0.85, 0.55), 0.35), (*scr(c, 1560, 220), 200 * c.z, PALE, 0.4),
                                       (*scr(c, 1230, 1256), 260 * c.z, (1.0, 0.82, 0.5), 0.5)])
    elif sid in ('look4', 'look', 'final'):             # the fourth floor that is not there, her (and later him) in a window
        if sid == 'look4':
            c.cam(0.8 + 0.08 * u, 560, 760 - 60 * u)
            lit = ease(min(1.0, lt / 0.8))
            wave = 0.4 + 0.3 * math.sin(t * 1.4)
            four = True
        elif sid == 'look':
            c.cam(0.85 + 0.12 * u, 560, 1150 - 420 * ease(min(1.0, lt / 1.6)))
            lit = ease(min(1.0, max(0.0, (t - T['four'] - 0.9) / 0.5)))
            wave = ease(min(1.0, max(0.0, (t - T['four'] - 1.5) / 0.8)))
            four = True
        else:
            c.cam(0.7 + 0.25 * u, 560, 1000 - 450 * u)
            a2 = wt(62, 4)
            lit = ease(min(1.0, max(0.0, (t - a2) / 0.6)))
            wave = 0.5 + 0.3 * math.sin(t * 1.2)
            four = t >= a2 - 0.3

        def her(c_, wx, wy):
            if lit > 0.05:
                if sid == 'final':
                    PL.shawl_woman(c_, wx - 22, wy + 40, 200, t, hand=wave)
                    SHADE.draw(c_, wx + 30, wy + 46, 0.2, t=t, **dict(B0, la1=6, ra1=6, smile=0.0))
                else:
                    PL.shawl_woman(c_, wx, wy + 40, 210, t, hand=wave)
        PL.building(c, t, fourth=four, lit4=lit, her=her)
        img = grade_night(c.out(), c, [(*scr(c, 650, 390), 230 * c.z, (0.85, 0.95, 1.0), 0.9 * lit), (*scr(c, 1560, 220), 200 * c.z, PALE, 0.3)],
                          tint=(0.15, 0.2, 0.42))
        if sid == 'look' and T['four'] + 0.9 <= t < T['four'] + 1.2:
            flash = 0.25 * (1 - (t - T['four'] - 0.9) / 0.3)
        if sid == 'look4' and lt < 0.3 and lt > 0.05:
            flash = 0.15
    elif sid in ('tease', 'jump1', 'jump2'):
        if sid == 'tease':                              # a glimpse of her face (never white on the first frames)
            img, fl = face_jump(c, max(0.0, lt - 0.35), t)
            flash = fl if lt >= 0.35 else 0.0
            if lt < 0.35:
                img = (img.astype(np.float32) * 0.25).astype(np.uint8)
        else:
            img, flash = face_jump(c, lt, t)
    elif sid in ('face', 'jumpend'):
        if sid == 'face':
            c.vgrad(0, 1920, '#0a0e18', '#05070c')
            c.cam(1.0, 540, 960)
            for x in range(-900, 2000, 140):
                c.stroke([(x, 0), (x, 1920)], 18, '#0e1214')
            p2 = 0.8 + 0.2 * (math.sin(t * 27) > 0.0)
            rev = max(0.06, min(1.0, lt / 0.8) * p2)
            PL.bhola_ghost(c, 540, 1000 - 30 * u, 0.62 + 0.08 * u, t, reveal=rev, open_=0.6 * mouth('bholaghost', t), tilt=-4 + 3 * math.sin(t * 0.9))
            img = toon.night(c.out(), 0.5, tint=(0.6, 0.7, 0.9), vignette=0.9, glows=[(960, 1050, 800, TUBE, 0.35)])
        else:
            img, flash = face_jump(c, lt, t, 'him')
    elif sid in ('dusk', 'out'):                        # the handover at dusk
        c.cam(0.92 + 0.04 * u, 600, 1150)
        PL.gate_set(c, t, open_=1.0, power=0.6, mode='dusk')
        if sid == 'dusk':
            BHOLA.draw(c, t=t, **DUSK_IN.at(t), **bhola_dusk(t))
            KAKA.draw(c, 330, 1610, 0.86, turn=0.3, t=t, **kaka_dusk(t))
            # his cloth bag
        else:
            w = KAKA_GO.at(t)
            P = dict(B0, smile=0.4)
            if t > ls(9) + 2.4:
                P.update(head=-16, smile=-0.2, brow=0.6)
                w['back'] = False
                w['turn'] = 0.0
            KAKA.draw(c, t=t, **w, **alive(P, t, 1.1, 'kaka'))
            BHOLA.draw(c, 330, 1610, 0.84, turn=0.3, t=t, **alive(dict(B0, smile=0.3, ra1=40, ra2=-60, look=0.4), t))
        img = dusk_grade(c.out())
    elif sid in ('kakad', 'bholad'):                    # close-ups at dusk, turned to each other
        if sid == 'kakad':
            c.cam(1.0 + 0.04 * u, 640, 1150)
            PL.day_backdrop(c, t, 'left', 'dusk')
            KAKA.draw(c, 480, 2640, 1.85, turn=0.3, t=t, **kaka_dusk(t))
        else:
            c.cam(1.0 + 0.04 * u, 500, 1150)
            PL.day_backdrop(c, t, 'right', 'dusk')
            BHOLA.draw(c, 640, 2620, 1.85, turn=-0.3, t=t, **bhola_dusk(t))
        img = dusk_grade(c.out())
    elif sid in ('night', 'pov', 'two', 'cling', 'gaten', 'newg'):
        things = []
        open_ = 0.0
        lamp = 1.0
        if sid == 'night':
            c.cam(0.9 + 0.06 * u, 560, 1130)
        elif sid == 'pov':                              # from his desk towards the gate: she comes nearer in the dark beats
            c.cam(0.86 + 0.06 * u, 620, 1080)
            open_ = ease(min(1.0, max(0.0, (t - T['pov'] - 1.4) / 0.6)))
            if T['pov'] + 0.28 <= t < T['pov'] + 0.8:
                things.append(lambda c_: PL.shawl_woman(c_, 640, 1110, 300, t))
            elif T['pov'] + 1.0 <= t < T['pov'] + 1.6:
                things.append(lambda c_: PL.shawl_woman(c_, 610, 1236, 640, t))
        elif sid == 'two':
            c.cam(0.8 + 0.03 * u, 580, 1070)
            open_ = 1.0
        elif sid == 'cling':
            c.cam(1.0 + 0.08 * u, 420, 1180)
            lamp = 0.6 + 0.4 * (math.sin(t * 0.7) > -0.5)
        elif sid == 'gaten':
            c.cam(0.95 + 0.04 * u, 600, 1150)
        else:
            c.cam(0.95 + 0.04 * u, 520, 1150)
        p2 = pw if sid in ('night', 'pov', 'two') else (0.5 + 0.5 * (math.sin(t * 23) > -0.3) if sid != 'newg' else 0.85 + 0.15 * math.sin(t * 31))
        PL.gate_set(c, t, open_=open_, power=p2, mode='night', things=things, lamp_on=lamp)
        glow_extra = []
        if sid == 'night':
            BHOLA.draw(c, t=t, **NIGHT_WALK.at(t), **bhola_desk_night(t))
        elif sid == 'two':
            BHOLA.draw(c, 330, 1610, 0.84, turn=0.3, t=t, **bhola_two(t))
            PL.shawl_woman(c, 800, 1560, 1040, t, lift=10 + 6 * math.sin(t * 1.7), tilt=-4 + 2 * math.sin(t * 0.9))
        elif sid == 'cling':
            w = CLING.at(t)
            info = BHOLA.draw(c, t=t, **w, **bhola_cling(t))
            ang = -0.6 + 0.9 * math.sin(t * 1.3)
            tp = torch(c, info['hand_r'], w['s'], ang)
            glow_extra = [(*scr(c, tp[0] + 300 * math.cos(ang), tp[1] + 300 * math.sin(ang)), 380 * c.z, TORCH, 0.8),
                          (*scr(c, *tp), 120 * c.z, TORCH, 0.6)]
        elif sid == 'gaten':
            w = GATE_RUN.at(t)
            info = BHOLA.draw(c, t=t, **w, **bhola_gate_pose(t))
            tp = torch(c, info['hand_r'], w['s'], 1.3)
            glow_extra = [(*scr(c, *tp), 200 * c.z, TORCH, 0.6)]
        elif sid == 'newg':
            NEWG.draw(c, t=t, **NEWG_WALK.at(t), **newg_pose(t))
        img = grade_night(c.out(), c, PL.tube_glow(c, p2, lamp) + glow_extra)
    elif sid in ('tiffin', 'think', 'phone', 'dark', 'up0'):
        c.cam(1.0 + 0.05 * u, 620, 1150)

        def draw(her_a, P, prop):
            c.vgrad(0, 1920, '#17223e', '#0d1322')
            c.poly([(-1300, 0), (420, 0), (420, 2300), (-1300, 2300)], '#4f6676', 0)
            c.poly([(-200, 300), (380, 300), (380, 330), (-200, 330)], mixc('#59606a', '#f4fbff', pw), 3)
            c.poly([(-300, 500), (100, 500), (100, 900), (-300, 900)], '#18202c', 3)
            c.stroke([(-100, 500), (-100, 900)], 3)
            for k in range(10):
                x = 560 + k * 100
                c.stroke([(x, 500), (x, 1500)], 10, '#1b2322')
            c.stroke([(480, 760), (1600, 760)], 12, '#1b2322')
            c.oval(1000 + (30 * t) % 400 - 200, 1250, 520, 60, '#26304a', 0)
            if her_a > 0:
                PL.shawl_face(c, 1080 - 30 * her_a, 860 + 30 * (1 - her_a), 0.42, t, open_=0.05, tilt=10, reveal=0.25 * her_a)
            info = BHOLA.draw(c, 450, 2620, 1.85, turn=0.2, t=t, **P)
            if prop == 'phone':
                PL.phone_prop(c, info['hand_r'], 1.85, skin=BHOLA.skin)
            elif prop == 'tiffin':
                hx = (info['hand_l'][0] + info['hand_r'][0]) / 2
                hy = (info['hand_l'][1] + info['hand_r'][1]) / 2
                if t < T['cat'] + 0.5:
                    PL.tiffin(c, (hx, hy), 1.85, t)
            elif prop == 'torch':
                torch(c, info['hand_r'], 1.85, -0.3)
            return c.out()

        if sid == 'tiffin':
            P = bhola_tiffin(t)
            prop = 'tiffin' if t < T['cat'] + 0.5 else 'torch'
            if t >= T['cat'] + 0.5:
                P = dict(P, ra1=max(P['ra1'], 70), ra2=min(P['ra2'], -20))
            img = grade_night(draw(0.0, P, prop), c, [(*scr(c, 90, 315), 1000 * c.z, TUBE, 0.9 * pw)])
        elif sid == 'think':
            img = grade_night(draw(0.0, bhola_think(t), None), c, [(*scr(c, 90, 315), 1000 * c.z, TUBE, 0.9 * pw)])
        elif sid in ('phone', 'up0'):
            img = grade_night(draw(0.0, bhola_phone(t), 'phone'), c, [(*scr(c, 90, 315), 1000 * c.z, TUBE, 0.9 * pw),
                                                                       (*scr(c, 560, 1500), 360, (0.7, 0.85, 1.0), 0.3)])
        else:
            a = ease((t - ls(24) + 0.6) / 1.6)
            P = bhola_dark(t)
            im = draw(0.0, P, 'phone').astype(np.float32)
            if a > 0:
                c.im[:] = 0
                im = im * (1 - a) + draw(a, P, 'phone').astype(np.float32) * a
            pb = 1.0 if t < T['dies'] + 0.5 else 0.0
            img = toon.night(im.astype(np.uint8), 1.0, tint=(0.14, 0.18, 0.38) if pw < 0.2 else DARK,
                             glows=[(*scr(c, 90, 315), 1000 * c.z, TUBE, 0.9 * pw), (*scr(c, 560, 1500), 420, (0.7, 0.85, 1.0), 0.25 + 0.2 * pb),
                                    (*scr(c, 1080, 860), 360, PALE, 0.25 * a)])
    elif sid == 'cat':                                  # the boundary wall at night: a cat, a tin can, then paratha
        c.cam(1.45 + 0.05 * u, 1250, 900)
        clang = T['cat'] + 0.5
        canx = 1160 + 30 * ease(min(1.0, max(0.0, (t - clang + 0.3) / 0.3)))
        cany = 870 + 330 * ease(min(1.0, max(0.0, (t - clang) / 0.3)) ** 2) if t > clang else 870
        eat = ease(min(1.0, max(0.0, (t - ls(13) - 1.0) / 0.5)))
        arch = 1.0 if clang - 0.2 < t < clang + 0.8 else 0.0

        def catf(c_):
            PL.cat(c_, 1320, 886, 1.0, t, look=-0.8 if t < ls(13) else 0.0, eat=eat, arch=arch)
            if t >= ls(13) + 0.3:                       # half a paratha flies onto the wall
                k = ease(min(1.0, (t - ls(13) - 0.3) / 0.5))
                px, py = 900 + 330 * k, 980 - 200 * math.sin(math.pi * k) - 100 * k
                c_.oval(px, py, 40, 14, '#d9a65a', 2.5, rot=3 * k)
            PL.tin_can(c_, canx, cany, 0.9, rot=0.0 if t < clang else min(2.5, (t - clang) * 6))
        PL.gate_set(c, t, open_=0.0, power=pw, mode='night', cat=catf)
        img = grade_night(c.out(), c, PL.tube_glow(c, pw) + [(*scr(c, 1300, 820), 140 * c.z, (0.85, 1.0, 0.6), 0.35)])
    elif sid in ('clock', 'clock2'):
        c.cam(1.0 + 0.1 * u, 540, 860)
        PL.clock(c, t + (0 if sid == 'clock' else 7), 2.0)
        p2 = pw if sid == 'clock' else 0.8
        img = toon.night(c.out(), 0.8, tint=(0.4, 0.5, 0.7), vignette=0.8, glows=[(960, 120, 1100, TUBE, 0.5 * p2)])
    elif sid == 'reg':                                  # her pale hand writes "Flat 404"
        c.cam(1.45 + 0.08 * u, 640, 820)
        rows = [('8/12', 'R. Sharma', '102', '9:40', cv2.FONT_HERSHEY_SCRIPT_SIMPLEX, '#2a3a6a'),
                ('8/12', 'Gupta ji', '301', '11:15', cv2.FONT_HERSHEY_SCRIPT_SIMPLEX, '#2a3a6a'),
                ('9/12', 'Courier', '203', '6:30', cv2.FONT_HERSHEY_SCRIPT_SIMPLEX, '#2a3a6a')]
        prog = min(1.0, max(0.0, (lt - 0.3) / max(0.8, d - 0.9)))
        px, py = PL.register_page(c, t, rows, live=('10/12', 'Flat 404', '', '2:00'), prog=prog, hand=True)
        PL.her_hand_writing(c, px, py)
        img = toon.night(c.out(), 0.9, tint=DARK, vignette=0.75, glows=[(500, 100, 1400, TUBE, 0.95 * pw)])
    elif sid in ('drift', 'nightwalk'):
        c.cam(0.92 + 0.06 * u, 620, 1400)
        PL.building(c, t)
        glows = [(*scr(c, 540, 1530), 260 * c.z, (1.0, 0.85, 0.55), 0.3), (*scr(c, 1230, 1256), 260 * c.z, (1.0, 0.82, 0.5), 0.5)]
        if sid == 'drift':
            hx = 1200 - 660 * ease(min(1.0, lt / (d - 0.4)))
            k = max(0.0, 1 - max(0.0, (lt - (d - 1.0)) / 0.8))
            if k > 0:
                keep = c.im.copy()
                PL.shawl_woman(c, hx, 1760, 330, t, lift=10 + 5 * math.sin(t * 2))
                c.im = (keep * (1 - k) + c.im * k).astype(np.uint8)
        else:
            w = NIGHT2.at(t)
            info = BHOLA.draw(c, t=t, **w, **alive(dict(B0, rf=50, ra2=-10, brow=0.7), t))
            tp = torch(c, info['hand_r'], w['s'], -1.7)
            glows.append((*scr(c, tp[0], tp[1] - 80), 260 * c.z, TORCH, 0.8))
        img = grade_night(c.out(), c, glows)
    elif sid == 'count':                                # over his shoulder: he counts the floors, pre-dawn
        c.cam(0.75 + 0.04 * u, 640, 1200)
        PL.building(c, t)
        P = alive(dict(B0, head=-14, rf=120, ra2=-10, brow=1.0), t)
        k = int(max(0, (t - ls(26))) / 0.55)
        P['rf'] = 120 + 14 * math.sin(2 * math.pi * 1.8 * t) if t < le(26) else 60
        BHOLA.draw(c, 80, 2360, 1.25, back=True, t=t, **P)
        img = toon.night(c.out(), 0.9, tint=(0.3, 0.34, 0.6), glows=[(*scr(c, 540, 1300), 700 * c.z, (1.0, 0.85, 0.55), 0.3)])
    elif sid in ('morn', 'court'):
        if sid == 'morn':
            c.cam(0.66 + 0.02 * u, 600, 1250 - 60 * u)
        else:
            c.cam(1.15 + 0.04 * u, 860, 1560)
        PL.building(c, t, day=True)
        if sid == 'morn':
            BHOLA.draw(c, t=t, **MORN_WALK.at(t), **bhola_morn(t))
        else:
            BHOLA.draw(c, 700, 1960, 0.62, turn=0.35, t=t, **bhola_court(t))
            info = AUNTY.draw(c, t=t, **AUNTY_IN.at(t), **aunty_pose(t))
            milk(c, info['hand_l'], 0.66)
        img = day_grade(c.out())
    elif sid == 'aunty':                                # Sharma aunty, close, comic
        c.cam(1.0 + 0.03 * u, 760, 1150)
        PL.building(c, t, day=True)
        c.poly([(-1300, 1100), (2400, 1100), (2400, 2400), (-1300, 2400)], (0, 0, 0), 0) if False else None
        if t < ls(31) + 0.3:
            info = AUNTY.draw(c, 900, 2620, 1.85, turn=-0.3, t=t, **aunty_pose(t))
        else:
            info = AUNTY.draw(c, t=t, **AUNTY_OUT.at(t), **aunty_pose(t))
        milk(c, info['hand_l'], 1.85)
        img = day_grade(c.out())
    elif sid in ('desk', 'laugh'):
        c.cam(0.95 + 0.04 * u, 560, 1150)
        PL.gate_set(c, t, open_=1.0, power=0.0, mode='day')
        if sid == 'desk':
            KAKA.draw(c, t=t, **KAKA_IN.at(t), **kaka_desk_day(t))
            BHOLA.draw(c, 330, 1610, 0.84, turn=0.3, t=t, **bhola_desk_day(t))
        else:
            KAKA.draw(c, t=t, **KAKA_OUT.at(t), **laugh_pose_k(t))
            BHOLA.draw(c, 330, 1610, 0.84, turn=0.3, t=t, **laugh_pose_b(t))
        img = day_grade(c.out())
    elif sid in ('pages', 'old', 'write', 'regend'):
        if sid == 'pages':                              # twenty years of nights: "404" in every hand
            c.cam(1.1 + 0.05 * u, 640, 700 + 600 * u)
            F = (cv2.FONT_HERSHEY_SCRIPT_SIMPLEX, cv2.FONT_HERSHEY_SCRIPT_COMPLEX, cv2.FONT_HERSHEY_SIMPLEX, cv2.FONT_HERSHEY_TRIPLEX)
            C = ('#2a3a6a', '#141018', '#7a1f1f', '#1f4a2a')
            years = ['14/11/06', '02/03/09', '19/07/11', '08/01/14', '25/09/16', '11/04/19', '30/12/21', '17/06/24', '10/12/26']
            rows = [(y, '', '404', '2:00', F[k % 4], C[(k * 3) % 4]) for k, y in enumerate(years)]
            PL.register_page(c, t, rows)
            img = day_grade(c.out())
        elif sid == 'old':
            c.cam(1.2 + 0.2 * u, 560, 780 - 60 * u)
            rows = [('12/11/06', 'Sharma ji', '102', '9:10', cv2.FONT_HERSHEY_SCRIPT_SIMPLEX, '#3a4a6a'),
                    ('13/11/06', 'Courier', '301', '4:40', cv2.FONT_HERSHEY_SCRIPT_SIMPLEX, '#3a4a6a'),
                    ('14/11/06', 'Shankar', '404', '2:00', cv2.FONT_HERSHEY_SCRIPT_COMPLEX, '#1a1010')]
            PL.register_page(c, t, rows, old=True)
            img = toon.night(c.out(), 0.35, tint=(0.9, 0.8, 0.6), vignette=0.8)
        elif sid == 'write':
            c.cam(1.3 + 0.1 * u, 620, 760)
            rows = [('14/11/06', 'Shankar', '404', '2:00', cv2.FONT_HERSHEY_SCRIPT_COMPLEX, '#1a1010')]
            prog = min(1.25, max(0.0, (lt - 0.3) / max(0.8, d - 0.9)))
            PL.register_page(c, t, rows, old=True, live=('11/12/26', 'Bhola', '', ''), prog=prog)
            img = toon.night(c.out(), 0.9, tint=(0.4, 0.5, 0.62), vignette=0.85, glows=[(960, 100, 1400, TUBE, 0.55 + 0.1 * math.sin(t * 40))])
        else:                                           # a month later: his own line, in his own hand
            c.cam(1.3 + 0.12 * u, 620, 820)
            rows = [('10/01/27', 'Milkman', '102', '5:30', cv2.FONT_HERSHEY_SCRIPT_SIMPLEX, '#2a3a6a'),
                    ('10/01/27', 'Courier', '204', '4:10', cv2.FONT_HERSHEY_SCRIPT_SIMPLEX, '#2a3a6a'),
                    ('11/01/27', 'Bhola', '404', '2:00', cv2.FONT_HERSHEY_SCRIPT_COMPLEX, '#141018')]
            PL.register_page(c, t, rows)
            img = toon.night(c.out(), 0.9, tint=DARK, vignette=0.85, glows=[(*scr(c, 420, 790), 420 * c.z, TUBE, 0.6)])
            if 0.6 < lt < 0.9:
                flash = 0.15
    elif sid in ('kakac0', 'kakac', 'bholac', 'bholaw', 'kakaw', 'kakaw2'):
        dawn = sid in ('bholaw', 'kakaw', 'kakaw2')
        mode = 'dawn' if dawn else 'day'
        if sid.startswith('bhola'):
            c.cam(1.0 + 0.04 * u, 640, 1150)
            PL.day_backdrop(c, t, 'left', mode)
            n = 34 if sid == 'bholac' else 50
            BHOLA.draw(c, 480, 2620, 1.85, turn=0.3, t=t, **bhola_close(t, n, 'afraid' if sid == 'bholac' else 'firm'))
        else:
            c.cam(1.0 + 0.04 * u, 520, 1150)
            PL.day_backdrop(c, t, 'right', mode)
            KAKA.draw(c, 680, 2640, 1.85 + (0.08 * u if sid == 'kakaw2' else 0.0), turn=-0.3, t=t, **kaka_close(t, hard=sid == 'kakaw2'))
        img = dawn_grade(c.out()) if dawn else day_grade(c.out())
        if sid == 'kakaw2':
            img = toon.night(img, 0.45, tint=(0.75, 0.68, 0.66), vignette=0.95)
    elif sid == 'flash':                                # the memory, in sepia: Shankar follows her up the stairs
        c.cam(0.78 + 0.05 * u, 540, 1180)

        def her_at(c_, edges):
            k = 16 + 4 * ease(lt / d)
            y, s_ = PL.stair_y(k)
            PL.shawl_woman(c_, 640 - 60 * ease(lt / d), y, 1000 * s_ * 1.15, t, lift=8)
        PL.stairwell(c, t, bulb=0.8, her_at=her_at)
        SHANKAR.draw(c, t=t, **SHANK.at(t), **climb_pose(t, 'shankar', False))
        img = sepia(toon.night(c.out(), 0.5, tint=(0.7, 0.7, 0.7), glows=[(960, 300, 600, (1.0, 0.9, 0.6), 0.5)]), t)
    elif sid in ('climbday', 'stairs'):
        w = (CLIMB_DAY if sid == 'climbday' else CLIMB).at(t)
        c.cam(0.75 + 0.05 * u, 560, min(1250, w['y'] - 500 * w['s'] + 200))
        bul = 0.0 if sid == 'climbday' else 0.75 + 0.25 * math.sin(t * 9) * (math.sin(t * 2.7) > 0.6)
        bx, by = PL.stairwell(c, t, bulb=bul, day=sid == 'climbday')
        info = BHOLA.draw(c, t=t, **w, **climb_pose(t, torch_=sid == 'stairs'))
        if sid == 'climbday':
            img = toon.night(c.out(), 0.2, tint=(1.0, 0.95, 0.85), vignette=0.6, glows=[(*scr(c, -270, 700), 700 * c.z, (1.0, 0.95, 0.8), 0.4)])
        else:
            hx, hy = info['hand_r']
            img = grade_night(c.out(), c, [(*scr(c, bx, by), 420 * c.z, (1.0, 0.86, 0.55), 0.7 * bul),
                                           (*scr(c, hx, hy - 300 * w['s']), 330 * c.z * w['s'] + 80, TORCH, 0.7)])
    elif sid == 'up':                                   # what he sees: the steps go on into the dark
        c.cam(0.85 + 0.25 * u, 540, 1100 - 260 * u)
        PL.stairwell(c, t, upper=True, bulb=0.0)
        tx = 540 + 120 * math.sin(t * 1.7)
        ty = 1250 - 260 * u + 60 * math.sin(t * 1.1)
        img = toon.night(c.out(), 1.0, tint=(0.1, 0.12, 0.24), vignette=0.9, glows=[(*scr(c, tx, ty), 300, TORCH, 1.0)])
    elif sid == 'panic':
        c.cam(1.0 + 0.05 * u, 640, 1150)
        PL.stairwell(c, t, upper=True, bulb=0.0)
        info = BHOLA.draw(c, 520, 2640, 1.85, turn=0.15, t=t, **panic_pose(t))
        tp = torch(c, info['hand_r'], 1.85, -1.3)
        img = toon.night(c.out(), 1.0, tint=(0.12, 0.14, 0.28), vignette=0.85,
                         glows=[(*scr(c, tp[0], tp[1] - 120), 520, TORCH, 0.85), (*scr(c, 520, 980), 380, TORCH, 0.45)])
    elif sid == 'run':
        c.cam(0.75, 540, 1250)
        PL.stairwell(c, t, upper=True, bulb=0.0)
        w = RUN.at(t)
        info = BHOLA.draw(c, t=t, **w, **bhola_run_pose(t))
        tp = torch(c, info['hand_r'], w['s'], 0.9 + 0.5 * math.sin(t * 9))
        img = toon.night(c.out(), 1.0, tint=(0.1, 0.12, 0.24), vignette=0.9,
                         glows=[(*scr(c, *tp), 360 * c.z * w['s'] + 140, TORCH, 0.95),
                                (*scr(c, w['x'], w['y'] - 640 * w['s']), 420 * c.z * w['s'] + 60, TORCH, 0.4)])
    elif sid == 'door':
        c.cam(0.95 + 0.12 * u, 540, 1000)
        op = ease(min(1.0, max(0.0, (t - wt(44, 4)) / 1.4)))
        PL.door404(c, t, op)
        tx, ty = 540 + 40 * math.sin(t * 2.3), 760 + 30 * math.sin(t * 1.7)
        img = toon.night(c.out(), 1.0, tint=(0.12, 0.14, 0.28), vignette=0.85,
                         glows=[(*scr(c, tx, ty), 340, TORCH, 0.95), (*scr(c, 600, 1050), 300 * c.z, TUBE, 0.5 * op)])
    elif sid == 'room':
        c.cam(0.95 + 0.2 * u, 540, 1000 + 140 * u)
        p2 = 0.45 + 0.4 * (math.sin(t * 31) > 0.3)
        PL.room404(c, t, rock=1.0 - 0.6 * u, power=p2)
        img = toon.night(c.out(), 1.0, tint=(0.2, 0.26, 0.4), vignette=0.8,
                         glows=[(*scr(c, 540, 380), 900 * c.z, TUBE, 0.6 * p2), (*scr(c, 470, 1262), 260 * c.z, TORCH, 0.6)])
    elif sid == 'roof':
        c.cam(0.72 + 0.04 * u, 450, 1250)
        PL.roof(c, t)
        BHOLA.draw(c, t=t, **ROOF_WALK.at(t), **bhola_roof(t))
        img = day_grade(c.out())
    elif sid == 'plate':
        c.cam(1.0 + 0.12 * u, 560, 900)
        dust = 1.0 - ease(min(1.0, max(0.0, (lt - 0.4) / 1.4)))
        PL.plate(c, t, dust)
        img = toon.night(c.out(), 0.25, tint=(0.95, 0.85, 0.7), vignette=0.75)
    elif sid == 'roofc':
        c.cam(1.0 + 0.04 * u, 640, 1150)
        PL.roof(c, t)
        info = BHOLA.draw(c, 520, 2620, 1.85, turn=0.15, t=t, **bhola_roofc(t))
        hx = (info['hand_l'][0] + info['hand_r'][0]) / 2
        hy = (info['hand_l'][1] + info['hand_r'][1]) / 2
        hy -= 170
        c.poly([(hx - 110, hy - 150), (hx + 110, hy - 160), (hx + 116, hy - 10), (hx - 104, hy)], '#a8862e', 4)
        PL.text(c, '404', hx - 80, hy - 40, 64, '#3a2a0c', 4)
        img = toon.night(day_grade(c.out()), 0.2, tint=(0.9, 0.88, 0.95), vignette=0.7)
    elif sid == 'dawn':
        c.cam(0.95 + 0.04 * u, 520, 1150)
        PL.gate_set(c, t, open_=1.0, power=0.0, mode='dawn')
        KAKA.draw(c, t=t, **KAKA_DAWN.at(t), **kaka_dawn_pose(t))
        BHOLA.draw(c, 250, 1610, 0.84, turn=0.3, t=t, **bhola_sleep_pose(t))
        img = dawn_grade(c.out())
    elif sid == 'site':
        c.cam(0.85 + 0.06 * u, 600, 1100 - 40 * u)
        PL.site(c, t)
        PL.shawl_woman(c, 650, 1720, 560, t, hand=0.5 + 0.2 * math.sin(t))
        img = sepia(day_grade(c.out()), t)
    elif sid == 'wait':
        c.cam(0.95, 560, 1150 - 40 * u)
        PL.gate_set(c, t, open_=0.0, power=0.0, mode='day')
        PL.shawl_woman(c, 700, 1590, 620, t)
        if 0.3 < lt / d < 0.65:
            toon.rain(c, t, n=260, box=(-700, 400, 1900, 1800))
        for k in range(10):
            lx = (190 * k + 40 * math.sin(t * 1.3 + k)) % 2200 - 500
            ly = (180 * t * (0.7 + 0.1 * k) + 260 * k) % 1300 + 500
            c.oval(lx, ly, 14, 7, '#5a7a3a', 1.5, rot=t * 2 + k)
        x = c.out().astype(np.float32) * (0.62 + 0.38 * math.cos(lt * 5.2))
        img = sepia(np.clip(x, 0, 255).astype(np.uint8), t)
    elif sid == 'hooks':
        c.cam(1.0 + 0.25 * u, 540 + 200 * u, 900 + 40 * u)
        PL.caps_wall(c, t)
        img = toon.night(c.out(), 0.6, tint=(0.6, 0.7, 0.85), vignette=0.85, glows=[(*scr(c, 766, 1030), 260 * c.z, TUBE, 0.35)])
    elif sid == 'month':
        c.cam(1.0 + 0.08 * u, 540, 860)
        PL.calendar(c, t, (lt - 0.3) / 0.9)
        img = toon.night(c.out(), 0.8, tint=(0.4, 0.5, 0.7), vignette=0.8, glows=[(960, 120, 1100, TUBE, 0.5)])
    elif sid == 'fog':
        c.cam(0.9 + 0.08 * u, 540, 1150)
        lamp = 1.0 - 0.7 * (math.sin(t * 13) > 0.85)

        def who(c_):
            SHADE.draw(c_, t=t, **FOG_WALK.at(t), **dict(B0, head=6, smile=0.0, brow=0.0, la1=6, ra1=6))
        PL.street_fog(c, t, lamp, who)
        fw = FOG_WALK.at(t)
        img = toon.night(c.out(), 1.0, tint=DARK, vignette=0.85,
                         glows=[(*scr(c, 762, 720), 420 * c.z, (0.9, 0.93, 1.0), 0.75 * lamp), (*scr(c, 560, 1150), 520 * c.z, (0.7, 0.78, 0.95), 0.35),
                                (*scr(c, fw['x'] + 60 * fw['s'], fw['y'] - 760 * fw['s']), 520 * c.z * fw['s'] + 40, (0.78, 0.84, 1.0), 0.7)])
    elif sid in ('guard', 'newphone'):
        c.cam(1.0 + 0.05 * u, 680, 1150)
        p2 = 0.5 + 0.5 * (math.sin(t * 29) > -0.2)
        PL.booth_night(c, t, p2)
        if sid == 'guard':
            NEWG.draw(c, 520, 2620, 1.85, turn=-0.2, t=t, **guard_pose(t))
        else:
            info = NEWG.draw(c, 520, 2620, 1.85, turn=0.2, t=t, **newphone_pose(t))
            PL.phone_prop(c, info['hand_r'], 1.85, skin=NEWG.skin)
        img = toon.night(c.out(), 1.0, tint=(0.22, 0.27, 0.46), vignette=0.8,
                         glows=[(*scr(c, 290, 233), 800, TUBE, 0.65 * p2), (*scr(c, 520, 900), 420, TUBE, 0.4 * p2)])
    elif sid == 'kakahome':
        c.cam(0.95 + 0.04 * u, 560, 1150)
        bx, by = PL.kaka_room(c, t)
        info = KAKA.draw(c, 620, 1680, 1.05, turn=0.2, t=t, **kaka_home_pose(t))
        PL.phone_prop(c, info['hand_r'], 1.05, skin=KAKA.skin)
        img = toon.night(c.out(), 0.85, tint=(0.35, 0.33, 0.45), vignette=0.8,
                         glows=[(*scr(c, bx, by), 700 * c.z, (1.0, 0.85, 0.55), 0.75), (*scr(c, 1260, 640), 300 * c.z, PALE, 0.35)])
    else:
        raise ValueError(sid)
    return img, s, flash


def milk(c, hand, s):
    """Two milk packets in her hand."""
    hx, hy = hand
    for k in range(2):
        c.blob([(hx - 30 * s + k * 26 * s, hy), (hx - 34 * s + k * 26 * s, hy + 70 * s), (hx - 4 * s + k * 26 * s, hy + 76 * s),
                (hx + 2 * s + k * 26 * s, hy + 4 * s)], '#eef4fa', 2.5, n=4)
        c.stroke([(hx - 28 * s + k * 26 * s, hy + 30 * s), (hx - 2 * s + k * 26 * s, hy + 32 * s)], 3 * s, '#2f6fd8')


class Composer:
    def __init__(self):
        self.badge = pill('रात की कहानी · पूरी कहानी', font(POP_B, 32))
        self.title = plain('फ़्लैट 404 की मेहमान', font(POP_B, 92), fg=(245, 242, 235, 255), stroke=9)
        self.handle = plain('@bablu.masterji', font(POP_M, 30), fg=(255, 255, 255, 150), stroke=2)
        self.card = EndText('NAYI KAHANI', 'MANGALVAAR SHAAM 6 BAJE')
        f = font(KALAM, 58)
        maxw = 1500
        self.subs = []
        for Lr in VLINES:
            ws = [w['w'] for w in Lr['words']]
            rows, space = layout_words(ws, f, maxw)
            for mw in range(maxw, 300, -30):
                r2, sp2 = layout_words(ws, f, mw)
                if len(r2) != len(rows):
                    break
                rows, space = r2, sp2
            states = [render_text_block(rows, space, f, (lambda i, k=k: RED + (255,) if i == k else (245, 242, 235, 255)), lh=78)
                      for k in range(-1, len(ws))]
            self.subs.append(dict(start=Lr['start'], end=Lr['start'] + Lr['dur'] + 0.15, times=[Lr['start'] + w['t'] for w in Lr['words']],
                                  states=states))

    def frame(self, t):
        img, s, flash = scene(t)
        x = img.astype(np.float32)
        lt = t - s['start']
        if t < 0.5:
            x *= t / 0.5
        elif lt < 0.1 and s['id'] not in ('jump1', 'jump2', 'jumpend', 'tease'):
            x *= 0.4 + 6 * lt
        if flash > 0:
            x = x * (1 - flash) + np.array((232, 240, 255), np.float32) * flash
        out = np.ascontiguousarray(np.clip(x, 0, 255).astype(np.uint8))
        if s['id'] in ('jump1', 'jump2', 'jumpend') or (s['id'] == 'tease' and lt > 0.35):
            l2 = lt if s['id'] != 'tease' else lt - 0.35
            dx, dy = int(16 * math.sin(l2 * 83) * math.exp(-l2 * 2.2)), int(12 * math.sin(l2 * 67 + 1) * math.exp(-l2 * 2.2))
            out = np.roll(np.roll(out, dx, axis=1), dy, axis=0)
        if t >= T['card']:
            out = self.end_card(out, t - T['card'])
        else:
            if s['id'] not in ('jump1', 'jump2', 'jumpend', 'tease'):
                blit(out, self.badge, FW // 2 - self.badge.shape[1] // 2, 30, 1.0)
            a = min(1.0, max(0.0, (t - 0.5) / 0.4), max(0.0, (T['tease'] - 0.1 - t) / 0.4))
            a = min(a, max(0.0, (shot_of('look4')['start'] + 0.3 - t) / 0.4))
            if a > 0 and t < T['tease']:
                blit(out, self.title, FW // 2 - self.title.shape[1] // 2, 170 - self.title.shape[0] // 2, a)
            for it in self.subs:
                if it['start'] - 0.05 <= t < it['end']:
                    k = sum(1 for v in it['times'] if v <= t) - 1
                    im = it['states'][k + 1]
                    fade = min(1.0, (t - it['start'] + 0.05) / 0.12, (it['end'] - t) / 0.12)
                    blit(out, im, FW // 2 - im.shape[1] // 2, 975 - im.shape[0] // 2, fade)
        blit(out, self.handle, FW - self.handle.shape[1] - 36, 26, 1.0)
        return out

    def end_card(self, frame, u):
        a = min(1.0, max(0.0, u / 0.35))
        x = frame.astype(np.float32)
        soft = cv2.GaussianBlur(x, (0, 0), 1 + 13 * a)
        out = np.ascontiguousarray((soft * (1 - 0.62 * a)).astype(np.uint8))
        sc = 1.0 + 0.04 * max(0.0, u)
        big = cv2.resize(self.card.big, None, fx=sc, fy=sc, interpolation=cv2.INTER_LINEAR)
        blit(out, big, FW // 2 - big.shape[1] // 2, 440 - big.shape[0] // 2, min(1.0, max(0.0, u / 0.3)))
        blit(out, self.card.sub, FW // 2 - self.card.sub.shape[1] // 2, 590, min(1.0, max(0.0, (u - 0.35) / 0.3)))
        return out


# ================================================================== sound
def ghost_voice(a):
    x = a + sfx.lp(a, 200) * 0.5
    x = x / (np.abs(x).max() + 1e-6) * 0.85
    return sfx.reverb(x, 0.42, sfx.IR_HALL)


def echo(x, wet=0.3):
    if x.ndim == 2:
        x = x.mean(axis=0)
    return sfx.reverb(x, wet, sfx.IR_HALL)


def creak(d=1.3, f0=190.0):
    tt = np.arange(int(d * SR)) / SR
    f = f0 * (1 + 0.25 * np.sin(2 * np.pi * 1.3 * tt) + 0.06 * np.sin(2 * np.pi * 17 * tt))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sign(np.sin(ph)) * 0.4 + np.sin(ph * 2.01) * 0.3
    x = sfx.bp(x, 300, 3500)
    env = np.clip(tt / 0.1, 0, 1) * np.clip((d - tt) / 0.3, 0, 1) * (0.6 + 0.4 * np.sin(2 * np.pi * 2.1 * tt) ** 2)
    return sfx.reverb(x * env * 0.5, 0.3, sfx.IR_HALL)


def bangles(g=1.0, seed=1):
    r = np.random.default_rng(seed)
    tt = np.arange(int(0.8 * SR)) / SR
    x = np.zeros(len(tt))
    for t0 in (0.0, 0.07, 0.32, 0.36):
        for f in (2350.0, 3120.0, 4410.0):
            uu = np.clip(tt - t0 - r.uniform(0, 0.01), 0, None)
            x += np.sin(2 * np.pi * f * (1 + r.uniform(-0.02, 0.02)) * uu) * np.exp(-uu / 0.09) * (uu > 0) * 0.15
    return sfx.reverb(x * g, 0.35, sfx.IR_HALL)


def scratch(d=1.5, seed=3):
    r = np.random.default_rng(seed)
    tt = np.arange(int(d * SR)) / SR
    x = sfx.bp(r.normal(0, 1, len(tt)), 2500, 7000)
    env = (0.5 + 0.5 * np.sin(2 * np.pi * 5.5 * tt + 2 * np.sin(2 * np.pi * 1.3 * tt))) ** 2
    return x * env * 0.12


def birds(d=1.6, seed=5):
    r = np.random.default_rng(seed)
    tt = np.arange(int(d * SR)) / SR
    x = np.zeros(len(tt))
    for t0 in r.uniform(0, max(0.1, d - 0.3), 6):
        uu = np.clip(tt - t0, 0, None)
        f = 3000 + 1300 * np.sin(2 * np.pi * 14 * uu) + r.uniform(-300, 300)
        ph = 2 * np.pi * np.cumsum(f) / SR
        x += np.sin(ph) * np.exp(-uu / 0.06) * (uu > 0) * 0.12
    return sfx.reverb(x, 0.2, sfx.IR_HALL)


def clang():
    """A tin can falling on the floor."""
    tt = np.arange(int(0.9 * SR)) / SR
    x = np.zeros(len(tt))
    for t0, g in ((0.0, 1.0), (0.18, 0.5), (0.3, 0.3)):
        uu = np.clip(tt - t0, 0, None)
        for f in (820.0, 1370.0, 2210.0, 3100.0):
            x += np.sin(2 * np.pi * f * uu) * np.exp(-uu / 0.08) * (uu > 0) * 0.18 * g
    return sfx.reverb(x, 0.2, sfx.IR_ROOM)


def meow():
    tt = np.arange(int(0.6 * SR)) / SR
    f = 700 + 300 * np.sin(np.pi * tt / 0.6)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = (np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph)) * np.sin(np.pi * tt / 0.6) ** 0.7 * 0.3
    return sfx.reverb(x, 0.15, sfx.IR_ROOM)


def ring(d=2.0):
    """A phone ringing at the other end (the new watchman's call)."""
    tt = np.arange(int(d * SR)) / SR
    on = ((tt % 1.0) < 0.4).astype(float)
    x = (np.sin(2 * np.pi * 425 * tt) * on) * 0.15
    return sfx.bp(x, 300, 3000)


def hum(d):
    tt = np.arange(int(d * SR)) / SR
    return (np.sin(2 * np.pi * 100 * tt) * 0.5 + np.sin(2 * np.pi * 200 * tt) * 0.25 + np.sin(2 * np.pi * 300 * tt) * 0.12) * 0.06


def mix():
    n = int(TOTAL * SR) + SR
    out = np.zeros((2, n))
    vo = np.zeros(n)

    def put(x, t, g=1.0, pan=0.0):
        s = int(max(0.0, t) * SR)
        if x.ndim == 1:
            x = np.stack([x, x])
        e = min(n, s + x.shape[1])
        if e > s:
            out[0, s:e] += x[0, :e - s] * g * (1 - max(0.0, pan))
            out[1, s:e] += x[1, :e - s] * g * (1 + min(0.0, pan))

    for Lr in VLINES:
        a = read_wav(HERE / 'voice' / f"{Lr['key']}.wav")
        if Lr['n'] in (24, 46):                        # her whisper at his ear
            wsp, lead = sfx.ghost_whisper(a)
            put(wsp, Lr['start'] - lead, 1.4, pan=0.55)
        elif Lr['who'] in ('ghost', 'bholaghost'):
            put(ghost_voice(a), Lr['start'], 1.4, pan=0.2)
        elif Lr['n'] == 21:                            # Kaka on the phone
            put(sfx.phone_voice(a), Lr['start'], 1.05, pan=-0.2)
        elif Lr['n'] == 47:                            # shouting in the stairwell
            put(echo(a, 0.3), Lr['start'], 1.0)
        else:
            put(sfx.voice(a), Lr['start'], 1.0)
        vo[int(Lr['start'] * SR):int((Lr['start'] + Lr['dur']) * SR)] = 1
    env = smooth(smooth(vo, int(SR * 0.12)), int(SR * 0.12))
    duck = 1 - 0.5 * np.clip(env, 0, 1)
    quiet = np.ones(n)                                 # silence before each big scare, and under the end card
    for a, b in ((T['dies'] + 0.1, T['jump1']), (ls(46) + L(46)['dur'] + 0.1, T['jump2']), (T['jumpend'] - 0.9, T['jumpend']),
                 (T['card'] + 0.6, TOTAL + 1)):
        quiet[int(a * SR):int(min(n, b * SR))] = 0.0
    quiet = smooth(quiet, int(SR * 0.25))
    nightm = np.ones(n)                                # crickets only at night
    for a, b in ((T['dusk'], T['night']), (T['morn'], ls(41)), (T['dawn'], shot_of('month')['start'])):
        nightm[int(a * SR):int(b * SR)] = 0.0
    nightm = smooth(nightm, int(SR * 0.3))
    cr = sfx.crickets(TOTAL)
    wd = sfx.wind(TOTAL, 0.5)
    dr = sfx.drone(TOTAL, [(T['dies'], T['jump1'] + 0.05)])
    m = min(n, cr.shape[1], wd.shape[1], dr.shape[1])
    fade = np.clip(np.arange(m) / (SR * 1.0), 0, 1)
    bed = (cr[:, :m] * 0.8 * nightm[:m] + wd[:, :m] * 0.28) * quiet[:m] + dr[:, :m] * 0.26 * nightm[:m] * quiet[:m]
    out[:, :m] += bed * duck[:m] * fade
    tn = sfx.tune(TOTAL + 1, 'eerie', seed=404)        # the same soft music-box tune as the three parts (seed 404)
    m2 = min(m, tn.shape[1])
    out[:, :m2] += tn[:, :m2] * 0.14 * quiet[:m2] * (1 - 0.35 * np.clip(env[:m2], 0, 1)) * fade[:m2]
    # --- cold open
    put(sfx.riser(1.8), T['tease'] - 1.45, 0.3)
    put(sfx.hit(), T['tease'] + 0.35, 0.8)
    put(sfx.strings(), T['tease'] + 0.35, 0.7)
    put(bangles(1.0, 9), ls(2) + 1.2, 0.3, pan=0.4)
    # --- dusk: birds, his steps, the laugh
    put(birds(2.0, 4), T['dusk'] + 0.2, 0.4)
    for k in range(4):
        put(sfx.footstep(0.6), T['dusk'] + 0.4 + k * 0.55, 0.35)
    for k in range(4):
        put(sfx.footstep(0.6), ls(9) + 0.4 + k * 0.5, 0.3, pan=0.2)
    put(sfx.sting(), le(9) - 0.6, 0.2)
    # --- midnight: steps, the clang, the meow
    for k in range(4):
        put(sfx.footstep(0.7), T['night'] + 0.3 + k * 0.48, 0.4)
    put(clang(), T['cat'] + 0.5, 0.9)
    put(sfx.whoosh(0.4), T['cat'] + 0.45, 0.4)
    put(meow(), ls(13) - 0.2, 0.5, pan=0.3)
    put(meow(), le(13) + 0.1, 0.35, pan=0.3)
    # --- two o'clock: the clock, the flicker, her bangles nearer each time, the take
    for k in range(4):
        put(sfx.click(), ls(14) + k * 1.0, 0.45)
    put(sfx.click(), ls(14) + 1.6, 0.3)
    put(bangles(1.0, 1), ls(14) + 2.0, 0.25, pan=0.4)
    put(sfx.sting(), T['pov'] + 0.28, 0.35)
    put(bangles(1.0, 2), T['pov'] + 0.9, 0.45, pan=0.2)
    put(sfx.strings(), T['pov'] + 1.0, 0.4)
    put(creak(1.3), T['pov'] + 1.4, 0.5, pan=0.1)
    put(sfx.heartbeat(4, 100), T['pov'] + 0.2, 0.45)
    put(sfx.hit(), T['pov'] + 2.12, 0.6)
    put(sfx.whoosh(0.5), T['pov'] + 2.35, 0.5)
    put(scratch(max(0.8, L(17)['dur'] - 0.4)), ls(17) + 0.3, 0.5)
    put(bangles(1.0, 3), le(16) + 0.1, 0.6, pan=0.3)
    put(sfx.choir(2.6), shot_of('drift')['start'] + 0.1, 0.25)
    put(sfx.heartbeat(6, 110), ls(21) + 0.8, 0.5)
    put(sfx.riser(1.6), T['four'] + 0.9 - 1.5, 0.35)
    put(sfx.strings(), T['four'] + 0.9, 0.6)
    put(sfx.sting(), T['four'] + 0.92, 0.45)
    put(sfx.click(), T['dies'] + 0.5, 0.8)
    put(bangles(1.0, 4), T['dies'] + 1.25, 0.7, pan=0.6)
    put(sfx.riser(1.4), T['jump1'] - 1.4, 0.35)
    put(sfx.hit(), T['jump1'], 1.0)
    put(sfx.strings(), T['jump1'], 1.0)
    put(sfx.sting(), T['jump1'], 0.6)
    # --- the rest of that night, the morning
    put(sfx.heartbeat(8, 96), ls(25) + 0.3, 0.35)
    put(birds(2.4, 5), T['morn'] + 0.2, 0.55)
    put(birds(1.6, 6), ls(28) + 0.5, 0.35)
    put(birds(1.8, 7), ls(30) + 0.2, 0.3)
    for k in range(4):
        put(sfx.footstep(0.5), ls(28) - 1.1 + k * 0.5, 0.3, pan=0.3)
    put(birds(1.6, 8), ls(32) - 0.5, 0.35)
    for k in range(4):
        put(sfx.footstep(0.6), ls(32) - 0.5 + k * 0.5, 0.3, pan=0.2)
    put(sfx.whoosh(0.6), shot_of('flash')['start'], 0.35)
    put(sfx.choir(2.4), shot_of('flash')['start'] + 0.2, 0.2)
    put(sfx.sting(), ls(36) + 0.4, 0.3)
    # --- the roof
    for k in range(int(L(37)['dur'] / 0.5)):
        put(echo(sfx.footstep(0.6), 0.25), ls(37) + 0.2 + k * 0.5, 0.3)
    put(birds(2.0, 9), ls(38), 0.45)
    put(sfx.wind(2.5, 0.6), T['plate'], 0.5)
    put(sfx.strings(), T['plate'] + 0.6, 0.3)
    put(sfx.choir(2.0), ls(40), 0.15)
    # --- night two: the climb, door 404, the room, the register
    for k in range(int((le(42) - ls(41)) / 0.5)):
        put(echo(sfx.footstep(0.7), 0.35), ls(41) + 0.3 + k * 0.5, 0.35)
    put(sfx.heartbeat(6, 120), ls(43), 0.5)
    put(sfx.riser(2.0), wt(44, 4) - 1.8, 0.3)
    put(creak(1.6, 150.0), wt(44, 4), 0.65)
    put(sfx.choir(2.4), ls(45), 0.25)
    for k in range(6):
        put(creak(0.35, 240.0), ls(45) + k * 0.65, 0.12)
    put(scratch(1.6, 4), T['write'] + 0.3, 0.6)
    put(sfx.riser(1.2), T['jump2'] - 1.2, 0.35)
    put(sfx.hit(), T['jump2'], 1.0)
    put(sfx.strings(), T['jump2'], 1.0)
    put(sfx.sting(), T['jump2'], 0.6)
    # --- the run, dawn, the truth
    for k in range(int((_gn['start'] - _rn['start']) / 0.28)):
        put(echo(sfx.footstep(0.8), 0.35), _rn['start'] + 0.1 + k * 0.28, 0.5)
    put(sfx.heartbeat(6, 132), _rn['start'] + 0.4, 0.45)
    put(bangles(1.0, 5), _rn['start'] + 1.0, 0.5, pan=-0.4)
    for k in range(6):
        put(sfx.footstep(0.7), _gn['start'] + 0.1 + k * 0.28, 0.45, pan=0.2)
    put(birds(2.0, 10), T['dawn'] + 0.2, 0.5)
    for k in range(4):
        put(sfx.footstep(0.6), T['dawn'] + 0.4 + k * 0.5, 0.35, pan=0.2)
    put(sfx.whoosh(0.6), shot_of('site')['start'], 0.35)
    put(sfx.choir(2.4), shot_of('site')['start'] + 0.2, 0.18)
    dw = L(52)['dur']
    put(sfx.rain(dw * 0.4), ls(52) + dw * 0.3, 0.3)
    put(bangles(0.8, 6), ls(52) + 0.6, 0.25, pan=0.3)
    put(sfx.sting(), shot_of('hooks')['start'] + 0.5, 0.35)
    put(birds(1.6, 11), ls(54) - 0.2, 0.35)
    # --- a month later
    put(sfx.whoosh(0.4), shot_of('month')['start'] + 0.4, 0.3)
    for k in range(2):
        put(sfx.footstep(0.6), _ng['start'] + 0.2 + k * 0.45, 0.35)
    for ts in np.arange(math.ceil(ls(56)), shot_of('fog')['start']):
        put(sfx.click(), float(ts), 0.5)
    nst = int((shot_of('fog')['end'] - shot_of('fog')['start'] - 0.3) / 0.62)
    for k in range(nst):
        put(echo(sfx.footstep(0.8), 0.4), shot_of('fog')['start'] + 0.3 + k * 0.62, 0.15 + 0.5 * k / max(1, nst - 1))
    put(sfx.heartbeat(5, 100), shot_of('fog')['start'] + 0.5, 0.45)
    put(sfx.strings(), shot_of('guard')['start'] + 0.05, 0.35)
    put(sfx.choir(2.0), ls(58), 0.18)
    put(bangles(1.0, 7), le(58) - 0.2, 0.45, pan=0.5)
    put(ring(1.6), ls(59) - 1.7, 0.4)
    put(sfx.heartbeat(4, 104), ls(60), 0.35)
    put(scratch(1.2, 5), T['regend'] + 0.2, 0.3)
    put(sfx.sting(), T['regend'] + 0.6, 0.4)
    put(sfx.choir(3.0), wt(62, 4), 0.25)
    put(bangles(1.0, 8), wt(62, 4) + 0.6, 0.45, pan=0.4)
    put(sfx.riser(1.2), T['jumpend'] - 1.2, 0.3)
    put(sfx.hit(), T['jumpend'], 1.0)
    put(sfx.strings(), T['jumpend'], 1.0)
    put(sfx.sting(), T['jumpend'], 0.6)
    out = np.tanh(out * 1.1) * 0.9
    return out[:, :int(TOTAL * SR)]


# ================================================================== main
NAME = 'Flat_404_ki_Mehmaan_Poori_Kahani_16x9.mp4'


def encode(frames, path):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{FW}x{FH}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', str(path)],
                         stdin=subprocess.PIPE)
    C = Composer()
    for i, k in enumerate(frames):
        p.stdin.write(C.frame(k / FPS).tobytes())
        if i % 300 == 0:
            print('frame', k, flush=True)
    p.stdin.close()
    if p.wait() != 0:
        raise SystemExit('encode failed')


def mux(vid):
    out = HERE / 'out'
    out.mkdir(exist_ok=True)
    write_wav(HERE / 'mix.wav', mix())
    final = out / NAME
    tmp = out / 'final.part.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(vid), '-i', str(HERE / 'mix.wav'), '-map', '0:v', '-map', '1:a',
                    '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                    '-shortest', '-movflags', '+faststart', str(tmp)], check=True)
    os.replace(tmp, final)
    print('done', final, round(TOTAL, 2))


def main(argv):
    cmd = argv[0] if argv else 'plan'
    nf = int(round(TOTAL * FPS))
    if cmd == 'plan':
        for s in SHOTS:
            print(f"{s['id']:9s} {s['start']:7.2f} {s['end']:7.2f} {s['end'] - s['start']:5.1f}  {s['place']}")
        for Lr in VLINES:
            print(f"  L{Lr['n']:<3d}{Lr['who']:10s}{Lr['start']:7.2f}-{Lr['start'] + Lr['dur']:7.2f}  {Lr['text'][:40]}")
        line, bad = variety(SHOTS, TOTAL, max_stay=30, max_shot=12)
        print(line)
        for b in bad:
            print('  FIX:', b)
        print('TOTAL', round(TOTAL, 1))
        return
    if cmd == 'stills':
        outd = HERE / 'stills16x9'
        outd.mkdir(exist_ok=True)
        C = Composer()
        for tv in [float(v) for v in argv[1].split(',')]:
            cv2.imwrite(str(outd / f't{tv:06.2f}.jpg'), cv2.cvtColor(C.frame(tv), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 85])
        return
    if cmd == 'video':
        vid = HERE / 'video_noaudio_16x9.mp4'
        encode(range(nf), vid)
        mux(vid)
    if cmd == 'chunk':
        k, N = int(argv[1]), int(argv[2])
        a, b = nf * k // N, nf * (k + 1) // N
        encode(range(a, b), HERE / f'chunk_{k}.mp4')
        print('chunk done', k)
    if cmd == 'join':
        N = int(argv[1])
        lst = HERE / 'chunks.txt'
        lst.write_text(''.join(f"file 'chunk_{k}.mp4'\n" for k in range(N)))
        vid = HERE / 'video_noaudio_16x9.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(lst), '-c', 'copy', str(vid)], check=True)
        mux(vid)


if __name__ == '__main__':
    main(sys.argv[1:])
