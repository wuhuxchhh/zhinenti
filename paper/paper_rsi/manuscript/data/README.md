# Raw records behind Section 5.6 (Table 4)

One CSV per recording. Columns: `frame,t_ms,R,G,B,C,d_mm`, one row per frame,
36.7 Hz nominal (dt 27.2 ms; ToF frames 29 ms).

| File | What it is | Used for |
|---|---|---|
| `E0__alpha__*.csv` | empty field of view, dark room | ambient term 803 counts |
| `E1__step2__*.csv` | A4 card, 173 lx, five positions 27.8, 22.4, 17.2, 12.1, 10.0 cm | distance law: net counts 4080, 4731, 5649, 6733, 7491 over the dark-room α = 803; log–log exponent 0.59 (R² = 0.995) |
| `E1b__small_target__*.csv` | 3 cm card, same lamp, 12.2, 8.7, 5.9 cm | small-target law: net counts 211, 316, 838 (×3.97); log–log exponent 1.91 (R² = 0.96) |
| `CHECK__lampstep__*.csv` | lamp switched on at t≈6.5 s | ambient term 1390 counts |
| `CHECK__hand10_lamp__*.csv` | hand at 19 cm, lamp on | +80 counts from a hand |
| `L__idle_r1__*.csv` | hand away, 20 s | TV p50 = 85 |
| `CHECK__wave6_lamp__*.csv` | fast waving at 6 cm, lamp on | TV p50 = 415, max 1312 |
| `CHECK__closewave__*.csv` | fast waving at ~10 cm, dark | TV p50 = 337, max 1055 |

`d_mm` is the VL53L0X range; 0 means the sensor timed out or the target was
beyond 1200 mm. The colour sensor and the ToF sit behind apertures ~5 cm apart, so
`d_mm` is a proxy for stand-off, not a calibration of it.

Window energy is recomputed offline with the firmware rule,
`TV = sum_k sum_c |V_c[k] - V_c[k-1]|` over 12 frames.

**Not used for the 173 lx results.** An earlier 16-position sweep at ≈37 lx
(`hw/data/e1_raw.csv`, 11.6 → 42 cm, with `hw/data/e1_fit.txt`: α = 1115,
β = 604 counts at 12 cm) is a separate low-light capture.  The d^-0.49
large-target exponent quoted in earlier drafts belongs to that 37 lx sweep only;
it is not the 173 lx E1 series above and is not mixed with it.  The small card
was stepped 12.2 → 5.9 cm, not 30 → 6 cm.
