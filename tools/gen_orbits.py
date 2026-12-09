"""Generate the inline hero SVG: a planet with orbits (back halves, planet, front halves). Units: 1 unit = 1px when the planet is 208px wide (CSS --av).
Center (0,0) = center of the planet; planet radius = 104.
Usage: python3 tools/gen_orbits.py > orbits.svg, then paste over <svg class="orbits">...</svg> in index.html.
Change the seed below for a different scatter of rings and stars."""
import math, random

R = random.Random(20261209)
f = lambda x: f"{x:.1f}".rstrip("0").rstrip(".")

def ellipse_arc(rx, ry, rot, a0, a1, steps=1):
    """SVG path for the part of an ellipse from angle a0 to a1 (degrees, ellipse-local), rotated by rot."""
    t = math.radians(rot)
    def pt(a):
        a = math.radians(a)
        x, y = rx * math.cos(a), ry * math.sin(a)
        return x * math.cos(t) - y * math.sin(t), x * math.sin(t) + y * math.cos(t)
    x0, y0 = pt(a0); x1, y1 = pt(a1)
    large = 1 if (a1 - a0) % 360 > 180 else 0
    return f"M{f(x0)} {f(y0)}A{f(rx)} {f(ry)} {f(rot)} {large} 1 {f(x1)} {f(y1)}"

back, front = [], []

