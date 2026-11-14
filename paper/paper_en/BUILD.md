# paper_en — build notes

English manuscript, 14 pages, A4, Times New Roman + STIX Two Math.
Everything quantitative comes from the emulator in `../figs_gen/`.

## Build

```
xelatex main.tex
bibtex  main
xelatex main.tex
xelatex main.tex
```

TeX Live is at `D:\texlive\2026\bin\windows\`.  The current `main.pdf` was built
with that sequence and reports 0 LaTeX warnings, 0 overfull boxes.

## Files

| file | content |
|---|---|
| `main.tex` | the manuscript (sections 1–8 + data availability) |
| `references.bib` | 26 entries; `unsrtnat`, numeric, DOIs on |
| `figs/*.png` | the eight figures, 7.1 in wide at 600 dpi |

## Where the numbers come from

`../figs_gen/sim_pipeline.py` implements the signal chain
`V = g(A + B (d_ref/d)^2 cos θ)(1 + m sin 2πft)`, clips at 16 bit, adds shot
(`κ√V`) and read noise, applies the firmware normalisation and runs the
two-threshold classifier.  `../figs_gen/gen_figs_en.py` draws every figure from
that module, so text, tables and figures cannot drift apart: if a parameter
changes, re-run `python gen_figs_en.py` (all eight) or
`python gen_figs_en.py confusion` (one) and rebuild.

`../figs_gen/results.txt` holds the fixed-seed numbers quoted in Sections 5–6.

## Before submission

1. Author list, affiliations, corresponding author, funding.
2. Journal template (this file uses a generic `article` layout).
3. Replace the emulator outputs with measured data if a measurement campaign is
   run; Sections 5–7 are written so that the swap does not change the argument.
