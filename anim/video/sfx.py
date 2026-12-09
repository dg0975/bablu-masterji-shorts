"""Horror sounds made in code (no samples): drone bed, doorbell, sting, strings stab, hit, riser,
whoosh, heartbeat, static, wind, choir, plus voice treatment (reverb, ghost whisper)."""
import numpy as np
from scipy.signal import fftconvolve, butter, sosfilt

SR = 48000
rng = np.random.default_rng(7)


def t_axis(d):
    return np.arange(int(d * SR)) / SR


def env_ad(n, a, d, curve=4.0):
    """Attack (s) then exponential decay over the rest."""
    t = np.arange(n) / SR
    e = np.where(t < a, t / max(a, 1e-4), np.exp(-(t - a) * curve / max(d, 1e-3)))
    return e


def bp(x, lo, hi, order=2):
    sos = butter(order, [lo, hi], btype='band', fs=SR, output='sos')
    return sosfilt(sos, x)


def lp(x, f, order=2):
    return sosfilt(butter(order, f, btype='low', fs=SR, output='sos'), x)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, btype='high', fs=SR, output='sos'), x)


def reverb_ir(seconds=1.6, decay=3.5, seed=1):
    r = np.random.default_rng(seed)
    n = int(seconds * SR)
    t = np.arange(n) / SR
    ir = r.normal(0, 1, (2, n)) * np.exp(-t * decay)
    ir[:, :int(0.012 * SR)] *= np.linspace(0, 1, int(0.012 * SR))
    ir = np.stack([lp(ir[0], 6000), lp(ir[1], 5200)])
    return ir / np.abs(ir).sum(axis=1, keepdims=True) * 18


IR_ROOM = reverb_ir(1.1, 5.0, 1)
IR_HALL = reverb_ir(3.0, 2.2, 2)


def reverb(mono, wet=0.25, ir=IR_ROOM):
    """mono -> stereo with a little room."""
    dry = np.stack([mono, mono])
    w = np.stack([fftconvolve(mono, ir[0])[:len(mono) + len(ir[0]) - 1],
                  fftconvolve(mono, ir[1])[:len(mono) + len(ir[1]) - 1]])
    out = np.zeros((2, w.shape[1]))
    out[:, :len(mono)] += dry * (1 - wet)
    out += w * wet
    return out


def saw(f, t):
    return 2 * ((f * t) % 1.0) - 1


# ----------------------------------------------------------------- one-shots (stereo arrays)
def doorbell():
    out = []
    for f0, d in ((659.3, 0.5), (523.3, 1.6)):
        t = t_axis(d)
        tone = (np.sin(2 * np.pi * f0 * t) + 0.35 * np.sin(2 * np.pi * f0 * 2.01 * t)
                + 0.15 * np.sin(2 * np.pi * f0 * 3.02 * t)) * env_ad(len(t), 0.004, d * 0.9, 3.0)
        out.append(tone)
    x = np.concatenate([out[0], out[1]]) * 0.5
    return reverb(x, 0.3, IR_ROOM)


def sting():
    t = t_axis(1.8)
    fs = [311.1, 329.6, 349.2, 466.2, 493.9, 622.3]
    x = sum(saw(f * (1 + 0.004 * i), t) for i, f in enumerate(fs)) / len(fs)
    x = hp(x, 300) * env_ad(len(t), 0.008, 1.2, 3.5)
    n = rng.normal(0, 1, len(t)) * env_ad(len(t), 0.002, 0.25, 6) * 0.5
    x = x + hp(n, 1500)
    return reverb(x * 0.55, 0.35, IR_HALL)


