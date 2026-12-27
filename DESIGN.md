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
