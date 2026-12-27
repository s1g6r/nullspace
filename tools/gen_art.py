#!/usr/bin/env python3
"""The Nullspace illustration set.

Everything is built from one primitive: a 96-well microplate drawn as a real
object in 30-degree isometric, with wall thickness, material gradients, lit
rims and recessed bores. Scenes compose that object with instrument parts.

Projection:  sx = ox + (u - v)*cos30*k ,  sy = oy + (u + v)*sin30*k - lift*k
A circle of radius r in the u-v plane lands as an axis-aligned ellipse,
rx = r*cos30*sqrt2, ry = r*sin30*sqrt2.
"""
import math, os

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "site", "assets")
os.makedirs(OUT, exist_ok=True)

C, S, K = math.cos(math.radians(30)), math.sin(math.radians(30)), math.sqrt(2)
MM = 2.889
PW, PD = 127.76 * MM, 85.48 * MM          # SBS footprint
TH = 30                                    # drawn wall thickness
PITCH, WR = 9 * MM, 3.3 * MM
U0, V0 = 14.38 * MM, 11.24 * MM
ROWS, COLS = 8, 12

AM, AM2, JD, JD2 = "#f5a524", "#ffd79a", "#2dd4a7", "#a8f2da"


class Iso:
    def __init__(self, ox, oy, k=1.0):
        self.ox, self.oy, self.k = ox, oy, k

    def P(self, u, v, lift=0.0):
        return (self.ox + (u - v) * C * self.k,
                self.oy + (u + v) * S * self.k - lift * self.k)


MOTION = '''<style>
@keyframes nsPulse{0%,100%{opacity:.5}50%{opacity:1}}
@keyframes nsFlow{to{stroke-dashoffset:-32}}
@keyframes nsFloat{0%,100%{transform:translateY(0)}50%{transform:translateY(-7px)}}
@keyframes nsRing{0%{transform:scale(.6);opacity:.55}100%{transform:scale(1.9);opacity:0}}
.hl{animation:nsPulse 5s ease-in-out infinite}
.fw{stroke-dasharray:5 11;animation:nsFlow 1.9s linear infinite}
.fl{animation:nsFloat 8s ease-in-out infinite}
.rg{transform-box:fill-box;transform-origin:center;animation:nsRing 4.4s ease-out infinite}
@media(prefers-reduced-motion:reduce){[class^='sc'],.hl,.fw,.fl,.rg{animation:none!important}}
</style>
'''

DEFS = f'''<defs>{MOTION}
<linearGradient id="top" x1="0" y1="0" x2=".7" y2="1">
  <stop offset="0" stop-color="#2b3444"/><stop offset=".45" stop-color="#1e2635"/><stop offset="1" stop-color="#161d29"/>
</linearGradient>
<linearGradient id="sideL" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1b2230"/><stop offset="1" stop-color="#0c1017"/></linearGradient>
<linearGradient id="sideR" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#121926"/><stop offset="1" stop-color="#080b11"/></linearGradient>
<radialGradient id="bore" cx=".38" cy=".30" r=".85">
  <stop offset="0" stop-color="#0a0e15"/><stop offset=".62" stop-color="#121925"/><stop offset="1" stop-color="#222c3c"/>
</radialGradient>
<radialGradient id="liq" cx=".36" cy=".30" r=".78">
  <stop offset="0" stop-color="{AM2}"/><stop offset=".46" stop-color="{AM}"/><stop offset="1" stop-color="#a86312"/>
</radialGradient>
<radialGradient id="liqJ" cx=".36" cy=".30" r=".78">
  <stop offset="0" stop-color="{JD2}"/><stop offset=".46" stop-color="{JD}"/><stop offset="1" stop-color="#11705a"/>
</radialGradient>
<radialGradient id="halo"><stop offset="0" stop-color="{AM}" stop-opacity=".55"/><stop offset="1" stop-color="{AM}" stop-opacity="0"/></radialGradient>
<radialGradient id="haloJ"><stop offset="0" stop-color="{JD}" stop-opacity=".5"/><stop offset="1" stop-color="{JD}" stop-opacity="0"/></radialGradient>
<radialGradient id="cast"><stop offset="0" stop-color="#000" stop-opacity=".72"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>
<linearGradient id="sheet" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="{AM}" stop-opacity=".30"/><stop offset="1" stop-color="{AM}" stop-opacity=".02"/>
</linearGradient>
<linearGradient id="cone" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="#cfe0ff" stop-opacity=".22"/><stop offset="1" stop-color="#cfe0ff" stop-opacity="0"/>
</linearGradient>
<linearGradient id="barrel" x1="0" y1="0" x2="1" y2="0">
  <stop offset="0" stop-color="#121925"/><stop offset=".34" stop-color="#364054"/><stop offset="1" stop-color="#0d131d"/>
</linearGradient>
<filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="9"/></filter>
<filter id="tight" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="2.4"/></filter>
<filter id="g2" x="-80%" y="-80%" width="260%" height="260%">
  <feGaussianBlur stdDeviation="6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
</defs>'''


