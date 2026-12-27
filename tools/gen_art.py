#!/usr/bin/env python3
"""Author the Nullspace illustration set.

Two-colour story throughout: amber = apparatus / what the design cannot separate,
jade = biology / what it can. Everything is generated so the pieces carry real
density (hundreds of elements) rather than reading as flat clip-art.
"""
import math, os, random

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "site", "assets")
os.makedirs(OUT, exist_ok=True)

AM, AM2 = "#f5a524", "#ffc46b"
JD, JD2 = "#2dd4a7", "#7ef0cc"
STEEL = "#4a5costume"  # placeholder, replaced below
STEEL = "#49536a"


def defs(extra=""):
    return f"""<defs>
<filter id="g1" x="-60%" y="-60%" width="220%" height="220%">
  <feGaussianBlur stdDeviation="3.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
<filter id="g2" x="-80%" y="-80%" width="260%" height="260%">
  <feGaussianBlur stdDeviation="7" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
<radialGradient id="warm"><stop offset="0" stop-color="{AM}" stop-opacity=".30"/><stop offset="1" stop-color="{AM}" stop-opacity="0"/></radialGradient>
<radialGradient id="cool"><stop offset="0" stop-color="{JD}" stop-opacity=".26"/><stop offset="1" stop-color="{JD}" stop-opacity="0"/></radialGradient>
<radialGradient id="void"><stop offset="0" stop-color="#05070a" stop-opacity=".95"/><stop offset="1" stop-color="#05070a" stop-opacity="0"/></radialGradient>
<linearGradient id="flow" x1="0" y1="0" x2="1" y2="0">
  <stop offset="0" stop-color="{AM}" stop-opacity=".55"/><stop offset=".55" stop-color="#8fa0c4" stop-opacity=".34"/><stop offset="1" stop-color="{JD}" stop-opacity=".42"/>
</linearGradient>
<linearGradient id="panel" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="#1b2435" stop-opacity=".92"/><stop offset="1" stop-color="#0e1420" stop-opacity=".92"/>
</linearGradient>
{extra}</defs>"""


def wrap(w, h, body, extra=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" fill="none" '
            f'role="img" aria-hidden="true">{defs(extra)}{body}</svg>')


def save(name, s):
    with open(os.path.join(OUT, name), "w") as f:
        f.write(s)
    print(f"{name:26s} {len(s)/1024:6.1f} KB")


