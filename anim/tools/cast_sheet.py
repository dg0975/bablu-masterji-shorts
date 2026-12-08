"""Cast sheet: the character rigs on a plain grey card in flat light, so a character can be checked against
the owner's reference art (art/stories/<story>/00_cast.jpg) before any shot is rendered.

    python3 anim/tools/cast_sheet.py <out_dir> [side] [front] [woman] [lying]     (no names = all panels)

Each panel is a 1080x1920 JPEG. Add a panel here for every new character.
"""
import math
import sys
from pathlib import Path

import cv2
import numpy as np

ANIM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ANIM))
from gn.core import Painter                      # noqa: E402
from gn.geom import rect                         # noqa: E402
from gn import people as pp, rigs                # noqa: E402
from gn.people import Tx                         # noqa: E402

W, H = 1080, 1920
LIGHT = (-0.55, -0.83)


def card(seed):
    p = Painter(W, H, seed=seed, ambient=(0.80, 0.80, 0.82))
    p.fill(rect(0, 0, W, H), '#8f8b82')
    p.stains(rect(0, 0, W, H), '#4a463f', cover=0.4, scale='L', opacity=0.16, soft=0.6)
    snap = p.snapshot()
    p.restore(snap, seed=seed)                   # same drawing mode as an animation frame
    return p


def done(p):
    return p.finish(desat=0.1, vignette=0.25, bloom=0.0)


def side():
    p = card(41)
    for x, P in ((290, rigs.side_pose(y=14, lean=4, eyes='open')),
                 (780, rigs.side_pose(y=40, lean=8, eyes='wide', brow=1.0, mouth='open', fnx=190, ffx=-230,
                                      foot_f=-18, sh_n=-24, el_n=24, sh_f=24, el_f=18))):
        T = Tx(x, 940, 0.72)
        with p.figure(light=LIGHT, anchor=T.pt(0, 0)):
            rigs.rohan_side(p, T, P)
    return done(p)


def front():
    p = card(42)
    T = Tx(540, 520, 1.5)
    with p.figure(light=LIGHT, anchor=T.pt(0, 400)):
        pp.rohan_torso_front(p, T, np.random.default_rng(2))
        pp.rohan_head_front(p, T.about(0, 130, 2), expr='scared', rng=np.random.default_rng(1), shade_side=1,
                            gaze=(-5, -1))
    return done(p)


def woman():
    p = card(43)
    for x, face, reach in ((330, 'profile', 0.0), (800, 'front', 0.7)):
        T = Tx(x, 330, 0.74)
        with p.figure(light=LIGHT, anchor=T.pt(0, 900)):
            pp.woman_standing(p, T, np.random.default_rng(31), reach=reach, face=face)
    return done(p)


def lying():
    p = card(44)
    for y, kw in ((560, dict()), (1500, dict(sit=79.0, lift=0.2, knees=0.8, push=1.0, hug=1.0, eyes='wide'))):
        T = Tx(110, y, 0.44)
        with p.figure(light=LIGHT, anchor=T.pt(880, 20)):
            rigs.rohan_lying_anim(p, T, **kw)
    return done(p)


PANELS = dict(side=side, front=front, woman=woman, lying=lying)

if __name__ == '__main__':
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for name in (sys.argv[2:] or list(PANELS)):
        img = PANELS[name]()
        cv2.imwrite(str(out / f'cast_{name}.jpg'), cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
        print('cast', name, flush=True)
