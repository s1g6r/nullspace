# Nullspace

Verification infrastructure for automated science, starting in biology.

Generation of scientific claims is scaling with compute. Verification is not.
This repository holds the first research project on that gap: determining what a
plate-based experiment can and cannot establish, from its design, before it runs.

## What is here

```
PAPER.md                  the write-up
PRODUCT.md                product truth
research/nullspace/       the library
research/scripts/         the analyses, in order
research/results/         measured outputs and figures
research/notes/           decision log
site/                     the public page
```

## The library

```python
from nullspace.design import PlateDesign
from nullspace.identifiability import design_audit
from nullspace.contrasts import mean_contrast, positional_leakage, segregation_index
from nullspace.artifact import control_layout, spurious_activity, positional_coverage

d = PlateDesign.from_wells(wells, treatment="treatment", nuisance=("plate","row","col"))
design_audit(d, reference="DMSO")
# -> unidentifiable_dimensions, median_alias, max_alias, frac_unidentifiable, ...
```

Three quantities, all computable from layout metadata before a plate is run:

| | what it reports |
|---|---|
| **aliasing fraction** | share of a contrast lying inside the nuisance span; at 1 the comparison is unidentifiable by any estimator |
| **unidentifiable dimension** | how many independent contrasts the design cannot see at all |
| **positional coverage** | share of the positional range the controls occupy, which decides whether a later correction interpolates or extrapolates |

## Reproducing

```
pip install numpy pandas scipy scikit-learn pyarrow matplotlib
python3 research/scripts/01_build_fields.py
python3 research/scripts/02_layout_experiment.py
python3 research/scripts/03_audit_jump_layouts.py
python3 research/scripts/04_figures.py
```

Data is public: JUMP metadata from `jump-cellpainting/datasets`, profiles from
the Cell Painting Gallery on the AWS Registry of Open Data. Nothing here needs
credentials or a wet lab.

## Status

Early. There is no product, no pricing, no customers and no funding. The library
works and the measurements reproduce. See `PAPER.md` section 7 for limitations,
stated at length and on purpose.

## The site

Two pages, both built from `film/`:

- `site/index.html` is the home page: what Nullspace is for, the research
  areas and the latest work. Source in `film/home/src/`. The helix, robots and
  check are drawings of the idea, not results.
- `site/plate/index.html` is the first study. Source in `film/plate/src/`, and
  its numbers come from `research/scripts/06_film_data.py`.

To rebuild both: `cd film && npm install && npm run build`.

The page before it is still here as `site/index.src.html` with `site/scene.js`
and `tools/build.py`.
