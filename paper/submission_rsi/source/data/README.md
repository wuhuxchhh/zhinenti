# Raw records behind Section 5.6 (Table 4)

One CSV per recording. Columns: `frame,t_ms,R,G,B,C,d_mm`, one row per frame,
36.7 Hz nominal (dt 27.2 ms; ToF frames 29 ms).

| File | What it is | Used for |
|---|---|---|
| `E0__alpha__*.csv` | empty field of view, dark room | ambient term 803 counts |
| `E1__step2__*.csv` | A4 card, 28 cm → 10 cm, 16 plateaus, 173 lx | distance law d^-0.49 |
| `E1b__small_target__*.csv` | 3 cm card, 30 cm → 6 cm | small-target law d^-1.85 |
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