def strings():
    """Screeching high violin cluster (psycho-style stab, a little longer)."""
    t = t_axis(1.6)
    x = np.zeros_like(t)
    for f in (1760, 1864, 1975, 2093, 2217):
        vib = 1 + 0.012 * np.sin(2 * np.pi * 7.3 * t + f)
        ph = 2 * np.pi * np.cumsum(f * vib) / SR
        x += np.sign(np.sin(ph)) * 0.4 + np.sin(ph) * 0.6
    x = bp(x / 5, 1200, 7000) * env_ad(len(t), 0.02, 1.4, 2.5)
    return reverb(x * 0.4, 0.3, IR_HALL)


def hit():
    t = t_axis(3.0)
    f = 38 + 90 * np.exp(-t * 9)
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(len(t), 0.004, 2.6, 2.4)
    n = lp(rng.normal(0, 1, len(t)), 900) * env_ad(len(t), 0.002, 0.6, 5) * 0.8
    metal = hp(rng.normal(0, 1, len(t)), 3000) * env_ad(len(t), 0.001, 0.15, 7) * 0.25
    x = np.tanh((boom * 1.4 + n + metal) * 1.3) * 0.85
    return reverb(x, 0.3, IR_HALL)


def riser(d=2.4):
    t = t_axis(d)
    f = 180 * (2 ** (t / d * 3))
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR)
    n = bp(rng.normal(0, 1, len(t)), 800, 6000)
    e = (t / d) ** 2.2
    x = (tone * 0.35 + n * 0.5) * e
    return reverb(x * 0.6, 0.25, IR_ROOM)


def whoosh(d=0.7):
    t = t_axis(d)
    n = rng.normal(0, 1, len(t))
    u = np.clip(t / d, 0, 1)
    x = bp(n, 200, 900) * (1 - u) + bp(n, 1500, 6000) * u
    e = np.sin(np.pi * u) ** 1.5
    return reverb(x * e * 0.6, 0.2)


def heartbeat(n=4, bpm=78):
    beat = 60 / bpm
    t = t_axis(beat * n + 0.6)
    x = np.zeros_like(t)
    for k in range(n):
        for off, amp in ((0.0, 1.0), (0.22, 0.7)):
            s = int((k * beat + off) * SR)
            tt = t_axis(0.35)
            th = np.sin(2 * np.pi * (48 + 30 * np.exp(-tt * 20)) * tt) * env_ad(len(tt), 0.005, 0.25, 6)
            x[s:s + len(tt)] += th[:len(x) - s] * amp
    return reverb(lp(x, 220) * 0.9, 0.12)


def static(d):
    t = t_axis(d)
    n = bp(rng.normal(0, 1, len(t)), 1800, 7000)
    am = 0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 3.1 * t)) * (rng.random(len(t)) > 0.002)
    hum = 0.25 * np.sin(2 * np.pi * 50 * t) + 0.12 * np.sin(2 * np.pi * 100 * t)
    x = (n * am * 0.18 + hum * 0.2)
    return np.stack([x, x * 0.9])


def wind(d, strength=1.0):
    t = t_axis(d)
    n = rng.normal(0, 1, len(t))
    x = bp(n, 250, 900) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.23 * t + 1) ** 2)
    x += bp(n, 1200, 2400) * 0.25 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.37 * t) ** 2)
    e = np.sin(np.pi * np.clip(t / d, 0, 1))
    return np.stack([x * e, np.roll(x, 400) * e]) * 0.35 * strength


def choir(d=2.6):
    t = t_axis(d)
    x = np.zeros_like(t)
    for f in (220, 261.6, 311.1, 329.6, 440):
        for det in (-1.5, 0, 1.4):
            ph = 2 * np.pi * np.cumsum(f + det + 0.8 * np.sin(2 * np.pi * 5 * t)) / SR
            x += saw(1, ph / (2 * np.pi)) * 0.3
    x = bp(x, 500, 1600) + bp(x, 2200, 3200) * 0.4
    e = np.clip(t / 0.8, 0, 1) * np.clip((d - t) / 0.9, 0, 1)
    return reverb(x / 15 * e, 0.45, IR_HALL)