def poly(pts, **kw):
    d = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    a = " ".join(f'{k.replace("_","-")}="{v}"' for k, v in kw.items())
    return f'<polygon points="{d}" {a}/>'


def plate(iso, lit=None, lift=0.0, detail=2, shadow=True, body=True, dim=1.0, scan=False):
    """Draw one microplate. `lit(r,c)` returns None, 'am' or 'jd'."""
    lit = lit or (lambda r, c: None)
    k = iso.k
    o = []
    tl, tr = iso.P(0, 0, lift), iso.P(PW, 0, lift)
    br, bl = iso.P(PW, PD, lift), iso.P(0, PD, lift)
    th = TH * k

    if shadow:
        mx, my = (tl[0] + br[0]) / 2, (tl[1] + br[1]) / 2 + th + 10 * k
        o.append(f'<ellipse cx="{mx:.0f}" cy="{my:.0f}" rx="{300*k:.0f}" ry="{96*k:.0f}" '
                 f'fill="url(#cast)" filter="url(#soft)"/>')
    if body:
        o.append(poly([bl, br, (br[0], br[1] + th), (bl[0], bl[1] + th)], fill="url(#sideL)"))
        o.append(poly([br, tr, (tr[0], tr[1] + th), (br[0], br[1] + th)], fill="url(#sideR)"))
        o.append(poly([(bl[0], bl[1] + th - 7 * k), (br[0], br[1] + th - 7 * k),
                       (br[0], br[1] + th), (bl[0], bl[1] + th)], fill="#0a0e14"))
    o.append(poly([tl, tr, br, bl], fill="url(#top)", opacity=f"{dim:.2f}"))
    o.append(f'<path d="M{tl[0]:.1f} {tl[1]:.1f} L{tr[0]:.1f} {tr[1]:.1f}" stroke="#56637c" stroke-width="{2.2*k:.1f}"/>')
    o.append(f'<path d="M{tl[0]:.1f} {tl[1]:.1f} L{bl[0]:.1f} {bl[1]:.1f}" stroke="#46526a" stroke-width="{2*k:.1f}"/>')
    o.append(f'<path d="M{bl[0]:.1f} {bl[1]:.1f} L{br[0]:.1f} {br[1]:.1f}" stroke="#2b3444" stroke-width="{1.4*k:.1f}"/>')
    o.append(f'<path d="M{tr[0]:.1f} {tr[1]:.1f} L{br[0]:.1f} {br[1]:.1f}" stroke="#2b3444" stroke-width="{1.4*k:.1f}"/>')

    ins = 7 * MM
    o.append(poly([iso.P(ins, ins, lift), iso.P(PW - ins, ins, lift),
                   iso.P(PW - ins, PD - ins, lift), iso.P(ins, PD - ins, lift)],
                  fill="#141b26", stroke="#333d4e", stroke_width=f"{1.2*k:.1f}"))

    rx, ry = WR * C * K * k, WR * S * K * k
    halos, wells = [], []
    for r in range(ROWS):
        for c in range(COLS):
            x, y = iso.P(U0 + c * PITCH, V0 + r * PITCH, lift)
            m = lit(r, c)
            if m:
                halos.append(f'<ellipse class="hl" cx="{x:.1f}" cy="{y:.1f}" rx="{rx*2.5:.1f}" ry="{ry*2.5:.1f}" '
                             f'fill="url(#{"halo" if m=="am" else "haloJ"})" '
                             f'style="animation-delay:{((r*COLS+c)%11)*0.42:.2f}s"/>')
            if detail >= 2:
                wells.append(f'<ellipse cx="{x:.1f}" cy="{y+3.4*k:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="#070a0f"/>')
            wells.append(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="url(#bore)"/>')
            if m:
                g = "liq" if m == "am" else "liqJ"
                if detail >= 2:
                    wells.append(f'<ellipse cx="{x:.1f}" cy="{y+0.8*k:.1f}" rx="{rx*0.80:.1f}" ry="{ry*0.80:.1f}" '
                                 f'fill="url(#{g})" filter="url(#tight)" opacity=".95"/>')
                wells.append(f'<ellipse cx="{x:.1f}" cy="{y+0.8*k:.1f}" rx="{rx*0.78:.1f}" ry="{ry*0.78:.1f}" fill="url(#{g})"/>')
                wells.append(f'<ellipse cx="{x-rx*0.30:.1f}" cy="{y-ry*0.34:.1f}" rx="{rx*0.20:.1f}" '
                             f'ry="{ry*0.22:.1f}" fill="#fff" opacity=".38"/>')
            if detail >= 1:
                wells.append(f'<path d="M{x-rx:.1f} {y:.1f} A{rx:.1f} {ry:.1f} 0 0 1 {x+rx:.1f} {y:.1f}" '
                             f'stroke="{"#ffcf8a" if m=="am" else ("#bff0e2" if m else "#48556c")}" '
                             f'stroke-width="{1.5*k:.1f}" fill="none" opacity="{0.85 if m else 0.75}"/>')
                wells.append(f'<path d="M{x+rx:.1f} {y:.1f} A{rx:.1f} {ry:.1f} 0 0 1 {x-rx:.1f} {y:.1f}" '
                             f'stroke="#0a0e14" stroke-width="{1.2*k:.1f}" fill="none" opacity=".8"/>')
    o += halos + wells
    if scan:
        dx, dy = PW * C * k, PW * S * k
        a, b = iso.P(0, 0, lift), iso.P(0, PD, lift)
        o.append(f'<linearGradient id="scang" x1="0" y1="0" x2="1" y2="0">'
                 f'<stop offset="0" stop-color="{AM2}" stop-opacity="0"/>'
                 f'<stop offset=".5" stop-color="#fff" stop-opacity=".85"/>'
                 f'<stop offset="1" stop-color="{AM2}" stop-opacity="0"/></linearGradient>')
        uid = f"{int(round(k*1000))}"
        o.append(f'<style>@keyframes nsScan{uid}{{0%{{transform:translate(0,0);opacity:0}}'
                 f'12%{{opacity:.95}}88%{{opacity:.95}}'
                 f'100%{{transform:translate({dx:.1f}px,{dy:.1f}px);opacity:0}}}}'
                 f'.sc{uid}{{animation:nsScan{uid} 5.4s cubic-bezier(.45,0,.55,1) infinite}}</style>')
        o.append(poly([a, b, (b[0] + 7 * C * k, b[1] + 7 * S * k), (a[0] + 7 * C * k, a[1] + 7 * S * k)],
                      fill="url(#scang)", **{"class": "sc" + uid}))
    nx, ny = iso.P(6 * MM, 6 * MM, lift)
    o.append(f'<path d="M{nx:.1f} {ny+4*k:.1f} l{9*k:.1f} {-5*k:.1f} l{9*k:.1f} {5*k:.1f} l{-9*k:.1f} {5*k:.1f} Z" fill="#3b4557"/>')
    return "".join(o)


def svg(x, y, w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {w} {h}" fill="none" '
            f'role="img" aria-hidden="true">{DEFS}{body}</svg>')


def save(name, s):
    with open(os.path.join(OUT, name), "w") as f:
        f.write(s)
    print(f"{name:24s} {len(s)/1024:6.1f} KB")


EDGE = lambda r, c: "am" if min(r, c, ROWS - 1 - r, COLS - 1 - c) == 0 else None


# ───────────────────────────────────────────────── hero: plate under the optic
def hero():
    """The plate, and the image stack its edge artifact propagates into."""
    o = []
    iso = Iso(300, 150, 0.62)
    link, bodyp = [], []
    for i in range(4):
        pi = Iso(566 + i * 150, 132 - i * 27, 0.52)
        bodyp.append('<g class="fl" style="animation-delay:%.2fs">' % (i*0.9))
        bodyp.append(poly([pi.P(0, 0), pi.P(PW, 0), pi.P(PW, PD), pi.P(0, PD)],
                          fill="#101826", fill_opacity=f"{0.42-i*0.075:.2f}",
                          stroke="#3d4a5c", stroke_opacity=f"{0.66-i*0.075:.2f}", stroke_width="1.2"))
        for r in range(0, ROWS, 2):
            for cc in range(0, COLS, 2):
                x, y = pi.P(U0 + cc * PITCH, V0 + r * PITCH)
                t = max(0.0, 1 - min(r, cc, ROWS - 1 - r, COLS - 1 - cc) / 2.6)
                bodyp.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{2.2+1.5*t:.1f}" fill="{AM}" '
                             f'opacity="{(0.14+0.68*t)*(1-i*0.15):.2f}"/>')
        bodyp.append('</g>')
        prev = iso.P(PW / 2, PD / 2) if i == 0 else Iso(566 + (i - 1) * 150, 132 - (i - 1) * 27, 0.52).P(PW / 2, PD / 2)
        here = pi.P(PW / 2, PD / 2)
        link.append(f'<line class="fw" x1="{prev[0]:.1f}" y1="{prev[1]:.1f}" x2="{here[0]:.1f}" y2="{here[1]:.1f}" '
                    f'stroke="{AM}" stroke-width="1.8" opacity="{0.5-i*0.07:.2f}" '
                    f'style="animation-delay:{i*0.34:.2f}s"/>')
    o += link + bodyp
    o.append(plate(iso, EDGE, scan=True))
    return svg(130, 20, 1070, 360, "".join(o))


