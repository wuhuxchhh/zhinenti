"""
sim_pipeline.py -- numerical emulator of the RGBC temporal-reflectance
gesture pipeline (signal model + noise + firmware normalisation + decision
rule + Monte-Carlo scoring).

Signal model (Eq. 4 of the manuscript), per frame and per channel c:

    V_c = I_r * [ A_c + B_c * cos(theta) * (d_ref / d)^2 ] * (1 + m sin 2*pi*f_m*t)
    V_c <- clip(V_c, 0, FS)
    V_c <- V_c + kappa*sqrt(V_c)*N(0,1) + sigma0*N(0,1)
    V_c <- round(V_c)

    A_c : ambient (hand-independent) term, counts at 300 lx
    B_c : reflected term at d = D_REF, theta = 0, 300 lx
    I_r : ambient scalar (lux / 300); a silicon photodiode is linear in
          irradiance until it saturates, so a bright window drives the clear
          channel into full scale and the decision collapses
    d   : hand distance.  The four classes are distance profiles, which is
          what the ToF channel and the operator actually produce.
    theta: wrist tilt; it only attenuates the reflected term by cos(theta).

Downstream (normalisation, TV, dual threshold, peak trend) is exactly the
algorithm implemented in the firmware, so every number reported in the
manuscript is an output of this file.
"""

import numpy as np

# ---------------------------------------------------------------- sensor ----
FS = 65535.0                                            # 16-bit full scale
A_REF = np.array([3573.0, 3599.0, 3084.0, 9000.0])      # counts at 300 lx
B_REF = np.array([3684.0, 2871.0, 2926.0, 8600.0])      # counts at 300 lx
LU_REF = 300.0
D_REF = 12.0            # cm, reference stand-off (hand spans the 2x13 deg FoV)
KAPPA = 0.26            # shot-noise gain (counts per sqrt(count))
SIGMA0 = 8.0            # read-noise floor (counts)

# ------------------------------------------------------------ thresholds ----
T_STATIC = 4000.0
T_FAST = 12000.0
DELTA = 800.0
TAU = 0.8               # s, double-click interval
FS_HZ = 40.0
NF = 12
C_NOMINAL = 15000.0     # firmware normalisation target

CLASSES = ["idle", "approach", "recede", "wave"]


# --------------------------------------------------------------- profiles ---
def distance_profile(cls, t, d0, rng, delay=0.0):
    """Hand distance d(t) in cm over one decision window.

    delay (fraction of the window) models a late onset: the operator starts
    the gesture after the window has already been opened.
    """
    n = t.size
    tau = np.clip(t - delay * t[-1], 0.0, None)      # gesture clock, held at 0
    span = max(tau[-1], 1e-9)
    if cls == "idle":
        return np.full(n, d0) + rng.normal(0.0, 0.05, n)
    if cls == "approach":
        return d0 * (1.55 - 0.55 * tau / span) + rng.normal(0.0, 0.15, n)
    if cls == "recede":
        return d0 * (1.00 + 0.55 * tau / span) + rng.normal(0.0, 0.15, n)
    if cls == "wave":
        amp = rng.uniform(0.28, 0.38)
        frq = rng.uniform(2.2, 2.8)
        ph = rng.uniform(0.0, 2 * np.pi)
        return d0 * (1.0 + amp * np.sin(2 * np.pi * frq * tau + ph)) \
            + rng.normal(0.0, 0.15, n)
    raise ValueError(cls)


def read_frames(cls, d0=12.0, theta=40.0, lux=300.0, rng=None, flicker=0.0,
                gain=1.0, sigma0=SIGMA0, skin=1.0, jitter_d=True):
    """One decision window -> (4, NF) integer counts.

    `skin` scales the reflected term trial-to-trial (melanin content, skin
    oiliness, sleeve or glove); `jitter_d` randomises the nominal stand-off by
    +-15 % to represent how different subjects hold the hand.
    """
    rng = np.random.default_rng() if rng is None else rng
    t = np.arange(NF) / FS_HZ
    if jitter_d:
        d0 = d0 * rng.uniform(0.85, 1.15)
    delay = rng.uniform(0.0, 0.35)
    d = np.maximum(distance_profile(cls, t, d0, rng, delay), 1.0)
    ir = (lux / LU_REF) * gain
    flux = (D_REF / d) ** 2 * np.cos(np.deg2rad(theta))
    V = ir * (A_REF[:, None] + skin * B_REF[:, None] * flux[None, :])
    if flicker > 0.0:
        V = V * (1.0 + flicker * np.sin(2 * np.pi * 100.0 * t
                                        + rng.uniform(0.0, 2 * np.pi)))
    V = np.clip(V, 0.0, FS)
    V = V + KAPPA * np.sqrt(np.maximum(V, 1.0)) * rng.standard_normal(V.shape)
    V = V + sigma0 * rng.standard_normal(V.shape)
    return np.round(V)


