"""Test sheets for the cartoon people (anim/gn/toon.py): look at them after any change to toon.Villager.

    python3 anim/tools/rig_sheet.py work/rig        # writes work/rig_poses.jpg, _turn.jpg, _back.jpg, _walk.jpg

poses: a few people from the front in three poses (joins at the shoulders, elbows and knees).
turn:  each person turned from the left side view to the right side view (face, hair, ears, feet).
back:  the same people from behind.
walk:  six moments of one walk cycle in a three-quarter view, a side view and from the front.
Every figure must read as one body: no part with its own ring of outline, nothing folding over itself.
"""
import sys
from pathlib import Path

import cv2

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from gn import toon  # noqa: E402

PEOPLE = [toon.Villager(skin='#c98d5f', kurta='#2f7fc1', lower='#f4f0e6', scarf='#c0392b'),
          toon.Villager(skin='#b9794c', kurta='#7a4a2c', lower='#f1ecdf', turban='#2e8b57', moustache='#f2efe8', old=True, sleeves='full'),
          toon.Villager(skin='#b67d54', kurta='#24424e', lower='#2b2f3a', lower_kind='pants', sleeves='full', face='long', eye=0.7,
                        stubble=True, collar='#172a31'),
          toon.Villager(skin='#c68a5c', kurta='#a8326b', lower='#d9a441', lower_kind='saree', hair_style='bun', sleeves='half'),
          toon.Villager(skin='#b07a4e', kurta='#b39a63', lower='#8f7a4c', lower_kind='pants', sleeves='full', cap='#3b4a6b',
                        moustache='#1a1412', belly=0.7, glasses=True)]


def sheet(path, rows, s=0.56, dx=176, x0=100):
    """rows: [(person or list of people, [pose, pose, ...]), ...]"""
    c = toon.Canvas(1080, 1920)
    c.vgrad(0, 1920, '#cfe6f2', '#eef3e6')
    for r, (who, poses) in enumerate(rows):
        y = int(1920 / len(rows) * (r + 1)) - 30
        c.poly([(0, y), (1080, y), (1080, y + 14), (0, y + 14)], '#9fb58a', 0)
        for k, pose in enumerate(poses):
            v = who[k % len(who)] if isinstance(who, (list, tuple)) else who
            v.draw(c, x0 + k * dx, y, s, t=1.0, **pose)
    cv2.imwrite(path, cv2.cvtColor(c.out(), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])
    print(path)


def main(out):
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    four = PEOPLE[:4]
    sheet(out + '_poses.jpg', [(four, [dict()] * 4),
                               (four, [dict(la1=60, la2=40, ra1=20, ra2=-110, step=0.9, lean=4, mouth=0.6)] * 4),
                               (four, [dict(la1=140, la2=20, ra1=35, ra2=-95, step=-0.9, head=8, look=0.8, brow=0.8)] * 4)], s=0.62, dx=260, x0=150)
    turns = [dict(turn=u) for u in (-1.0, -0.6, -0.3, 0.3, 0.6, 1.0)]
    sheet(out + '_turn.jpg', [(p, turns) for p in PEOPLE], s=0.36)
    sheet(out + '_back.jpg', [(PEOPLE, [dict(back=True)] * 5), (PEOPLE, [dict(back=True, walk=0.1)] * 5)], s=0.6, dx=205, x0=120)
    phases = [0.0, 0.125, 0.25, 0.375, 0.5, 0.625]
    sheet(out + '_walk.jpg', [(PEOPLE[0], [dict(turn=0.62, walk=p) for p in phases]), (PEOPLE[2], [dict(turn=1.0, walk=p) for p in phases]),
                              (PEOPLE[1], [dict(turn=0.0, walk=p) for p in phases])])


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'work/rig')
