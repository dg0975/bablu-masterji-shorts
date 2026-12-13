"""Test sheets for the living backgrounds (anim/gn/life.py): look at them after any change to that module.

    python3 anim/tools/life_sheet.py work/life        # writes work/life_day0.jpg, _day1.jpg, _night0.jpg, ..., _room1.jpg

Each sheet is drawn at two moments, so you can see that things move: a village by day (clouds, birds, trees, a field,
smoke, washing, a pond, a cow, dogs, hens, people passing, butterflies, leaves, a fire, wind), a night (moon, stars,
bats, fog, fireflies, cats) and a room (fan, curtains, clock, lantern, bulb, dust, a cat).
"""
import sys
import time
from pathlib import Path

import cv2

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from gn import toon, life  # noqa: E402

W1 = toon.Villager(skin='#c68a5c', kurta='#a8326b', lower='#d9a441', lower_kind='saree', hair_style='bun', sleeves='half')
M1 = toon.Villager(skin='#b9794c', kurta='#e9e2d0', lower='#f1ecdf', turban='#c0392b', moustache='#1c1512')

def day(t):
    c = toon.Canvas(1080, 1920)
    c.vgrad(0, 1100, '#8fcdf0', '#dff1f7')
    life.clouds(c, t, y=240)
    life.birds(c, t, y=430, n=5)
    c.poly([(0, 1100), (1080, 1100), (1080, 1920), (0, 1920)], '#8fc46a', 0)
    life.field(c, 0, 1080, 1110, 1190, t)
    life.tree(c, 170, 1260, 620, t, 'round', seed=1)
    life.tree(c, 520, 1210, 520, t, 'palm', seed=2)
    life.tree(c, 880, 1250, 600, t, 'banyan', seed=3)
    life.tree(c, 680, 1290, 150, t, 'bush', seed=4)
    life.flag(c, 400, 1280, 300, t)
    life.smoke(c, 300, 1130, t)
    life.clothesline(c, 600, 1330, 1040, 1320, t)
    life.passerby(c, t, W1, y=1470, s=0.42, t0=-3.0, carry='pot')
    life.passerby(c, t, M1, x0=1220, x1=-140, y=1520, s=0.46, t0=-1.0, carry='bundle')
    life.water(c, 40, 420, 1560, 1680, t)
    life.grass(c, 0, 1080, 1560, t, n=12)
    life.cow(c, 700, 1700, 0.8, t)
    life.dog(c, 240, 1850, 0.9, t)
    life.dog(c, 520, 1870, 0.8, t, flip=True, color='#8a8a8a', walk=t * 1.6)
    life.hen(c, 880, 1860, 1.0, t)
    life.hen(c, 990, 1820, 0.9, t, flip=True, color='#f2efe6', seed=3)
    life.butterflies(c, t, box=(100, 1250, 980, 1500))
    life.leaves(c, t, n=8)
    life.fire(c, 120, 1760, t, 0.8)
    life.perched(c, 760, 1318, 1.0, t)
    life.perched(c, 930, 1312, 0.9, t, color='#8a6a4a', seed=2)
    life.gust(c, t, n=3, box=(0, 600, 1080, 1000))
    return c

def night(t):
    c = toon.Canvas(1080, 1920)
    c.vgrad(0, 1100, '#0d1530', '#27345a')
    life.stars(c, t)
    life.moon(c, 820, 300, 90, t)
    life.bats(c, t)
    c.poly([(0, 1100), (1080, 1100), (1080, 1920), (0, 1920)], '#1f3a34', 0)
    life.tree(c, 200, 1280, 700, t, 'banyan', seed=3, leaf='#1f4a2c', trunk='#3a2a1e')
    life.fog(c, t, 1150, 1500)
    life.fireflies(c, t)
    life.cat(c, 760, 1500, 1.0, t)
    life.cat(c, 540, 1700, 1.2, t, flip=True, color='#d98a3a', eyes='#7fd66a')
    # indoors strip
    c.poly([(0, 1740), (1080, 1740), (1080, 1920), (0, 1920)], '#d8b98a', 3)
    return c

def room(t):
    c = toon.Canvas(1080, 1920)
    c.vgrad(0, 1920, '#e7cf9e', '#d8b98a')
    c.poly([(0, 1500), (1080, 1500), (1080, 1920), (0, 1920)], '#a97c50', 3)
    life.fan(c, 540, 260, t)
    life.curtain(c, 120, 520, 170, 460, t)
    life.curtain(c, 300, 520, 170, 460, t, side=-1, color='#3f8fc4')
    life.clock(c, 820, 520, t)
    life.lantern(c, 300, 0, t, 330)
    life.bulb(c, 700, 0, t, 300, lit=0.5 + 0.5 * (int(t * 7) % 2))
    life.motes(c, t)
    life.cat(c, 880, 1500, 1.0, t, color='#f2efe6', eyes='#6ab0e8')
    return c

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else 'work/life'
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    for name, fn in (('day', day), ('night', night), ('room', room)):
        t0 = time.time()
        for i, t in enumerate((1.0, 1.6)):
            c = fn(t)
            cv2.imwrite(f'{out}_{name}{i}.jpg', cv2.cvtColor(c.out(), cv2.COLOR_RGB2BGR))
        print(name, round((time.time() - t0) / 2, 2), 's a frame; life:', sorted(c.stats['life']))
