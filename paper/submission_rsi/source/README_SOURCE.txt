Source package for
  "Colour-channel temporal reflectance: a four-band RGBC radiometer and its
   operating envelope"
  Jie Zhang, Haolong Tang, Jinzhe Li
  College of Physics, Chengdu University of Technology, Chengdu, Sichuan 610059, China

Submitted to Review of Scientific Instruments (AIP Publishing).

----------------------------------------------------------------------
WHAT IS IN HERE
----------------------------------------------------------------------
main_rsi.tex        Manuscript source.  Class: REVTeX 4.2 with the AIP
                    substyle, both part of a standard TeX Live installation:
                        \documentclass[aip,rsi,reprint,...]{revtex4-2}
                    Nothing else has to be downloaded; aip4-2.rtx and
                    aipnum4-2.bst ship with revtex in TeX Live.

main_rsi.bbl        Pre-built bibliography (aipnum4-2).  Supplied so the
                    manuscript compiles without running BibTeX; delete it if
                    you prefer to rebuild from the .bib.

references.bib      All 27 references, with DOIs.

figs/               Ten figure files, all at 600 dpi or better at the printed
                    size:
                      fig_skin_channel.png   skin reflectance and channel
                                             responsivity (figure 1)
                      fig_pipeline.png       firmware signal chain (figure 2)
                      fig_confusion.png      confusion matrix of the emulator
                                             (figure 3)
                      fig_waveform.png       four representative windows
                                             (figure 4)
                      fig_tv.png             cumulative window energy
                                             (figure 5)
                      fig_geometry.png       operating envelope (figure 6)
                      fig_snr.png            illuminance behaviour and SNR
                                             (figure 7)
                      fig_lambert.png        geometric model in isolation
                                             (figure 8)
                      fig_setup.png          sensing geometry and block diagram
                                             (figure 9)
                      fig_device.jpg         photograph of the assembled unit
                                             (figure 10, 1800 px wide)

----------------------------------------------------------------------
HOW TO BUILD
----------------------------------------------------------------------
    pdflatex main_rsi
    bibtex   main_rsi      (optional if main_rsi.bbl is kept)
    pdflatex main_rsi
    pdflatex main_rsi

Expected result: 16 pages, US Letter, two-column, no warnings.
Two passes are needed because the cross-references and the citation
numbers are resolved on the second run; a single pass produces the same
page count but leaves ?? where the section and equation numbers go.

Switching to the single-column manuscript layout for review is a one-word
change in the document class: replace "reprint" with "preprint".

----------------------------------------------------------------------
DATA AND CODE
----------------------------------------------------------------------
data/               The raw recordings behind Section V F and Table IV,
                    as they came off the logger (columns frame, t_ms, R,
                    G, B, C, d_mm), with a README describing each file.
                    E0__alpha is the empty-field baseline; E1__step2 and
                    E1b__small_target are the distance plateaus at 173 lx;
                    CHECK__* are the spot checks (lamp step, waving, palm
                    at distance); L__idle_r1 is the idle reference.

The manuscript also states the availability of the software behind the
figures and the acquisition: the emulator (sim_pipeline.py), the figure
generator (gen_figs_en.py), the acquisition firmware (stream.ino), the
host logger (collect.py) and the tilt-sweep script (tilt.py).  Those are
not embedded in this archive; they are available from the corresponding
author on request, and the calibration recipe of Section V G is written
so that the constants can be re-derived without them.
