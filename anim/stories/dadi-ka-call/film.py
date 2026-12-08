"""'Dadi ka call': a 30 s one-off horror story (code-drawn characters, Gemini voices, code-made sound).
Frames are drawn in parallel, then camera moves / subtitles at 30 fps.

    python3 film.py plan            # print the timeline
    python3 film.py draw            # draw all animation frames (parallel)
    python3 film.py stills 3.2,9.5  # check composed frames (after draw)
    python3 film.py video           # compose, mix, mux -> out/

Story: at 3 in the night Dadi calls and asks Rohan to open the door, she is standing outside. His hand is on
the latch when he remembers that Dadi passed away three years ago. Then her voice comes from behind him.
"""
import json
import math
import os
import subprocess
import sys
from multiprocessing import Pool
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).parent
ANIM = HERE.parents[1]                       # anim/ (engine in anim/gn, helpers in anim/video)
for _p in (ANIM / 'video', ANIM, HERE):
    sys.path.insert(0, str(_p))
import sfx  # noqa: E402
from build import (font, layout_words, render_text_block, blit, pill, plain, keys, warp, shake, flash_a,  # noqa: E402
                   finish_frame, write_wav, smooth, ANTON, POP_B, POP_M, KALAM, RED, W, H, FPS, SR)
from PIL import Image, ImageDraw, ImageFilter  # noqa: E402

AFPS = 30                     # a new drawing every frame (smooth)
FR = HERE / 'frames'
LINES = json.loads((HERE / 'voice' / 'lines.json').read_text())
TEASER, ENDCARD = 1.2, 1.9


def L(n):
    return LINES[n - 1]


def wt(n, i):
    """start of word i of line n, from the line start"""
    return L(n)['words'][i]['t']


# ================================================================== timeline
def plan():
    shots, lines = [], []
    t = 0.0

    def shot(sid, dur, ev, **kw):
        nonlocal t
        s = dict(id=sid, start=t, end=t + dur, ev=ev, **kw)
        shots.append(s)
        t += dur
        return s

    def line(n, at):
        lines.append(dict(n=n, start=at, **L(n)))

    # teaser: the last picture first (she is already behind him)
    shot('teaser', TEASER, dict(whisper=-6.0, appear=-6.0, reveal=0.35), kind='close')
    # 1 sofa: asleep, the phone vibrates, he sits up; her voice on the phone, he looks towards the door
    s0 = t
    ring = 0.4
    l1 = s0 + 0.7
    l2 = l1 + L(1)['dur'] + 0.25
    shot('sofa', l2 + L(2)['dur'] + 0.3 - s0, dict(ding=ring, up=1.2, look=l2 - s0 + wt(2, 1) - 0.2, answer=l2 - s0 - 0.3))
    line(1, l1); line(2, l2)
    # 2 hallway: walks to the door, his hand goes to the latch
    s0 = t
    l3 = s0 + 0.8
    shot('hall_in', l3 + L(3)['dur'] + 0.1 - s0, dict(stop=2.1, peep=max(2.27, l3 - s0 + wt(3, 3) - 0.1)), kind='hall',
         mode='approach')
    line(3, l3)
    # 3 he remembers: jumps back from the door
    s0 = t
    l4 = s0 + 0.4
    shot('hall_jump', l4 + L(4)['dur'] + 0.1 - s0, dict(ding=0.2), kind='hall', mode='jump')
    line(4, l4)
    # 4 close: her voice behind him, she comes out of the dark, her hand on his shoulder
    s0 = t
    l5 = s0 + 0.6
    reveal = l5 + L(5)['dur'] + 0.2 - s0
    shot('close', reveal + 2.1, dict(whisper=l5 - s0, appear=l5 - s0 + 0.5, reveal=reveal), kind='close')
    line(5, l5)
    shot('end', ENDCARD, {}, kind='end')
    return shots, lines, t


# ================================================================== drawing (parallel)
def make_shot(s):
    import shots as G
    sid, ev = s['id'], s['ev']
    if sid == 'sofa':
        return G.SofaShot(ev)
    if s.get('kind') == 'hall':
        return G.HallShot(ev, s['mode'])
    if s.get('kind') == 'close':
        return G.CloseShot(ev)
    return None


