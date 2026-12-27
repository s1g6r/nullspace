# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Primary: machine-learning and computational-biology teams running closed-loop or
active-learning experimental campaigns, where a model proposes experiments, a
lab executes them, and the results are fed back into the model. They are
technical, read statistics fluently, and are accountable for whether a campaign
converged on real biology.

Secondary: the research lead or scientific director who decides which of many
candidate hits receives the next tranche of experimental budget, and who carries
the cost when a program advances on a result that does not replicate.

Both arrive already suspicious that something in their pipeline is wrong, and
usually cannot say which part.

## Product Purpose

Automated science is scaling the production of scientific claims far faster than
the verification of them. Nullspace builds the verification side: infrastructure
that establishes what an experiment can and cannot support, before and after it
runs, so that an autonomous discovery loop converges on biology rather than on
its own apparatus.

Success is that a team can state, with evidence, which of their results their
experiment was actually capable of establishing.

## Positioning

The mechanism is identifiability analysis of experimental designs, computed from
design metadata alone and therefore available before any sample is consumed.

Where existing tools attempt to remove technical artifact after measurement,
Nullspace determines whether removal is possible at all, by measuring whether
the comparison of interest is separable from the nuisance structure of the
design. A comparison that lies inside the span of the design's nuisance factors
is not recoverable by any estimator, and saying so is a claim competitors in
batch correction cannot make, because their product assumes the opposite.

The adjacent claim, specific to control placement: whether a later correction
interpolates or extrapolates is fixed by where the control wells sit, which is a
design-time decision and is computable in advance.

## Operating Context

Plate-based biology, initially high-content imaging. Work arrives as plate maps,
layout files and instrument output, passes through per-plate normalisation and
batch correction, and leaves as hit lists and model training data. Campaigns run
across multiple batches, sites, operators and reagent lots, and those factors are
recorded inconsistently or not at all.

Teams outsource execution to CROs and cloud labs, so the people analysing the
data frequently did not design or run the plate.

## Capabilities and Constraints

Confirmed and built:

- Design-matrix construction from well tables, including plate, row, column,
  batch, source and a continuous edge/ring coordinate.
- Aliasing fraction for a treatment contrast against the nuisance subspace, with
  its variance-inflation reading, validated against brute-force OLS.
- Count of unidentifiable contrast dimensions, the null space the project is
  named for.
- Difference-of-means contrasts in well space, positional leakage, nuisance
  loading, deterministic structural bias, and a control-segregation index.
- Measurement of positional artifact from control-only plates, per-well bias,
  spurious activity, positional coverage, and correction schemes fitted on
  controls only.
- Vectorised per-plate auditing across thousands of plates.

Constraints: software only, no wet lab. The method needs design metadata, which
is often incomplete; where a nuisance factor was never recorded it cannot be
tested, and the honest output is that the question is unanswerable rather than a
reassuring number.

Undecided: pricing, packaging, and whether the first interface is a library, a
service, or both.

## Brand Commitments

Name: Nullspace. Chosen because the comparisons an experiment cannot support are
exactly those lying in the null space of its nuisance-orthogonalised design
matrix, so the name states the mechanism rather than decorating it.

Voice: precise, unembellished, willing to report that a question cannot be
answered. The product's credibility rests on not overclaiming, so the surface
must not either.

## Evidence on Hand

Real, generated in this project from public JUMP Cell Painting data and
reproducible from the scripts in `research/`:

- JUMP metadata, 2,526 plates and 1,151,809 wells, used to establish that DMSO
  controls occupy two plate columns across essentially every contributing source.
- Eight control-only plates, 4,655 shared features, used to measure positional
  artifact in wells that are biologically identical.
- Measured artifact magnitude: about 0.8 robust-SD of spurious phenotypic
  activity, 30% of features with more than 10% of variance explained by ring
  distance alone, median edge-to-interior shift 0.57 SD.
- Between-batch field correlation 0.24, below the 0.5 break-even, so transferred
  corrections provably increase artifact; measured increase 14-45%, and optimal
  shrinkage recovers only 1.5-6.4%.
- Control layouts at fixed control count change spurious activity by 14-32%.
- A linear ring correction fitted on JUMP's two control columns, which span 25%
  of the ring range, inflates spurious activity 2.8x by extrapolation.

Absent and not to be fabricated: customers, revenue, funding, partnerships,
team members, benchmarks against commercial tools, and any claim of regulatory
standing. There is no deployment and no user base.

## Product Principles

1. Report what the design can establish, never promise that artifact was removed.
2. Prefer a stated impossibility to a reassuring estimate.
3. Every claim on any surface must be reproducible from the code in this repo.
4. Design-time checks outrank post-hoc correction, because the measurements show
   correction cannot be transferred.
5. Say plainly when a factor was not recorded and the question is therefore open.

## Accessibility & Inclusion

No product-specific requirement established. Standard web accessibility applies.

<!-- Inference note: the user approved the thesis, the name and the paper-first
     research aim through a structured question round earlier in this session,
     then instructed that work continue without further questions. Users,
     operating context, voice and principles above are inferred from that brief
     and from the research actually performed here; they are not separately
     confirmed. Evidence on Hand is measured, not inferred. -->
