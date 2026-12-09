"""Paint the hero picture procedurally, in the manner of an oil painting (style reference: homepage/2.jpg):
an ivory planet in heavy brushwork, ONE broad ring that passes in front of it, and a few barely visible gold lines.
Outputs (transparent background, to sit on the brushed-black canvas tile):
  planet-<w>.webp  at two sizes, and canvas.jpg  (tileable brushed black).
Usage: python3 paint_planet.py OUTDIR"""
import math, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter

OUT = sys.argv[1]
R = random.Random(29)
NR = np.random.default_rng(29)

SS = 2                      # supersampling
r = 200 * SS                # planet radius in working pixels (final: 200 px)
W, H = 8 * r, 6 * r         # final 1600 x 1200
cx, cy = W / 2, H / 2
TILT = math.radians(-26)
RX, RY = 3.15 * r, 0.62 * r  # ring outer ellipse (ry/rx ~ 0.2)

rgb = np.zeros((H, W, 3), np.float32)
alpha = np.zeros((H, W), np.float32)
height = np.zeros((H, W), np.float32)


def hexc(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)


class Batch:
    """Strokes drawn in one batch overwrite each other (opaque paint); the batch is then laid over the canvas."""
    def __init__(self, op=1.0, thick=1.0, mask=None):
        self.c = Image.new("RGBA", (W, H), (0, 0, 0, 0)); self.h = Image.new("L", (W, H), 0)
        self.dc = ImageDraw.Draw(self.c); self.dh = ImageDraw.Draw(self.h)
        self.op, self.thick, self.mask = op, thick, mask

    def stroke(self, pts, width, color, bristles=5, gap=0.25, hval=None):
        """A brush stroke along pts: several parallel bristle lines, each slightly different in tone."""
        pts = np.asarray(pts, np.float32)
        d = np.gradient(pts, axis=0); n = np.stack([-d[:, 1], d[:, 0]], 1)
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-6
        bw = max(1.0, width / bristles * 1.6)
        for b in range(bristles):
            if R.random() < gap: continue
            off = (b - (bristles - 1) / 2) * width / bristles + R.uniform(-0.3, 0.3) * width / bristles
            p = pts + n * off
            # bristles drag: shorten randomly at either end
            k0 = R.randint(0, max(0, len(p) // 5)); k1 = len(p) - R.randint(0, max(0, len(p) // 4))
            p = p[k0:k1]
            if len(p) < 2: continue
            j = R.uniform(0.86, 1.12)
            c = tuple(int(max(0, min(255, v * j))) for v in color)
            seg = [tuple(q) for q in p]
            self.dc.line(seg, fill=c + (255,), width=int(round(bw)), joint="curve")
            self.dh.line(seg, fill=int((hval if hval is not None else 150) * R.uniform(0.6, 1.0)), width=int(round(bw)))

    def lay(self):
        a = np.asarray(self.c, np.float32)
        la = a[..., 3] / 255 * self.op
        if self.mask is not None: la *= self.mask
        col = a[..., :3]
        global rgb, alpha, height
        rgb = rgb * (1 - la[..., None]) + col * la[..., None]
        alpha = alpha * (1 - la) + la
        height = height * (1 - 0.55 * la) + np.asarray(self.h, np.float32) / 255 * self.thick * la


def ring_pt(t, s):
    x, y = s * RX * math.cos(t), s * RY * math.sin(t)
    return (cx + x * math.cos(TILT) - y * math.sin(TILT), cy + x * math.sin(TILT) + y * math.cos(TILT))


def ring_path(t0, t1, s, n=None, wob=0.0, ph=0.0):
    n = n or max(3, int(abs(t1 - t0) * RX / (6 * SS)))
    out = []
    for i in range(n):
        t = t0 + (t1 - t0) * i / (n - 1)
        ss = s + wob * math.sin(3 * t + ph) * 0.5 + wob * math.sin(7.3 * t + 2 * ph) * 0.3
        out.append(ring_pt(t, ss))
    return out


SILVER = [hexc(h) for h in ("#e2ddd1", "#d6d0c3", "#c8c2b5", "#ebe5d8", "#bcb6a9")]
GOLD = [hexc(h) for h in ("#d8b36a", "#c99d4f", "#e8c98a", "#b08540")]


def paint_ring(front):
    """The one ring, painted along its curve. front=True paints the near half (over the planet)."""
    # each half reaches a little past the ends of the ring, so the two halves overlap there without a seam
    lo, hi = (-0.3, math.pi + 0.3) if front else (math.pi - 0.3, 2 * math.pi + 0.3)
    # ring body: many short strokes along the curve across the band s in [0.79, 1.0]
    for layer in range(3):
        b = Batch(op=0.92 if layer == 0 else 0.8, thick=1.0)
        for _ in range(1300 if layer == 0 else 800):
            t = R.uniform(lo - 0.3, hi); s = R.uniform(0.79, 1.0)
            L = R.uniform(0.25, 0.7)
            pts = ring_path(max(lo, t), min(hi, t + L), s, n=24, wob=0.003, ph=R.uniform(0, 6))
            # light falls from the upper left: the left end of the ring is brighter
            x = pts[0][0] / W
            base = SILVER[R.randrange(len(SILVER))] * (1.06 - 0.22 * x)
            if R.random() < 0.07: base = GOLD[R.randrange(len(GOLD))] * 0.95
            b.stroke(pts, width=R.uniform(3, 7) * SS, color=base, bristles=R.randint(4, 8), gap=0.2, hval=130)
        b.lay()
    # gold and ivory edge lines, several nearly identical, like scratched outlines
    b = Batch(op=0.95, thick=0.6)
    for s, cols, w in ((1.0, GOLD, 1.6), (0.995, GOLD, 1.0), (0.80, GOLD, 1.4), (0.79, SILVER, 1.0), (0.9, GOLD, 0.8)):
        for _ in range(2):
            t0 = lo + R.uniform(0, 0.12); t1 = hi - R.uniform(0, 0.12)
            b.stroke(ring_path(t0, t1, s + R.uniform(-0.006, 0.006), wob=0.004, ph=R.uniform(0, 6)),
                     width=w * SS * 1.5, color=cols[R.randrange(len(cols))], bristles=2, gap=0.1, hval=90)
    b.lay()


# ---------------------------------------------------------------- back half of the ring
paint_ring(front=False)

# ---------------------------------------------------------------- the planet
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
dx, dy = (xx - cx) / r, (yy - cy) / r
rr = np.sqrt(dx ** 2 + dy ** 2)
# a slightly uneven, hand-painted edge
ang = np.arctan2(dy, dx)
edge = 1 + 0.006 * np.sin(5 * ang + 1) + 0.004 * np.sin(13 * ang + 2)
disk = np.clip((edge - rr) * r / 2.5, 0, 1)
nz = np.sqrt(np.clip(1 - rr ** 2, 0, 1))
Ld = np.array([-0.72, -0.58, 0.38]); Ld /= np.linalg.norm(Ld)
lam = 0.10 + 0.9 * np.clip(dx * Ld[0] + dy * Ld[1] + nz * Ld[2], 0, 1)


def ramp(v):
    stops = [(0.0, "#1c1a17"), (0.2, "#3a3630"), (0.45, "#7d776b"), (0.7, "#c9c2b2"), (0.88, "#e9e3d4"), (1.0, "#faf6ec")]
    v = np.asarray(v, np.float32); out = np.zeros(v.shape + (3,), np.float32)
    for (a, ca), (b2, cb) in zip(stops, stops[1:]):
        m = (v >= a) & (v <= b2); f = ((v - a) / (b2 - a))[m][:, None]
        out[m] = hexc(ca) * (1 - f) + hexc(cb) * f
    return out


under = ramp(lam)
rgb = rgb * (1 - disk[..., None]) + under * disk[..., None]
alpha = alpha * (1 - disk) + disk
height = height * (1 - disk) + 0.3 * disk


def sphere_color(x, y):
    u, v = (x - cx) / r, (y - cy) / r
    z = math.sqrt(max(0.0, 1 - u * u - v * v))
    l = 0.10 + 0.9 * max(0.0, u * Ld[0] + v * Ld[1] + z * Ld[2])
    return ramp(np.array([l]))[0]


# brushwork: short curved strokes that wrap around the sphere, cross-hatched, toned by the light
for layer, (n, wmin, wmax) in enumerate(((2200, 4, 9), (2600, 2.5, 6), (1800, 1.5, 3.5))):
    b = Batch(op=0.9, thick=1.0, mask=disk)
    for _ in range(n):
        while True:
            u, v = R.uniform(-1, 1), R.uniform(-1, 1)
            if u * u + v * v < 1.0: break
        x, y = cx + u * r, cy + v * r
        # direction: along latitude circles of a tilted axis, with a second cross-hatching family
        base_ang = math.atan2(v, u) + math.pi / 2 if R.random() < 0.5 else math.radians(-28)
        a = base_ang + R.gauss(0, 0.32)
        L = R.uniform(0.10, 0.34) * r
        bend = R.uniform(-0.2, 0.2)
        pts = []
        for i in range(8):
            f = i / 7 - 0.5
            aa = a + bend * f
            pts.append((x + math.cos(aa) * L * f, y + math.sin(aa) * L * f + bend * L * f * f))
        col = sphere_color(x, y) * R.uniform(0.93, 1.07)
        lit = float(sphere_color(x, y).mean()) / 255
        if R.random() < 0.025 * lit: col = GOLD[R.randrange(len(GOLD))] * (0.6 + 0.4 * lit)
        if R.random() < 0.04 * lit ** 3: col = hexc("#fbf8f0")
        b.stroke(pts, width=R.uniform(wmin, wmax) * SS, color=col, bristles=R.randint(3, 6), gap=0.3, hval=200)
    b.lay()

# a few long gold scratches on the surface (as in the reference)
b = Batch(op=0.55, thick=0.3, mask=disk * np.clip(lam * 1.3 - 0.2, 0, 1))
for _ in range(14):
    u, v = R.uniform(-0.8, 0.8), R.uniform(-0.8, 0.8)
    a = math.radians(R.gauss(-25, 25)); L = R.uniform(0.2, 0.55) * r
    x, y = cx + u * r, cy + v * r
    pts = [(x + math.cos(a) * L * (i / 5 - .5), y + math.sin(a) * L * (i / 5 - .5) + 0.06 * L * (i / 5 - .5) ** 2) for i in range(6)]
    b.stroke(pts, width=1.2 * SS, color=GOLD[R.randrange(len(GOLD))], bristles=1, gap=0, hval=80)
b.lay()

# the ring's shadow on the planet, just below the near half of the ring
xl = (xx - cx) * math.cos(-TILT) - (yy - cy - 0.10 * r) * math.sin(-TILT)
yl = (xx - cx) * math.sin(-TILT) + (yy - cy - 0.10 * r) * math.cos(-TILT)
sr = np.sqrt((xl / RX) ** 2 + (yl / RY) ** 2)
sh = gaussian_filter(((sr > 0.79) & (sr < 1.0) & (yl > 0)).astype(np.float32), 6 * SS) * disk
rgb *= (1 - 0.55 * sh)[..., None]

# the near half of the ring
paint_ring(front=True)

# ---------------------------------------------------------------- faint lines (若隐若现)
def faint(pts, width, color, op):
    b = Batch(op=op, thick=0.15)
    b.stroke(pts, width=width, color=color, bristles=1, gap=0, hval=40)
    b.lay()


def wobbly_ellipse(ex, ey, a, b2, rot, t0, t1, n=260, ph=0.0, wob=0.004):
    out = []
    for i in range(n):
        t = t0 + (t1 - t0) * i / (n - 1)
        k = 1 + wob * math.sin(4 * t + ph) + wob * 0.6 * math.sin(9 * t + 2 * ph)
        x, y = a * k * math.cos(t), b2 * k * math.sin(t)
        out.append((ex + x * math.cos(rot) - y * math.sin(rot), ey + x * math.sin(rot) + y * math.cos(rot)))
    return out


# loose orbits around the planet, partial, near-concentric (the reference has three or four)
for i, (a, e, rot, t0, t1, op) in enumerate((
        (1.42, 0.98, -0.3, 2.6, 7.4, 0.42), (1.58, 0.95, -0.5, 3.4, 6.9, 0.30), (1.82, 0.9, -0.4, 2.2, 5.0, 0.26),
        (2.05, 0.86, -0.45, 4.0, 7.0, 0.22), (2.35, 0.5, -0.38, 3.3, 6.0, 0.16))):
    for k in range(2):
        faint(wobbly_ellipse(cx + R.uniform(-6, 6) * SS, cy + R.uniform(-6, 6) * SS, a * r * R.uniform(.99, 1.01), a * e * r,
                             rot, t0 + R.uniform(-.1, .1), t1 + R.uniform(-.1, .1), ph=R.uniform(0, 6)),
              width=R.uniform(0.9, 1.5) * SS, color=GOLD[R.randrange(len(GOLD))], op=min(1, op * 1.5) * R.uniform(0.6, 1.0))
# long thin streaks, lower right and lower left
for (x0, y0, x1, y1, op) in ((0.62, 0.86, 0.98, 0.70, 0.30), (0.70, 0.93, 0.99, 0.80, 0.18),
                             (0.02, 0.62, 0.20, 0.47, 0.22), (0.0, 0.70, 0.12, 0.62, 0.14)):
    pts = [(W * (x0 + (x1 - x0) * i / 30), H * (y0 + (y1 - y0) * i / 30) - 0.02 * H * math.sin(math.pi * i / 30)) for i in range(31)]
    faint(pts, 1.1 * SS, GOLD[0], op)

# stars
for _ in range(70):
    x, y = R.uniform(0, W), R.uniform(0, H)
    if math.hypot((x - cx) / RX, (y - cy) / (2.2 * r)) < 1.0: continue
    s = R.choice([1.0, 1.2, 1.5, 2.0, 2.6]) * SS
    col = GOLD[0] if R.random() < 0.3 else hexc("#f3eee2")
    b = Batch(op=R.uniform(0.35, 0.95), thick=0.1)
    b.dc.ellipse((x - s, y - s, x + s, y + s), fill=tuple(int(c) for c in col) + (255,))
    b.lay()

# ---------------------------------------------------------------- impasto: light the paint relief
hs = gaussian_filter(height, 1.2 * SS)
gy, gx = np.gradient(hs)
k = 3.5
nx, ny, nzz = -gx * k, -gy * k, np.ones_like(hs)
nn = np.sqrt(nx ** 2 + ny ** 2 + nzz ** 2); nx, ny, nzz = nx / nn, ny / nn, nzz / nn
L2 = np.array([-0.55, -0.6, 0.58]); L2 /= np.linalg.norm(L2)
diff = nx * L2[0] + ny * L2[1] + nzz * L2[2]
flat = L2[2]
shade = 1 + 0.55 * (diff - flat)
hv = L2 + np.array([0, 0, 1.0]); hv /= np.linalg.norm(hv)
spec = np.clip(nx * hv[0] + ny * hv[1] + nzz * hv[2], 0, 1) ** 80 * 38
spec *= (np.abs(gx) + np.abs(gy) > 0.002) * (rgb.mean(axis=2) / 255) ** 2
out = np.clip(rgb * shade[..., None] + spec[..., None], 0, 255)

img = np.dstack([out, np.clip(alpha, 0, 1) * 255]).astype(np.uint8)
im = Image.fromarray(img, "RGBA")
# un-premultiplied edges: transparent pixels take a dark color so resampling does not halo
big = im.resize((W // SS, H // SS), Image.LANCZOS)
big.save(f"{OUT}/planet-1600.webp", quality=84, method=6)
big.resize((800, 600), Image.LANCZOS).save(f"{OUT}/planet-800.webp", quality=84, method=6)
big.save(f"{OUT}/planet-1600.png")

# ---------------------------------------------------------------- brushed black canvas (tileable)
T = 900
cv = np.zeros((T, T, 3), np.float32) + hexc("#0b0b0c")
ch = np.zeros((T, T), np.float32)
tile = Image.new("RGB", (T * 3, T * 3));
ci = Image.new("RGBA", (T * 3, T * 3), (11, 11, 12, 255)); hi_ = Image.new("L", (T * 3, T * 3), 0)
dc, dh = ImageDraw.Draw(ci), ImageDraw.Draw(hi_)
for _ in range(1400):
    x, y = R.uniform(T, 2 * T), R.uniform(T, 2 * T)
    a = math.radians(R.gauss(-4, 10)); L = R.uniform(60, 260)
    w = R.uniform(8, 26)
    tone = R.choice([9, 10, 11, 12, 13, 10, 9, 8])
    nb = R.randint(4, 9)
    for bb in range(nb):
        if R.random() < 0.3: continue
        off = (bb - nb / 2) * w / nb
        p0 = (x - math.cos(a) * L / 2 - math.sin(a) * off, y - math.sin(a) * L / 2 + math.cos(a) * off)
        p1 = (x + math.cos(a) * L / 2 - math.sin(a) * off, y + math.sin(a) * L / 2 + math.cos(a) * off)
        t2 = tone + R.randint(-2, 2)
        for ox in (-T, 0, T):
            for oy in (-T, 0, T):
                dc.line([(p0[0] + ox, p0[1] + oy), (p1[0] + ox, p1[1] + oy)], fill=(t2, t2, t2 + 1, 255), width=max(1, int(w / nb * 1.5)))
                dh.line([(p0[0] + ox, p0[1] + oy), (p1[0] + ox, p1[1] + oy)], fill=R.randint(60, 140), width=max(1, int(w / nb * 1.5)))
c = np.asarray(ci, np.float32)[T:2 * T, T:2 * T, :3]
h2 = gaussian_filter(np.asarray(hi_, np.float32)[T:2 * T, T:2 * T] / 255, 1.0, mode="wrap")
gy, gx = np.gradient(h2)
sh = 1 + 2.0 * (-gx * -0.55 + -gy * -0.6)
c = np.clip(c * sh[..., None], 0, 255)
Image.fromarray(c.astype(np.uint8), "RGB").save(f"{OUT}/canvas.jpg", quality=82, optimize=True, progressive=True)
print("done")
