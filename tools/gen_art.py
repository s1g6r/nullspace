#!/usr/bin/env python3
"""Static posters for the five live scenes.

These are not the artwork — site/scene.js renders that in WebGL. Each poster is
a flat suggestion of its own scene, shown until that scene is ready and kept as
the fallback wherever WebGL is unavailable. Deliberately small.
"""
import math, os, random

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "site", "assets")
os.makedirs(OUT, exist_ok=True)

AM, AM2, JD, JD2, WH = "#f5a524", "#ffd79a", "#2dd4a7", "#a8f2da", "#f4f5f7"

DEFS = f'''<defs>
<radialGradient id="warm"><stop offset="0" stop-color="{AM}" stop-opacity=".22"/><stop offset="1" stop-color="{AM}" stop-opacity="0"/></radialGradient>
<radialGradient id="cool"><stop offset="0" stop-color="{JD}" stop-opacity=".18"/><stop offset="1" stop-color="{JD}" stop-opacity="0"/></radialGradient>
<filter id="gl" x="-70%" y="-70%" width="240%" height="240%">
  <feGaussianBlur stdDeviation="3.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
</defs>'''


def svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" fill="none" '
            f'role="img" aria-hidden="true">{DEFS}{body}</svg>')


def save(name, s):
    open(os.path.join(OUT, name), "w").write(s)
    print(f"{name:22s} {len(s)/1024:5.1f} KB")


def arrow(x1, y1, x2, y2, col, w=3.0, op=1.0):
    a = math.atan2(y2 - y1, x2 - x1)
    hx, hy = x2 - math.cos(a) * 13, y2 - math.sin(a) * 13
    return (f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{hx:.0f}" y2="{hy:.0f}" stroke="{col}" '
            f'stroke-width="{w}" stroke-linecap="round" opacity="{op}"/>'
            f'<path d="M{x2:.0f} {y2:.0f} L{hx-math.sin(a)*6:.0f} {hy+math.cos(a)*6:.0f} '
            f'L{hx+math.sin(a)*6:.0f} {hy-math.cos(a)*6:.0f}Z" fill="{col}" opacity="{op}"/>')


# 1 ── a subspace inside a field of measurements
def hero():
    p = [f'<ellipse cx="520" cy="250" rx="420" ry="190" fill="url(#warm)"/>',
         f'<ellipse cx="700" cy="140" rx="280" ry="140" fill="url(#cool)"/>']
    rnd = random.Random(3)
    for _ in range(190):
        x, y = rnd.uniform(70, 1000), rnd.uniform(60, 390)
        p.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{1.5+rnd.random()*1.4:.1f}" '
                 f'fill="#6c7a99" opacity="{0.25+rnd.random()*0.5:.2f}"/>')
    quad = [(150, 300), (760, 236), (960, 330), (330, 400)]
    p.append('<path d="M' + " L".join(f"{x} {y}" for x, y in quad) +
             f'Z" fill="{AM}" fill-opacity=".07" stroke="{AM}" stroke-opacity=".5" stroke-width="1.4"/>')
    for i in range(1, 7):
        t = i / 7
        p.append(f'<line x1="{150+610*t:.0f}" y1="{300-64*t:.0f}" '
                 f'x2="{330+630*t:.0f}" y2="{400-70*t:.0f}" stroke="{AM}" stroke-opacity=".17" stroke-width="1"/>')
    ox, oy = 430, 322
    p.append(arrow(ox, oy, 560, 150, JD2, 3.4))
    p.append(arrow(ox, oy, 690, 196, JD2, 3.0))
    p.append(arrow(ox, oy, 700, 352, AM, 2.6, 0.6))
    p.append(arrow(ox, oy, 300, 368, AM, 2.4, 0.5))
    p.append(f'<circle cx="{ox}" cy="{oy}" r="7" fill="{WH}" filter="url(#gl)"/>')
    return svg(1070, 430, "".join(p))


# 2 ── claims branching faster than they are checked
def story():
    p = [f'<ellipse cx="590" cy="179" rx="460" ry="170" fill="url(#warm)"/>']
    rnd = random.Random(11)
    out = []

    def grow(x, y, a, ln, depth):
        if depth == 0:
            ok = rnd.random() < 0.2
            glow = ' filter="url(#gl)"' if ok else ''
            out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{3.2 if ok else 2.4}" '
                       f'fill="{JD2 if ok else AM}" opacity="{1 if ok else .75}"{glow}/>')
            return
        nx, ny = x + math.cos(a) * ln, y + math.sin(a) * ln
        out.append(f'<line x1="{x:.0f}" y1="{y:.0f}" x2="{nx:.0f}" y2="{ny:.0f}" '
                   f'stroke="{AM}" stroke-width="{0.6+depth*0.34:.1f}" '
                   f'opacity="{0.20+depth*0.09:.2f}" stroke-linecap="round"/>')
        for k in range(2 if depth > 3 else 3):
            grow(nx, ny, a + (k - 1) * rnd.uniform(0.3, 0.52), ln * 0.74, depth - 1)

    grow(70, 179, 0.0, 128, 5)
    return svg(1180, 358, "".join(p + out))


