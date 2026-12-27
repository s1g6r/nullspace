#!/usr/bin/env python3
"""A 96-well microplate as a real object: isometric, with wall thickness,
material gradients, lit rims, recessed bores and liquid.

Isometric projection at 30 degrees:
    sx = ox + (u - v)*cos30      sy = oy + (u + v)*sin30
A circle of radius r in the u-v plane lands as an axis-aligned ellipse with
rx = r*cos30*sqrt2, ry = r*sin30*sqrt2  (ratio 1:0.577).
"""
import math, os

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "site", "assets")
os.makedirs(OUT, exist_ok=True)

C, S = math.cos(math.radians(30)), math.sin(math.radians(30))
K = math.sqrt(2)
OX, OY = 232, 44
MM = 2.889                      # units per mm
W, D = 127.76 * MM, 85.48 * MM  # SBS footprint
TH = 30                         # drawn wall thickness
PITCH = 9 * MM
R = 3.3 * MM                    # well bore radius
U0, V0 = 14.38 * MM, 11.24 * MM

AM, AM2 = "#f5a524", "#ffd79a"


def P(u, v, lift=0.0):
    return (OX + (u - v) * C, OY + (u + v) * S - lift)


def poly(pts, **kw):
    d = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    a = " ".join(f'{k.replace("_","-")}="{v}"' for k, v in kw.items())
    return f'<polygon points="{d}" {a}/>'


