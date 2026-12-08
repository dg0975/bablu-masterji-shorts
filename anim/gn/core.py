"""Painter: a small watercolour + ink renderer for horror graphic-novel frames.

How a frame is made (same order a comic artist works in):
  1. paper           warm off-white sheet with fibre texture
  2. washes          every object is painted as a watercolour wash (wobbly edge, pigment
                     mottling, granulation, darker rim where pigment pools)
  3. ink             sketchy tapered ink lines, hatching and spot blacks on top
  4. light           the finished drawing is multiplied by a light map (dark ambient night,
                     moonlight shafts, phone / tube-light glows), emissive screens stay bright.
                     The light is compressed first (Painter.TONE), the way a graphic-novel artist paints
                     night: shadows are a cool grey wash you can still read the drawing through, never black
  4b. figures        every character is drawn inside `with p.figure(...)`: when the block ends the whole
                     figure gets a soft form shadow on the side away from the light, ink hatching in
                     that shadow and one bold ink contour round its silhouette
  5. finish          tone curve, muted colour grade, vignette, paper texture and grain

No AI and no network: numpy + OpenCV only.
"""
import math
import sys
import zlib
import numpy as np
import cv2

from .geom import resample, bez

F = np.float32
LUM = np.array([0.3, 0.59, 0.11], F)


def col(c):
    """'#rrggbb' or an (r, g, b) tuple (0-1 or 0-255) -> float32 array 0-1."""
    if isinstance(c, str):
        c = c.lstrip('#')
        return np.array([int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)], F)
    c = np.asarray(c, F)
    return c / 255 if c.max() > 1.5 else c


def fbm(h, w, cell, octaves, rng):
    out = np.zeros((h, w), F)
    amp, tot = 1.0, 0.0
    for _ in range(octaves):
        gh, gw = int(h / cell) + 3, int(w / cell) + 3
        g = rng.random((gh, gw)).astype(F)
        up = cv2.resize(g, (int(gw * cell), int(gh * cell)), interpolation=cv2.INTER_CUBIC)
        out += amp * up[:h, :w]
        tot += amp
        amp *= 0.5
        cell = max(1.5, cell / 2)
    out /= tot
    out -= out.mean()
    out /= out.std() + 1e-6
    return out


def smooth1d(n, sigma, rng):
    v = rng.normal(0, 1, n + int(6 * sigma) + 2).astype(F)
    v = cv2.GaussianBlur(v.reshape(1, -1), (0, 0), sigma).ravel()
    v = v[int(3 * sigma):int(3 * sigma) + n]
    v = v - v.mean()          # a very short line is a nearly flat piece of the noise: without this its wobble
    return np.clip(v / (v.std() + 1e-3), -2.5, 2.5)     # blew up and threw the stroke far from where it belongs