# ---------------------------------------------------------------- decision --
def tv_of(V):
    """Window energy: sum over frames and channels of |first difference|."""
    return float(np.abs(np.diff(V, axis=1)).sum())


def normalise(V):
    """Firmware gain normalisation: reference the window to a nominal clear level."""
    m = max(float(V[3].mean()), 1.0)
    return V * (C_NOMINAL / m)


def classify(V):
    """Dual threshold on TV, peak trend on the clear channel within the band."""
    V = normalise(V)
    tv = tv_of(V)
    if tv < T_STATIC:
        return "idle", tv
    if tv > T_FAST:
        return "wave", tv
    C = V[3]
    first, last = C[:3].sum(), C[-3:].sum()
    if last - first > DELTA:
        return "approach", tv
    if first - last > DELTA:
        return "recede", tv
    return "idle", tv


# ------------------------------------------------------------ Monte-Carlo ----
def confusion(d0=12.0, theta=40.0, lux=300.0, n_per_class=200, flicker=0.0,
              gain=1.0, seed=0):
    rng = np.random.default_rng(seed)
    cm = np.zeros((4, 4), dtype=int)
    for i, cls in enumerate(CLASSES):
        for _ in range(n_per_class):
            V = read_frames(cls, d0, theta, lux, rng, flicker=flicker,
                            gain=gain, skin=rng.uniform(0.70, 1.30))
            pred, _ = classify(V)
            cm[i, CLASSES.index(pred)] += 1
    return cm


def accuracy(lux=300.0, n_per_class=100, flicker=0.0, gain=1.0, seed=0, **kw):
    cm = confusion(lux=lux, n_per_class=n_per_class, flicker=flicker, gain=gain,
                   seed=seed, **kw)
    return 100.0 * np.trace(cm) / cm.sum()


def tv_samples(lux=300.0, n=200, seed=1):
    rng = np.random.default_rng(seed)
    return {c: np.array([tv_of(read_frames(c, lux=lux, rng=rng)) for _ in range(n)])
            for c in CLASSES}


# ---------------------------------------------------------------- geometry --
def distance_sweep(dist_cm, lux=300.0, n_per_class=100, seed=2):
    """Fixed gain, hand at d: the reflected term scales as (D_REF/d)^2."""
    return np.array([accuracy(d0=d, lux=lux, n_per_class=n_per_class, seed=seed)
                     for d in dist_cm])


def angle_sweep(theta_deg, lux=300.0, n_per_class=100, seed=3):
    """Fixed d0: the incident-angle factor cos(theta) attenuates the return."""
    return np.array([accuracy(lux=lux, n_per_class=n_per_class, theta=th,
                              seed=seed) for th in theta_deg])


def lux_sweep(lux, n_per_class=100, seed=4, **kw):
    return np.array([accuracy(lux=lx, n_per_class=n_per_class, seed=seed, **kw)
                     for lx in lux])


def snr_model(lux, rho_bar=0.215, dcos=0.45, fs=FS):
    """Relative modulation-to-noise ratio of the reflected term.

    Below saturation the noise is shot-limited, so SNR ~ sqrt(V): the reflected
    modulation grows faster than sqrt(V) as the light increases.  Above
    saturation the clear channel is pinned at full scale and the modulation is
    clipped away, so the usable signal collapses.
    """
    lux = np.atleast_1d(np.asarray(lux, dtype=float))
    v = (A_REF[3] + B_REF[3] * np.cos(np.deg2rad(40.0))) * lux / LU_REF
    shot = rho_bar * dcos * lux / np.sqrt(np.maximum(v, 1.0))
    head = (A_REF[3] + B_REF[3]) * lux / LU_REF
    room = 1.0 / (1.0 + (head / fs) ** 3)        # smooth roll-off at full scale
    return shot * room, shot, room
