"""Paint the light-theme first screen: dusk just after sunset (afterglow), in the same oil manner as paint_planet.py.
Two pictures:
  dusk-<w>.webp : the sky on the day half of the dial. Coordinates are tied to the dial: the image spans
                  x in [-1.6H, 1.6H] and y in [-1.6H, 0] around the pivot P (bottom center), H = hero height.
                  The horizon is 0.1H above P, i.e. at the bottom edge of the hero.
  star-<w>.webp : the evening star with Saturn's ring left as a thin halo (transparent; same geometry and size as
                  planet-<w>.webp, so it drops into the planet's place).
Usage: python3 tools/paint_dusk.py OUTDIR"""
import math, os, random, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from oil import Canvas, hexc, ramp, line_pts, ellipse_pts  # noqa: E402

OUT = sys.argv[1]
R = random.Random(1209)

# ------------------------------------------------------------------------------------------------ the dusk sky
SS = 2
HU = 750 * SS                      # one hero height, in working pixels
W, H = int(3.2 * HU), int(1.6 * HU)
PX, PY = W / 2, H                  # the pivot
YH = PY - 0.1 * HU                 # the horizon


def hgt(y):
    return (YH - y) / HU           # height above the horizon, in hero heights


# afterglow: the light is low and narrow; the sky behind the text is deep violet, quiet
SKY = [(-0.12, "#efe6d6"), (-0.02, "#f8e6c8"), (0.0, "#fbe7c2"), (0.025, "#f5c995"), (0.055, "#e59f84"),
       (0.09, "#c27d88"), (0.14, "#86628d"), (0.2, "#564884"), (0.3, "#3d3674"), (0.45, "#2e2a62"),
       (0.7, "#221f4c"), (1.0, "#1a1839"), (1.6, "#121129")]

cv = Canvas(W, H, R)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
hh = hgt(yy)
cv.rgb[:] = ramp(SKY, hh)
# the glow is strongest where the sun went down (at the center of the horizon)
glow = np.exp(-((xx - PX) / (1.1 * HU)) ** 2) * np.exp(-np.clip(hh, 0, None) / 0.09)
cv.rgb = cv.rgb * (1 - 0.35 * glow[..., None]) + hexc("#ffd9a6") * 0.35 * glow[..., None]
cv.alpha[:] = 1
cv.height[:] = 0.2


def sky_at(x, y):
    h = hgt(y)
    c = ramp(SKY, np.array([h]))[0]
    g = math.exp(-((x - PX) / (1.1 * HU)) ** 2) * math.exp(-max(h, 0) / 0.09)
    return c * (1 - 0.35 * g) + hexc("#ffd9a6") * 0.35 * g


# brushwork over the whole sky: long, nearly horizontal strokes in the local color
for layer, (n, wmin, wmax, lmin, lmax) in enumerate(((2400, 10, 26, 0.08, 0.36), (3200, 6, 16, 0.05, 0.24), (3200, 3, 9, 0.03, 0.14))):
    b = cv.batch(op=0.85, thick=0.8)
    for _ in range(n):
        x, y = R.uniform(-0.05 * W, 1.05 * W), R.uniform(0, H)
        up = hgt(y) > 0.3
        L = R.uniform(lmin, lmax) * HU * (0.6 if up else 1.0); a = math.radians(R.gauss(0, 3.0 if up else 1.8))
        dx, dy = math.cos(a) * L / 2, math.sin(a) * L / 2
        # paint picked up from a little higher or lower in the sky: neighboring bands interleave
        col = sky_at(x, y + R.gauss(0, 0.02 * HU)) * R.uniform(0.95, 1.05)
        if R.random() < 0.03: col = col * 0.88 + hexc(R.choice(["#6a5c98", "#b98090", "#2b2b5e"])) * 0.12
        b.stroke(line_pts(x - dx, y - dy, x + dx, y + dy, n=16, sag=R.uniform(-0.035, 0.035) * L),
                 width=R.uniform(wmin, wmax) * SS, color=col, bristles=R.randint(5, 10), gap=0.3, hval=200,
                 jitter=(0.93, 1.07))
    b.lay()

# cloud strata: dark bodies, undersides lit by the sun below the horizon. Quiet behind the text (h 0.25-0.6).
CLOUDS = [  # height, x center (in HU from P), length, thickness, lit strength
    (0.035, -0.45, 1.5, 0.010, 1.0), (0.06, 0.55, 1.3, 0.013, 1.0), (0.085, -0.05, 2.0, 0.016, 0.9),
    (0.12, 0.95, 1.1, 0.02, 0.8), (0.16, -0.9, 1.4, 0.024, 0.6), (0.24, 0.45, 1.3, 0.022, 0.35)]