# 3 ── one contrast, decomposed
def alias():
    p = [f'<ellipse cx="260" cy="400" rx="250" ry="210" fill="url(#warm)"/>']
    quad = [(60, 430), (300, 336), (470, 418), (226, 528)]
    p.append('<path d="M' + " L".join(f"{x} {y}" for x, y in quad) +
             f'Z" fill="{AM}" fill-opacity=".07" stroke="{AM}" stroke-opacity=".48" stroke-width="1.4"/>')
    for i in range(1, 6):
        t = i / 6
        p.append(f'<line x1="{60+240*t:.0f}" y1="{430-94*t:.0f}" x2="{226+244*t:.0f}" '
                 f'y2="{528-110*t:.0f}" stroke="{AM}" stroke-opacity=".16" stroke-width="1"/>')
        p.append(f'<line x1="{60+166*t:.0f}" y1="{430+98*t:.0f}" x2="{300+170*t:.0f}" '
                 f'y2="{336+82*t:.0f}" stroke="{AM}" stroke-opacity=".16" stroke-width="1"/>')
    O, TIP, SH = (150, 470), (330, 170), (352, 392)
    p.append(arrow(*O, *SH, AM2, 3.4))
    p.append(f'<line x1="{TIP[0]}" y1="{TIP[1]}" x2="{SH[0]}" y2="{SH[1]}" stroke="#9fb0cc" '
             f'stroke-width="1.5" stroke-dasharray="6 6" opacity=".7"/>')
    p.append(arrow(*SH, *TIP, JD2, 2.8))
    p.append(arrow(*O, *TIP, WH, 3.8))
    p.append(f'<circle cx="{TIP[0]}" cy="{TIP[1]}" r="8" fill="{WH}" filter="url(#gl)"/>')
    p.append(f'<circle cx="{SH[0]}" cy="{SH[1]}" r="6" fill="{AM2}" filter="url(#gl)"/>')
    for k in range(3):
        p.append(f'<ellipse cx="{SH[0]}" cy="{SH[1]}" rx="{26+k*30}" ry="{11+k*13}" '
                 f'stroke="{AM}" stroke-opacity="{0.3-k*0.08:.2f}" stroke-width="1.2"/>')
    return svg(520, 620, "".join(p))


# 4 ── the signature an instrument leaves
def field():
    p = [f'<ellipse cx="260" cy="300" rx="250" ry="230" fill="url(#warm)"/>']
    rows, cols = 15, 19
    pts = []
    for r in range(rows):
        row = []
        for c in range(cols):
            u, v = c / (cols - 1), r / (rows - 1)
            amp = (1 - min(u, v, 1 - u, 1 - v) * 2) ** 1.7
            row.append((48 + u * 424 - (1 - v) * 14, 150 + v * 220 - amp * 62, amp))
        pts.append(row)
    for r, row in enumerate(pts):
        p.append('<path d="M' + " L".join(f"{x:.0f} {y:.0f}" for x, y, _ in row) +
                 f'" stroke="#a9b6d2" stroke-opacity="{0.16+0.34*r/(rows-1):.2f}" stroke-width="1" fill="none"/>')
    for c in range(cols):
        p.append('<path d="M' + " L".join(f"{pts[r][c][0]:.0f} {pts[r][c][1]:.0f}" for r in range(rows)) +
                 f'" stroke="#a9b6d2" stroke-opacity=".16" stroke-width="1" fill="none"/>')
    for r in range(0, rows, 2):
        for c in range(0, cols, 2):
            x, y, amp = pts[r][c]
            if amp > 0.4:
                p.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{1.6+2.2*amp:.1f}" fill="{AM}" '
                         f'opacity="{0.3+0.6*amp:.2f}"/>')
    pad = [(60, 470), (470, 470), (410, 560), (120, 560)]
    p.append('<path d="M' + " L".join(f"{x} {y}" for x, y in pad) +
             'Z" fill="#121926" stroke="#2b3444" stroke-width="1.2"/>')
    for i in range(12):
        for j in range(5):
            p.append(f'<circle cx="{96+i*28+j*5:.0f}" cy="{486+j*15:.0f}" r="2" fill="#667593" opacity=".75"/>')
    for cx in (150, 262, 374):
        p.append(f'<line x1="{cx}" y1="300" x2="{cx}" y2="500" stroke="{JD}" stroke-width="1.3" '
                 f'stroke-dasharray="4 5" opacity=".55"/>')
        p.append(f'<circle cx="{cx}" cy="300" r="5" fill="{JD2}" filter="url(#gl)"/>')
    return svg(520, 620, "".join(p))


# 5 ── the loop, and its gate
def loop():
    cx, cy, rx, ry = 260, 320, 190, 82
    p = [f'<ellipse cx="260" cy="320" rx="250" ry="200" fill="url(#cool)"/>',
         f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" stroke="#5b6782" stroke-width="2"/>']
    for i in range(44):
        a = i / 44 * math.tau
        x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
        rej = i % 5 == 2
        if rej and -2.4 < a - math.pi < 0.6:
            k = (a - math.pi + 2.4) / 3.0
            p.append(f'<circle cx="{x-90*k:.0f}" cy="{y+46*k:.0f}" r="4" fill="{AM}" '
                     f'opacity="{0.7*(1-k):.2f}"/>')
        else:
            p.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{3.6 if rej else 4.4}" '
                     f'fill="{AM if rej else JD2}" opacity="{0.8 if rej else 0.95}"/>')
    gx, gy = cx - rx, cy
    for s in (-1, 1):
        p.append(f'<rect x="{gx-4:.0f}" y="{gy+s*18-26:.0f}" width="8" height="40" rx="3" fill="{AM2}"/>')
    p.append(f'<ellipse cx="{gx}" cy="{gy}" rx="34" ry="30" stroke="{AM}" stroke-width="2" '
             f'opacity=".6" filter="url(#gl)"/>')
    p.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx*0.55:.0f}" ry="{ry*0.55:.0f}" '
             f'stroke="{JD}" stroke-opacity=".18" stroke-width="1"/>')
    return svg(520, 620, "".join(p))


for n, fn in (("hero-rig.svg", hero), ("story-plates.svg", story),
              ("card-alias.svg", alias), ("card-field.svg", field), ("card-loop.svg", loop)):
    save(n, fn())
