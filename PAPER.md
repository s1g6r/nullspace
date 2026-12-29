# Positional coverage: a design-time criterion for control placement in plate-based screening

**Status:** draft, December 2026. All numbers reproduce from `research/scripts/`.

---

## Abstract

Image-based screens report activity relative to vehicle-control wells. We show,
on public JUMP Cell Painting data, that plate position produces about 0.8 robust
standard deviations of apparent phenotypic activity in wells that are
biologically identical, that this positional field barely reproduces at all between
plates (mean correlation 0.13 within a source, 0.02 between sources), and that
subtracting a reference field measured elsewhere therefore *increases* artifact
rather than removing it. Across 105 plate pairs drawn from three independent
laboratories, not one transfer reduced artifact and not one pair reached the
correlation at which transfer could begin to help. Because the field cannot be transported, correction must be
estimated within the plate, which makes it a property of where the control wells
sit. We define **positional coverage** — the share of a plate's positional range
occupied by its controls — and show that it determines whether a within-plate
correction interpolates or extrapolates. Across 1,872 JUMP compound plates,
median coverage is 0.25 and 89% fall below 0.5; a linear correction fitted on
that quarter-range inflates spurious activity 2.8-fold. Coverage is computable
from layout metadata before a plate is run, and at fixed control count a
ring-stratified layout reduces spurious activity by 13% relative to the
layout JUMP actually used and 24% relative to placing controls on the outer ring.

## 1. The problem

A screen computes, for well *i*, the control-referenced score

> s_i = y_i − mean over control wells of y

Under an additive artifact model y = β + a(position) + ε, the expectation of
s_i is β_i + (a(pos_i) − ā_C). The bracketed term is a bias. It is set by
*which* wells were compared, not by how many, so it does not shrink with
replication: adding control wells in the same positions reduces the variance of
the baseline and leaves its bias untouched.

This matters now because closed-loop campaigns feed these scores back into
models. A loop that selects on s will select on whatever a(position) rewards.

## 2. Measuring the artifact

Control-only plates are the clean probe: every well holds the same vehicle, so
any structure surviving per-plate robust standardisation is apparatus. We used
eight such plates from JUMP source_3 across three batches, 4,655 features shared
by all eight.

- 30% of features have more than 10% of their variance explained by ring index
  alone, a single positional covariate.
- The median feature shifts 0.57 robust SD between plate edge and interior.
- Read as a screen reads it, position produces a median 0.8 robust SD of
  apparent activity in wells where nothing is happening (Figure 1).

## 3. The field does not transport

If the field were stable it could be measured once and subtracted. It is not.

Subtracting a reference field reduces artifact only when the two fields
correlate above roughly 0.5 (at equal variance; exact break-evens 0.42-0.59
here). Measured values:

| comparison | mean r | n |
|---|---|---|
| ring coefficients, same batch | 0.706 | 7 pairs |
| ring coefficients, different batch | 0.479 | 21 pairs |
| batch-averaged 2-D field, different batch | 0.244 | 3 pairs |
| plate-to-plate 2-D field, same source | 0.130 | 37 pairs |
| **plate-to-plate 2-D field, different source** | **0.023** | 68 pairs |

The radial component partly reproduces; the full two-dimensional field barely
does, and between laboratories it is indistinguishable from nothing (Figures 2
and 5). Averaging plates within a batch raises the apparent correlation — 0.24
against 0.13 for single plates — because averaging suppresses well-level noise,
not because the field is more shared than it looks.

Extending the measurement to fifteen control-only plates across three
independent sources gives 105 plate pairs:

- **0 of 105 pairs reach the 0.5 break-even.**
- **0 of 105 naive transfers reduce artifact.** The mean change is +31% more
  artifact within a source and +45% between sources.
- Granting an optimal shrinkage coefficient, the best any linear transfer can
  achieve, the mean recovery is 1.4% within a source and −0.02% between them.
  The single best pair recovers 5.6%.

Observed norm ratios matched the values predicted from r to within 0.03, so the
mechanism is the geometry and not an artifact of the estimator.

The artifact itself is present at every source at similar magnitude — median
apparent activity 0.96 to 1.11 robust SD, with 17-30% of features exceeding 10%
of variance explained by ring alone — so this is a universal phenomenon with a
site-specific and largely plate-specific shape.

