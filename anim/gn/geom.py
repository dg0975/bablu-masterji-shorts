"""Geometry helpers: splines, simple shapes, transforms and a small perspective camera.

Every shape is a plain list of (x, y) points in canvas pixels, so it can be filled, inked,
hatched or used as a light / shadow area by the Painter.
"""
import math
import numpy as np


# ---------------------------------------------------------------- curves
def catmull(pts, closed=False, n=10):
    """Smooth curve through the given key points (Catmull-Rom)."""
    p = [tuple(map(float, q)) for q in pts]
    if len(p) < 3:
        return p
    out = []
    m = len(p)
    rng = range(m) if closed else range(m - 1)
    for i in rng:
        p0 = p[(i - 1) % m] if (closed or i > 0) else p[0]
        p1 = p[i]
        p2 = p[(i + 1) % m]
        p3 = p[(i + 2) % m] if (closed or i + 2 < m) else p[-1]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                       + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                       + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x, y))
    if not closed:
        out.append(p[-1])
    return out


def bez(p0, c, p1, n=16):
    """Quadratic bezier from p0 to p1 with control point c."""
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * p1[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * p1[1])
            for t in np.linspace(0, 1, n)]


def ellipse(cx, cy, rx, ry, rot=0.0, n=72, a0=0.0, a1=2 * math.pi):
    cr, sr = math.cos(rot), math.sin(rot)
    pts = []
    for a in np.linspace(a0, a1, n, endpoint=(a1 - a0) < 2 * math.pi - 1e-6):
        x, y = rx * math.cos(a), ry * math.sin(a)
        pts.append((cx + x * cr - y * sr, cy + x * sr + y * cr))
    return pts


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def rrect(x0, y0, x1, y1, r, n=6):
    r = min(r, (x1 - x0) / 2, (y1 - y0) / 2)
    pts = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -math.pi / 2), (x1 - r, y1 - r, 0),
                       (x0 + r, y1 - r, math.pi / 2), (x0 + r, y0 + r, math.pi)):
        for a in np.linspace(a0, a0 + math.pi / 2, n):
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def soft_poly(corners, bulge=0.06, n=8):
    """Polygon whose edges bow outward a little (cushions, pillows, blankets)."""
    c = np.mean(np.asarray(corners, float), axis=0)
    keys = []
    m = len(corners)
    for i in range(m):
        a = np.asarray(corners[i], float)
        b = np.asarray(corners[(i + 1) % m], float)
        mid = (a + b) / 2
        d = mid - c
        dn = d / (np.linalg.norm(d) + 1e-6)
        keys.append(tuple(a))
        keys.append(tuple(mid + dn * np.linalg.norm(b - a) * bulge))
    return catmull(keys, closed=True, n=n)


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def seg(a, b, n=2):
    return [lerp(a, b, t) for t in np.linspace(0, 1, n)]


def resample(pts, step=2.0):
    p = np.asarray(pts, float)
    if len(p) < 2:
        return p
    d = np.sqrt(((p[1:] - p[:-1]) ** 2).sum(1))
    s = np.concatenate([[0], np.cumsum(d)])
    if s[-1] < 1e-6:
        return p[:1]
    k = max(2, int(s[-1] / step) + 1)
    t = np.linspace(0, s[-1], k)
    return np.stack([np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])], 1)


def tf(pts, dx=0.0, dy=0.0, s=1.0, rot=0.0, ox=0.0, oy=0.0, sx=None, sy=None):
    """Scale (around ox, oy), rotate (degrees) and translate."""
    sx = s if sx is None else sx
    sy = s if sy is None else sy
    a = math.radians(rot)
    ca, sa = math.cos(a), math.sin(a)
    out = []
    for x, y in pts:
        x, y = (x - ox) * sx, (y - oy) * sy
        out.append((x * ca - y * sa + ox + dx, x * sa + y * ca + oy + dy))
    return out


def jitter(pts, amp, rng):
    return [(x + rng.normal(0, amp), y + rng.normal(0, amp)) for x, y in pts]


