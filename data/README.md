# Paper Lists

- [Paper index](papers.csv): entries from the [paper lists](../README.md#browse-papers), with section, keywords, title, venue, year, and paper link.
- [Method timeline](method_timeline.csv): the same entries ordered by year.
- [BibTeX](references.bib): standard citation metadata for the listed papers.
- [Constraint scenarios](constraint_scenarios.json): scenario labels and the representative papers shown in **Start here**. The optional `group` separates constraint structure from additional requirements.
  List picks in reading order within each role and state the guarantee and its conditions. An Applications listing needs an explicit `role` already supported by its reviewed tags.
  Set `review_complete` to `false` while a scenario has unresolved coverage.
- [Constraint tags](constraint_tags.json): reviewed matches by paper ID and Prediction or Generation role. `no_match` records papers with no supported match in the listed scenarios; `pending` and unlisted IDs lack evidence for a tag decision. These classifications do not remove papers from the full index.

A paper can appear in more than one section when it combines mechanisms or illustrates an application. These files contain public reference information only.

Section names follow the preprint. Taxonomy `code` values are stable web filter IDs, not displayed section numbers. Keep renamed headings in `previous_names` for old bookmarks and Markdown links. Use `section_aliases` when a filter ID changes.