**Consequence.** Correction must be estimated inside the plate, from its own
controls.

## 4. Positional coverage

If the correction is fitted on control wells, it can only interpolate across the
positions those controls occupy. Define positional coverage *c* as the share of
the plate's positional range the controls span.

Low coverage is not a loss of precision, it is extrapolation. Fitting a linear
ring trend on JUMP's two control columns, which span 25% of the ring range,
inflates spurious activity from 0.938 to 2.617 — the correction is nearly three
times larger than the artifact it was meant to remove.

Coverage is computable from layout metadata alone, before any sample is
consumed.

## 5. Audit of the JUMP corpus

We computed coverage for every plate in JUMP: 1,151,808 wells, 2,525 plates, 13
sources; 2,255 plates carry vehicle controls.

- Median ring coverage across compound plates: **0.25**.
- Median column coverage: **0.083**, i.e. 2 of 24 columns.
- **89% of the 1,872 compound plates have coverage below 0.5** (Figure 4).
- 91% confine controls to two or fewer distinct columns.
- CRISPR plates are worse: median coverage 0.125 on a median of 8 control wells.
- The pattern holds across 11 of 13 independent sites, so it is a field-wide
  convention rather than one laboratory's practice.

Dedicated reference plates (DMSO-only, TARGET2) have full coverage, as expected.

## 6. What to do instead

Holding the control count fixed and varying only placement, on the measured
field (Figure 3):

| layout | controls | spurious activity |
|---|---|---|
| ring-stratified | 32 | 0.820 |
| random | 32 | 0.825 |
| checkerboard | 32 | 0.858 |
| JUMP, columns 2 and 23 | 32 | 0.938 |
| single column | 16 | 0.998 |
| outer ring | 76 | 1.081 |

Ring-stratified placement costs nothing — same wells, same reagent — and both
lowers bias and restores full coverage so that a later correction interpolates.
Note that outer-ring placement is worst *despite* using more than twice as many
control wells, which is the replication-does-not-fix-bias result made concrete.

## 7. Limitations

Stated plainly, because the argument of this paper is about not overclaiming.

- The artifact field is measured on fifteen control-only plates from three
  sources. The transfer result rests on 105 plate pairs, which is a reasonable
  n, but on three laboratories, which is not many laboratories.
- All three sources are JUMP participants following a shared Cell Painting
  protocol. Sites outside that consortium may differ.
- Control-only plates may not carry exactly the field of a compound plate.
  Compound plates cannot answer this, because their controls never occupy the
  interior — which is itself the paper's point.
- Cell Painting only. Whether the coverage criterion transfers to other
  modalities, and to nuisance factors beyond position such as reagent lot,
  operator and run day, is untested and is the next thing we intend to test.
- The measured field used as ground truth in Section 6 contains well-level
  noise. Noise is unbiased and the compared layouts at n=32 share it, so it
  cannot explain the ordering, but it inflates the floor.
- We have not shown that any published JUMP finding is wrong. We show that a
  widespread layout convention makes a class of correction invalid.

## 8. Reproducing

```
python3 research/scripts/01_build_fields.py        # measure the field
python3 research/scripts/02_layout_experiment.py   # layouts, correction, transfer
python3 research/scripts/03_audit_jump_layouts.py  # coverage across all of JUMP
python3 research/scripts/05_cross_source.py        # transfer across laboratories
python3 research/scripts/04_figures.py             # figures
```

Inputs are public: JUMP metadata from `jump-cellpainting/datasets`, profiles from
the Cell Painting Gallery on the AWS Registry of Open Data.

## 9. A note on method

The first version of this analysis reported variance inflation up to 34x. That
number came from building contrasts out of centred indicator columns, which
differences a *sum* over treatment wells against a *sum* over control wells and
so weighted a 32-well control 32 times too heavily. Brute-force ordinary least
squares disagreed with the closed form by nine orders of magnitude, which is how
the error surfaced. Contrasts are now defined as explicit difference-of-means
vectors in well space (`research/nullspace/contrasts.py`), and every closed-form
quantity in this paper is checked against a direct computation.
