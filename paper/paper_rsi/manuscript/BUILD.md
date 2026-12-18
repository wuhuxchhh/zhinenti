# paper_en — build notes

Three layouts are built from one body of text:

| output | layout | pages | engine |
|---|---|---|---|
| `main.pdf` | generic `article`, 11 pt A4, Times New Roman + STIX Two Math | 19 | XeLaTeX |
| `main_mdpi.pdf` | MDPI Sensors, official `mdpi.cls` (13 March 2026) | 20 | pdfLaTeX |
| `main_rsi.pdf` | AIP / Review of Scientific Instruments, `revtex4-2` + AIP substyle | 16 | pdfLaTeX |

`main.tex` is the source of truth.  `main_mdpi.tex` and `main_rsi.tex` are
**generated** from it by `build_mdpi.py` and `build_rsi.py` — edit `main.tex`,
re-run the builder, rebuild.  Never edit the generated files directly, they are
overwritten every time.

## Build

Article version (XeLaTeX, required by `fontspec`/`unicode-math`):

```
xelatex main.tex
bibtex  main
xelatex main.tex
xelatex main.tex
```

AIP / RSI version (pdfLaTeX).  The class is stock REVTeX 4.2 — the AIP substyle
ships with it as `aip4-2.rtx`, so nothing needs downloading:

```
python build_rsi.py                 # two-column, journal layout  -> main_rsi.pdf
python build_rsi.py --preprint      # one-column manuscript       -> main_rsi_pre.pdf
pdflatex main_rsi.tex               # (or main_rsi_pre.tex)
bibtex   main_rsi
pdflatex main_rsi.tex
pdflatex main_rsi.tex
```

Both RSI variants come from the same body.  In `preprint` mode REVTeX puts the
abstract on its own page, which is the AIP submission convention, not a bug.



MDPI version (pdfLaTeX, required by `mdpi.cls`):

```
python build_mdpi.py
pdflatex main_mdpi.tex
bibtex   main_mdpi
pdflatex main_mdpi.tex
pdflatex main_mdpi.tex
```

Both report 0 LaTeX warnings and 0 overfull boxes with TeX Live 2026 at
`D:\texlive\2026\bin\windows\`.  `bibtex` is mandatory: running only `pdflatex`
turns every citation into `[?]` until a `.bbl` exists.

`Definitions/` must sit next to `main_mdpi.tex` — the class addresses its own
assets as `Definitions/...`, not relative to the class file.

## Files

| file | content |
|---|---|
| `main.tex` | the manuscript (sections 1–8 + data availability) |
| `main_mdpi.tex` | generated MDPI shell + identical body |
| `build_mdpi.py` | slices the body out of `main.tex`, writes the MDPI shell |
| `Definitions/` | the official MDPI class bundle (see below) |
| `references.bib` | 26 entries; `mdpi.bst` with DOIs |
| `figs/*.png` | the nine figures + one photo, drawn at the print width (see below) |

## Where the MDPI class came from

`mdpi.cls` is the official one, dated **13 March 2026**, taken together with its
whole `Definitions/` bundle (`journalnames.tex`, `mdpi.bst`, `logo-mdpi.eps`,
`logo-orcid.pdf`, `logo-updates.eps`) from the public mirror
`github.com/EmpyreanHYR/Self-made-LaTeX-Template-for-MDPI`, which republishes the
unmodified MDPI package.

Why not directly: TeX Live 2026 does not ship `mdpi.cls`, and
`www.mdpi.com/authors/latex` answers scripted requests with HTTP 403, so the zip
cannot be fetched automatically.  Two older mirrors were tried first and
rejected: the 2019 class predates `\dataavailability` and the 2021 class expects
the companion `template.tex` scaffolding (paracol first page, history macros) and
will not compile on its own.

## Where the numbers come from

`../figs_gen/sim_pipeline.py` implements the signal chain
`V = g(A + B min(1,(d_fill/d)^2) cos θ)(1 + m sin 2πft)`, clips at 16 bit, adds
shot (`κ√V`) and read noise, applies the firmware normalisation and runs the
two-threshold classifier.  `../figs_gen/gen_figs_en.py` draws every figure from
that module, so text, tables and figures cannot drift apart: if a parameter
changes, re-run `python gen_figs_en.py` (all of them) or
`python gen_figs_en.py confusion` (one) and rebuild.

**Canvas = print size.** `W = 4.85` in (12.3 cm) in `gen_figs_en.py`, which is
the width of the MDPI text block, so the PNGs are included at scale 1.0 and the
type prints at the size it was drawn (labels 7.6 pt).  Changing `W` changes the
printed type size inversely: a 7.1 in canvas would shrink everything to 0.68×.
`FIG_FONT_K` (env var) still multiplies every font as a last resort, but the
layouts are tuned for K = 1 and will overflow if it is raised much.

`../figs_gen/results.txt` holds the fixed-seed numbers quoted in Sections 5–6.
Section 5.6 and Table 4 are measured data; the raw CSVs are in `data/`.

## Before submission

1. Author list, affiliations, corresponding author, funding, ORCID.  Names are in
   place (Tang, Zhang, Li, Tan); the single affiliation, the corresponding
   e-mail (jiezhang@cdut.edu.cn) and telephone (+86-18398169652) are filled in.
   ORCID iDs (the ORCID icon) are still placeholders.
2. Figure type is now drawn at print size (see above), so no re-render is needed
   unless `W` changes.  The remaining small text is inside the block diagram and
   the pipeline boxes; both have been re-laid-out once already and further gains
   would mean dropping detail from the boxes.
3. Cover letter and the "no human subjects" statement.
