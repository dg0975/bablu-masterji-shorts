"""The owner's standing rules for every cartoon film, checked before the film is drawn.

    python3 anim/tools/film_check.py anim/stories/<story folder>

Reads the film's code (film.py and the other .py files beside it) and runs `film.py plan`. Ends with OK, or with
one line for each rule the film breaks (exit code 1). A film is not rendered or posted until this ends with OK.

1. One body that faces where it goes (owner, 9 Dec 2026): people walk with `toon.Walker`, never by sliding `x`
   with `step=`; people who talk are turned to each other (`turn=`).
2. Many backgrounds and scenes (owner, 10 Dec 2026): every shot has its `place`, and `film.py plan` prints
   `build.variety(...)` without a `FIX:` line (enough places for the length, no place held too long, no shot
   held too long).
3. A light tune under the whole video (owner, 10 Dec 2026): `sfx.tune(...)` in `mix()`.
Parts of a series (folders ending in -p<N>) also need the end card (`EndText`).

The finished video has its own check, `anim/tools/frame_check.py` (size, length, loudness, frozen stretches, cuts).
"""
import re
import subprocess
import sys
from pathlib import Path


def main(argv):
    if not argv:
        print(__doc__)
        return 1
    folder = Path(argv[0]).resolve()
    film = folder / 'film.py'
    if not film.exists():
        print(f'CHECK: no film.py in {folder}')
        return 1
    src = '\n'.join(p.read_text(encoding='utf-8') for p in sorted(folder.glob('*.py')))
    code = '\n'.join(line.split('#', 1)[0] for line in src.split('\n'))          # comments do not count
    bad, notes = [], []

    # 1. movement
    has_walker = 'Walker(' in code
    by_hand = len(re.findall(r'\.draw\([^\n]*\bstep=', code))
    people = len(re.findall(r'\bVillager\(', code))
    if by_hand and not has_walker:
        bad.append(f'{by_hand} draw call(s) move people with step= and there is no toon.Walker: every walk is a toon.Walker')
    elif by_hand:
        notes.append(f'{by_hand} draw call(s) still use step=: fine for a stamp or a shiver on the spot, never for a walk')
    if not has_walker:
        notes.append('nobody walks in this film (no toon.Walker): most shots should have a walk or a run')
    if people >= 2 and 'turn=' not in code and not has_walker:
        bad.append('people are never turned (no turn=): people who talk are turned to each other')

    # 2. many backgrounds
    if 'variety(' not in code:
        bad.append('film.py plan does not print build.variety(SHOTS, TOTAL): give every shot its place and print the report')
    r = subprocess.run([sys.executable, 'film.py', 'plan'], cwd=folder, capture_output=True, text=True)
    if r.returncode != 0:
        bad.append('`film.py plan` fails: ' + (r.stderr.strip().split('\n') or ['?'])[-1][:160])
    else:
        rep = [ln for ln in r.stdout.split('\n') if ln.startswith('places ')]
        if rep:
            print('plan  ', rep[-1])
        bad += [ln.strip().replace('FIX:', 'backgrounds:', 1) for ln in r.stdout.split('\n') if 'FIX:' in ln]

    # 3. the tune
    if 'sfx.tune(' not in code:
        bad.append('no background tune: add sfx.tune(...) to mix() (ANIM_RUN.md section 2, "The tune")')

    if re.search(r'-p\d+$', folder.name) and 'EndText(' not in code:
        bad.append('a part of a series without the end card (build.EndText)')

    for n in notes:
        print('note  ', n)
    print('OK' if not bad else 'CHECK: ' + '; '.join(bad))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
