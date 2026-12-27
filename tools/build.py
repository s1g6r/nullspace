#!/usr/bin/env python3
"""site/index.src.html -> site/index.html

Inlines each <img src="assets/*.svg"> as a real <svg> element. It has to be
inline: CSS animations inside an SVG do not run when the browser loads it
through <img> or <object>, so the artwork would sit frozen. Inlined, the five
files add about 44 KB over the wire once gzipped.

Run after tools/gen_art.py.
"""
import hashlib, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "site", "index.src.html")
DST = os.path.join(ROOT, "site", "index.html")
ASSETS = os.path.join(ROOT, "site", "assets")

IMG = re.compile(r'<img\b([^>]*)/?>', re.I)
ATTR = re.compile(r'(\w[\w-]*)="([^"]*)"')


def inline(m):
    rest = m.group(1)
    attrs = dict(ATTR.findall(rest))
    src = attrs.get("src", "")
    if not src.startswith("assets/") or not src.endswith(".svg"):
        return m.group(0)                      # leave any other image alone
    name = src.split("/")[-1]
    path = os.path.join(ASSETS, name)
    if not os.path.exists(path):
        sys.exit(f"missing asset: {name}")
    svg = open(path, encoding="utf-8").read().strip()
    head_end = svg.index(">")
    head, body = svg[: head_end + 1], svg[head_end + 1:]

    keep = {"role": "img", "class": ("art " + attrs.get("class", "")).strip()}
    if attrs.get("alt"):
        keep["aria-label"] = attrs["alt"]
    else:
        keep["aria-hidden"] = "true"
    vb = re.search(r'viewBox="([^"]+)"', head)
    keep["viewBox"] = vb.group(1) if vb else "0 0 100 100"
    keep["preserveAspectRatio"] = "xMidYMid meet"
    keep["fill"] = "none"
    keep["class"] = ("poster " + attrs.get("class", "")).strip()
    keep.pop("aria-label", None)
    keep["aria-hidden"] = "true"
    opened = "<svg xmlns=\"http://www.w3.org/2000/svg\" " + " ".join(
        f'{k}="{v}"' for k, v in keep.items() if v) + ">"
    poster = opened + body
    scene = attrs.get("data-scene")
    if not scene:
        return poster
    label = attrs.get("alt", "")
    return (f'<div class="visual" data-scene="{scene}" role="img" aria-label="{label}">'
            f'{poster}<canvas aria-hidden="true"></canvas></div>')


def main():
    src = open(SRC, encoding="utf-8").read()
    out, n = IMG.subn(inline, src)
    if not n:
        sys.exit("no <img src=\"assets/*.svg\"> found in the source")
    # stamp the module with its own hash: browsers cache scene.js separately
    # from the page, so without this a deploy ships new HTML against old JS
    sj = os.path.join(ROOT, "site", "scene.js")
    if os.path.exists(sj):
        h = hashlib.sha256(open(sj, "rb").read()).hexdigest()[:10]
        out = out.replace('src="scene.js"', f'src="scene.js?v={h}"')
    note = "<!-- built from index.src.html by tools/build.py; edit the source, not this file -->\n"
    out = out.replace("<!DOCTYPE html>", "<!DOCTYPE html>\n" + note, 1)
    open(DST, "w", encoding="utf-8").write(out)
    print(f"inlined {n} illustrations -> site/index.html ({len(out)/1024:.0f} KB)")


main()
