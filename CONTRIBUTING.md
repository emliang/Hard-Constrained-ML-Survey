# Contributing

[Home](README.md) · [Docs Index](docs/index.md)

This repository is a reader guide and living literature index. Contributions should improve understanding, comparison, or navigation for readers of hard-constrained ML papers.

## Add or Correct a Paper

1. Provide an original paper or proceedings link, publication venue, and year.
2. Suggest the closest numbered subsection in [data/taxonomy.json](data/taxonomy.json) (mirrored in the [paper lists](README.md#browse-papers)). Classify by the constraint-handling mechanism described in the paper rather than its title alone.
3. Write a few distinguishing keywords, such as `CBF action filtering` or `feasible-coordinate transport`.
4. Briefly explain the placement. A hybrid paper can appear in several sections when different mechanisms are relevant.

General model foundations should be identified as `Background`. Low measured violations, solver convergence, and by-construction feasibility support different claims.

## Single Source of Truth

Edit `data/papers.csv` and `data/references.bib` directly, then run:

```sh
python3 scripts/sync_and_validate.py
```

This script regenerates `docs/papers/*.md` (using standard Markdown `[Title](url)` links in chronological order), `data/method_timeline.csv`, and `site/data/papers.json`, and checks `README.md` counts, internal links, and anchors.

Issues are welcome when a proposed classification needs discussion. Other useful contributions include clearer comparisons, formulas, minimal implementations, and corrections to publication metadata.