# ─────────────────────────────────────────────────────────────── hero
def hero():
    W, H = 1240, 430
    p = [f'<ellipse cx="300" cy="215" rx="300" ry="190" fill="url(#warm)"/>',
         f'<ellipse cx="1010" cy="150" rx="230" ry="150" fill="url(#cool)"/>']

    # A. the plate — amber intensity by distance from the border
    cols, rows, sp, x0, y0 = 14, 16, 18.5, 66, 68
    R, C = rows, cols
    for r in range(rows):
        for c in range(cols):
            ring = min(r, c, R - 1 - r, C - 1 - c)
            t = max(0.0, 1 - ring / 4.2)
            cx, cy = x0 + c * sp, y0 + r * sp
            if t > 0.05:
                p.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{3.1+1.5*t:.2f}" fill="{AM}" '
                         f'opacity="{0.16+0.74*t:.2f}"{" filter=\"url(#g1)\"" if t>0.72 else ""}/>')
            else:
                p.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="2.9" fill="#232c3b" opacity=".85"/>')
    p.append(f'<rect x="{x0-20:.0f}" y="{y0-20:.0f}" width="{(cols-1)*sp+40:.0f}" height="{(rows-1)*sp+40:.0f}" '
             f'rx="16" stroke="#2b3447" stroke-width="1" opacity=".75"/>')

    # B. streamlines from the plate into the panel stack
    rnd = random.Random(11)
    src_x = x0 + (cols - 1) * sp + 26
    for i in range(18):
        sy = y0 - 6 + i * ((rows - 1) * sp + 12) / 17
        ty = 150 + (i - 8.5) * 13.5
        c1x, c2x = src_x + 120, 640
        p.append(f'<path d="M{src_x:.0f} {sy:.1f} C{c1x} {sy:.1f} {c2x} {ty:.1f} 706 {ty:.1f}" '
                 f'stroke="url(#flow)" stroke-width="{1.5 if i%3 else 2.1:.1f}" fill="none" '
                 f'opacity="{0.5+0.35*rnd.random():.2f}" stroke-linecap="round"/>')
        if i % 4 == 1:
            t = 0.45 + 0.3 * rnd.random()
            bx = (1-t)**3*src_x + 3*(1-t)**2*t*c1x + 3*(1-t)*t*t*c2x + t**3*706
            by = (1-t)**3*sy + 3*(1-t)**2*t*sy + 3*(1-t)*t*t*ty + t**3*ty
            p.append(f'<circle cx="{bx:.0f}" cy="{by:.0f}" r="2.6" fill="{AM2}" opacity=".9" filter="url(#g1)"/>')

    # C. the decomposition — four tilted panels
    for k in range(4):
        px, skew, ph = 706 + k * 56, 26, 236
        top, bot = 150 - ph / 2, 150 + ph / 2
        p.append(f'<path d="M{px+skew} {top} L{px+skew+40} {top-10} L{px+40} {bot-10} L{px} {bot}Z" '
                 f'fill="url(#panel)" stroke="#39445c" stroke-width="1" opacity="{0.95-0.07*k:.2f}"/>')
        for i in range(9):
            for j in range(3):
                ux, uy = 0.12 + j * 0.36, 0.09 + i * 0.105
                nx = px + skew * (1 - uy) + 40 * ux
                ny = top + (bot - top - 10) * uy - 10 * ux
                lit = ((i * 3 + j + k * 5) % 7) == 0
                col = JD2 if lit and (i + j) % 2 else (AM2 if lit else "#55compat")
                col = col if lit else "#4d5a75"
                p.append(f'<circle cx="{nx:.1f}" cy="{ny:.1f}" r="{2.6 if lit else 1.8}" fill="{col}" '
                         f'opacity="{0.95 if lit else 0.5}"{" filter=\"url(#g1)\"" if lit else ""}/>')

    # D. the split — recoverable above, null space below
    rnd2 = random.Random(5)
    up, dn = [], []
    for i in range(26):
        a = -0.62 + i * 0.047
        rr = 60 + 92 * rnd2.random()
        up.append((952 + rr * math.cos(a) * 1.5, 92 + rr * math.sin(a) * 0.82))
    for i in range(26):
        t = i / 25
        dn.append((950 + t * 236 + rnd2.uniform(-12, 12), 252 + t * 104 + rnd2.uniform(-16, 16)))

    for i, (ax, ay) in enumerate(up):
        for bx, by in up[i + 1:]:
            d = math.hypot(ax - bx, ay - by)
            if d < 62:
                p.append(f'<line x1="{ax:.0f}" y1="{ay:.0f}" x2="{bx:.0f}" y2="{by:.0f}" '
                         f'stroke="{JD}" stroke-width="1" opacity="{0.36*(1-d/62):.2f}"/>')
    for ax, ay in up:
        p.append(f'<circle cx="{ax:.0f}" cy="{ay:.0f}" r="2.7" fill="{JD2}" opacity=".92" filter="url(#g1)"/>')

    p.append(f'<ellipse cx="1150" cy="340" rx="170" ry="92" fill="url(#void)"/>')
    for i, (ax, ay) in enumerate(dn):
        f = 1 - i / 25
        if i:
            px_, py_ = dn[i - 1]
            p.append(f'<line x1="{px_:.0f}" y1="{py_:.0f}" x2="{ax:.0f}" y2="{ay:.0f}" '
                     f'stroke="{AM}" stroke-width="1.2" opacity="{0.42*f:.2f}"/>')
        p.append(f'<circle cx="{ax:.0f}" cy="{ay:.0f}" r="{1.6+2.0*f:.1f}" fill="{AM}" opacity="{0.22+0.7*f:.2f}"/>')

    # the two destinations, said once each
    p.append(f'<path d="M898 150 C928 150 934 112 962 104" stroke="{JD}" stroke-width="1.8" opacity=".6" fill="none"/>')
    p.append(f'<path d="M898 150 C928 150 936 214 960 252" stroke="{AM}" stroke-width="1.8" opacity=".6" fill="none"/>')
    return wrap(W, H, "".join(p))


