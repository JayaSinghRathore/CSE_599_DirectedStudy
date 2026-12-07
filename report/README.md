# Report

`cse599-report.pdf` is the final report (ACM `sigconf`, acmart v2.19,
same as the Overleaf "ACM Conference Proceedings Primary Article
Template").

## Build on Overleaf

1. Open the ACM template on Overleaf and upload `main.tex`,
   `references.bib`, and the `tables/` and `figures/` folders.
2. Set `main.tex` as the main document and compile with pdfLaTeX.

## Build locally

```sh
cd report
pdflatex main && bibtex main && pdflatex main && pdflatex main
```

If your TeX installation does not have the Libertine fonts that acmart
uses, `main.tex` falls back to Times so it still builds. Overleaf has the
right fonts.

## Regenerate tables and figures

```sh
python3 -m analysis.analyze_asym_sweep mix/output/asym-sweep results/cse599
python3 report/make_tables.py results/cse599 report/tables
cp results/cse599/fig-*.pdf report/figures/
```