def draw_shot(s):
    out = FR / s['id']
    out.mkdir(parents=True, exist_ok=True)
    n = int(math.ceil((s['end'] - s['start']) * AFPS)) + 1
    todo = [k for k in range(n) if not (out / f'{k:04d}.jpg').exists()]
    if not todo:
        return s['id'], 0
    sh = make_shot(s)
    if sh is None:
        return s['id'], 0
    for k in todo:
        img = sh.draw(k / AFPS)
        cv2.imwrite(str(out / f'{k:04d}.part.jpg'), cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 94])
        os.replace(out / f'{k:04d}.part.jpg', out / f'{k:04d}.jpg')
    return s['id'], len(todo)


# ================================================================== camera, effects, overlays
def cam_keys(s):
    ev, d = s['ev'], s['end'] - s['start']
    sid = s['id']
    if sid == 'teaser':
        return [(0, 1.34, 600, 800), (0.33, 1.36, 600, 795), (0.5, 1.62, 640, 770), (d, 1.68, 642, 766)]
    if sid == 'sofa':
        return [(0, 1.34, 440, 940), (ev['ding'], 1.36, 430, 960), (ev['ding'] + 0.3, 1.5, 410, 975), (ev['up'], 1.5, 410, 975),
                (ev['up'] + 1.0, 1.5, 470, 900), (ev['look'], 1.52, 470, 895), (d, 1.46, 520, 890)]
    if sid == 'hall_in':
        return [(0, 1.15, 520, 1060), (d, 1.24, 610, 1040)]
    if sid == 'hall_jump':
        return [(0, 1.25, 620, 1020), (ev['ding'], 1.27, 610, 1020), (ev['ding'] + 0.5, 1.2, 520, 1030), (d, 1.26, 480, 1030)]
    if sid == 'close':
        rv = ev['reveal']
        return [(0, 1.3, 470, 840), (ev['whisper'] + 0.8, 1.32, 500, 830), (rv - 0.05, 1.36, 590, 810),
                (rv + 0.2, 1.6, 640, 775), (d, 1.68, 645, 800)]
    return [(0, 1.0, 540, 960)]


SUB_Y = dict(sofa=1640, hall_in=1640, hall_jump=1640, close=1660)
SUB_F = font(KALAM, 70)