# ────────────────────────────────────────── story: a campaign of plates
def story():
    o = []
    for i in range(5):
        k = 0.50 - i * 0.055
        iso = Iso(190 + i * 196, 96 + i * 12, k)
        o.append(f'<g opacity="{1-i*0.14:.2f}">' + plate(iso, EDGE, detail=2 if i == 0 else (1 if i == 1 else 0)) + '</g>')
    return svg(0, 10, 1180, 270, "".join(o))


# ─────────────────────────── card 1: a contrast lifted off the deck
def card_alias():
    iso = Iso(250, 300, 0.56)
    o = [plate(iso, EDGE, scan=True)]
    base = iso.P(U0 + 3 * PITCH, V0 + 5 * PITCH)
    tip = iso.P(U0 + 3 * PITCH, V0 + 5 * PITCH, 258)
    shad = iso.P(U0 + 10.2 * PITCH, V0 + 1.4 * PITCH)
    o.append(f'<line x1="{base[0]:.1f}" y1="{base[1]:.1f}" x2="{shad[0]:.1f}" y2="{shad[1]:.1f}" '
             f'stroke="{AM}" stroke-width="7" stroke-linecap="round" opacity=".92" filter="url(#g2)"/>')
    o.append(f'<line x1="{tip[0]:.1f}" y1="{tip[1]:.1f}" x2="{shad[0]:.1f}" y2="{shad[1]:.1f}" '
             f'stroke="#9fb0cc" stroke-width="1.6" stroke-dasharray="6 6" opacity=".65"/>')
    o.append(f'<line x1="{base[0]:.1f}" y1="{base[1]:.1f}" x2="{tip[0]:.1f}" y2="{tip[1]:.1f}" '
             f'stroke="#f4f5f7" stroke-width="4" stroke-linecap="round" filter="url(#g2)"/>')
    o.append(f'<circle cx="{tip[0]:.1f}" cy="{tip[1]:.1f}" r="9" fill="#fff" filter="url(#g2)"/>')
    o.append(f'<circle cx="{shad[0]:.1f}" cy="{shad[1]:.1f}" r="6.5" fill="{AM2}" filter="url(#g2)"/>')
    for n in range(4):
        o.append(f'<ellipse class="rg" cx="{tip[0]:.1f}" cy="{tip[1]:.1f}" rx="26" ry="26" '
                 f'stroke="#fff" stroke-opacity=".4" stroke-width="1.2" '
                 f'style="animation-delay:{n*1.1:.2f}s"/>')
    return svg(-6, 112, 540, 620, "".join(o))