for (hc, xc, ln, th, lit) in CLOUDS:
    yc = YH - hc * HU; x0 = PX + xc * HU
    base = sky_at(x0, yc)
    body = base * 0.78 + hexc("#3e3858") * 0.22
    b = cv.batch(op=0.75, thick=0.9)
    for _ in range(int(520 * ln)):
        t = R.uniform(-0.5, 0.5)
        prof = math.sqrt(max(0.0, 1 - (2 * t) ** 2)) * max(0.0, math.sin(9 * t * ln + 3 * xc) * 0.6 + math.sin(23 * t + xc) * 0.3 + 0.35)
        x = x0 + t * ln * HU; y = yc + R.uniform(-0.5, 0.5) * th * 1.5 * HU * prof
        L = R.uniform(0.03, 0.12) * HU
        b.stroke(line_pts(x - L / 2, y, x + L / 2, y + R.gauss(0, 0.002) * HU, n=10),
                 width=R.uniform(3, 9) * SS * (0.4 + prof), color=body * R.uniform(0.93, 1.05), bristles=R.randint(3, 6), hval=160)
    b.lay()
    # the lit underside
    litc = ramp([(0, "#fff0cc"), (0.06, "#f7c58e"), (0.14, "#e49a8c"), (0.3, "#b77a95"), (0.8, "#6c5a8a")], np.array([hc]))[0]
    b = cv.batch(op=0.85 * lit, thick=0.6)
    for _ in range(int(150 * ln)):
        t = R.uniform(-0.48, 0.48)
        prof = math.sqrt(max(0.0, 1 - (2 * t) ** 2)) * max(0.0, math.sin(9 * t * ln + 3 * xc) * 0.6 + math.sin(23 * t + xc) * 0.3 + 0.35)
        x = x0 + t * ln * HU; y = yc + 0.75 * th * HU * prof * R.uniform(0.7, 1.05)
        L = R.uniform(0.02, 0.09) * HU
        b.stroke(line_pts(x - L / 2, y, x + L / 2, y, n=8), width=R.uniform(1.5, 4) * SS, color=litc * R.uniform(0.92, 1.06),
                 bristles=R.randint(2, 4), gap=0.2, hval=90)
    b.lay()

# the horizon: a bright seam with a little gold, and the pale band below it that melts into the page
b = cv.batch(op=0.9, thick=0.5)
for _ in range(500):
    x = R.uniform(0, W); y = YH + R.uniform(-0.004, 0.008) * HU
    L = R.uniform(0.05, 0.25) * HU
    col = hexc(R.choice(["#fff4dc", "#fbe3b6", "#ecc27e", "#fff8ea"]))
    b.stroke(line_pts(x - L / 2, y, x + L / 2, y, n=10), width=R.uniform(1.5, 4) * SS, color=col, bristles=3, gap=0.2, hval=70)
b.lay()

# faint gold lines (barely there) and the first stars, high up
b = cv.batch(op=0.22, thick=0.1)
for (x0, y0, x1, y1) in ((0.66, 0.90, 0.98, 0.80), (0.02, 0.84, 0.24, 0.76)):
    b.stroke(line_pts(W * x0, H * y0, W * x1, H * y1, n=30, sag=-0.01 * H), width=1.1 * SS, color=hexc("#e8c98a"), bristles=1, gap=0)
b.lay()
for _ in range(55):
    x, y = R.uniform(0, W), R.uniform(0, H)
    if hgt(y) < 0.55: continue
    b = cv.batch(op=R.uniform(0.3, 0.85) * min(1, (hgt(y) - 0.5) * 3), thick=0.05)
    b.dot(x, y, R.choice([1.0, 1.3, 1.6, 2.2]) * SS, hexc("#e8c98a") if R.random() < 0.3 else hexc("#f3eee2"))
    b.lay()