def build():
    VB_X, VB_Y, VB_W, VB_H = 4, 22, 562, 378
    o = []

    o.append(f'''<defs>
<linearGradient id="top" x1="0" y1="0" x2=".7" y2="1">
  <stop offset="0" stop-color="#2b3444"/><stop offset=".45" stop-color="#1e2635"/><stop offset="1" stop-color="#161d29"/>
</linearGradient>
<linearGradient id="sideL" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="#1b2230"/><stop offset="1" stop-color="#0c1017"/>
</linearGradient>
<linearGradient id="sideR" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="#121926"/><stop offset="1" stop-color="#080b11"/>
</linearGradient>
<radialGradient id="bore" cx=".38" cy=".30" r=".85">
  <stop offset="0" stop-color="#0a0e15"/><stop offset=".62" stop-color="#121925"/><stop offset="1" stop-color="#222c3c"/>
</radialGradient>
<radialGradient id="liq" cx=".36" cy=".30" r=".78">
  <stop offset="0" stop-color="{AM2}"/><stop offset=".46" stop-color="{AM}"/>
  <stop offset="1" stop-color="#a86312"/>
</radialGradient>
<radialGradient id="halo"><stop offset="0" stop-color="{AM}" stop-opacity=".55"/><stop offset="1" stop-color="{AM}" stop-opacity="0"/></radialGradient>
<radialGradient id="cast"><stop offset="0" stop-color="#000" stop-opacity=".72"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>
<filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="9"/></filter>
<filter id="tight" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="2.4"/></filter>
</defs>''')

    tl, tr, br, bl = P(0, 0), P(W, 0), P(W, D), P(0, D)

    # contact shadow
    cx_, cy_ = (tl[0] + br[0]) / 2, (tl[1] + br[1]) / 2 + TH + 10
    o.append(f'<ellipse cx="{cx_:.0f}" cy="{cy_:.0f}" rx="300" ry="96" fill="url(#cast)" filter="url(#soft)"/>')

    # two visible side walls, lower one first
    o.append(poly([bl, br, (br[0], br[1] + TH), (bl[0], bl[1] + TH)], fill="url(#sideL)"))
    o.append(poly([br, tr, (tr[0], tr[1] + TH), (br[0], br[1] + TH)], fill="url(#sideR)"))
    # the skirt's lower lip, a touch lighter so the extrusion reads
    o.append(poly([(bl[0], bl[1] + TH - 7), (br[0], br[1] + TH - 7),
                   (br[0], br[1] + TH), (bl[0], bl[1] + TH)], fill="#0a0e14"))

    o.append(poly([tl, tr, br, bl], fill="url(#top)"))

    # lit back rim + a soft specular along the upper-left edge
    o.append(f'<path d="M{tl[0]:.1f} {tl[1]:.1f} L{tr[0]:.1f} {tr[1]:.1f}" stroke="#56637c" stroke-width="2.2"/>')
    o.append(f'<path d="M{tl[0]:.1f} {tl[1]:.1f} L{bl[0]:.1f} {bl[1]:.1f}" stroke="#46526a" stroke-width="2"/>')
    o.append(f'<path d="M{bl[0]:.1f} {bl[1]:.1f} L{br[0]:.1f} {br[1]:.1f}" stroke="#2b3444" stroke-width="1.4"/>')
    o.append(f'<path d="M{tr[0]:.1f} {tr[1]:.1f} L{br[0]:.1f} {br[1]:.1f}" stroke="#2b3444" stroke-width="1.4"/>')

    # inner moat, so the deck is not one flat plane
    inset = 7 * MM
    im = [P(inset, inset), P(W - inset, inset), P(W - inset, D - inset), P(inset, D - inset)]
    o.append(poly(im, fill="#141b26", stroke="#333d4e", stroke_width="1.2"))

    rx, ry = R * C * K, R * S * K
    rows, cols = 8, 12
    halos, wells = [], []
    for r in range(rows):
        for c in range(cols):
            u, v = U0 + c * PITCH, V0 + r * PITCH
            x, y = P(u, v)
            ring = min(r, c, rows - 1 - r, cols - 1 - c)
            lit = ring == 0                      # the border ring carries the artifact
            if lit:
                halos.append(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx*2.5:.1f}" ry="{ry*2.5:.1f}" fill="url(#halo)"/>')
            # bore: a lower dark ellipse gives the wall its depth
            wells.append(f'<ellipse cx="{x:.1f}" cy="{y+3.4:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="#070a0f"/>')
            wells.append(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="url(#bore)"/>')
            if lit:
                wells.append(f'<ellipse cx="{x:.1f}" cy="{y+0.8:.1f}" rx="{rx*0.80:.1f}" ry="{ry*0.80:.1f}" '
                             f'fill="url(#liq)" filter="url(#tight)" opacity=".95"/>')
                wells.append(f'<ellipse cx="{x:.1f}" cy="{y+0.8:.1f}" rx="{rx*0.78:.1f}" ry="{ry*0.78:.1f}" fill="url(#liq)"/>')
                wells.append(f'<ellipse cx="{x-rx*0.30:.1f}" cy="{y-ry*0.34:.1f}" rx="{rx*0.20:.1f}" '
                             f'ry="{ry*0.22:.1f}" fill="#fff" opacity=".38"/>')
            # rim: lit on the upper-left arc only
            wells.append(f'<path d="M{x-rx:.1f} {y:.1f} A{rx:.1f} {ry:.1f} 0 0 1 {x+rx:.1f} {y:.1f}" '
                         f'stroke="{"#ffcf8a" if lit else "#48556c"}" stroke-width="1.5" fill="none" '
                         f'opacity="{0.85 if lit else 0.75}"/>')
            wells.append(f'<path d="M{x+rx:.1f} {y:.1f} A{rx:.1f} {ry:.1f} 0 0 1 {x-rx:.1f} {y:.1f}" '
                         f'stroke="#0a0e14" stroke-width="1.2" fill="none" opacity=".8"/>')

    o += halos + wells

    # A1 notch, so it reads as a real plate rather than a grid
    nx, ny = P(6 * MM, 6 * MM)
    o.append(f'<path d="M{nx:.1f} {ny+4:.1f} l9 -5 l9 5 l-9 5 Z" fill="#3b4557"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{VB_X} {VB_Y} {VB_W} {VB_H}" fill="none" '
            f'role="img" aria-hidden="true">' + "".join(o) + "</svg>")


p = os.path.join(OUT, "plate-iso.svg")
open(p, "w").write(build())
print(p, f"{os.path.getsize(p)/1024:.1f} KB")
