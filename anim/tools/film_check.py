"""The owner's standing rules for every cartoon film, checked before the film is drawn.

    python3 anim/tools/film_check.py anim/stories/<story folder>

Reads the film's code (film.py and the other .py files beside it) and runs `film.py plan`. Ends with OK, or with
one line for each rule the film breaks (exit code 1). A film is not rendered or posted until this ends with OK.

1. One body that faces where it goes (owner, 9 Dec 2026): people walk with `toon.Walker`, never by sliding `x`
   with `step=`. People who talk face each other, not the camera (owner, 13 Dec 2026): in at least 80% of the
   sampled frames where someone speaks with another person beside him, the speaker is turned to that person
   (`turn=toon.face_to(x, other_x)`).
2. Many backgrounds and scenes (owner, 10 Dec 2026): every shot has its `place`, and `film.py plan` prints
   `build.variety(...)` without a `FIX:` line (enough places for the length, no place held too long, no shot
   held too long).
3. A light tune under the whole video (owner, 10 Dec 2026): `sfx.tune(...)` in `mix()`.
4. Filmed from a comfortable distance (owner, 13 Dec 2026): people are not kept in close-up while they talk. A
   person drawn bigger than 1.45 (figure scale x zoom) is a close-up: at most 15% of the film, never longer than
   3 s at a time.
5. A living background (owner, 13 Dec 2026): in at least three quarters of the frames that show people (close-ups
   aside), at least two things move behind or around them (`gn/life.py`: clouds, birds, trees, smoke, animals, people
   passing ...).
Rules 4 and 5 are measured: 40 to 120 frames spread over the film are drawn (the film's own `Composer().frame(t)`, so
the voice clips must be there) and the engine notes for each what it shows.
Parts of a series (folders ending in -p<N>) also need the end card (`EndText`).

The finished video has its own check, `anim/tools/frame_check.py` (size, length, loudness, frozen stretches, cuts).
"""
import json
import os
import re
import subprocess
import sys
import tempfile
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

    # 4 and 5: draw frames spread over the film and read what the engine noted for each
    total = None
    if r.returncode == 0:
        m = re.findall(r'(?im)^\s*total\W+([0-9.]+)', r.stdout)
        ends = [float(v) for v in re.findall(r'(?m)^\S+\s+[0-9.]+\s+([0-9.]+)', r.stdout)]
        total = float(m[-1]) if m else (max(ends) if ends else None)
    if total:
        n = int(min(120, max(40, total)))
        times = [total * (k + 0.5) / n for k in range(n)]
        driver = ("import os, sys, json\nsys.argv = ['film.py']\nimport film\nC = film.Composer()\n"
                  "for t in json.loads(os.environ['FILM_CHECK_TIMES']):\n"
                  "    open(os.environ['TOON_STATS'], 'a').write(json.dumps(dict(frame=t)) + '\\n')\n    C.frame(t)\n")
        with tempfile.TemporaryDirectory() as tmp:
            log = os.path.join(tmp, 'frames.jsonl')
            q = subprocess.run([sys.executable, '-c', driver], cwd=folder, capture_output=True, text=True,
                               env=dict(os.environ, TOON_STATS=log, FILM_CHECK_TIMES=json.dumps(times)))
            rows = []
            for ln in (open(log) if os.path.exists(log) else []):
                d = json.loads(ln)
                if 'frame' in d:                      # a new frame: gather everything its canvases note
                    rows.append(dict(size=0.0, people=0, life=set(), cast=[]))
                elif rows:
                    rows[-1]['size'] = max(rows[-1]['size'], d['size'])
                    rows[-1]['people'] = max(rows[-1]['people'], d['people'])
                    rows[-1]['life'].update(d['life'])
                    rows[-1]['cast'] += d.get('cast', [])
        if q.returncode != 0 or len(rows) < n:          # a film without Composer().frame(t): fall back on its `stills` command
            with tempfile.TemporaryDirectory() as tmp:    # (one line for each canvas then, which is close enough)
                log = os.path.join(tmp, 'frames.jsonl')
                q2 = subprocess.run([sys.executable, 'film.py', 'stills', ','.join(f'{v:.2f}' for v in times)], cwd=folder,
                                    capture_output=True, text=True, env=dict(os.environ, TOON_STATS=log))
                rows = [dict(json.loads(ln), life=set(json.loads(ln)['life'])) for ln in open(log)] if os.path.exists(log) else []
            if q2.returncode != 0 or len(rows) < n // 2:
                rows = []
        if not rows:
            bad.append('could not draw the sample frames (Composer().frame(t) or `film.py stills`; are the voice clips there?): '
                       + ((q.stderr.strip().split('\n') or ['?'])[-1][:140]))
        else:
            step = total / len(rows)
            close = [x['size'] > 1.45 for x in rows]
            run = longest = 0
            for v in close:
                run = run + 1 if v else 0
                longest = max(longest, run)
            share = sum(close) / len(rows)
            ppl = [x for x in rows if x['people'] > 0 and x['size'] <= 1.45]       # people seen from a normal distance
            alive = sum(1 for x in ppl if len(x['life']) >= 2) / max(1, len(ppl))
            kinds = sorted({k for x in rows for k in x['life']})
            print(f'frames {len(rows)} sampled: close-ups {share:.0%} of the film, longest {longest * step:.1f} s; living background in '
                  f'{alive:.0%} of the frames with people; moving things: {", ".join(kinds) or "none"}')
            if share > 0.15:
                bad.append(f'people are in close-up for {share:.0%} of the film (limit 15%): film the talk from further away '
                           '(toon.framing(people, 1.2)), keep the place in the picture')
            if longest * step > 3.0 + step:
                bad.append(f'a close-up lasts about {longest * step:.0f} s (limit 3 s)')
            said = faced = 0                          # who speaks, and does he look at the one he speaks to?
            for x in rows:
                cast = x.get('cast', [])
                for px, ps, pf, pm in cast:
                    if pm <= 0.12:
                        continue
                    near = [q for q in cast if abs(q[0] - px) > 40 and q[1] >= 0.6 * ps]
                    if near:
                        ox = min(near, key=lambda q: abs(q[0] - px))[0]
                        said += 1
                        faced += pf * (1 if ox > px else -1) >= 0.4
            if said >= 4:
                print(f'talk   in {faced / said:.0%} of the frames where someone speaks to a person beside him, he faces that person')
                if faced / said < 0.8:
                    bad.append(f'speakers face the person they talk to in only {faced / said:.0%} of the talking frames (need 80%): turn them to '
                               'each other, turn=toon.face_to(x, other_x), not to the camera')
            if ppl and alive < 0.75:
                bad.append(f'only {alive:.0%} of the frames with people have two or more moving things in the background (need 75%): '
                           'add life from gn/life.py to every place')
    if re.search(r'-p\d+$', folder.name) and 'EndText(' not in code:
        bad.append('a part of a series without the end card (build.EndText)')

    for n in notes:
        print('note  ', n)
    print('OK' if not bad else 'CHECK: ' + '; '.join(bad))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