def drone(d, hush=None):
    """Low dissonant bed for the whole video; hush = list of (t0, t1) where it drops away."""
    t = t_axis(d)
    x = (np.sin(2 * np.pi * 55 * t) * 0.5 + np.sin(2 * np.pi * 58.27 * t) * 0.45
         + np.sin(2 * np.pi * 110.3 * t) * 0.18 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * t)))
    glass = np.sin(2 * np.pi * (1318 + 6 * np.sin(2 * np.pi * 4.2 * t)) * t) * 0.025 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.07 * t))
    air = bp(rng.normal(0, 1, len(t)), 120, 500) * 0.18 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.17 * t))
    m = x * 0.55 + glass + air
    g = np.ones_like(t)
    for (a, b) in (hush or []):
        ramp = np.clip(np.minimum((t - a) / 0.25, (b - t) / 0.4), 0, 1)
        g *= 1 - 0.85 * ramp
    m *= g
    st = np.stack([m, np.roll(m, 300)])
    return st


# ----------------------------------------------------------------- voice treatment
def voice(mono):
    warm = mono + lp(mono, 220) * 0.6
    warm = warm / (np.abs(warm).max() + 1e-6) * 0.9
    return reverb(warm, 0.14, IR_ROOM)


def ghost_whisper(mono):
    """Pitched-down, breathy, wide, with a reversed-reverb swell before the word."""
    k = 1.16
    idx = np.arange(0, len(mono) - 1, 1 / k)
    low = np.interp(idx, np.arange(len(mono)), mono)
    envl = lp(np.abs(low), 30)
    breath = bp(rng.normal(0, 1, len(low)), 1500, 6000) * envl * 1.6
    x = low * 0.7 + breath
    x = x / (np.abs(x).max() + 1e-6) * 0.8
    wet = reverb(x, 0.55, IR_HALL)
    pre = reverb(x[::-1], 1.0, IR_HALL)[:, ::-1] * 0.35
    out = np.zeros((2, pre.shape[1] + wet.shape[1]))
    out[:, :pre.shape[1]] += pre
    start = pre.shape[1] - len(x)
    out[:, start:start + wet.shape[1]] += wet
    out[0] *= 1.0
    out[1] = np.roll(out[1], 900)
    return out, start / SR


def footstep(gain=1.0):
    t = t_axis(0.35)
    th = np.sin(2 * np.pi * (70 + 40 * np.exp(-t * 30)) * t) * env_ad(len(t), 0.003, 0.12, 7)
    n = bp(rng.normal(0, 1, len(t)), 150, 1200) * env_ad(len(t), 0.002, 0.06, 8) * 0.5
    return reverb((th * 0.8 + n) * 0.5 * gain, 0.18)


def click():
    t = t_axis(0.08)
    x = hp(rng.normal(0, 1, len(t)), 2000) * env_ad(len(t), 0.0005, 0.02, 8)
    return reverb(x * 0.4, 0.1)


def beep():
    t = t_axis(0.25)
    x = np.sin(2 * np.pi * 1760 * t) * env_ad(len(t), 0.005, 0.2, 3)
    return reverb(x * 0.25, 0.15)


def buzz(d):
    t = t_axis(d)
    x = (np.sign(np.sin(2 * np.pi * 100 * t)) * 0.3 + np.sin(2 * np.pi * 50 * t) * 0.5) * 0.12
    x = lp(x, 1800) * (0.7 + 0.3 * (rng.random(len(t)) > 0.0005))
    return np.stack([x, x])