img = cv.finish(k=4.0, relief=0.5, spec_amt=14, blur=1.6 * SS)
im = Image.fromarray(img[..., :3], "RGB").resize((W // SS, H // SS), Image.LANCZOS)
im.save(f"{OUT}/dusk-2400.webp", quality=80, method=6)
im.resize((1200, 600), Image.LANCZOS).save(f"{OUT}/dusk-1200.webp", quality=80, method=6)
im.save(f"{OUT}/dusk-2400.png")

# ------------------------------------------------------------------------------------------------ the evening star
r = 200 * SS
W2, H2 = 8 * r, 6 * r
cx, cy = W2 / 2, H2 / 2
TILT = math.radians(-26)
RX, RY = 3.15 * r, 0.62 * r          # Saturn's ring, same as paint_planet.py
GOLD = [hexc(h) for h in ("#e8c98a", "#d8b36a", "#f2dcaa", "#c99d4f")]
cs = Canvas(W2, H2, R)
yy, xx = np.mgrid[0:H2, 0:W2].astype(np.float32)
d = np.hypot(xx - cx, yy - cy) / r
# the star and its glow
a = np.clip(0.5 * np.exp(-(d / 0.22) ** 2) + 0.22 * np.exp(-(d / 0.9) ** 2) + np.clip((0.06 - d) / 0.02, 0, 1), 0, 1)
cs.rgb[:] = hexc("#fff1d2"); cs.alpha[:] = a
b = cs.batch(op=1.0, thick=0.4)
b.dot(cx, cy, 0.05 * r, hexc("#fffbf2"))
b.lay()
b = cs.batch(op=0.35, thick=0.3)
for _ in range(90):  # the glow, laid in short dabs around the star
    ang = R.uniform(0, 2 * math.pi); rad = abs(R.gauss(0, 0.16)) * r + 0.05 * r; L = R.uniform(0.03, 0.08) * r
    x, y = cx + math.cos(ang) * rad, cy + math.sin(ang) * rad; ta = ang + math.pi / 2 + R.gauss(0, 0.4)
    b.stroke(line_pts(x - math.cos(ta) * L, y - math.sin(ta) * L, x + math.cos(ta) * L, y + math.sin(ta) * L, n=6),
             width=R.uniform(2, 4) * SS, color=hexc(R.choice(["#fff4dc", "#ffe6b8", "#f6d39a"])), bristles=2, gap=0.2)
b.lay()


def ring_pt(t, s):
    x, y = s * RX * math.cos(t), s * RY * math.sin(t)
    return (cx + x * math.cos(TILT) - y * math.sin(TILT), cy + x * math.sin(TILT) + y * math.cos(TILT))


# the ring, no planet inside it: a thin luminous band of gold strokes
def presence(t):  # how strongly the ring shows at angle t: it catches the light on one side and fades on the other
    return 0.25 + 0.75 * (0.5 + 0.5 * math.cos(t - 2.6)) ** 1.5


for layer in range(2):
    b = cs.batch(op=0.5 if layer == 0 else 0.4, thick=0.5)
    for _ in range(1100):
        t = R.uniform(0, 2 * math.pi)
        if R.random() > presence(t): continue
        s = R.uniform(0.95, 1.0); L = R.uniform(0.15, 0.5)
        pts = [ring_pt(t + L * i / 15, s + 0.003 * math.sin(3 * (t + L * i / 15))) for i in range(16)]
        col = GOLD[R.randrange(len(GOLD))] * (1.05 - 0.2 * pts[0][0] / W2)
        b.stroke(pts, width=R.uniform(1.5, 3.5) * SS, color=col, bristles=R.randint(2, 4), gap=0.35, hval=110)
    b.lay()
for s in (1.0, 0.996, 0.95):  # edge lines, broken where the ring fades
    t0 = R.uniform(0, 1)
    for seg in range(14):
        a0 = t0 + seg * 2 * math.pi / 14; a1 = a0 + 2 * math.pi / 14 * R.uniform(0.5, 0.95)
        b = cs.batch(op=0.55 * presence((a0 + a1) / 2), thick=0.2)
        b.stroke([ring_pt(a0 + (a1 - a0) * i / 30, s) for i in range(31)], width=1.0 * SS, color=GOLD[0], bristles=1, gap=0)
        b.lay()
# loose faint orbits, as in the night picture
for (a_, e, rot, t0, t1, op) in ((1.42, 0.98, -0.3, 2.6, 7.4, 0.3), (1.82, 0.9, -0.4, 2.2, 5.0, 0.2), (2.35, 0.5, -0.38, 3.3, 6.0, 0.14)):
    b = cs.batch(op=op, thick=0.1)
    b.stroke(ellipse_pts(cx, cy, a_ * r, a_ * e * r, rot, t0, t1, n=260, wob=0.004, ph=R.uniform(0, 6)),
             width=1.2 * SS, color=GOLD[1], bristles=1, gap=0)
    b.lay()
img = cs.finish(k=2.5, relief=0.4, spec_amt=10, blur=1.2 * SS)
st = Image.fromarray(img, "RGBA").resize((W2 // SS, H2 // SS), Image.LANCZOS)
st.save(f"{OUT}/star-1600.webp", quality=84, method=6)
st.resize((800, 600), Image.LANCZOS).save(f"{OUT}/star-800.webp", quality=84, method=6)
st.save(f"{OUT}/star-1600.png")
print("done")
