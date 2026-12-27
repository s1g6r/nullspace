# Design system — Nullspace

Recorded from the built page (`site/index.html`), not from intention. Values
below are what the file actually sets.

## World

The engineering computation pad and the statistical process-control chart: the
graphic tradition this audience reads daily. Chosen over the two defaults this
category produces — near-black with a neon accent, and its cream-editorial
opposite — both of which were explicitly excluded before the direction was
assigned.

## Colour

| token | value | role |
|---|---|---|
| `--paper` | `#e9eee4` | page ground, pale green computation pad |
| `--paper-lit` | `#f2f5ee` | panels, chart surfaces |
| `--paper-deep` | `#dde5d6` | readout strip, unfilled wells |
| `--ink` | `#1a1f19` | primary text, data marks |
| `--ink-soft` | `#49533f` | body text, field labels |
| `--ink-faint` | `#5c6654` | captions, axis text (4.5:1+ on both grounds) |
| `--limit` | `#b5302a` | **reserved**: control limits, failing points, failed verdict, negative status, the brand mark |
| `--edge` | `rgba(103,128,92,.42)` | rules and borders |

Strategy is Committed: the green ground owns the surface, red is semantic only.
Red was pulled back from section labels, register markers and the status badge
during review, because diluting it muted the verdict colour change in the
interactive plate — the one moment it has to carry meaning.

`--ink-faint` was darkened from `#6b7662` after the detector measured 4.1:1
against the paper, below the 4.5:1 floor.

## Grid

The quadrille is a real background surface, not an overlay texture: 14px
squares with a heavier rule every fifth square, at `.11` and `.20` alpha. It
was reduced from `.28`/`.46`, which competed with body text.

## Type

- **Archivo** — headings and body. h1 `clamp(2.1rem, 4.1vw, 3.4rem)`, tracking
  `-.028em`. Measured 54.4px at 1440px, inside the 6rem ceiling.
- **Archivo Narrow** — field labels, panel headers, table captions.
- **Martian Mono** — anything measured. Reserved for data, never used as a
  costume for "technical".
- Body measure 58ch at 1440px.

## Geometry

Round wells are the repeated form, carried into the brand mark, list bullets and
chart points. Panel radius 16px, chips and buttons fully rounded, cards 16px.
Elevation is declared once: border only, no shadow beneath it.

## Motion

One thesis: the chart recorder's pen. Traces plot left to right via
`pathLength` and `stroke-dashoffset`; well fills and radii transition on layout
change. `prefers-reduced-motion` renders everything already plotted.

## Charts

Both live in a 900-unit viewBox scaled to the container, so type is sized in
user units against the measured scale and the charts re-draw on resize. Below
620px they drop to fewer ticks, shorter labels and larger marks. `overflow:hidden`
is set on the SVG because SVG text is not clipped by the viewBox and a long
compact label widened the page.

## Verification performed

- Rendered and inspected at 360, 390, 430 and 1440px. Zero horizontal overflow
  at all four.
- Impeccable detector: 10 findings → 5. Contrast, undersized functional text and
  decorative ordinals fixed. The 5 remaining `cramped-padding` findings on
  `<section>` are a `clamp()` misread: computed `padding-top` measures 74px
  against a 1px border.
- Interactive plate exercised in-browser: coverage 0.25 → 1.00, activity
  0.938 → 0.820, verdict state flips.
- Independent review by a reviewer that had not seen the build reasoning; it
  caught a viewBox/drawing-height mismatch clipping an axis title, illegible
  chart type on mobile, red used decoratively against its own contract, and
  lost mobile nav destinations. All fixed.
- No separate shipped finish-reviewer or documenter agent exists in this
  harness; a general-purpose agent was briefed artifact-first in their place,
  and this file was written by hand rather than by the shipped documenter.

## Known gap

`REPO` and `CONTACT` at the top of the inline script are empty. While empty the
script paths render as plain text and no link ships. Setting them wires up the
code links, a Code nav item, the footer link and the correspondence line.

## Redesign — 27 Dec 2026

### Brief
Sagar's note on the previous build: the control-placement instrument was the
wrong hero ("no one cares about control placement"), the page read as lower
quality than Somn Labs, and it should be visual and colour-led. He is on the
Somn team and asked for that site to be adapted, not copied.