# ─────────────────────────────────────────────────────── story arbors
def arbors():
    W, H = 1100, 260
    p = [f'<ellipse cx="470" cy="130" rx="250" ry="120" fill="url(#warm)"/>',
         f'<ellipse cx="630" cy="130" rx="250" ry="120" fill="url(#cool)"/>']
    rnd = random.Random(31)

    def branch(x, y, ang, ln, w, depth, col, tip):
        if depth == 0 or ln < 5:
            p.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.3" fill="{tip}" opacity=".92"/>')
            return
        nx, ny = x + math.cos(ang) * ln, y + math.sin(ang) * ln
        p.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{nx:.1f}" y2="{ny:.1f}" stroke="{col}" '
                 f'stroke-width="{w:.2f}" opacity="{0.28+0.09*depth:.2f}" stroke-linecap="round"/>')
        for s in (-1, 1):
            branch(nx, ny, ang + s * rnd.uniform(0.28, 0.54), ln * rnd.uniform(0.63, 0.78),
                   max(0.5, w * 0.72), depth - 1, col, tip)
        if depth > 3 and rnd.random() < 0.45:
            branch(nx, ny, ang + rnd.uniform(-0.12, 0.12), ln * 0.6, max(0.5, w * 0.6), depth - 2, col, tip)

    for s, col, tip, hub in ((-1, AM, AM2, 492), (1, JD, JD2, 608)):
        for k in range(5):
            branch(hub, 130, (math.pi if s < 0 else 0) + (k - 2) * 0.26, 46, 2.1, 5, col, tip)
        p.append(f'<line x1="{hub}" y1="130" x2="550" y2="130" stroke="{col}" stroke-width="1.6" opacity=".55"/>')
        p.append(f'<circle cx="{hub}" cy="130" r="6" fill="{tip}" filter="url(#g2)" opacity=".95"/>')
    p.append(f'<circle cx="550" cy="130" r="3.4" fill="#eef1f5" opacity=".85" filter="url(#g1)"/>')
    return wrap(W, H, "".join(p))


# ───────────────────────────────────────────── card 1 — identifiability
def card_alias():
    W, H = 520, 620
    p = [f'<ellipse cx="260" cy="400" rx="250" ry="190" fill="url(#warm)"/>']
    cx, cy = 250, 408

    def proj(u, v):
        return cx + u * 1.0 - v * 0.74, cy + u * 0.30 + v * 0.40

    # the nuisance plane
    corners = [proj(-205, -165), proj(205, -165), proj(205, 165), proj(-205, 165)]
    p.append('<path d="M' + " L".join(f"{x:.1f} {y:.1f}" for x, y in corners) +
             f'Z" fill="{AM}" fill-opacity=".055" stroke="{AM}" stroke-opacity=".30" stroke-width="1.2"/>')
    for i in range(-4, 5):
        a, b = proj(i * 51, -165), proj(i * 51, 165)
        c, d = proj(-205, i * 41), proj(205, i * 41)
        for (x1, y1), (x2, y2) in ((a, b), (c, d)):
            p.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                     f'stroke="{AM}" stroke-opacity=".15" stroke-width="1"/>')

    ox, oy = proj(-70, 40)
    tipx, tipy = 352, 150               # the contrast, lifted out of the plane
    shx, shy = proj(118, -52)           # its shadow inside the plane

    p.append(f'<line x1="{ox:.1f}" y1="{oy:.1f}" x2="{shx:.1f}" y2="{shy:.1f}" stroke="{AM}" '
             f'stroke-width="5" stroke-linecap="round" opacity=".92" filter="url(#g1)"/>')
    p.append(f'<line x1="{tipx}" y1="{tipy}" x2="{shx:.1f}" y2="{shy:.1f}" stroke="#8fa0c4" '
             f'stroke-width="1.4" stroke-dasharray="5 5" opacity=".6"/>')
    p.append(f'<line x1="{ox:.1f}" y1="{oy:.1f}" x2="{tipx}" y2="{tipy}" stroke="#eef1f5" '
             f'stroke-width="3" stroke-linecap="round" filter="url(#g1)"/>')
    p.append(f'<circle cx="{tipx}" cy="{tipy}" r="7" fill="#eef1f5" filter="url(#g2)"/>')
    p.append(f'<circle cx="{shx:.1f}" cy="{shy:.1f}" r="5.5" fill="{AM2}" filter="url(#g1)"/>')
    p.append(f'<circle cx="{ox:.1f}" cy="{oy:.1f}" r="4" fill="#6d7891"/>')

    rnd = random.Random(77)
    for _ in range(46):
        u, v = rnd.uniform(-200, 200), rnd.uniform(-160, 160)
        x, y = proj(u, v)
        p.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{1.4+1.4*rnd.random():.1f}" fill="{AM}" '
                 f'opacity="{0.14+0.4*rnd.random():.2f}"/>')
    for k in range(5):
        p.append(f'<ellipse cx="{tipx}" cy="{tipy}" rx="{18+k*22}" ry="{18+k*22}" stroke="#eef1f5" '
                 f'stroke-opacity="{0.16-k*0.03:.2f}" stroke-width="1"/>')
    return wrap(W, H, "".join(p))