# ───────────────────────────── card 2: the measured field above the deck
def card_field():
    iso = Iso(250, 330, 0.56)
    o = [plate(iso, EDGE)]
    rows, cols = 11, 15
    grid = []
    for r in range(rows):
        line = []
        for c in range(cols):
            u, v = c / (cols - 1) * PW, r / (rows - 1) * PD
            e = min(u / PW, v / PD, 1 - u / PW, 1 - v / PD) * 2
            h = 128 * (1 - e) ** 1.7 + 26
            line.append((iso.P(u, v, h), h))
        grid.append(line)
    for r, line in enumerate(grid):
        d = "M" + " L".join(f"{p[0]:.1f} {p[1]:.1f}" for p, _ in line)
        o.append(f'<path d="{d}" stroke="#93a0bb" stroke-opacity="{0.22+0.42*r/(rows-1):.2f}" stroke-width="1.2" fill="none"/>')
    for c in range(cols):
        d = "M" + " L".join(f"{grid[r][c][0][0]:.1f} {grid[r][c][0][1]:.1f}" for r in range(rows))
        o.append(f'<path d="{d}" stroke="#93a0bb" stroke-opacity=".22" stroke-width="1" fill="none"/>')
    for r in range(rows):
        for c in range(cols):
            (x, y), h = grid[r][c]
            t = (h - 26) / 128
            if t > 0.42:
                o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{1.7+2.5*t:.1f}" fill="{AM}" opacity="{0.3+0.65*t:.2f}"/>')
    for (cc, rr) in ((2, 2), (7, 5), (12, 8)):
        (x, y), h = grid[rr][cc]
        g = iso.P(cc / (cols - 1) * PW, rr / (rows - 1) * PD)
        o.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{g[0]:.1f}" y2="{g[1]:.1f}" stroke="{JD}" '
                 f'stroke-width="1.3" stroke-dasharray="4 5" opacity=".6"/>')
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="{JD2}" filter="url(#g2)"/>')
    return svg(-6, 150, 540, 620, "".join(o))


