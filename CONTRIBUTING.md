# Contributing

[Home](README.md) · [Docs Index](docs/index.md)

This repository is a reader guide and living literature index. Contributions should improve understanding, comparison, or navigation for readers of hard-constrained ML papers.

## Add or Correct a Paper

1. Provide an original paper or proceedings link, publication venue, and year.
2. Suggest the closest numbered subsection in [data/taxonomy.json](data/taxonomy.json) (mirrored in the [paper lists](README.md#browse-papers)). Classify by the constraint-handling mechanism described in the paper rather than its title alone.
3. Write a few distinguishing keywords, such as `CBF action filtering` or `feasible-coordinate transport`.
4. Briefly explain the placement. A hybrid paper can appear in several sections when different mechanisms are relevant.

General model foundations should be identified as `Background`. Low measured violations, solver convergence, and by-construction feasibility support different claims.

## Single Source of Truth & Preprint Sync

Edit `data/papers.csv`, `data/references.bib`, or `data/site_meta.json` directly, then run:

```sh
python3 scripts/sync_and_validate.py
```

This script automatically regenerates `docs/papers/*.md` (using standard Markdown `[Title](url)` links in chronological order), `data/method_timeline.csv`, `site/data/papers.json`, and updates `README.md` counts, preprint status, and citation blocks. Pushing to `main` automatically rebuilds and deploys the portal via GitHub Actions.

To compare the companion repository against a local LaTeX preprint directory:

```sh
python3 scripts/check_preprint_sync.py
```

Issues are welcome when a proposed classification needs discussion. Other useful contributions include clearer comparisons, formulas, minimal implementations, and corrections to publication metadata.
