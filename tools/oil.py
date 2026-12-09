"""A small oil-painting engine: opaque brush strokes made of bristle lines, laid in batches, then lit as paint relief
(impasto). Used by paint_dusk.py. (paint_planet.py predates it and carries its own copy.)"""
import math
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter


def hexc(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)


def ramp(stops, v):
    """stops: [(position, "#rrggbb"), ...] ascending; v: array of positions -> colors (..., 3)."""
    xs = np.array([s[0] for s in stops], np.float32)
    cs = np.stack([hexc(s[1]) for s in stops])
    v = np.asarray(v, np.float32)
    return np.stack([np.interp(v, xs, cs[:, k]) for k in range(3)], -1).astype(np.float32)


class Canvas:
    def __init__(self, W, H, rng):
        self.W, self.H, self.R = W, H, rng
        self.rgb = np.zeros((H, W, 3), np.float32)
        self.alpha = np.zeros((H, W), np.float32)
        self.height = np.zeros((H, W), np.float32)

    def batch(self, op=1.0, thick=1.0, mask=None):
        return Batch(self, op, thick, mask)

    def finish(self, k=3.5, relief=0.55, spec_amt=38.0, blur=2.4, light=(-0.55, -0.6, 0.58)):
        hs = gaussian_filter(self.height, blur)
        gy, gx = np.gradient(hs)
        nx, ny, nz = -gx * k, -gy * k, np.ones_like(hs)
        nn = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2); nx, ny, nz = nx / nn, ny / nn, nz / nn
        L = np.array(light, np.float32); L /= np.linalg.norm(L)
        diff = nx * L[0] + ny * L[1] + nz * L[2]
        shade = 1 + relief * (diff - L[2])
        hv = L + np.array([0, 0, 1.0], np.float32); hv /= np.linalg.norm(hv)
        spec = np.clip(nx * hv[0] + ny * hv[1] + nz * hv[2], 0, 1) ** 80 * spec_amt
        spec *= (np.abs(gx) + np.abs(gy) > 0.002) * (self.rgb.mean(axis=2) / 255) ** 2
        out = np.clip(self.rgb * shade[..., None] + spec[..., None], 0, 255)
        return np.dstack([out, np.clip(self.alpha, 0, 1) * 255]).astype(np.uint8)


class Batch:
    """Strokes in one batch overwrite each other (opaque paint); lay() puts the batch over the canvas."""

    def __init__(self, cv, op, thick, mask):
        self.cv = cv
        self.c = Image.new("RGBA", (cv.W, cv.H), (0, 0, 0, 0)); self.h = Image.new("L", (cv.W, cv.H), 0)
        self.dc = ImageDraw.Draw(self.c); self.dh = ImageDraw.Draw(self.h)
        self.op, self.thick, self.mask = op, thick, mask

    def stroke(self, pts, width, color, bristles=5, gap=0.25, hval=150, jitter=(0.88, 1.1)):
        R = self.cv.R
        pts = np.asarray(pts, np.float32)
        d = np.gradient(pts, axis=0); n = np.stack([-d[:, 1], d[:, 0]], 1)
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-6
        bw = max(1.0, width / bristles * 1.6)
        for b in range(bristles):
            if R.random() < gap: continue
            off = (b - (bristles - 1) / 2) * width / bristles + R.uniform(-0.3, 0.3) * width / bristles
            p = pts + n * off
            k0 = R.randint(0, max(0, len(p) // 5)); k1 = len(p) - R.randint(0, max(0, len(p) // 4))
            p = p[k0:k1]
            if len(p) < 2: continue
            j = R.uniform(*jitter)
            c = tuple(int(max(0, min(255, v * j))) for v in color)
            seg = [tuple(q) for q in p]
            self.dc.line(seg, fill=c + (255,), width=int(round(bw)), joint="curve")
            self.dh.line(seg, fill=int(hval * R.uniform(0.6, 1.0)), width=int(round(bw)))

    def dot(self, x, y, r, color):
        self.dc.ellipse((x - r, y - r, x + r, y + r), fill=tuple(int(c) for c in color) + (255,))

    def lay(self):
        cv = self.cv
        a = np.asarray(self.c, np.float32)
        la = a[..., 3] / 255 * self.op
        if self.mask is not None: la = la * self.mask
        cv.rgb = cv.rgb * (1 - la[..., None]) + a[..., :3] * la[..., None]
        cv.alpha = cv.alpha * (1 - la) + la
        cv.height = cv.height * (1 - 0.55 * la) + np.asarray(self.h, np.float32) / 255 * self.thick * la


def line_pts(x0, y0, x1, y1, n=12, sag=0.0):
    return [(x0 + (x1 - x0) * i / (n - 1), y0 + (y1 - y0) * i / (n - 1) + sag * math.sin(math.pi * i / (n - 1))) for i in range(n)]


def ellipse_pts(cx, cy, rx, ry, rot, t0, t1, n=200, wob=0.0, ph=0.0):
    out = []
    for i in range(n):
        t = t0 + (t1 - t0) * i / (n - 1)
        k = 1 + wob * math.sin(4 * t + ph) + wob * 0.6 * math.sin(9 * t + 2 * ph)
        x, y = rx * k * math.cos(t), ry * k * math.sin(t)
        out.append((cx + x * math.cos(rot) - y * math.sin(rot), cy + x * math.sin(rot) + y * math.cos(rot)))
    return out