def bbox(pts):
    p = np.asarray(pts, float)
    return p[:, 0].min(), p[:, 1].min(), p[:, 0].max(), p[:, 1].max()


# ---------------------------------------------------------------- camera
class Cam:
    """Pinhole camera. World: x right, y up, z away from the viewer (metres)."""

    def __init__(self, eye, target, f, cx, cy):
        self.eye = np.asarray(eye, float)
        fwd = np.asarray(target, float) - self.eye
        self.fwd = fwd / np.linalg.norm(fwd)
        r = np.cross([0, 1, 0], self.fwd)
        self.right = r / np.linalg.norm(r)
        self.up = np.cross(self.fwd, self.right)
        self.f, self.cx, self.cy = f, cx, cy

    def __call__(self, X):
        d = np.asarray(X, float) - self.eye
        z = max(1e-3, d @ self.fwd)
        return (self.cx + self.f * (d @ self.right) / z, self.cy - self.f * (d @ self.up) / z)

    def depth(self, X):
        return (np.asarray(X, float) - self.eye) @ self.fwd

    NEAR = 0.08

    def clip_poly(self, pts3):
        """Clip a 3D polygon against the near plane (Sutherland-Hodgman)."""
        P = [np.asarray(q, float) for q in pts3]
        out = []
        m = len(P)
        for i in range(m):
            a, b = P[i], P[(i + 1) % m]
            da, db = self.depth(a) - self.NEAR, self.depth(b) - self.NEAR
            if da >= 0:
                out.append(a)
            if (da >= 0) != (db >= 0):
                t = da / (da - db)
                out.append(a + (b - a) * t)
        return out

    def clip_seg(self, a, b):
        a, b = np.asarray(a, float), np.asarray(b, float)
        da, db = self.depth(a) - self.NEAR, self.depth(b) - self.NEAR
        if da < 0 and db < 0:
            return None
        if da < 0:
            a = a + (b - a) * (da / (da - db))
        elif db < 0:
            b = a + (b - a) * (da / (da - db))
        return a, b

    def poly(self, pts3, n=1):
        """Project a 3D polygon (near-clipped); edges subdivided n times."""
        P = self.clip_poly(pts3)
        out = []
        m = len(P)
        for i in range(m):
            a, b = P[i], P[(i + 1) % m]
            for t in np.linspace(0, 1, n, endpoint=False):
                out.append(self(a + (b - a) * t))
        return out

    def line(self, a, b, n=12):
        c = self.clip_seg(a, b)
        if c is None:
            return []
        a, b = c
        return [self(a + (b - a) * t) for t in np.linspace(0, 1, n)]

    def scale_at(self, X):
        """Pixels per metre at world point X."""
        return self.f / max(1e-3, self.depth(X))


def box_faces(cam, x0, x1, y0, y1, z0, z1):
    """Visible faces of an axis-aligned box as dict name -> 2D polygon (drawn back to front)."""
    P = lambda x, y, z: (x, y, z)
    faces = {
        'front': [P(x0, y0, z0), P(x1, y0, z0), P(x1, y1, z0), P(x0, y1, z0)],
        'back': [P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)],
        'top': [P(x0, y1, z0), P(x1, y1, z0), P(x1, y1, z1), P(x0, y1, z1)],
        'bottom': [P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1)],
        'left': [P(x0, y0, z0), P(x0, y0, z1), P(x0, y1, z1), P(x0, y1, z0)],
        'right': [P(x1, y0, z0), P(x1, y0, z1), P(x1, y1, z1), P(x1, y1, z0)],
    }
    normals = {'front': (0, 0, -1), 'back': (0, 0, 1), 'top': (0, 1, 0), 'bottom': (0, -1, 0),
               'left': (-1, 0, 0), 'right': (1, 0, 0)}
    out = {}
    for k, pts in faces.items():
        c = np.mean(np.asarray(pts, float), 0)
        v = cam.eye - c
        if np.dot(v, normals[k]) > 1e-6:
            out[k] = [cam(p) for p in pts]
    return out