def blur(m, sigma):
    if sigma <= 0:
        return m
    if sigma < 12:
        return cv2.GaussianBlur(m, (0, 0), sigma)
    k = int(sigma / 6)
    h, w = m.shape[:2]
    small = cv2.resize(m, (max(1, w // k), max(1, h // k)), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), sigma / k)
    return cv2.resize(small, (w, h), interpolation=cv2.INTER_LINEAR)


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


_NOISE = {}
_FINISH = {}
_QUANT = {}


class Painter:
    PAD = 256
    INK_GAIN = 1.3                 # every inked line this much heavier (graphic-novel line weight)
    TONE = (0.27, 0.62, 0.42)      # light response: floor, gamma, how much of the light's colour is removed.
    #                                None = plain multiply (the old, much darker look)

    def __init__(self, w=1080, h=1920, seed=7, paper='#efe7d6', ink='#15110f',
                 ambient=(0.30, 0.32, 0.40)):
        self.w, self.h = w, h
        self.rng = np.random.default_rng(seed)
        self.paper = col(paper)
        self.inkc = col(ink)
        self.c = np.empty((h, w, 3), F)
        self.c[:] = self.paper
        self.ink = np.zeros((h, w), np.uint8)
        self._dirty = False
        self.light = np.empty((h, w, 3), F)
        self.light[:] = col(ambient)
        self.emit = np.zeros((h, w, 3), F)
        key = (w, h, seed)
        if key not in _NOISE:
            H2, W2 = h + self.PAD, w + self.PAD
            r = np.random.default_rng(seed)
            nL = fbm(H2, W2, 300, 3, r)
            nM = fbm(H2, W2, 70, 3, r)
            nF = fbm(H2, W2, 70, 3, r)
            nS = fbm(H2, W2, 16, 2, r)
            nG = fbm(H2, W2, 4.0, 2, r)
            g = r.random((int(H2 / 120) + 3, int(W2 / 9) + 3)).astype(F)
            v = cv2.resize(g, (W2 + 40, H2 + 400), interpolation=cv2.INTER_CUBIC)[:H2, :W2]
            nV = (v - v.mean()) / (v.std() + 1e-6)
            X, Y = np.meshgrid(np.arange(w, dtype=F), np.arange(h, dtype=F))
            _NOISE[key] = (nL, nM, nF, nS, nG, nV, X, Y)
        self.nL, self.nM, self.nF, self.nS, self.nG, self.nV, self.X, self.Y = _NOISE[key]
        self.seed = seed
        self._collect = []
        self._keyc = {}
        self._fseed = seed
        self.anchor = False
        self.tone = self.TONE
        self.ink_gain = self.INK_GAIN

    # ------------------------------------------------------------ animation helpers
    def snapshot(self):
        """Freeze the painted background + its lights, to draw moving characters on top frame by frame."""
        self.flush()
        return (self.c.copy(), self.light.copy(), self.emit.copy())

    def restore(self, snap, seed=None):
        self.c = snap[0].copy()
        self.light = snap[1].copy()
        self.emit = snap[2].copy()
        self.ink[:] = 0
        self._dirty = False
        self._collect = []
        self.rng = np.random.default_rng(self.seed if seed is None else seed)
        self._fseed = self.seed if seed is None else seed
        self._keyc = {}
        self.anchor = True          # textures and ink wobble stay attached to each moving part

    def _rc(self):
        """Random stream for one drawing call. In animation frames it is keyed by the call site (the chain of
        caller lines outside this file) plus a per-site counter, so the same part gets the same texture and
        ink wobble in every frame even when other parts draw a different number of strokes."""
        if not self.anchor:
            return self.rng
        f = sys._getframe(1)
        while f is not None and f.f_code.co_filename == __file__:
            f = f.f_back
        key = []
        while f is not None and len(key) < 12:
            key.append(f.f_lineno)
            key.append(len(f.f_code.co_name))
            f = f.f_back
        h = zlib.crc32(repr(key).encode())
        n = self._keyc.get(h, 0)
        self._keyc[h] = n + 1
        return np.random.default_rng([self._fseed, h, n])

    # ------------------------------------------------------------ masks
    def _crop(self, field, x0, y0, x1, y1):
        ox, oy = self._rc().integers(0, self.PAD, 2)
        if self.anchor:
            h, w = y1 - y0, x1 - x0
            return field[oy:oy + h, ox:ox + w]
        return field[y0 + oy:y1 + oy, x0 + ox:x1 + ox]

    @staticmethod
    def _is_poly(p):
        return len(p) > 0 and np.ndim(p[0]) == 1 and len(p[0]) == 2

    def mask(self, shapes, evenodd=False):
        """Anti-aliased float mask from one polygon, a list of polygons, or a mask array."""
        if isinstance(shapes, np.ndarray) and shapes.ndim == 2 and shapes.shape == (self.h, self.w):
            return shapes.astype(F)
        polys = [shapes] if self._is_poly(shapes) else list(shapes)
        m = np.zeros((self.h, self.w), np.uint8)
        arrs = [np.round(np.asarray(p, float) * 16).astype(np.int32) for p in polys if len(p) >= 3]
        if evenodd:
            cv2.fillPoly(m, arrs, 255, cv2.LINE_AA, 4)
        else:
            for a in arrs:
                cv2.fillPoly(m, [a], 255, cv2.LINE_AA, 4)
        return m.astype(F) / 255

    def _bb(self, m, pad):
        ys, xs = np.nonzero(m > 0.003)
        if len(xs) == 0:
            return None
        return (int(max(0, xs.min() - pad)), int(max(0, ys.min() - pad)),
                int(min(self.w, xs.max() + pad + 1)), int(min(self.h, ys.max() + pad + 1)))

    def ramp(self, x0, y0, x1, y1):
        """Linear 0->1 ramp from (x0,y0) to (x1,y1)."""
        dx, dy = x1 - x0, y1 - y0
        L2 = dx * dx + dy * dy + 1e-6
        return np.clip(((self.X - x0) * dx + (self.Y - y0) * dy) / L2, 0, 1)

    def radial(self, cx, cy, r, power=1.5):
        d = np.sqrt((self.X - cx) ** 2 + (self.Y - cy) ** 2) / r
        return np.clip(1 - d, 0, 1) ** power

    def noise_mask(self, shape, cover=0.5, scale='M', soft=0.25, origin=None):
        """Blotchy random patches inside a shape (stains, damp, dirt). scale V = vertical streaks.
        origin=(x, y): a canvas point that moves with the shape (a character's hips, say); the patches are then
        fixed to that point, so stains ride on a moving character instead of sliding across it."""
        m = self.mask(shape)
        field = {'L': self.nL, 'M': self.nM, 'S': self.nS, 'V': self.nV}[scale]
        if origin is None:
            n = self._crop(field, 0, 0, self.w, self.h)
            thr = np.quantile(n, 1 - cover)
            return m * smoothstep(thr - soft, thr + soft, n)
        ox, oy = self._rc().integers(0, self.PAD, 2)
        out = np.zeros((self.h, self.w), F)
        bb = self._bb(m, 0)
        if bb is None:
            return out
        x0, y0, x1, y1 = bb
        fh, fw = field.shape
        ix = (np.arange(x0, x1) - int(round(origin[0])) + fw // 2 + int(ox)) % fw
        iy = (np.arange(y0, y1) - int(round(origin[1])) + fh // 2 + int(oy)) % fh
        qk = (self.seed, scale, round(float(cover), 3))
        thr = _QUANT.get(qk)
        if thr is None:
            thr = _QUANT[qk] = float(np.quantile(field[::4, ::4], 1 - cover))
        out[y0:y1, x0:x1] = m[y0:y1, x0:x1] * smoothstep(thr - soft, thr + soft, field[np.ix_(iy, ix)])
        return out

    # ------------------------------------------------------------ washes
    def wash(self, shape, color, opacity=1.0, knock=False, wobble=2.5, bleed=0.9, edge=0.35,
             var=0.11, gran=0.05, flat=False):
        """Watercolour wash. knock=True paints the object opaque over what is behind it."""
        if knock:
            self.flush()
        m = self.mask(shape)
        if knock and self._collect:
            for g in self._collect:
                np.maximum(g.mask, m, out=g.mask)
        pad = int(wobble * 3 + bleed * 3 + 14)
        bb = self._bb(m, pad)
        if bb is None:
            return
        x0, y0, x1, y1 = bb
        mo = m[y0:y1, x0:x1]
        sub = self.c[y0:y1, x0:x1]
        if knock:
            sub[:] = sub * (1 - mo[..., None]) + self.paper * mo[..., None]
        mm = mo
        if wobble > 0:
            fx = self._crop(self.nM, x0, y0, x1, y1) * wobble
            fy = self._crop(self.nF, x0, y0, x1, y1) * wobble
            gx = self.X[y0:y1, x0:x1] - x0 + fx
            gy = self.Y[y0:y1, x0:x1] - y0 + fy
            mm = cv2.remap(mo, gx.astype(F), gy.astype(F), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
            mm = np.maximum(mm, mo ** 4)
        if bleed > 0:
            mm = cv2.GaussianBlur(mm, (0, 0), bleed)
        if flat:
            dens = mm * opacity
        else:
            inner = cv2.GaussianBlur(mm, (0, 0), 4 + bleed * 2)
            edgeb = np.clip(mm - inner, 0, 1)
            nl = self._crop(self.nL, x0, y0, x1, y1)
            nm = self._crop(self.nM, x0, y0, x1, y1)
            ng = self._crop(self.nG, x0, y0, x1, y1)
            dens = mm * (1 + var * (0.6 * nl + 0.4 * nm)) + edge * 2.2 * edgeb
            dens = dens * (1 + gran * ng)
            dens = np.clip(dens * opacity, 0, 1.4)
        c = col(color)
        sub *= np.clip(1 - dens[..., None] * (1 - c), 0, 1)

    def fill(self, shape, color, **kw):
        kw.setdefault('knock', True)
        self.wash(shape, color, **kw)

    def shade(self, shape, color='#3a3f5a', opacity=0.6, **kw):
        kw.setdefault('edge', 0.25)
        self.wash(shape, color, opacity=opacity, **kw)

    def stains(self, shape, color, cover=0.35, scale='M', opacity=0.5, soft=0.5, origin=None, **kw):
        self.wash(self.noise_mask(shape, cover, scale, soft, origin), color, opacity=opacity, wobble=0, **kw)

    def gradient_wash(self, shape, color, p0, p1, opacity=0.7, **kw):
        m = self.mask(shape) * self.ramp(*p0, *p1)
        self.wash(m, color, opacity=opacity, wobble=0, **kw)

    # ------------------------------------------------------------ ink
    def _stamp(self, pts, widths, alpha, rough):
        p = np.asarray(pts, float)
        r = np.maximum(0.45, np.asarray(widths, float) / 2)
        pad = int(r.max()) + 3
        x0 = int(max(0, p[:, 0].min() - pad)); y0 = int(max(0, p[:, 1].min() - pad))
        x1 = int(min(self.w, p[:, 0].max() + pad + 1)); y1 = int(min(self.h, p[:, 1].max() + pad + 1))
        if x1 <= x0 or y1 <= y0:
            return
        tmp = np.zeros((y1 - y0, x1 - x0), np.uint8)
        for (x, y), rr in zip(p, r):
            cv2.circle(tmp, (int((x - x0) * 16), int((y - y0) * 16)), int(rr * 16), 255, -1, cv2.LINE_AA, 4)
        a = tmp.astype(F) / 255 * alpha
        if rough > 0:
            ng = self._crop(self.nS, x0, y0, x1, y1)
            a *= np.clip(1 - rough * np.clip(ng, 0, None), 0, 1)
        sub = self.ink[y0:y1, x0:x1]
        np.maximum(sub, (a * 255).astype(np.uint8), out=sub)
        self._dirty = True

    def line(self, pts, w=2.4, taper=0.3, jit=0.7, press=0.25, alpha=1.0, over=0.0,
             closed=False, sketch=0, rough=0.0, minw=0.35, wprof=None):
        """Hand-inked line: tapered ends, pressure variation, slight wobble, optional re-strokes."""
        pts = list(pts)
        if len(pts) < 2:
            return
        if closed:
            pts = pts + [pts[0]]
        q = np.asarray(pts, float)
        q[:, 0] = np.clip(q[:, 0], -2 * self.w, 3 * self.w)
        q[:, 1] = np.clip(q[:, 1], -2 * self.h, 3 * self.h)
        p = resample(q, 1.0)
        n = len(p)
        if n < 2:
            return
        if over:
            d0 = p[0] - p[min(4, n - 1)]; d0 /= np.linalg.norm(d0) + 1e-6
            d1 = p[-1] - p[max(-5, -n)]; d1 /= np.linalg.norm(d1) + 1e-6
            e0 = [p[0] + d0 * k for k in np.arange(over, 0, -1.0)]
            e1 = [p[-1] + d1 * k for k in np.arange(1.0, over + 1)]
            p = np.concatenate([np.array(e0).reshape(-1, 2), p, np.array(e1).reshape(-1, 2)])
            n = len(p)
        tang = np.gradient(p, axis=0)
        tang /= np.linalg.norm(tang, axis=1, keepdims=True) + 1e-6
        nrm = np.stack([-tang[:, 1], tang[:, 0]], 1)
        R = self._rc()
        w = w * self.ink_gain
        for k in range(1 + sketch):
            ww = w if k == 0 else w * R.uniform(0.45, 0.7)
            aa = alpha if k == 0 else alpha * 0.55
            off = smooth1d(n, max(6, n / 5), R) * jit * (1 if k == 0 else 1.6)
            q = p + nrm * off[:, None]
            u = np.linspace(0, 1, n)
            L = n
            tl = min(0.5, (taper * 40) / max(L, 1)) if taper else 0
            if tl > 0:
                t = np.minimum(1, np.minimum(u / tl, (1 - u) / tl))
                prof = minw + (1 - minw) * (t * t * (3 - 2 * t))
            else:
                prof = np.ones(n)
            prof = prof * (1 + press * smooth1d(n, max(8, n / 4), R))
            if wprof is not None:
                wp = np.asarray(wprof, float)
                prof = prof * np.interp(u, np.linspace(0, 1, len(wp)), wp)
            if k > 0:
                a0 = int(R.uniform(0, 0.25) * n)
                a1 = n - int(R.uniform(0, 0.25) * n)
                q, prof = q[a0:a1], prof[a0:a1]
                if len(q) < 2:
                    continue
            self._stamp(q, ww * np.clip(prof, 0.15, 2), aa, rough)

    def outline(self, poly, w=2.4, **kw):
        kw.setdefault('taper', 0)
        self.line(poly, w=w, closed=True, **kw)

    def lines(self, polys, w=2.0, **kw):
        for p in polys:
            self.line(p, w=w, **kw)

    def hatch(self, shape, angle=45, sp=7.0, w=1, alpha=0.8, jit=0.5, seg=(30, 120), gap=(2, 16),
              cross=False, edge_soft=0.3, density=None):
        """Ink hatching clipped to a shape (soft, slightly ragged boundary)."""
        m = self.mask(shape)
        if density is not None:
            m = m * density
        bb = self._bb(m, 2)
        if bb is None:
            return
        x0, y0, x1, y1 = bb
        mm = m[y0:y1, x0:x1]
        hh, ww = mm.shape
        tmp = np.zeros((hh, ww), np.uint8)
        a = math.radians(angle)
        d = np.array([math.cos(a), math.sin(a)])
        nv = np.array([-d[1], d[0]])
        c = np.array([ww / 2, hh / 2])
        R = math.hypot(ww, hh) / 2 + 4
        thick = max(1, int(round(w)))
        G = self._rc()
        for k in np.arange(-R, R, sp):
            base = c + nv * (k + G.uniform(-0.2, 0.2) * sp)
            s = -R + G.uniform(0, seg[0])
            while s < R:
                L = G.uniform(*seg)
                p0 = base + d * s
                p1 = base + d * (s + L)
                mid = (p0 + p1) / 2 + nv * G.normal(0, jit * 2)
                pts = np.round(np.array(bez(p0, mid, p1, 5)) * 16).astype(np.int32)
                cv2.polylines(tmp, [pts], False, 255, thick, cv2.LINE_AA, 4)
                s += L + G.uniform(*gap)
        rag = np.clip((mm - 0.5 + edge_soft * self._crop(self.nS, x0, y0, x1, y1) * 0.5) * 3 + 0.5, 0, 1) \
            if edge_soft else mm
        val = tmp.astype(F) / 255 * rag * alpha
        sub = self.ink[y0:y1, x0:x1]
        np.maximum(sub, (val * 255).astype(np.uint8), out=sub)
        self._dirty = True
        if cross:
            self.hatch(shape, angle + 75, sp * 1.25, w, alpha * 0.85, jit, seg, gap, False, edge_soft, density)

    def dots(self, shape, n=200, r=(0.6, 1.4), alpha=0.8):
        """Stipple dots inside a shape (stubble, dirt)."""
        m = self.mask(shape)
        ys, xs = np.nonzero(m > 0.4)
        if len(xs) == 0:
            return
        G = self._rc()
        if self.anchor:
            # stable dots: same relative spots inside the shape every frame
            x0, y0 = xs.min(), ys.min()
            bw, bh = xs.max() - x0 + 1, ys.max() - y0 + 1
            for _ in range(n):
                fx, fy, rr = G.random(), G.random(), G.uniform(*r)
                xi, yi = int(x0 + fx * bw), int(y0 + fy * bh)
                if 0 <= yi < self.h and 0 <= xi < self.w and m[yi, xi] > 0.4:
                    self._stamp([(xi + 0.5, yi + 0.5)], [2 * rr], alpha * m[yi, xi], 0)
            return
        idx = G.integers(0, len(xs), n)
        for i in idx:
            x, y = xs[i] + G.random(), ys[i] + G.random()
            self._stamp([(x, y)], [2 * G.uniform(*r)], alpha * m[ys[i], xs[i]], 0)

    def splatter(self, shape, n=30, color=None, r=(0.8, 3.0), alpha=0.6):
        self.dots(shape, n, r, alpha)

    def shadow_hatch(self, lo=0.10, hi=0.32, sp=6.5, angle=55, alpha=0.7, cross_below=0.0, where=None):
        """Hatch every area the light map leaves in shadow (darker -> denser)."""
        lum = self.light @ np.array([0.3, 0.59, 0.11], F)
        dens = smoothstep(hi, lo, lum)
        if where is not None:
            dens = dens * self.mask(where)
        self.hatch(dens, angle=angle, sp=sp, alpha=alpha, seg=(10, 38), gap=(4, 26), edge_soft=0.6, jit=0.9)
        if cross_below:
            d2 = smoothstep(cross_below, cross_below * 0.5, lum)
            if where is not None:
                d2 = d2 * self.mask(where)
            self.hatch(d2, angle=angle + 80, sp=sp * 1.2, alpha=alpha * 0.8, seg=(10, 34), gap=(4, 26), edge_soft=0.6, jit=0.9)

    def flush(self):
        if self._dirty:
            a = self.ink.astype(F) / 255
            self.c *= (1 - a[..., None])
            self.c += self.inkc * a[..., None]
            self.ink[:] = 0
            self._dirty = False

    def spot_black(self, shape, opacity=0.92, **kw):
        """Solid ink area (graphic-novel 'spotted blacks')."""
        self.flush()
        kw.setdefault('wobble', 1.2)
        kw.setdefault('edge', 0.1)
        kw.setdefault('var', 0.06)
        self.wash(shape, self.inkc, opacity=opacity, **kw)

    class _Group:
        def __init__(self, painter):
            self.p = painter
            self.mask = np.zeros((painter.h, painter.w), F)

        def __enter__(self):
            self.p._collect.append(self)
            return self

        def __exit__(self, *a):
            self.p._collect.remove(self)

    def collect(self):
        """with p.collect() as g: ...  -> g.mask is the union of every object painted inside."""
        return Painter._Group(self)

    # ------------------------------------------------------------ figures (characters)
    _HF = {}

    def hatch_field(self, dens, angle=58, sp=6.0, w=1, alpha=0.5, anchor=(0.0, 0.0), seg=(14, 46), gap=(3, 14),
                    jit=0.6, key=0):
        """Ink hatching inside a density map (0-1). The strokes sit on a fixed lattice round `anchor` (a point
        that moves with the character, like the hips), so the pattern rides with the figure and never
        flickers when its outline changes from frame to frame."""
        bb = self._bb(dens, 2)
        if bb is None:
            return
        x0, y0, x1, y1 = bb
        a = math.radians(angle)
        d = np.array([math.cos(a), math.sin(a)])
        nv = np.array([-d[1], d[0]])
        A = np.asarray(anchor, float)
        cr = np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1]], float) - A
        kn, ks = cr @ nv, cr @ d
        i0, i1 = int(math.floor(kn.min() / sp)), int(math.ceil(kn.max() / sp))
        s0, s1 = ks.min(), ks.max()
        PER = 1536.0
        tmp = np.zeros((y1 - y0, x1 - x0), np.uint8)
        thick = max(1, int(round(w)))
        org = np.array([x0, y0], float)
        for i in range(i0, i1 + 1):
            ck = (angle, sp, seg, gap, jit, key, i)
            pat = Painter._HF.get(ck)
            if pat is None:
                G = np.random.default_rng([977, int(key), i + 100000])
                off = (i + G.uniform(-0.2, 0.2)) * sp
                s, dashes = G.uniform(0, seg[1]), []
                while s < PER:
                    L = G.uniform(*seg)
                    dashes.append((s, s + L, G.normal(0, jit * 2)))
                    s += L + G.uniform(*gap)
                pat = Painter._HF[ck] = (off, dashes)
            off, dashes = pat
            base = A + nv * off - org
            for per in range(int(math.floor(s0 / PER)), int(math.floor(s1 / PER)) + 1):
                for a0, a1, j in dashes:
                    a0, a1 = a0 + per * PER, a1 + per * PER
                    if a1 < s0 or a0 > s1:
                        continue
                    p0, p1 = base + d * a0, base + d * a1
                    mid = (p0 + p1) / 2 + nv * j
                    pts = np.round(np.array(bez(p0, mid, p1, 5)) * 16).astype(np.int32)
                    cv2.polylines(tmp, [pts], False, 255, thick, cv2.LINE_AA, 4)
        val = tmp.astype(F) / 255 * dens[y0:y1, x0:x1] * alpha
        sub = self.ink[y0:y1, x0:x1]
        np.maximum(sub, (np.clip(val, 0, 1) * 255).astype(np.uint8), out=sub)
        self._dirty = True

    def contour(self, m, w=3.0, light=(-0.55, -0.83), var=0.4, alpha=1.0, min_len=50):
        """One bold ink line round the silhouette of a mask (a whole figure, holes included): heavier on the
        side away from the light, lighter towards it. No wobble, so it is rock steady from frame to frame."""
        mb = (cv2.GaussianBlur(m, (0, 0), 1.0) > 0.5).astype(np.uint8)
        cs, _ = cv2.findContours(mb, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
        lx, ly = light
        for c in cs:
            if len(c) < min_len:
                continue
            q = c[:, 0, :].astype(float)
            k = 9
            ker = np.ones(k) / k
            qs = np.stack([np.convolve(np.r_[q[-(k // 2):, i], q[:, i], q[:k // 2, i]], ker, 'valid') for i in (0, 1)], 1)
            t = np.roll(qs, -3, 0) - np.roll(qs, 3, 0)
            t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-6
            n = np.stack([t[:, 1], -t[:, 0]], 1)
            pr = qs[::max(1, len(qs) // 24)] + n[::max(1, len(qs) // 24)] * 4
            xi = np.clip(pr[:, 0].astype(int), 0, self.w - 1)
            yi = np.clip(pr[:, 1].astype(int), 0, self.h - 1)
            if m[yi, xi].mean() > 0.5:                   # n must point out of the shape
                n = -n
            wd = w * self.ink_gain * np.clip(1 + var * -(n[:, 0] * lx + n[:, 1] * ly), 0.45, 1.6)
            keep = (q[:, 0] > 1) & (q[:, 0] < self.w - 2) & (q[:, 1] > 1) & (q[:, 1] < self.h - 2)
            if keep.sum() > 2:
                self._stamp(qs[keep], wd[keep], alpha, 0)

    def model(self, m, light=(-0.55, -0.83), form=0.5, hatch=0.42, contour=3.0, color='#2b2833', r=None,
              anchor=None, angle=58, sp=5.5, key=0):
        """Give a finished figure (mask m) its volume: a soft form shadow along the side away from the light,
        ink hatching in the deeper part of that shadow, and a bold contour. light = direction TO the light
        in screen pixels (x right, y down), e.g. (-0.55, -0.83) = from the upper left."""
        self.flush()
        bb = self._bb(m, 4)
        if bb is None:
            return
        x0, y0, x1, y1 = bb
        mm = m[y0:y1, x0:x1]
        if r is None:
            r = float(np.clip(math.sqrt(float(mm.sum())) / 15.0, 7.0, 34.0))
        lx, ly = light
        nl = math.hypot(lx, ly) + 1e-6
        lx, ly = lx / nl, ly / nl
        if form or hatch:
            b = blur(mm, r)
            gy, gx = np.gradient(b)
            d = np.clip((gx * lx + gy * ly) * r * 2.6, 0, 1) * mm
            full = np.zeros((self.h, self.w), F)
            if form:
                full[y0:y1, x0:x1] = d
                self.wash(full, color, opacity=form, wobble=0, bleed=0, flat=True)
            if hatch:
                full[y0:y1, x0:x1] = smoothstep(0.28, 0.8, d)
                if anchor is None:
                    ys, xs = np.nonzero(mm > 0.5)
                    anchor = (x0 + float(xs.mean()), y0 + float(ys.mean())) if len(xs) else (x0, y0)
                self.hatch_field(full, angle=angle, sp=sp, alpha=hatch, anchor=anchor, key=key)
        if contour:
            self.contour(m, w=contour, light=(lx, ly))

    class _Figure(_Group):
        def __init__(self, painter, kw):
            super().__init__(painter)
            self.kw = kw

        def __exit__(self, *a):
            super().__exit__(*a)
            if a[0] is None:
                self.p.model(self.mask, **self.kw)

    def figure(self, **kw):
        """with p.figure(light=(-0.55, -0.83), anchor=hips_xy) as fig: draw one character.  Like collect()
        (fig.mask = its silhouette), and when the block ends the figure gets form shadow, hatching and a bold
        contour (see model()). Draw every character inside one of these so they all share the same look."""
        return Painter._Figure(self, kw)

    def light_reset(self, shape, color, soft=1.5):
        """Replace the light inside a shape (so room lights do not fall on a foreground figure)."""
        m = blur(self.mask(shape), soft)[..., None]
        self.light = self.light * (1 - m) + col(color) * m

    def defocus(self, sigma=2.0):
        """Soft-focus everything painted so far (background depth of field)."""
        self.flush()
        self.c = cv2.GaussianBlur(self.c, (0, 0), sigma)

    def rim(self, shapes, dx=-7, dy=0, color=(0.6, 0.7, 0.95), k=0.9, soft=2.5):
        """Rim light on the edges of a silhouette that face the light (light comes from -dx,-dy side)."""
        m = self.mask(shapes)
        sh = np.roll(np.roll(m, int(dx), axis=1), int(dy), axis=0)
        r = np.clip(m - sh, 0, 1)
        self.light += blur(r, soft)[..., None] * col(color) * k

    # ------------------------------------------------------------ light
    def light_add(self, shape, color, k=1.0, soft=30):
        m = blur(self.mask(shape), soft)
        self.light += m[..., None] * col(color) * k

    def lamp(self, x, y, r, color, k=1.0, power=1.8):
        self.light += self.radial(x, y, r, power)[..., None] * col(color) * k

    def shadow(self, shape, k=0.7, soft=10):
        m = blur(self.mask(shape), soft)
        self.light *= (1 - k * m)[..., None]

    def emissive(self, shape, color=(1, 1, 1), k=1.0, soft=1.0):
        m = blur(self.mask(shape), soft)[..., None]
        self.light = self.light * (1 - m) + col(color) * k * m

    def glow(self, x, y, r, color, k=0.5, power=2.2):
        self.emit += self.radial(x, y, r, power)[..., None] * col(color) * k

    def glow_shape(self, shape, color, k=0.4, soft=30):
        self.emit += blur(self.mask(shape), soft)[..., None] * col(color) * k

    def paste(self, img, quad, emissive=1.0, alpha=None):
        """Put a rendered picture (float RGB 0-1) into a 4-point quad (TL, TR, BR, BL)."""
        self.flush()
        h, w = img.shape[:2]
        src = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
        M = cv2.getPerspectiveTransform(src, np.float32(quad))
        warped = cv2.warpPerspective(img.astype(F), M, (self.w, self.h), flags=cv2.INTER_LINEAR)
        a = np.ones((h, w), F) if alpha is None else alpha.astype(F)
        m = cv2.warpPerspective(a, M, (self.w, self.h), flags=cv2.INTER_LINEAR)[..., None]
        self.c = self.c * (1 - m) + warped * m
        if emissive:
            self.light = self.light * (1 - m) + emissive * m

    # ------------------------------------------------------------ output
    def lit(self):
        self.flush()
        L = self.light
        if self.tone:
            floor, g, ds = self.tone
            L = np.maximum(L, 0)
            lum = (L @ LUM)[..., None]
            L = lum + (L - lum) * (1 - ds)
            L = floor + (1 - floor) * np.power(L, g)
        return self.c * L + self.emit

    def finish(self, img=None, exposure=1.0, desat=0.22, lift='#0e1119', contrast=1.06,
               vignette=0.5, grain=0.014, bloom=0.25, tint_shadow=(0.0, 0.01, 0.035),
               tint_high=(0.03, 0.015, -0.02), seed=3):
        x = (self.lit() if img is None else img) * exposure
        if bloom:
            hi = np.clip(x - 0.75, 0, None)
            x = x + blur(hi, 14) * bloom + blur(hi, 45) * bloom * 0.8
        # soft shoulder
        x = np.where(x < 0.75, x, 0.75 + 0.25 * (1 - np.exp(-(x - 0.75) / 0.25)))
        lum = (x @ np.array([0.3, 0.59, 0.11], F))[..., None]
        x = lum + (x - lum) * (1 - desat)
        x = np.clip((x - 0.42) * contrast + 0.42, 0, None)
        lum = (x @ np.array([0.3, 0.59, 0.11], F))[..., None]
        x = x + (1 - lum) ** 2 * np.array(tint_shadow, F) * (lum > 0.02) + lum ** 2 * np.array(tint_high, F)
        lift = col(lift)
        x = lift + x * (1 - lift)
        h, w = x.shape[:2]
        fk = (h, w, seed)
        if fk not in _FINISH:
            X, Y = np.meshgrid(np.linspace(-1, 1, w, dtype=F), np.linspace(-1, 1, h, dtype=F))
            r = np.sqrt((X * 1.0) ** 2 + (Y * 0.82) ** 2)
            vg = smoothstep(0.45, 1.35, r).astype(F)
            rng0 = np.random.default_rng(seed)
            fib = fbm(h, w, 6, 2, rng0) * 0.5 + fbm(h, w, 40, 2, rng0) * 0.5
            tex = (1 - 0.035 * np.clip(fib, -2, 2)).astype(F)
            gr = rng0.normal(0, 1, (h, w, 1)).astype(F)
            _FINISH[fk] = (vg, tex, gr)
        vg, tex, gr = _FINISH[fk]
        if vignette:
            x = x * (1 - vignette * vg)[..., None]
        x = x * tex[..., None]
        if grain:
            x = x + gr * grain * (0.4 + 0.6 * (1 - x.mean(2, keepdims=True)))
        return (np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8)


def save(img_u8, path):
    cv2.imwrite(str(path), cv2.cvtColor(img_u8, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_PNG_COMPRESSION, 6])