class Subs:
    def __init__(self, lines, shots):
        self.items = []
        for Lr in lines:
            ws = [w['w'] for w in Lr['words']]
            rows, space = layout_words(ws, SUB_F)
            for mw in range(900, 300, -30):             # same number of rows, but evenly filled (no lonely last word)
                r2, sp2 = layout_words(ws, SUB_F, mw)
                if len(r2) != len(rows):
                    break
                rows, space = r2, sp2
            states = [render_text_block(rows, space, SUB_F, (lambda i, k=k: RED + (255,) if i == k else (245, 242, 235, 255)), lh=92)
                      for k in range(-1, len(ws))]
            sid = next(s['id'] for s in shots if s['start'] <= Lr['start'] < s['end'])
            self.items.append(dict(start=Lr['start'], end=Lr['start'] + Lr['dur'] + 0.15,
                                   times=[Lr['start'] + w['t'] for w in Lr['words']], states=states, y=SUB_Y.get(sid, 1470)))

    def draw(self, frame, t):
        for it in self.items:
            if it['start'] - 0.05 <= t < it['end']:
                k = sum(1 for x in it['times'] if x <= t) - 1
                img = it['states'][k + 1]
                fade = min(1.0, (t - it['start'] + 0.05) / 0.12, (it['end'] - t) / 0.12)
                blit(frame, img, W // 2 - img.shape[1] // 2, it['y'] - img.shape[0] // 2, fade)


def hook_img():
    f = font(ANTON, 140)
    rows = [[('RAAT', 0), ('3', 0), ('BAJE', 0)], [('DADI', 1), ('KA', 0), ('CALL?!', 0)]]
    space = f.getlength(' ')
    widths = [sum(f.getlength(w) for w, _ in r) + space * (len(r) - 1) for r in rows]
    pad, lh = 40, 158
    bw, bh = int(max(widths) + pad * 2), int(lh * 2 + pad * 2)
    txt = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(txt)
    for ri, r in enumerate(rows):
        x = (bw - widths[ri]) / 2
        for w, red in r:
            d.text((x, pad + ri * lh), w, font=f, fill=(RED + (255,)) if red else (245, 242, 235, 255), stroke_width=7, stroke_fill=(0, 0, 0, 255))
            x += f.getlength(w) + space
    sh = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
    sh.paste((0, 0, 0, 220), (0, 0), txt.split()[3])
    sh = sh.filter(ImageFilter.GaussianBlur(12))
    return np.asarray(Image.alpha_composite(sh, txt)).astype(np.float32) / 255


class Composer:
    def __init__(self):
        self.shots, self.lines, self.total = plan()
        self.subs = Subs(self.lines, self.shots)
        self.badge = pill('RAAT KI KAHANI', font(POP_B, 30))
        self.handle = plain('@bablu.masterji', font(POP_M, 30), fg=(250, 248, 240, 140))
        self.hook = hook_img()
        self.cache = {}
        end = next(s for s in self.shots if s['id'] == 'end')
        bg = cv2.imread(str(FR / 'close' / '0000.jpg'))
        bg = cv2.cvtColor(bg, cv2.COLOR_BGR2RGB).astype(np.float32) if bg is not None else np.zeros((H, W, 3), np.float32)
        self.end_bg = (cv2.GaussianBlur(bg, (0, 0), 14) * 0.38).astype(np.uint8)
        self.end_big = plain('NAYI KAHANI', font(ANTON, 170), fg=(245, 242, 235, 255), stroke=6)
        self.end_sub = plain('KAL SHAAM 4 BAJE', font(ANTON, 86), fg=RED + (255,), stroke=5)
        self.end_t0 = end['start']

    def drawn(self, sid, lt):
        k = int(lt * AFPS + 1e-6)
        key = (sid, k)
        if key not in self.cache:
            self.cache.clear()
            path = FR / sid / f'{k:04d}.jpg'
            if not path.exists():
                ks = sorted(int(p.stem) for p in (FR / sid).glob('[0-9][0-9][0-9][0-9].jpg'))
                path = FR / sid / f'{min(ks, key=lambda x: abs(x - k)):04d}.jpg'
            self.cache[key] = cv2.cvtColor(cv2.imread(str(path)), cv2.COLOR_BGR2RGB)
        return self.cache[key]

    def frame(self, s, t):
        sid, ev = s['id'], s['ev']
        lt = t - s['start']
        d = s['end'] - s['start']
        if sid == 'end':
            return self.end_frame(t)
        src = self.drawn(sid, lt)
        z, cx, cy = keys(lt, cam_keys(s))
        dx = dy = 0.0
        flash, fade = 0.0, 1.0
        if sid == 'teaser':
            a, b = shake(lt, 0.35, 0.8, 11, 4); dx += a; dy += b
            flash = flash_a(lt, 0.4, 0.62)
        if sid == 'sofa':
            a, b = shake(lt, ev['ding'], 0.5, 4, 1); dx += a; dy += b
        if sid == 'hall_jump':
            a, b = shake(lt, ev['ding'] + 0.1, 0.5, 9, 2); dx += a; dy += b
        if sid == 'close':
            a, b = shake(lt, ev['reveal'], 0.7, 12, 3); dx += a; dy += b
            flash = flash_a(lt, ev['reveal'], 0.7)
            fade = min(1.0, max(0.0, (d - lt) / 0.4))
        f = warp(src, z, cx, cy, dx, dy)
        x = f.astype(np.float32)
        if sid != 'teaser' and sid != 'sofa':
            fade = min(fade, (lt * FPS) / 3 + 0.25)
        if sid != 'close':
            fade = min(fade, (d - lt) * FPS / 3 + 0.2)
        out = finish_frame(x, t, fade, flash)
        if sid == 'teaser':
            blit(out, self.hook, W // 2 - self.hook.shape[1] // 2, 150, 1.0)
        first = self.shots[1]['start']
        if first <= t < first + 0.6:
            blit(out, self.hook, W // 2 - self.hook.shape[1] // 2, 150, 1 - (t - first) / 0.6)
        if t >= first:
            blit(out, self.badge, W // 2 - self.badge.shape[1] // 2, 64, min(1.0, (t - first) / 0.3))
        self.subs.draw(out, t)
        blit(out, self.handle, W // 2 - self.handle.shape[1] // 2, 1838, 1.0)
        return out

    def end_frame(self, t):
        u = t - self.end_t0
        fade = min(1.0, u / 0.35, (ENDCARD - u) / 0.25 + 0.1)
        out = finish_frame(self.end_bg.astype(np.float32), t, 1.0)
        s = 1.0 + 0.04 * u
        big = cv2.resize(self.end_big, None, fx=s, fy=s, interpolation=cv2.INTER_LINEAR)
        blit(out, big, W // 2 - big.shape[1] // 2, 780 - big.shape[0] // 2, min(1.0, u / 0.3))
        blit(out, self.end_sub, W // 2 - self.end_sub.shape[1] // 2, 940, min(1.0, max(0.0, (u - 0.35) / 0.3)))
        blit(out, self.handle, W // 2 - self.handle.shape[1] // 2, 1838, 1.0)
        return (out.astype(np.float32) * fade).astype(np.uint8)


# ================================================================== sound
def ghost_voice(a):
    """Her voice inside the flat: close, hollow, a long tail (no pitch change, so the word timings stay right)."""
    x = a + sfx.lp(a, 220) * 0.4
    x = x / (np.abs(x).max() + 1e-6) * 0.85
    return sfx.reverb(x, 0.42, sfx.IR_HALL)


def mix(shots, lines, total):
    n = int(total * SR) + SR
    out = np.zeros((2, n))
    vo = np.zeros(n)

    def put(x, t, g=1.0):
        s = int(max(0.0, t) * SR)
        if x.ndim == 1:
            x = np.stack([x, x])
        e = min(n, s + x.shape[1])
        out[:, s:e] += x[:, :e - s] * g

    for Lr in lines:
        a = read_wav(HERE / 'voice' / f"{Lr['key']}.wav")
        if Lr['n'] == 2:
            put(sfx.phone_voice(a), Lr['start'], 1.0)            # Dadi on the phone
        elif Lr['n'] == 5:
            put(ghost_voice(a), Lr['start'], 1.45)               # Dadi behind him (a whisper: lifted to the narrator's level)
        else:
            put(sfx.voice(a), Lr['start'], 1.0)
        vo[int(Lr['start'] * SR):int((Lr['start'] + Lr['dur']) * SR)] = 1
    S = {s['id']: s for s in shots}
    hush = []
    put(sfx.sting(), 0.35, 0.7)
    put(sfx.hit(), 0.33, 0.5)
    s = S['sofa']; e = s['ev']; b = s['start']
    rings = max(1, int((e['answer'] - e['ding']) / 0.9))
    put(sfx.vibrate(rings), b + e['ding'], 0.85)
    put(sfx.heartbeat(4, 92), b + e['ding'] + 0.5, 0.45)
    put(sfx.click(), b + e['answer'], 0.8)
    put(sfx.static(s['end'] - s['start'] - e['answer'] - 0.2), b + e['answer'] + 0.1, 0.12)
    s = S['hall_in']; b = s['start']
    k = 0
    while k * 0.475 < s['ev']['stop'] - 0.1:
        put(sfx.footstep(0.9), b + 0.1 + k * 0.475, 0.7)
        k += 1
    put(sfx.wind(s['end'] - s['start'], 0.5), b, 0.4)
    put(sfx.riser(2.2), s['end'] + 0.2 - 2.2, 0.4)
    s = S['hall_jump']; e = s['ev']; b = s['start']
    put(sfx.hit(), b + e['ding'], 0.8)
    put(sfx.whoosh(0.5), b + e['ding'] + 0.1, 0.6)
    put(sfx.footstep(1.6), b + e['ding'] + 0.52, 0.9)
    put(sfx.heartbeat(6, 108), b + e['ding'] + 0.8, 0.6)
    s = S['close']; e = s['ev']; b = s['start']
    hush.append((b, b + e['reveal'] + 0.05))
    put(sfx.heartbeat(5, 66), b + 0.1, 0.5)
    put(sfx.choir(3.2), b + e['appear'] - 0.1, 3.0)
    put(sfx.riser(2.2), b + e['reveal'] - 2.2, 0.5)
    put(sfx.strings(), b + e['reveal'], 0.8)
    put(sfx.hit(), b + e['reveal'], 0.95)
    put(sfx.sting(), b + e['reveal'], 0.5)
    bed = sfx.drone(total, hush)
    env = smooth(smooth(vo, int(SR * 0.12)), int(SR * 0.12))
    duck = 1 - 0.5 * np.clip(env, 0, 1)
    fade = np.clip(np.arange(bed.shape[1]) / (SR * 1.2), 0, 1) * np.clip((total - np.arange(bed.shape[1]) / SR) / 1.5, 0, 1)
    out[:, :bed.shape[1]] += bed * 0.32 * duck[:bed.shape[1]] * fade
    out = np.tanh(out * 1.1) * 0.9
    return out[:, :int(total * SR)]


def read_wav(path):
    o = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'],
                       capture_output=True, check=True).stdout
    return np.frombuffer(o, np.int16).astype(np.float64) / 32768


# ================================================================== main
def encode(path, frames_iter, n):
    tmp = path.with_suffix('.part.mp4')
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', str(FPS),
                          str(tmp)], stdin=subprocess.PIPE)
    for f in frames_iter:
        p.stdin.write(f.tobytes())
    p.stdin.close()
    if p.wait() != 0:
        raise SystemExit('encode failed')
    os.replace(tmp, path)


def main(argv):
    cmd = argv[0] if argv else 'plan'
    shots, lines, total = plan()
    if cmd == 'plan':
        for s in shots:
            print(f"{s['id']:10s} {s['start']:6.2f} {s['end']:6.2f} {round(s['end'] - s['start'], 2):5.2f}",
                  {k: round(v, 2) for k, v in s['ev'].items()})
        print('total', round(total, 2), 'drawn frames', sum(int(math.ceil((s['end'] - s['start']) * AFPS)) + 1 for s in shots if s['id'] != 'end'))
        return
    if cmd == 'draw':
        todo = [s for s in shots if s['id'] != 'end']
        order = sorted(todo, key=lambda s: -(s['end'] - s['start']) * {'close': 1.9, 'teaser': 1.9, 'sofa': 1.1}.get(s['id'], 1.0))
        with Pool(2) as pool:
            for sid, n in pool.imap_unordered(draw_shot, order):
                print('drawn', sid, n, flush=True)
        return
    C = Composer()
    if cmd == 'stills':
        outd = HERE / 'stills'
        outd.mkdir(exist_ok=True)
        for tv in [float(v) for v in argv[1].split(',')]:
            s = next(s for s in C.shots if s['start'] <= tv < s['end'])
            fr = C.frame(s, tv)
            cv2.imwrite(str(outd / f"t{tv:05.2f}_{s['id']}.jpg"), cv2.cvtColor(fr, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])
        return
    if cmd == 'video':
        sc = HERE / 'scenes'
        sc.mkdir(exist_ok=True)
        lst = []
        for i, s in enumerate(C.shots):
            n0, n1 = int(round(s['start'] * FPS)), int(round(s['end'] * FPS))
            path = sc / f"{i:02d}_{s['id']}.mp4"
            encode(path, (C.frame(s, k / FPS) for k in range(n0, n1)), n1 - n0)
            lst.append(f"file '{path}'")
            print('scene', s['id'], n1 - n0, flush=True)
        (sc / 'list.txt').write_text('\n'.join(lst) + '\n')
        vid = HERE / 'video_noaudio.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(sc / 'list.txt'), '-c', 'copy', str(vid)], check=True)
        st = mix(C.shots, C.lines, total)
        write_wav(HERE / 'mix.wav', st)
        out = HERE / 'out'
        out.mkdir(exist_ok=True)
        final = out / 'Raat_ki_Kahani_Dadi_ka_Call_30s.mp4'
        tmp = out / 'final.part.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(vid), '-i', str(HERE / 'mix.wav'), '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                        '-shortest', '-movflags', '+faststart', str(tmp)], check=True)
        os.replace(tmp, final)
        print('done', final, round(total, 2))


if __name__ == '__main__':
    main(sys.argv[1:])