### What actually changed
The first build never looked at the reference. On this pass the reference was
opened, screenshotted and measured. What makes it good is not its palette — it
is that every section is carried by a large authored illustration (517x618 per
research card, 1000x240 for the story piece). The previous build had 320x190
flat diagrams. That gap, not colour choice, was the quality problem.

### Direction
Structure adapted from the reference: sticky masthead with an outline pill,
huge centred display hero over a wide illustration, 32px rounded shelves
stacking down the page, large research cards with illustration plus white pill
CTA, honest status block.

Made Nullspace's own by:
- Type: Plus Jakarta Sans + Inter + JetBrains Mono (reference uses Manrope +
  Geist). Nothing lifted.
- Colour: a two-tone semantic system instead of the reference's single blue.
  Amber (#f5a524) is apparatus and out-of-spec; jade (#2dd4a7) is recoverable
  signal and in-spec. Both appear inside the illustrations, so the colour
  carries the thesis rather than decorating it. Primary CTA is amber, not blue.
- Subject: five illustrations authored from scratch by tools/gen_art.py —
  a measurement separating into recoverable signal and null space; a two-sided
  arbor; a contrast lifted out of a nuisance plane; a measurement field; a
  gate on a closed loop.

### Decisions worth flagging
- The plate widget was kept but demoted out of the hero into the findings
  section, where it is evidence rather than the opening statement.
- Illustrations are generated, not hand-written, so density (hundreds of
  elements) is achievable and the set stays regenerable. Source committed.
- story-arbors.svg was cut from 214KB to 74KB by reducing recursion depth; at
  depth 6 the branch count was indefensible for the visual gain.

### Scanner disposition (detect.mjs, 8 findings)
- 5 cramped-padding — false positive, same clamp() misread as the previous
  pass. Measured in the browser: sections 100px, cards 44-62px.
- 2 overused-font — intentional. A display face plus a text face is the
  standard pairing and what the reference does.
- 1 dark-glow — intentional. An amber shadow on the primary CTA's hover only,
  used once, as a lift affordance.

### Verification
Rendered at 1440 and 390. Zero horizontal overflow at both, no console errors,
all five illustrations load, both charts draw, fonts resolve. Live at
https://s1g6r.github.io/nullspace/ and checked in a real browser: the plate
still flips coverage 0.25 -> 1.00 and activity 0.938 -> 0.820 on
ring-stratified, verdict amber -> jade.

No independent reviewer was used on this pass.

### Art pass 2 — same day

Sagar's verdict on pass 1: "vibecoded slop", the images not impressive.
Correct. Pass 1's illustrations were abstract generative vector art — dot
grids, gradient streamlines, a recursive branching tree. That is the most
recognisably machine-made genre there is, and it is not what the reference
does. The reference illustrates *objects* with depth and material.

Rebuilt on one primitive: a 96-well microplate in 30-degree isometric with
real wall thickness and a visible skirt, per-face material gradients, well
rims lit on the upper arc and dark on the lower, recessed bores with inner
shadow, liquid with a meniscus highlight, the A1 notch and a contact shadow.
The finding lives in the object — the border ring glows because that is where
the artifact is — instead of being annotated beside it.

Scenes compose that object: the plate feeding an image stack (hero), a
campaign of plates receding (story), a contrast lifted off the deck with its
aliased shadow (identifiability), a measured surface floating above the plate
(fields), plates through a gate (loop).

Deleted: hero-split.svg, story-arbors.svg. Both were the old genre.

## Motion pass — 27 Dec 2026

Sagar asked for the movement the reference has. Read how it actually does it
rather than guessing: IntersectionObserver plus the Web Animations API for
one-time entrances, and plain CSS keyframes for ambient loops. Easing is
cubic-bezier(0.16, 1, 0.3, 1) throughout. Both layers are progressive
enhancement — the page is fully visible and readable with the script removed.

Two layers here:

**Entrances** (JS). Headings wipe up from behind a clip-path mask with a
small translate; cards rise and scale from .968 while their tag, title, body,
button and illustration stagger in behind them; figure groups stagger their
children at 110ms. Each element fires once, then is unobserved.

**Ambient** (CSS inside the SVGs). A reader scan sweeps the deck of the hero
and identifiability plates on a 5.4s cycle. Lit wells breathe on a 5s pulse,
offset per well so the border shimmers rather than blinking in unison. Data
marches along the hero's connectors as dashes flowing from the plate into the
image stack. The image planes drift on an 8s float. The lifted contrast pings
expanding rings.

### Decisions worth flagging
- **The illustrations had to be inlined into the HTML.** Verified by test:
  CSS animations inside an SVG run when the file is the document and when it
  is inline, but NOT when the browser loads it through <img>, and not through
  <object> either. As <img> the art sat frozen on four identical frames.
  Inline it animates (389 running animations on the page).
- That makes index.html a build artifact. tools/build.py inlines the five
  SVGs into site/index.src.html and writes site/index.html. Edit the source,
  never the built file. Cost is 469 KB raw, 55 KB gzipped — acceptable for
  five illustrations, and it is one request instead of six.
- Inlining collides IDs and keyframe names across the five files. The shared
  gradient definitions are byte-identical so collisions there are harmless,
  but the scan keyframes encode a travel distance that depends on each
  plate's scale, so those are suffixed per scale (nsScan620, nsScan560).

### Verification
389 animations running; the hero region produced four distinct frames over
three seconds. Under prefers-reduced-motion both layers go fully silent — 0
animations, two identical frames. Zero horizontal overflow at 390 and 1440,
no console errors. Scanner unchanged at 8 findings, all previously
dispositioned.

## Live scenes — 27 Dec 2026

Sagar: "his images actually look good and engrossing", and asked for live
things. Inspected the reference properly this time instead of reading its
stylesheet. The finding that mattered:

**The reference's illustrations are not SVG.** Each one is a three.js WebGL
canvas (data-engine="three.js r180") — 838x988 per research card, plus the
hero and story scenes. The SVG sits behind as a static poster
(.research-poster) and is swapped out once the scene is ready. Our static SVG
set was the poster layer with nothing behind it, which is exactly why it read
as flat next to his.

### What was built
three.js 0.188 vendored into site/vendor (no CDN dependency). site/scene.js
builds a real 3D microplate — body, recessed deck, 96 instanced well openings,
rims, and emissive liquid in the lit wells — and composes five scenes from it:
plate feeding an image stack (hero), plates receding (story), a beam lifted
off the deck with its aliased bar (identifiability), a displaced field surface
(fields), and rotating gate rings (loop). ACES tone mapping, key/rim/warm
three-point lighting, pointer parallax, idle drift.

Each scene mounts lazily on first intersection, stops rendering when scrolled
away or the tab is hidden, and is skipped entirely under reduced motion after
one static frame. The inline SVG poster stays visible until a scene is ready,
so a machine without WebGL keeps the full page.

### Decisions worth flagging
- **The ECG squiggle was removed, not resized.** It is the reference's own
  signature mark (.story-signature) and lifting it was the single clearest
  ripoff tell on the page.
- **The first-result section is gone.** Sagar did not want the findings laid
  out in full. Replaced with "Latest from Nullspace" — dated items at headline
  level, with the plate-layout finding as its own article — and a closing
  panel. Both follow the reference's structure: a news block, then a panel
  that says "early-stage research lab" without listing what the lab lacks.
  The old status block, which listed no customers / no funding / no
  partnerships, went with it. That was my addition, and it was a liability
  list rather than positioning.
- The interactive plate widget and the two data charts went with that section.
  The live 3D now carries the interaction instead.
- A solid deck slab was hiding every well in the first 3D pass. The wells are
  now built on the top face rather than recessed into a solid body.
- Cameras auto-fit the plate's bounding box against the canvas aspect, so the
  same scene frames correctly in a wide hero and a portrait card.

### Scanner disposition (14 findings)
- 5 cramped-padding, 2 overused-font, 1 dark-glow — as previously dispositioned.
- 5 shape-assembled-illustration (advisory) — the inline SVGs are assembled
  from primitives. They are posters behind live 3D now; accepted.
- 1 flat-type-hierarchy — samples only 11.5-16.6px, the body and label range.
  Display type runs 40-70px above it; the scanner is not seeing that span.

### Verification
All five scenes reach scene-ready under WebGL; no console errors; zero
horizontal overflow at 390 and 1440. Verified with SwiftShader in headless
Chromium — I have not seen it on real GPU hardware, so judge the final look
on your Mac.

### Camera framing — what went wrong and the fix

Three wrong attempts before this worked, recorded because the failure mode is
not obvious:

1. Axis-aligned extents (`sizeX / tan(fov/2) / aspect`). Wrong once the scene
   is rotated: the world AABB of a rotated object is far larger than the
   object, so the solver fitted a correct camera to the wrong shape and the
   subject came out small.
2. Bounding sphere. Wrong for anything not roughly spherical — fitting a wide
   flat scene's sphere into the *smaller* of the two field-of-view angles put
   the camera miles away.
3. Projecting the world AABB's corners. Same flaw as (1): the corners of an
   axis-aligned box around a rotated object stick out into empty space.

What works: compute the subject's bounding box in its OWN local space, push
those 8 corners through its world matrix to get the true oriented box, then
solve for distance by projecting them and iterating until the largest |NDC|
hits a target fill fraction. Transparent glow sheets are tagged
`userData.noFit` and excluded, since they are much larger than the subject.

Measuring separate ndcX and ndcY then showed the remaining problem: in a wide
frame the camera's downward angle maps scene *depth* into vertical screen
space, so a 2.97:1 hero was being fitted to its height with ndcX at 0.47 —
half the width unused. Fixed by lowering the wide scenes' cameras, steepening
the portrait cards' cameras (their ndcY went 0.51 to ~0.72), flattening the
hero stack, and giving each visual an explicit aspect-ratio instead of
inheriting the poster's.

### Still short of the reference
The hero fills about three quarters of its frame width, not all of it; a
plate plus a receding stack is an inherently deep composition and depth costs
vertical room. And these were tuned against SwiftShader in headless Chromium,
not real GPU hardware.

## Variety pass — 27 Dec 2026

Sagar: the plate repeated five times was repetitive, and the reference has
variety. Correct. Somn runs five *different* subjects — EEG rig, wearables,
dendrites, data panels, a hand — held together by one visual language, not one
prop five times. I had taken "object illustration" and turned it into a single
object.

Five distinct scenes now, unified by palette and lighting rather than subject:

1. **Hero — the null space itself.** A drifting field of measurement points
   with a translucent subspace cutting through it; jade vectors clear the
   plane and are recoverable, amber vectors lie inside it and are not. This is
   literally what the lab's name means, and it belongs at the top.
2. **Story — claims outpacing checks.** A recursive tree branching outward,
   almost every tip amber and unverified, a scattered few jade.
3. **Identifiability — the decomposition.** One white contrast vector, its
   amber projection lying in the subspace, the jade residual that survives,
   with the dashed drop between them and rings pulsing at the foot.
4. **Measurement fields — an instrument's signature.** A warped surface
   rippling above a flat sensor array, with probes reading down through it.
5. **Loop integrity — the gate.** Particles orbiting a ring; at the gate the
   rejected ones peel outward in amber and fade, the admitted stay jade.

### Decisions worth flagging
- The microplate is gone entirely. It was literal where the subject is
  abstract, and it could only ever say one thing.
- Posters were regenerated to match their scenes. They are now deliberately
  thin sketches rather than detailed artwork, since they exist only until
  WebGL takes over. **The page dropped from 461 KB to 74 KB — 15 KB gzipped.**
- tools/plate.py deleted.

### Verification
All five scenes reach ready; no console errors; zero horizontal overflow at
390 and 1440. Under reduced motion the WAAPI entrances go silent and scenes
render one static frame instead of animating. Scanner at 13, all previously
dispositioned categories. Checked under SwiftShader, not real GPU.

## Instruments and the sticky stack — 27 Dec 2026

Two notes from Sagar, both right:

**"Pure math, it's just a triangle."** The abstract pass read as diagrams, not
objects. People read objects faster and trust them more.

**"The scroll animation through the interests section."** I had not looked at
what that actually is.

### What the reference actually does, read from its source
- Research cards are `position: sticky` with staggered pin offsets (104, 122,
  140px) and a `--card-scale` custom property. They **stack**: each card pins
  under the masthead, shrinks slightly, and the next rides up over it. The
  hero does the same with `--opening-pin` / `--opening-scale`.
- Scene construction, from research-scenes.js: **no raw boxes.** Every solid is
  an `ExtrudeGeometry` of a rounded profile with a bevel, so each edge catches
  a highlight. Materials are named and differentiated — `silver` at metalness
  .86, `rubber` at .08/.72, `ceramic`, `dark`, an emissive accent — rather than
  one grey. Connections are `TubeGeometry` along a `CatmullRomCurve3` with
  spheres travelling the curve. Screens are live `CanvasTexture`s redrawn each
  frame with their own synthetic readout.

That construction vocabulary is the whole difference between "primitives" and
"an object", and I had been using primitives.

### Built
A sticky card stack driven by a rAF-throttled scroll handler: scale to 0.945
and a 0.30 dim overlay as the next card covers each one. Disabled under 940px
and under reduced motion; without the script the cards simply stack normally.

Five instruments, each with housing, feet, bevelled edges, differentiated
materials, cable runs with travelling dots, and a live panel:
1. **Hero** — an imaging bench: column, cantilevered optic with a light cone,
   an illuminated specimen slide carrying the edge artifact, a cable to a
   panel drawing a positional heat field with a scan line.
2. **Story** — the claim tree, limbs as instanced lit cylinders rather than
   flat lines, tips mostly amber and a scattered few jade.
3. **Identifiability** — a bench with an etched deck grid, a machined post for
   the measurement, the amber aliased bar lying in the subspace, the jade
   residual rising, and a panel showing the two as live bars.
4. **Fields** — a sensor array of ceramic pads under a rippling field sheet,
   jade probes dropping through it, panel beside.
5. **Loop** — carrier pucks riding a steel rail through a gate arch with a lit
   aperture; rejected carriers peel outward and fade, tally on the gate panel.

### Verification
All five reach ready; no console errors; zero horizontal overflow at 390 and
1440. Stack measured while scrolling: cards pin at 96/112/128px and scale
1 → 0.946 with dim 0 → 0.29. Reduced motion silences the entrances and the
stack, and scenes render one static frame. Checked under SwiftShader, not
real GPU hardware.

## Sectioning, nav and the story object — 27 Dec 2026

Three notes from Sagar: a Code link nobody needs, the second section's visual
is bad, and the page looks "chopped" compared with the reference.

### What the reference actually does with sections
Measured every top-level child of its `<main>`: **every section has a
transparent background.** There is one continuous body ground, `rgb(9,10,12)`,
and sections are divided only by generous padding-bottom (110–140px). The
rounded shelves I had copied are its individual *cards* — the lab panel, the
stacked research cards, the hero's own `border-radius: 0 0 32px 32px` — not
full-width bands.

I had been alternating two background colours across full-bleed sections,
which produced a visible seam at every boundary. That is the "chopped" look.

Removed the banding: one ground, air between sections, rounded cards floating
on it. The scanner independently agreed — `cramped-padding` went from 5
findings to 1, and the total from 13 to 9, because the bands were the padding
problem rather than a false positive.

### Nav
The reference's nav is Research / News / About. Ours was carrying a Code item
pointing at the repository, which is a thing we care about and visitors do
not. Removed from the masthead; it stays in the footer, where a link to the
source belongs.

### The story object
The branching tree went. It was lopsided, read as abstract, and did not say
what the paragraph beside it says. Replaced with a rack of sample tubes:
glass bodies, steel collars, amber contents, and a scattered few lit jade,
with a reader passing along the rack lifting each tube it reaches. Many
produced, a few ever checked — which is the sentence next to it.

### Verification
All five scenes ready; no console errors; zero horizontal overflow at 390 and
1440; every section background confirmed transparent. SwiftShader, not real
GPU.

### The opening split — correction

Sagar: there is no split between the first and second sections. He was right,
and I had swung from one error to the other — first banding every section
(seams everywhere), then stripping all backgrounds (no boundary at all).

What the reference actually does, measured on its elements:
- `.hero` — background the same `rgb(9,10,12)` as the body, but
  `border-radius: 0 0 32px 32px`, `position: sticky; top: 92px; z-index: 0`
- the second section, its intro panel — background `rgb(16,20,27)`, a visibly
  *lighter* surface, `border-radius: 32px 32px 0 0`, `position: relative;
  z-index: 1`
- both wrapped in one `.opening-stack` with ~87px of margin below
- every section after that: transparent, on the page ground

So exactly one banded boundary, at the top of the page: the hero pins with a
rounded bottom and the lighter panel rides up over it. The wrapper matters —
without it a sticky hero would pin for the whole document instead of for that
stretch.

Built to match: `.opening` wrapper, hero sticky at 78px with a 38px rounded
bottom, `.story-panel` lighter at `var(--shelf)` with a 38px rounded top above
it on z-index 1. Below 600px the hero goes static, since pinning on a short
viewport costs more than it gives.