# corona: soft glow plus a bundle of scratched, slightly off-center rings (image 1)
back.append('<circle r="250" fill="url(#corona)"/>')
rings = []
for i in range(34):
    r = 107 + (i ** 1.25) * 3.2 + R.uniform(-2, 2)
    cx, cy = R.uniform(-2.5, 2.5), R.uniform(-2.5, 2.5)
    op = max(0.05, 0.36 - i * 0.009) * R.uniform(0.6, 1.1)
    w = R.uniform(0.4, 1.0)
    dash = ""
    if R.random() < 0.45:
        c = 2 * math.pi * r; on = c * R.uniform(0.35, 0.8)
        dash = f' stroke-dasharray="{f(on)} {f(c - on)}" stroke-dashoffset="{f(R.uniform(0, c))}"'
    rings.append(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" stroke-width="{f(w)}" opacity="{op:.2f}"{dash}/>')
back.append('<g class="o-ivory" fill="none">' + "".join(rings) + "</g>")

# gold orbits: each one a bundle of 2-3 nearly identical strokes, like hand-scratched lines (images 1, 2, 4)
orbits = [  # rx, ry, rotation, strokes, opacity, arc (None = full)
    (300, 70, -24, 3, 0.85, None),     # the ring that passes in front of the portrait
    (372, 150, -24, 2, 0.55, (200, 520)),
    (448, 128, -30, 3, 0.6, None),
    (505, 205, -19, 2, 0.4, (140, 430)),
    (420, 165, 61, 2, 0.45, (-40, 250)),  # the crossing orbit, tilted the other way (image 1)
    (540, 250, -27, 1, 0.3, (170, 330)),
]
g = []
for a0, a1, dst in ((180, 360, None), (0, 180, front)):
    el = f'<path d="{ellipse_arc(306, 76, -24, a0, a1)}" class="o-ivory" stroke-width="7" opacity=".16"/>'
    (g if dst is None else dst).append(el)
for k, (rx, ry, rot, n, op, arc) in enumerate(orbits):
    for s in range(n):
        drx, dry, drot = R.uniform(-4, 4), R.uniform(-3, 3), R.uniform(-1.2, 1.2)
        w = R.uniform(0.5, 1.3); o = op * R.uniform(0.6, 1.0)
        if k == 0:
            # draw the back (upper) half here; the lower half goes into the front layer, over the portrait
            g.append(f'<path d="{ellipse_arc(rx+drx, ry+dry, rot+drot, 180, 360)}" stroke-width="{f(w)}" opacity="{o:.2f}"/>')
            front.append(f'<path d="{ellipse_arc(rx+drx, ry+dry, rot+drot, 0, 180)}" stroke-width="{f(w)}" opacity="{o:.2f}"/>')
        elif arc is None:
            g.append(f'<ellipse rx="{f(rx+drx)}" ry="{f(ry+dry)}" transform="rotate({f(rot+drot)})" stroke-width="{f(w)}" opacity="{o:.2f}"/>')
        else:
            a0, a1 = arc[0] + R.uniform(-8, 8), arc[1] + R.uniform(-8, 8)
            g.append(f'<path d="{ellipse_arc(rx+drx, ry+dry, rot+drot, a0, a1)}" stroke-width="{f(w)}" opacity="{o:.2f}"/>')
back.append('<g class="o-gold" fill="none" stroke-linecap="round">' + "".join(g) + "</g>")

# a ruled line with tick marks, like a measuring scale (image 1)
x0, y0, x1, y1 = 165, -70, 540, -238
L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L; nx, ny = -uy, ux
ticks = []
for i in range(1, 40):
    d = i * L / 40; h = 6 if i % 5 == 0 else 3
    px, py = x0 + ux * d, y0 + uy * d
    ticks.append(f"M{f(px)} {f(py)}l{f(nx*h)} {f(ny*h)}")
back.append(f'<g class="o-ivory" fill="none" opacity=".4"><path d="M{x0} {y0}L{x1} {y1}" stroke-width=".7"/>'
            f'<path d="{"".join(ticks)}" stroke-width=".7"/></g>')

# a small planet and its ring, lower left (image 1)
back.append('<g class="o-ivory" fill="none" opacity=".6"><circle cx="-372" cy="176" r="15" stroke-width=".9"/>'
            '<circle cx="-371" cy="177" r="11" stroke-width=".5"/></g>')

# stars
stars = []
while len(stars) < 80:
    x, y = R.uniform(-560, 560), R.uniform(-560, 560)
    if math.hypot(x, y) < 250: continue
    if abs(x) < 380 and y > 120: continue  # keep stars off the name, tagline and links below the planet
    r = R.choice([0.6, 0.7, 0.8, 1.0, 1.2, 1.6]); o = R.uniform(0.25, 0.9)
    cls = "o-gold-fill" if R.random() < 0.25 else "o-ivory-fill"
    stars.append(f'<circle class="{cls}" cx="{f(x)}" cy="{f(y)}" r="{r}" opacity="{o:.2f}"/>')
back.append("<g>" + "".join(stars) + "</g>")

# a moon that travels the third orbit (paused for visitors who ask for reduced motion)
moon_path = ellipse_arc(448, 128, -30, 0, 359.9)
back.append(f'<path id="moonpath" d="{moon_path}" fill="none" stroke="none"/>'
            '<circle class="o-ivory-fill" r="3.6"><animateMotion dur="120s" repeatCount="indefinite"><mpath href="#moonpath"/></animateMotion></circle>')

planet = ('<g class="sphere"><circle r="104" fill="url(#sph)"/>'
          '<circle r="104" fill="url(#sph-shade)"/>'
          )
bs_d, bs_l = [], []
for i in range(190):  # brushwork: short strokes, mostly along a tilted latitude
    while True:
        x, y = R.uniform(-100, 100), R.uniform(-100, 100)
        if math.hypot(x, y) < 100: break
    L = R.uniform(5, 15); a = math.radians(R.gauss(-22, 28))
    dx, dy = L * math.cos(a) / 2, L * math.sin(a) / 2
    seg = f"M{f(x-dx)} {f(y-dy)}l{f(2*dx)} {f(2*dy)}"
    # darker strokes toward the lower right (the shadow side), lighter ones toward the light
    (bs_d if (x + y) / 2 + R.gauss(0, 30) > 0 else bs_l).append(seg)
planet += ('<g fill="none" stroke-linecap="round" clip-path="url(#sph-clip)">'
           f'<path d="{"".join(bs_d)}" class="sph-dark" stroke-width=".8"/>'
           f'<path d="{"".join(bs_l)}" class="sph-light" stroke-width=".7"/></g>')
sc = []
for i in range(16):  # gold streaks on the surface
    a = R.uniform(0, 360); r = R.uniform(30, 98); span = R.uniform(10, 34)
    sc.append(f'<path d="{ellipse_arc(r, r*R.uniform(.55,.95), R.uniform(-40,10), a, a+span)}" stroke-width="{f(R.uniform(.4,1.1))}" opacity="{R.uniform(.25,.7):.2f}"/>')
planet += '<g class="o-gold" fill="none" stroke-linecap="round" clip-path="url(#sph-clip)">' + "".join(sc) + '</g></g>'

defs = ('<defs><radialGradient id="corona" gradientUnits="userSpaceOnUse" r="250">'
        '<stop offset=".40" style="stop-color:var(--corona);stop-opacity:.75"/>'
        '<stop offset=".52" style="stop-color:var(--corona);stop-opacity:.32"/>'
        '<stop offset=".75" style="stop-color:var(--corona);stop-opacity:.08"/>'
        '<stop offset="1" style="stop-color:var(--corona);stop-opacity:0"/></radialGradient>'
        '<radialGradient id="sph" gradientUnits="userSpaceOnUse" cx="-34" cy="-40" r="150">'
        '<stop offset="0" style="stop-color:var(--sphere-hi)"/><stop offset=".55" style="stop-color:var(--sphere-mid)"/>'
        '<stop offset="1" style="stop-color:var(--sphere-lo)"/></radialGradient>'
        '<radialGradient id="sph-shade" gradientUnits="userSpaceOnUse" cx="-30" cy="-36" r="150">'
        '<stop offset=".5" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".55"/></radialGradient>'
        '<clipPath id="sph-clip"><circle r="104"/></clipPath>'
        '</defs>')

vb = 'viewBox="-570 -570 1140 1140"'
out = (f'<svg class="orbits" {vb} aria-hidden="true" focusable="false">{defs}' + "".join(back) + planet
       + '<g class="o-gold" fill="none" stroke-linecap="round">' + "".join(front) + "</g></svg>")
print(out)