# ──────────────────────────────────────────────── card 2 — the field
def card_field():
    W, H = 520, 620
    p = [f'<ellipse cx="260" cy="300" rx="250" ry="230" fill="url(#warm)"/>']
    rows, cols = 19, 22
    pts = []
    for r in range(rows):
        row = []
        for c in range(cols):
            u, v = c / (cols - 1), r / (rows - 1)
            edge = min(u, v, 1 - u, 1 - v) * 2          # 0 at border, 1 at centre
            amp = (1 - edge) ** 1.7
            x = 46 + u * 428 - (1 - v) * 16
            y = 150 + v * 330 - amp * 66 + math.sin(u * 6.4 + v * 2.2) * 7
            row.append((x, y, amp))
        pts.append(row)

    for r, row in enumerate(pts):                        # surface, back to front
        d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y, _ in row)
        o = 0.18 + 0.5 * (r / (rows - 1))
        p.append(f'<path d="{d}" stroke="#7d8aa8" stroke-opacity="{o:.2f}" stroke-width="1.1" fill="none"/>')
    for c in range(cols):
        d = "M" + " L".join(f"{pts[r][c][0]:.1f} {pts[r][c][1]:.1f}" for r in range(rows))
        p.append(f'<path d="{d}" stroke="#7d8aa8" stroke-opacity=".20" stroke-width="1" fill="none"/>')

    for r in range(0, rows, 2):                          # warm crests at the border
        for c in range(0, cols, 2):
            x, y, amp = pts[r][c]
            if amp > 0.34:
                p.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{1.6+2.6*amp:.1f}" fill="{AM}" '
                         f'opacity="{0.25+0.68*amp:.2f}"{" filter=\"url(#g1)\"" if amp>0.74 else ""}/>')
    for c in (4, 11, 18):                                # a few probes down to the baseline
        x, y, _ = pts[6][c]
        p.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x:.1f}" y2="{y+96:.0f}" stroke="{JD}" '
                 f'stroke-width="1.2" stroke-dasharray="3 4" opacity=".55"/>')
        p.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{JD2}" filter="url(#g1)"/>')
    return wrap(W, H, "".join(p))


# ───────────────────────────────────────────────── card 3 — the loop
def card_loop():
    """A campaign's results falling through a gate: only what survives re-enters."""
    W, H = 520, 620
    CX, GY = 258, 318
    p = [f'<ellipse cx="258" cy="318" rx="240" ry="250" fill="url(#cool)"/>']
    rnd = random.Random(23)

    # the loop, closing behind the gate
    p.append(f'<path d="M432 196 C486 268 486 392 408 452" stroke="{JD}" stroke-opacity=".22" '
             f'stroke-width="1.4" stroke-dasharray="4 8" fill="none"/>')
    p.append(f'<path d="M96 452 C24 392 24 268 82 196" stroke="{JD}" stroke-opacity=".22" '
             f'stroke-width="1.4" stroke-dasharray="4 8" fill="none"/>')

    # candidates arriving from the campaign
    items = []
    for i in range(30):
        c = i % 5
        x = CX - 136 + c * 68 + rnd.uniform(-9, 9)
        y = 86 + (i // 5) * 29 + rnd.uniform(-5, 5)
        items.append((x, y, (i * 3) % 7 not in (1, 4)))
    for x, y, keep in items:
        col = JD2 if keep else AM
        p.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="9" height="9" rx="2.5" fill="{col}" '
                 f'opacity="{0.86 if keep else 0.8:.2f}"/>')
        p.append(f'<line x1="{x+4.5:.1f}" y1="{y+10:.1f}" x2="{CX+(x-CX)*0.30:.1f}" y2="{GY-26:.0f}" '
                 f'stroke="{col}" stroke-width="1" opacity=".26"/>')

    # the gate itself — an aperture with a lit rim
    p.append(f'<path d="M58 {GY} L198 {GY}" stroke="#5b6782" stroke-width="3" stroke-linecap="round"/>')
    p.append(f'<path d="M318 {GY} L458 {GY}" stroke="#5b6782" stroke-width="3" stroke-linecap="round"/>')
    p.append(f'<path d="M198 {GY} L198 {GY}" stroke="{AM2}" stroke-width="3"/>')
    for sx in (198, 318):
        p.append(f'<circle cx="{sx}" cy="{GY}" r="6" fill="{AM2}" filter="url(#g2)"/>')
    p.append(f'<rect x="200" y="{GY-3}" width="116" height="6" rx="3" fill="{AM}" opacity=".16"/>')
    for k in range(4):
        p.append(f'<ellipse cx="{CX}" cy="{GY}" rx="{64+k*52}" ry="{16+k*13}" stroke="{AM}" '
                 f'stroke-opacity="{0.20-k*0.045:.2f}" stroke-width="1"/>')

    # below: what passed, and what was turned away
    for i, (x, y, keep) in enumerate(items):
        ex = CX + (x - CX) * 0.30
        if keep:
            tx = CX - 92 + (i % 7) * 31 + rnd.uniform(-4, 4)
            ty = 430 + (i // 7) * 26
            p.append(f'<path d="M{ex:.1f} {GY+4} C{ex:.1f} {GY+40} {tx:.1f} {ty-38:.0f} {tx:.1f} {ty:.0f}" '
                     f'stroke="{JD}" stroke-width="1.2" opacity=".40" fill="none"/>')
            p.append(f'<rect x="{tx:.1f}" y="{ty:.0f}" width="9" height="9" rx="2.5" fill="{JD2}" opacity=".92"/>')
        else:
            side = -1 if x < CX else 1
            tx, ty = CX + side * (228 + rnd.uniform(0, 30)), GY + rnd.uniform(-54, 72)
            p.append(f'<path d="M{ex:.1f} {GY-10} C{ex+side*60:.1f} {GY-16:.0f} {tx-side*54:.1f} '
                     f'{ty-18:.0f} {tx:.1f} {ty:.0f}" stroke="{AM}" stroke-width="1.3" opacity=".44" fill="none"/>')
            p.append(f'<rect x="{tx:.1f}" y="{ty:.0f}" width="8" height="8" rx="2.5" fill="{AM}" opacity=".30"/>')

    p.append(f'<rect x="{CX-104}" y="418" width="216" height="128" rx="18" stroke="{JD}" '
             f'stroke-opacity=".30" stroke-width="1.3" fill="{JD}" fill-opacity=".035"/>')
    return wrap(W, H, "".join(p))


for n, fn in (("hero-split.svg", hero), ("story-arbors.svg", arbors),
              ("card-alias.svg", card_alias), ("card-field.svg", card_field),
              ("card-loop.svg", card_loop)):
    save(n, fn())
