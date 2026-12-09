"""Checks on a finished video before it is posted: size, length, loudness, and stretches where the picture
does not change (a frozen shot) or is black.

    python3 anim/tools/frame_check.py work/short.mp4 [min_seconds=55] [max_seconds=63]

Prints one line per check and ends with OK or with the list of problems (exit code 1). A frozen stretch is a run
of frames where less than 0.03% of the picture changes; anything over 1 s is reported with its times, so look at
those frames: a deliberate black beat or a held end card is fine, a shot where nobody moves is not.
It also counts the cuts (the picture changes all at once and stays changed) and reports the longest stretch without
one: more than 12 s on one picture is reported, because the owner finds a video that stays on one view boring.
Nobody can listen to the audio here: the loudness figure only proves that there is sound at a normal level.
"""
import json
import re
import subprocess
import sys

import numpy as np


def main(argv):
    path = argv[0]
    lo, hi = (float(argv[1]) if len(argv) > 1 else 55.0), (float(argv[2]) if len(argv) > 2 else 63.0)
    bad = []
    info = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', path],
                                     capture_output=True, text=True, check=True).stdout)
    v = next(s for s in info['streams'] if s['codec_type'] == 'video')
    a = next((s for s in info['streams'] if s['codec_type'] == 'audio'), None)
    dur = float(info['format']['duration'])
    print(f"video  {v['width']}x{v['height']} {v['r_frame_rate']} fps, {dur:.2f} s, {int(info['format']['size']) / 1e6:.1f} MB")
    if (v['width'], v['height']) != (1080, 1920):
        bad.append('not 1080x1920')
    if v['r_frame_rate'] != '30/1':
        bad.append('not 30 fps')
    if not lo <= dur <= hi:
        bad.append(f'length {dur:.1f} s is outside {lo:g}-{hi:g} s')
    if a is None:
        bad.append('no audio')
    else:
        err = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'ebur128', '-f', 'null', '-'],
                             capture_output=True, text=True).stderr
        m = re.findall(r'I:\s+(-?[\d.]+) LUFS', err)
        lufs = float(m[-1]) if m else -99.0
        print(f'audio  {lufs:.1f} LUFS (target about -14)')
        if not -17.0 <= lufs <= -11.0:
            bad.append(f'loudness {lufs:.1f} LUFS')
    w, h = 216, 384
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vf', f'scale={w}:{h}', '-pix_fmt', 'gray', '-f', 'rawvideo', '-'],
                         capture_output=True, check=True).stdout
    f = np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.float32)
    fps = 30.0
    change = (np.abs(np.diff(f, axis=0)) > 3).mean((1, 2))
    mean = f.mean((1, 2))
    runs, start = [], None
    for i, still in enumerate(list(change < 0.0003) + [False]):
        if still and start is None:
            start = i
        elif not still and start is not None:
            if (i - start) / fps > 1.0:
                runs.append((start / fps, i / fps, float(mean[start:i + 1].mean())))
            start = None
    print(f'frames {len(f)}, frozen stretches over 1 s: {len(runs)}')
    for t0, t1, m in runs:
        kind = 'black' if m < 4 else 'dark' if m < 20 else 'picture'
        print(f'  {t0:6.2f} - {t1:6.2f} s  ({t1 - t0:.1f} s, {kind}, mean level {m:.0f})')
        if kind != 'black' or t1 - t0 > 2.0:
            bad.append(f'frozen {kind} {t0:.1f}-{t1:.1f} s')
    # cuts: most of the picture changes at once, and half a second later it is still a different picture (not a flash)
    # (measured against how bright the picture is, so cuts between two dark pictures count too)
    mad = np.abs(np.diff(f, axis=0)).mean((1, 2)) / (0.5 * (mean[1:] + mean[:-1]) + 10.0)
    cuts = [0.0]
    for i in np.nonzero(mad > 0.22)[0]:
        j, k = min(len(f) - 1, i + 15), max(0, i - 1)
        if (i + 1) / fps - cuts[-1] > 0.5 and np.abs(f[j] - f[k]).mean() / (0.5 * (mean[j] + mean[k]) + 10.0) > 0.18:
            cuts.append((i + 1) / fps)
    gaps = np.diff(cuts + [dur])
    g = int(gaps.argmax())
    print(f'cuts   {len(cuts) - 1} at ' + ' '.join(f'{v:.1f}' for v in cuts[1:]) + f'; longest stretch on one picture {gaps[g]:.1f} s (from {cuts[g]:.1f} s)')
    if gaps[g] > 12.0:
        bad.append(f'{gaps[g]:.1f} s without a cut from {cuts[g]:.1f} s')
    if mean[: int(fps * 0.2)].max() > 235:
        bad.append('the first frames are white')
    print('OK' if not bad else 'CHECK: ' + '; '.join(bad))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
