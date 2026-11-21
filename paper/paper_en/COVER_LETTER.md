# Cover letter — *Sensors* (MDPI)

Draft. Replace the bracketed fields before sending. Keep it to one page; the
editor reads the first paragraph and the last.

---

Dear Editor,

Please consider the enclosed manuscript, **“Colour-channel temporal reflectance:
a camera-free gesture front end for a desk-level study companion”**, for
publication in *Sensors* as an Article.

**What the paper is about.** Desk-level study companions need to know when a hand
arrives, leaves, reaches or waves, and they need to do it without a camera if
they are to survive on a student's desk. We ask a narrower question than the
gesture-recognition literature usually asks: given a commodity four-channel RGBC
colour sensor, a fixed integration time and a 40 Hz sample rate, what does a
physically grounded decision layer actually deliver, and where does it stop
working? The sensor is treated as a four-band radiometer rather than a colour
camera; the reflection of a hand is modelled with a three-Gaussian skin
spectrum, propagated through the measured channel responsivities, and reduced to
a single windowed energy feature.

**What is new.** Three things, in our view:

1. a radiometric model that predicts the operating envelope of a colour sensor
   as a gesture front end — working distance, wrist tilt and ambient
   illuminance — instead of a classifier benchmark;
2. a full numerical emulator of the firmware signal chain (16-bit quantisation,
   shot and read noise, full-scale clipping, per-window gain normalisation), so
   every number in the paper can be reproduced from the released code;
3. a measured build that **falsifies the model's absolute scale by an order of
   magnitude** while leaving its structure intact, plus the re-derived
   thresholds that follow. We report the failure rather than tuning the
   constants until the two agree; the disagreement is the most transferable
   result in the paper, because anyone who ports a colour sensor to a new
   enclosure will hit it.

**Why *Sensors*.** The contribution sits at the junction of a physical
transduction model and an embedded implementation, which is the readership of
the Physical Sensors and Intelligent Sensors sections. The paper is deliberately
narrow and self-contained: 9 figures, 4 tables, one device, code and raw CSV
files released.

**Status.** The manuscript is original, has not been published elsewhere and is
not under consideration by another journal. All authors have read and approved
the submitted version. The authors declare no conflict of interest. The work
involved no human-subject research: the only person in the field of view was an
author operating the device, and no third-party data were collected.

Suggested reviewers are listed in the submission form; we have no objection to
the editor choosing others.

Yours sincerely,

Jie Zhang (corresponding author)
[affiliation]
[email]
on behalf of Haolong Tang and Jinzhe Li

---

## Notes for the submission form

- Section: *Physical Sensors* (alternatively *Intelligent Sensors*).
- Keywords: colour sensor; temporal reflectance; gesture recognition;
  camera-free sensing; edge inference; Lambertian model.
- Data availability: raw CSVs and the emulator are in the supplementary archive;
  point the editor at `data/` and `figs_gen/`.
- APC: [confirm current CHF figure with the journal office before submission].