# ──────────────────────────── card 3: a gate on what re-enters the loop
def card_loop():
    o = []
    SCAT = lambda r, c: "jd" if (r * 5 + c * 3) % 7 == 0 else None
    # rejected: turned aside, dimmed, amber
    o.append('<g opacity=".4">' + plate(Iso(96, 150, 0.40), EDGE, detail=1) + '</g>')
    o.append(f'<path d="M196 196 C150 184 118 176 96 172" stroke="{AM}" stroke-width="2" '
             f'stroke-dasharray="6 6" opacity=".55"/>')
    # the gate
    gy = 300
    o.append(f'<ellipse cx="258" cy="{gy}" rx="196" ry="56" stroke="{AM}" stroke-opacity=".30" stroke-width="1.4"/>')
    o.append(f'<ellipse cx="258" cy="{gy}" rx="150" ry="42" stroke="{AM}" stroke-opacity=".18" stroke-width="1"/>')
    for sx in (62, 454):
        o.append(f'<circle cx="{sx}" cy="{gy}" r="7" fill="{AM2}" filter="url(#g2)"/>')
    # queued above, admitted below
    o.append(plate(Iso(276, 160, 0.44), EDGE, detail=2))
    o.append(plate(Iso(258, 436, 0.50), SCAT, detail=2))
    o.append(f'<path d="M272 250 L264 384" stroke="{JD}" stroke-width="2" stroke-dasharray="6 6" opacity=".6"/>')
    o.append(f'<path d="M258 392 l-9 -16 l18 0 Z" fill="{JD2}"/>')
    return svg(-6, 40, 540, 620, "".join(o))


for n, fn in (("hero-rig.svg", hero), ("story-plates.svg", story),
              ("card-alias.svg", card_alias), ("card-field.svg", card_field),
              ("card-loop.svg", card_loop)):
    save(n, fn())
