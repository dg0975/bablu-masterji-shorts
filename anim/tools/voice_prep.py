"""Voice clips from the GitHub voice job -> one trimmed WAV per line, long pauses shortened, with word timings.

usage: python3 anim/tools/voice_prep.py storyboards/<file>.json <clips_dir> anim/stories/<dir>/voice

<clips_dir> is the folder scripts/get_voice.sh filled (it contains clips/<key>.wav). The lines are read from the
storyboard exactly like scripts/voice_job.py reads them, so the keys match. Writes <out>/L1.wav, L2.wav ... and
<out>/lines.json = [{key: "L1", text, dur, words: [{w, t, d}], voice, beat, sub}], in storyboard order.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'engine' / 'scripts'))
import sarvam_tts as st  # noqa: E402

SR = 48000
MAXP = 0.5           # longest pause kept inside a line (s)


def read(path):
    out = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(out, np.int16).astype(np.float64) / 32768


def process(path, text, dst):
    a = read(path)
    hop = SR // 100
    rms = np.sqrt(np.convolve(a * a, np.ones(hop) / hop, mode='same'))[::hop]
    thr = max(0.008, rms.max() * 0.05)
    on = rms > thr
    idx = np.nonzero(on)[0]
    s, e = max(0, idx[0] - 3), min(len(on), idx[-1] + 12)
    runs, start = [], None
    for n in range(s, e):
        if on[n] and start is None:
            start = n
        if not on[n] and start is not None:
            runs.append([start, n])
            start = None
    if start is not None:
        runs.append([start, e])
    merged = [runs[0]]
    for r in runs[1:]:
        if r[0] - merged[-1][1] < 18:           # gaps under 0.18 s are part of the phrase
            merged[-1][1] = r[1]
        else:
            merged.append(r)
    pieces, t, voiced = [], 0.0, []
    for i, (r0, r1) in enumerate(merged):
        if i:
            gap = (r0 - merged[i - 1][1]) / 100
            keep = min(gap, MAXP)
            g0 = merged[i - 1][1] * hop
            pieces.append(a[g0:g0 + int(keep * SR)])
            t += keep
        seg = a[max(0, r0 * hop - 2400 if i == 0 else r0 * hop):r1 * hop]
        voiced.append((t, t + len(seg) / SR))
        pieces.append(seg)
        t += len(seg) / SR
    y = np.concatenate(pieces)
    fade = int(0.01 * SR)
    y[:fade] *= np.linspace(0, 1, fade)
    y[-fade:] *= np.linspace(1, 0, fade)
    words = [w for w in re.sub(r'[।,.!?]', ' ', text).split() if w]
    phrases = [ph.split() for ph in re.split(r'[,।.!?]', text) if ph.strip()]
    timed = []
    if len(phrases) == len(voiced):               # phrases line up with the voiced runs
        for ph, (v0, v1) in zip(phrases, voiced):
            L = sum(len(w) + 1 for w in ph)
            c = v0
            for w in ph:
                d = (v1 - v0) * (len(w) + 1) / L
                timed.append(dict(w=w, t=round(c, 3), d=round(d, 3)))
                c += d
    else:                                         # spread the words over the voiced time by length
        tot = sum(v1 - v0 for v0, v1 in voiced)
        L = sum(len(w) + 1 for w in words)
        acc = 0.0
        for w in words:
            pos = acc / L * tot
            for v0, v1 in voiced:
                if pos <= v1 - v0:
                    tt = v0 + pos
                    break
                pos -= v1 - v0
            else:
                tt = voiced[-1][1]
            timed.append(dict(w=w, t=round(tt, 3), d=0.2))
            acc += len(w) + 1
    data = (np.clip(y, -1, 1) * 32767).astype(np.int16)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', str(dst)],
                   input=data.tobytes(), check=True)
    return dict(text=text, dur=round(len(y) / SR, 3), words=timed)


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    sb_path, clips, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    if (clips / 'clips').is_dir():
        clips = clips / 'clips'
    out.mkdir(parents=True, exist_ok=True)
    sb = json.loads(sb_path.read_text())
    meta = []
    for n, (i, j, text) in enumerate(st.lines(sb)):
        c = st.beat_cfg(sb, i, j)
        k = st.clip_key(c, text)
        f = clips / f'{k}.wav'
        if not f.exists():
            sys.exit(f'missing clip for line {n + 1} (key {k}): {text}')
        shown = re.sub(r'<[^>]+>', '', text).strip()        # inline voice tags are not subtitled
        m = process(f, shown, out / f'L{n + 1}.wav')
        m.update(key=f'L{n + 1}', voice=c.get('voice'), beat=i, sub=j)
        meta.append(m)
        print(m['key'], m['dur'], m['voice'], shown[:40])
    (out / 'lines.json').write_text(json.dumps(meta, ensure_ascii=False, indent=1))
    print('lines', len(meta), 'total voice', round(sum(m['dur'] for m in meta), 1), 's')


if __name__ == '__main__':
    main()