def vibrate(n=3, on=0.55, off=0.35):
    """A phone vibrating on cloth: n short motor buzzes with a soft rattle (an incoming call at night)."""
    d = n * (on + off)
    t = t_axis(d)
    ph = np.mod(t, on + off)
    gate = np.clip(ph / 0.03, 0, 1) * np.clip((on - ph) / 0.05, 0, 1)
    motor = np.sin(2 * np.pi * 168 * t) * 0.6 + np.sign(np.sin(2 * np.pi * 84 * t)) * 0.18
    rattle = bp(rng.normal(0, 1, len(t)), 900, 3200) * (0.5 + 0.5 * np.sin(2 * np.pi * 168 * t)) * 0.25
    x = lp((motor + rattle) * gate, 3500) * 0.5
    return reverb(x, 0.1, IR_ROOM)


def phone_voice(mono):
    """A voice heard from a phone speaker: thin and a little harsh, close, no room."""
    x = bp(mono, 420, 3300, order=3)
    x = np.tanh(x / (np.abs(x).max() + 1e-6) * 2.2) * 0.62
    return np.stack([x, x])


def rain(d, inside=False):
    """Steady rain: a wide hiss with a slow swell (muffled when heard from inside a room)."""
    out = []
    t = t_axis(d)
    for k in range(2):
        x = rng.normal(0, 1, len(t))
        x = bp(x, 700, 6500) * 0.5 + hp(x, 5000) * 0.18
        if inside:
            x = lp(x, 1700) * 1.4
        out.append(x * (0.82 + 0.18 * np.sin(2 * np.pi * t / 3.7 + k)) * 0.16)
    return np.stack(out)


def thunder(d=3.4):
    """A crack, then a long rolling rumble."""
    t = t_axis(d)
    crack = bp(rng.normal(0, 1, len(t)), 150, 2400) * np.exp(-t / 0.09) * 0.9
    roll = lp(rng.normal(0, 1, len(t)), 150, order=3) * 9.0
    roll *= np.clip(t / 0.05, 0, 1) * np.exp(-t / 1.1) * (0.6 + 0.4 * np.sin(2 * np.pi * 5.3 * t) * np.sin(2 * np.pi * 0.9 * t))
    x = crack + roll
    return reverb(x / (np.abs(x).max() + 1e-6) * 0.8, 0.35, IR_HALL)


def plop():
    """One water drop landing."""
    t = t_axis(0.12)
    f = 950 * np.exp(-t / 0.035) + 280
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.03) * 0.6
    return np.stack([x, x])


def crickets(d):
    """Night insects: thin pulsing chirps, two layers a little apart."""
    t = t_axis(d)
    out = []
    for f0, rate, per, ph in ((4300.0, 27.0, 0.93, 0.0), (4850.0, 31.0, 1.31, 0.4)):
        gate = ((np.sin(2 * np.pi * rate * t) > 0.1) & (((t + ph) % per) < per * 0.45)).astype(float)
        out.append(np.sin(2 * np.pi * f0 * t) * lp(gate, 400) * 0.035)
    return np.stack([out[0] + out[1] * 0.5, out[1] + out[0] * 0.5])


def anklet():
    """Payal: two quick shakes of small bells (chhan-chhan)."""
    d = 0.7
    t = t_axis(d)
    x = np.zeros(len(t))
    for t0 in (0.0, 0.05, 0.11, 0.3, 0.34, 0.41):
        for f in (3100.0, 4250.0, 5600.0, 7100.0):
            tt = np.clip(t - t0 - rng.uniform(0, 0.012), 0, None)
            x += np.sin(2 * np.pi * f * (1 + rng.uniform(-0.01, 0.01)) * tt) * np.exp(-tt / 0.07) * (tt > 0) * 0.12
    return reverb(x, 0.3, IR_HALL)


