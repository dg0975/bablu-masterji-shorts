"""The recurring "Birbal se Tez?" cast (Akbar-Birbal folk tales), made 16 Dec 2026 for `stories/moral-birbal-chhoti-lakeer`.
Our own looks, never a TV serial's. Later Akbar-Birbal stories reuse this file unchanged, so the people look the same.

    from cast import akbar_birbal as ab
    info = ab.AKBAR.draw(c, x, y, ab.SCALE['akbar'], t=t, **pose);  ab.royal(c, info, ab.SCALE['akbar'], t)

AKBAR needs `royal()` after every draw (pearls and the turban jewel with its plume).
"""
import math

from gn import toon

# Akbar: gold turban with a white plume and a red jewel, maroon jama, bottle-green sash, round face, thick moustache,
# a little royal belly, a string of pearls.
AKBAR = toon.Villager(skin='#c48a5c', kurta='#7a1f3d', lower='#f2e6c8', lower_kind='pants', hair='#2a1d16', turban='#f2b632',
                      moustache='#2a1d16', face='round', sleeves='full', scarf='#2e6b4f', belly=0.35, eye=0.95)
# Birbal: red turban, white angrakha, mustard trousers, teal stole, long face, neat moustache.
BIRBAL = toon.Villager(skin='#b9794c', kurta='#f4efe2', lower='#d9b55a', lower_kind='pants', hair='#1c1512', turban='#d9534f',
                       moustache='#1c1512', face='long', sleeves='full', scarf='#2a9d8f', eye=1.0)
# Chhote Lal: the plump, over-eager court clerk (comic relief). Small white turban, round glasses, green kurta, dhoti.
CHHOTE = toon.Villager(skin='#d49a6a', kurta='#5a9a48', lower='#f4f0e6', lower_kind='dhoti', hair='#1c1512', turban='#f6efdc',
                       moustache='#3a2a20', face='round', sleeves='half', belly=0.85, eye=1.15, glasses=True)
# courtiers and a guard for the background
SABHA1 = toon.Villager(skin='#b07650', kurta='#3f74c4', lower='#efe6cf', turban='#f2efe6', moustache='#e9e6df', old=True,
                       face='long', sleeves='full')
SABHA2 = toon.Villager(skin='#c98d5f', kurta='#e8872a', lower='#f4f0e6', turban='#7c5aa8', moustache='#1c1512', face='round',
                       sleeves='full', belly=0.4)
GUARD = toon.Villager(skin='#a86e44', kurta='#2e5a8a', lower='#e9dfc6', lower_kind='pants', turban='#c0392b', moustache='#1c1512',
                      face='long', sleeves='full')
SCALE = dict(akbar=0.86, birbal=0.85, chhote=0.78)

N = 'a warm, lively Indian grandmother (Naani) telling a quick, playful story to her grandchildren, clear and bright, quiz-show energy'
VOICES = {
    'narrator': dict(name='Naani', engine='gemini', gvoice='Gacrux', offscreen=True, rate=1, style=N),
    'akbar': dict(name='Akbar', engine='gemini', gvoice='Alnilam', rate=1,
                  style='Badshah Akbar, a grand, good-humoured Mughal emperor in his 40s with a deep, rich, royal voice'),
    'birbal': dict(name='Birbal', engine='gemini', gvoice='Iapetus', rate=1,
                   style="Birbal, the emperor's witty, confident minister in his 40s, smooth, smiling and clever voice"),
    'darbari': dict(name='Chhote Lal', engine='gemini', gvoice='Achird', rate=1,
                    style='Chhote Lal, a plump, comic court clerk who is always over-eager and a little silly, funny nasal voice'),
}


def royal(c, info, s, t):
    """Akbar's pearls and his turban jewel: a red stone in gold with a white plume that sways."""
    hx, hy = info['head']
    for k in range(9):
        a = math.pi * (0.15 + 0.7 * k / 8)
        c.oval(hx + 70 * s * math.cos(a), hy + 140 * s + 60 * s * math.sin(a), 7 * s, 7 * s, '#fbf8f0', 1.5)
    tx, ty = info['top']
    jx, jy = tx + 4 * s, ty + 62 * s
    sw = 6 * math.sin(t * 2.2)
    c.blob([(jx - 6 * s, jy), (jx - 18 * s + sw * s, jy - 70 * s), (jx + sw * s, jy - 120 * s), (jx + 14 * s, jy - 60 * s)], '#f8f6ef', 2.5, n=5)
    c.oval(jx, jy, 16 * s, 18 * s, '#e8b53a', 2.5)
    c.oval(jx, jy, 9 * s, 10 * s, '#d0233a', 0)
    for k in range(5):
        c.oval(jx - 28 * s + k * 14 * s, jy + 22 * s + 6 * s * math.sin(k * 0.8), 5 * s, 5 * s, '#fbf8f0', 1.5)
