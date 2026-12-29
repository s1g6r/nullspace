# Decision log

Running record of what was decided and why, written as the work happened.
Entries that changed a conclusion are marked **load-bearing**.

## 2026-12-27

### Thesis selection
Three umbrella theses were scored: verification infrastructure for automated
science, preclinical-to-human translation fidelity, and experiments as
first-class computational objects. Verification won on competitive whitespace,
time to first result, and provability on public data. Translation has the higher
ceiling but is blocked on paired preclinical/clinical outcome data that is
largely unpublished. Experiment-as-object sits in a known adoption graveyard
(Autoprotocol, Antha) and next to two freshly funded YC companies.

Strategic note recorded at the time: running verification across other people's
loops is how the paired data for the translation thesis would be accumulated, so
thesis A is the route to thesis B rather than a substitute for it.

### Candidates killed early
Self-driving labs (capital-intensive, heavily funded), wet-lab-for-AI-labs
(Petrichor, already funded and already drawing "why this CRO over any other"
scepticism publicly), experiment design optimisation (Halmos), lab software
(Ordo, Scispot, Benchling), negative-results marketplace (supply-side cold start
on Petrichor's turf).

### **Load-bearing: the contrast definition was wrong, and the first headline was wrong**
The first analysis built contrasts from centred indicator matrices and reported
a median variance inflation of 34x for JUMP's layout, with 100% of contrasts
"severely aliased". That was an artifact of the encoding: differencing centred
indicators compares a sum over treatment wells with a sum over control wells, so
a 32-well control carried 32x its proper weight.

Caught by running brute-force OLS against the closed form; they disagreed by
nine orders of magnitude and the Monte Carlo variance ratio came back 1.07
against a predicted 33.94.

Rewritten as explicit difference-of-means vectors in well space. The honest
layout effect is 14-32%, not 34x. This is recorded rather than quietly fixed
because the first number was the more impressive one.

### **Load-bearing: the estimand was also wrong**
After fixing contrasts, bias was being summarised as |mean_i a(pos_i) − ā_C|,
averaging over treatment wells before taking the absolute value. That reports
only the plate-wide offset and cancels exactly the per-well variation that moves
individual compounds across a hit threshold. Replaced with per-well bias and a
profile-distance measure of spurious activity, which is what a screen actually
thresholds on.

### **Load-bearing: the transfer result reversed the argument**
The original pitch was "control placement is the problem". The measurements said
something stronger and different: the positional field does not transport
between batches at all (full-field r = 0.24 against a 0.5 break-even), so
reference-based correction is not merely imperfect, it is harmful. That makes
within-plate correction mandatory, which in turn makes control *coverage* the
governing design property. Coverage became the paper's contribution as a result
of the measurement, not before it.

### Choices made without the user, flagged for review
- Name: Nullspace. First pick "Tare" was dropped because TareBio is a YC S26
  company.
- The site states plainly that there is no product, no funding and no customers.
  This loses some polish and was chosen deliberately: a lab whose subject is
  overclaiming cannot overclaim on its own front page.
- No university logo wall, unlike comparable lab sites, because no affiliation
  has been established and implying one would be false.
- Figure 3 originally carried the title "at identical control count", which was
  untrue for two of six layouts (outer ring n=76, single column n=16). Control
  counts are now printed on every bar.

### Open and not yet answered
- Does the coverage criterion generalise beyond plate position to reagent lot,
  operator, instrument and run day?
- Do control-only plates carry the same field as compound plates? Not answerable
  from JUMP, because compound-plate controls never occupy the interior.
- n is small: 8 plates, 3 batches, one source for the field; 3 cross-batch
  pairs for the transfer result. The corpus audit is large (2,255 plates) but
  that is a layout audit, not a measurement.

### **Load-bearing: extending to three laboratories changed the strength of the claim**
The single-source study rested on three batch-level fields and three cross-batch
pairs, which was the paper's weakest point. Pulling seven more control-only
plates from source_5 and source_10 gave fifteen plates across three independent
laboratories and 105 plate pairs.

The result got stronger rather than weaker, which is the outcome that was not
guaranteed:

- 0 of 105 pairs reach the 0.5 break-even.
- 0 of 105 naive transfers reduce artifact.
- Same-laboratory field correlation 0.130; different-laboratory 0.023.
- Artifact magnitude is comparable at all three sites (0.96-1.11 robust SD),
  so the phenomenon is universal while its shape is plate-specific.

Also recorded: batch-averaged fields correlate 0.244 while single plates
correlate 0.130 within a source. Averaging raises apparent correlation by
suppressing well-level noise, not because more of the field is shared. The
paper states both numbers so the earlier one is not read as superseded data.

### Review findings acted on
An independent reviewer, briefed artifact-first and without the build
reasoning, found: a viewBox height shorter than the drawing height, clipping an
axis title on the page's first exhibit; chart type rendering at roughly 4.5 CSS
px on a phone; red used decoratively in five places against the project's own
rule that it means a limit or a failure; two mobile nav destinations dropped
with no replacement; body measure running to about 80 characters; and no
outbound link to the code anywhere on a page whose entire argument is "check
this yourself". All were real and all are fixed, except the last, which is
blocked on the repository not existing yet.

### The per-contrast label missed blind contrasts (2026-12-29)
`contrast_report` labelled a contrast "unidentifiable" only when its alias
fraction reached 0.999. That fraction measures how much of the contrast's
length survives the nuisance terms, which is not the same as whether it can be
estimated. A drug that sits only in the last column scored 0.53 and was called
"severely aliased" although no estimator can separate it from that column.

Now each contrast is checked for estimability first (`is_estimable`). Checked
against ordinary least squares on 3,087 contrasts from 400 random small plates:
no disagreements. The old label missed 813 of the 1,536 that cannot be
estimated. `unidentifiable_dimension` was already right, and no result in the
paper uses this label.