def _lullaby(d, seed=1):
    """A slow, sad music-box lullaby in a minor key, for the horror stories (original, made in code): three beats to
    the bar, one plucked note on most beats over an eight-bar round of chords, a soft low note under every bar, a long
    hall echo. Stereo, peak 1.0."""
    rng = np.random.default_rng(seed)
    root = (57, 55, 52, 59)[seed % 4]                 # A, G, E or B minor
    beat = 60.0 / (66 + (seed * 5) % 13)
    fq = lambda m: 440.0 * 2 ** ((m - 69) / 12.0)
    chords = [(0, 3, 7), (0, 3, 7), (5, 8, 12), (0, 3, 7), (8, 12, 15), (5, 8, 12), (7, 11, 14), (0, 3, 7)]   # i i iv i VI iv V i
    shapes = [(2, 1, 0), (0, 1, 2), (2, 0, 1), (1, 2, 1)]                                                      # the chord tone on each beat
    n = int(d * SR) + 5 * SR
    x = np.zeros(n)

    def add(y, t, g):
        i = int(max(0.0, t) * SR)
        e = min(n, i + len(y))
        x[i:e] += y[:e - i] * g

    def box(m):                                       # one tooth of the music box, with a second comb a hair out of tune
        t = np.arange(int(2.6 * SR)) / SR
        f = fq(m)
        y = (np.sin(2 * np.pi * f * t) + 0.45 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 6)
             + 0.2 * np.sin(2 * np.pi * 3.01 * f * t) * np.exp(-t * 10) + 0.35 * np.sin(2 * np.pi * f * 1.004 * t))
        return y * np.exp(-t / 0.75) * np.clip(t / 0.004, 0, 1)

    def low(m):
        t = np.arange(int(3.0 * SR)) / SR
        return np.sin(2 * np.pi * fq(m) * t) * np.exp(-t / 1.4) * np.clip(t / 0.03, 0, 1)

    t0, bar = 0.5, 0
    while t0 < d + 1.0:
        k = bar % 8
        ch = chords[k]
        shape = (2, 1, 0) if k == 0 else (0, -1, -1) if k == 7 else shapes[int(rng.integers(len(shapes)))]
        for b, c in enumerate(shape):
            if c < 0 or (b == 2 and rng.random() < 0.3):
                continue                              # the round ends on one long note; now and then the third beat rests
            add(box(root + 12 + ch[c]), t0 + b * beat + rng.normal(0, 0.006), 0.8 + 0.2 * rng.random())
        if k in (0, 4):
            add(box(root + 24 + ch[0]), t0 + 0.01, 0.22)
        add(low(root - 12 + ch[0] - (12 if ch[0] >= 7 else 0)), t0, 0.5)
        t0 += 3 * beat
        bar += 1
    st = reverb(lp(x, 5000), 0.4, IR_HALL)[:, :int(d * SR)]
    return st / (np.abs(st).max() + 1e-9)


def tune(d, style='desi', seed=1):
    """A light, original background tune, made in code; every video has one under it (owner, 10 Dec 2026). Stereo,
    peak 1.0; a different `seed` gives a different key and tempo, so every story has its own tune.
    - 'eerie': a slow, sad music-box lullaby for the horror stories. Mix it at about 0.10-0.14, duck it under the
      voices, and take it out with the other sound before the scare.
    - 'desi' (tabla-style taps, bouncy bass and a plucked melody), 'lofi' (slow and soft), 'funky' (playful), from the
      older skit engine (`engine/scripts/make_short.py`): for the stories that are not horror, at about 0.10-0.16."""
    if style == 'eerie':
        return _lullaby(d, seed)
    import importlib.util
    from pathlib import Path
    from scipy.signal import resample_poly
    path = Path(__file__).resolve().parents[2] / 'engine' / 'scripts' / 'make_short.py'
    spec = importlib.util.spec_from_file_location('_skit_engine', path)
    ms = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ms)
    fn = {'desi': ms.music_lively, 'lofi': ms.music_lofi, 'funky': ms.music_funky}[style]
    x = np.asarray(fn(int(d * ms.SR) + ms.SR, seed=seed), np.float64)
    x = resample_poly(x, SR, ms.SR)[:int(d * SR)]
    x = x / (np.abs(x).max() + 1e-9)
    return np.stack([x, x])
