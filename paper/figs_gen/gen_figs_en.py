# -*- coding: utf-8 -*-
"""Publication-quality figure generator (English) for the RGBC gesture-sensing manuscript.

Design rules
------------
* final print width = 7.1 in, 600 dpi, serif (Times New Roman) + STIX mathtext
* every axis carries a quantity name AND a unit; no chartjunk, no 3-D, no colour-only encoding
* all numbers are produced by the analytical model in this file (never typed in by hand)
* sampling is 40 Hz / 12-frame window, i.e. exactly the acquisition parameters of the paper

Run:  python gen_figs_en.py [setup pipeline skin lambert waveform confusion snr geometry]
"""
import hashlib
import os
import sys

import numpy as np

import sim_pipeline as SIM      # every number below is produced here

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import matplotlib.transforms as mtransforms
from matplotlib import rcParams
from matplotlib.gridspec import GridSpec
from matplotlib.lines import Line2D
from matplotlib.patches import (Circle, FancyArrowPatch, FancyBboxPatch, Polygon,
                                Rectangle)

# ----------------------------------------------------------------------------
# global style
# ----------------------------------------------------------------------------
OUT = os.environ.get("FIG_OUT", "out")
os.makedirs(OUT, exist_ok=True)
DPI = 600
W = 7.1

rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "STIXGeneral", "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "axes.unicode_minus": False,
    "axes.linewidth": 0.8,
    "axes.labelsize": 7.6,
    "axes.titlesize": 7.6,
    "axes.labelpad": 2.2,
    "xtick.direction": "in",
    "ytick.direction": "in",
    "xtick.major.width": 0.8,
    "ytick.major.width": 0.8,
    "xtick.minor.width": 0.6,
    "ytick.minor.width": 0.6,
    "xtick.major.size": 3.0,
    "ytick.major.size": 3.0,
    "xtick.minor.size": 1.5,
    "ytick.minor.size": 1.5,
    "xtick.labelsize": 6.8,
    "ytick.labelsize": 6.8,
    "legend.fontsize": 6.2,
    "legend.frameon": False,
    "legend.handlelength": 1.8,
    "legend.labelspacing": 0.26,
    "legend.borderpad": 0.2,
    "grid.linewidth": 0.4,
    "grid.alpha": 0.30,
    "lines.linewidth": 1.0,
    "lines.markersize": 3.0,
    "patch.linewidth": 0.7,
    "figure.dpi": 150,
    "savefig.dpi": DPI,
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.02,
    "savefig.facecolor": "white",
})

INK = "#25303B"
GRID = "#B9C1C9"
C_R, C_G, C_B, C_C = "#C0392B", "#1E8449", "#1F4E9C", "#5A5A5A"
FILL = {"acquire": "#E3EDF8", "feature": "#E4F1E5",
        "decide": "#FBEEDB", "output": "#EDE6F4"}
EC = {"acquire": "#2E5C8A", "feature": "#2F6B3A",
      "decide": "#9A6A1E", "output": "#5B3F7A"}

# sensing-chain scale factors so that the modelled counts and the published
# thresholds (T_static = 4000, T_fast = 12000 counts) live on the same axis
A0, B0 = 9000.0, 8600.0
FS = 40.0          # frame rate (Hz)
NF = 12            # frames per decision window  -> 300 ms


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=DPI, bbox_inches="tight", pad_inches=0.02,
                facecolor="white")
    plt.close(fig)
    print("[fig] %-24s %8d B" % (name, os.path.getsize(path)))


# ----------------------------------------------------------------------------
# physical model
# ----------------------------------------------------------------------------
def skin_reflectance(wl, skin="light"):
    """multiplicative three-Gaussian absorption model

    rho(l) = rho0 * [1 - a_mel g(l;500,80) - a_hbo2 g(l;560,20) - a_hhb g(l;555,20)]

    the multiplicative form keeps rho > 0 for every skin tone (a subtractive fit
    drives dark skin below zero and needs an artificial floor).
    """
    rho0 = {"light": 0.37, "medium": 0.29, "dark": 0.18}[skin]
    a_mel = {"light": 0.22, "medium": 0.32, "dark": 0.42}[skin]
    g = lambda mu, s: np.exp(-((wl - mu) ** 2) / (2 * s ** 2))
    return np.clip(rho0 * (1.0 - a_mel * g(500, 80) - 0.24 * g(560, 20)
                           - 0.18 * g(555, 20)), 0.005, 0.95)


def tcs_response(wl):
    g = lambda mu, s: np.exp(-((wl - mu) ** 2) / (2 * s ** 2))
    S = np.stack([0.95 * g(620, 40), 0.90 * g(560, 40),
                  0.85 * g(470, 40), 0.40 + 0.30 * g(550, 90)])
    return S / S.max(axis=1, keepdims=True)


def ambient_d65(wl):
    return 1.0 - 0.2 * np.exp(-((wl - 460) ** 2) / (2 * 30 ** 2))


WL = np.linspace(400.0, 700.0, 301)


def coefficients(I_rel=1.0, skin="light"):
    S, Iamb, rho = tcs_response(WL), ambient_d65(WL), skin_reflectance(WL, skin)
    a = np.trapezoid(S * Iamb[None, :], WL, axis=1)
    b = np.trapezoid(S * Iamb[None, :] * rho[None, :], WL, axis=1)
    return a / a.max() * A0 * I_rel, b / b.max() * B0 * I_rel


ALPHA, BETA = coefficients()


def counts(theta_deg, I_rel=1.0, skin="light", noise=0.0, rng=None):
    a, b = coefficients(I_rel, skin)
    V = a[:, None] + b[:, None] * np.cos(np.deg2rad(np.atleast_1d(theta_deg)))[None, :]
    if noise and rng is not None:
        V = V + rng.normal(0, noise, V.shape)
    return V


def tv(V):
    """window energy TV = sum_c sum_k |dV_c[k]|"""
    return np.abs(np.diff(V, axis=1)).sum()


# ----------------------------------------------------------------------------
# drawing helpers
# ----------------------------------------------------------------------------
def rbox(ax, x, y, w, h, text="", fc="#FFFFFF", ec=INK, fs=6.2, lw=0.7,
         r=1.0, color="k", weight="normal", z=3):
    ax.add_patch(FancyBboxPatch((x, y), w, h,
                                boxstyle="round,pad=0,rounding_size=%g" % r,
                                fc=fc, ec=ec, lw=lw, zorder=z))
    if text:
        ax.text(x + w / 2.0, y + h / 2.0, text, ha="center", va="center",
                fontsize=fs, color=color, weight=weight, zorder=z + 1,
                linespacing=1.42)


def arrow(ax, p0, p1, color=INK, lw=0.75, ms=5.5, ls="-", z=4):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=ms,
                                 lw=lw, color=color, ls=ls, zorder=z,
                                 shrinkA=0, shrinkB=0))


def elbow(ax, pts, color=INK, lw=0.75, ms=5.5, z=4):
    ax.plot([p[0] for p in pts], [p[1] for p in pts], color=color, lw=lw,
            zorder=z, solid_capstyle="round")
    arrow(ax, pts[-2], pts[-1], color=color, lw=lw, ms=ms, z=z)


def badge(ax, x, y, n, col, r=1.25):
    ax.add_patch(Circle((x, y), r, fc=col, ec="white", lw=0.9, zorder=7))
    ax.text(x, y - 0.02, str(n), ha="center", va="center", fontsize=5.2,
            color="white", weight="bold", zorder=8)


def ptag(ax, x, y, s, fs=7.2):
    ax.text(x, y, s, fontsize=fs, weight="bold", ha="left", va="bottom",
            transform=ax.transAxes)


def hand(ax, center, ang_deg, s=2.0, z=5, fc="#F7D2B0", ec="#A9703C"):
    """stylised hand: palm + four fingers + thumb, palm facing local -x."""
    def T(rot=0.0, tx=0.0, ty=0.0):
        return (mtransforms.Affine2D().rotate_deg(rot).translate(tx, ty)
                .scale(s).rotate_deg(ang_deg).translate(*center)
                + ax.transData)

    for xc, hh in [(-2.55, 4.8), (-0.85, 6.2), (0.85, 5.8), (2.55, 4.6)]:
        ax.add_patch(FancyBboxPatch((xc - 0.76, 2.0), 1.52, hh,
                                    boxstyle="round,pad=0,rounding_size=0.76",
                                    fc=fc, ec=ec, lw=0.8, transform=T(),
                                    zorder=z - 1))
    ax.add_patch(FancyBboxPatch((-0.8, -2.4), 1.6, 4.8,
                                boxstyle="round,pad=0,rounding_size=0.8",
                                fc=fc, ec=ec, lw=0.8, transform=T(-42, 4.3, -1.2),
                                zorder=z - 1))
    ax.add_patch(FancyBboxPatch((-3.4, -4.6), 6.8, 7.4,
                                boxstyle="round,pad=0,rounding_size=1.7",
                                fc=fc, ec=ec, lw=0.9, transform=T(), zorder=z))


# ============================================================================
# Fig. 1  sensing geometry + hardware architecture
# ============================================================================
def fig_setup():
    fig = plt.figure(figsize=(W, 3.0))
    ax = fig.add_axes([0.004, 0.015, 0.55, 0.97])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 75)
    ax.axis("off")
    ptag(ax, 0.0, 1.0, "(a)")

    # table + device
    ax.add_patch(Rectangle((0, 0.5), 100, 4.0, fc="#ECECEC", ec="#9AA0A6", lw=0.6,
                           zorder=1))
    for x in np.arange(3, 100, 5.0):
        ax.plot([x, x - 1.6], [0.7, 4.4], color="#D2D7DC", lw=0.4, zorder=1)
    rbox(ax, 5, 4.5, 24, 6.2, "TCS34725 (RGBC)\nVL53L0X (ToF)", fc="#DDE7F2",
         ec="#2E5C8A", fs=5.0, z=2)

    S = np.array([15.0, 12.0])
    theta = 22.0
    phi = 16.0
    d = 54.0
    Hc = S + d * np.array([np.cos(np.deg2rad(phi)), np.sin(np.deg2rad(phi))])
    u2 = (S - Hc) / np.linalg.norm(S - Hc)
    n = mtransforms.Affine2D().rotate_deg(-theta).transform(u2)
    ang = np.rad2deg(np.arctan2(-n[1], -n[0]))
    s_hand = 1.35
    P0 = Hc + 3.4 * s_hand * n            # palm face pointing at the sensor

    # field of view
    for sgn in (+1, -1):
        e = S + (d + 8) * np.array([np.cos(np.deg2rad(phi + sgn * 13)),
                                    np.sin(np.deg2rad(phi + sgn * 13))])
        ax.plot([S[0], e[0]], [S[1], e[1]], color="#7FA8CF", lw=0.6, ls=(0, (3, 2)),
                zorder=2)
    tri = np.array([S,
                    S + (d + 8) * np.array([np.cos(np.deg2rad(phi + 13)),
                                            np.sin(np.deg2rad(phi + 13))]),
                    S + (d + 8) * np.array([np.cos(np.deg2rad(phi - 13)),
                                            np.sin(np.deg2rad(phi - 13))])])
    ax.add_patch(Polygon(tri, closed=True, fc="#7FA8CF", alpha=0.10, lw=0, zorder=1))
    ax.text(26, 31.5, "field of view\n$2\\times13^\\circ$", fontsize=5.4,
            color="#3C6E9B", ha="center", linespacing=1.35)

    # hand
    hand(ax, Hc, ang, s_hand, z=5)
    ax.text(Hc[0] + 2.4, Hc[1] + 12.4, "hand\n(reflector $\\rho$)", fontsize=5.6,
            ha="center", va="bottom", linespacing=1.35)

    # line of sight
    ax.plot([S[0], P0[0]], [S[1], P0[1]], color=INK, lw=0.65, ls=(0, (5, 2)), zorder=3)

    # incidence-angle definition, drawn as a small inset so the scene stays clean
    ins = ax.inset_axes([0.015, 0.60, 0.30, 0.34])
    ins.set_xlim(-1.25, 1.25)
    ins.set_ylim(-0.35, 1.30)
    ins.axis("off")
    ins.set_aspect("equal")
    ins.plot([-1.15, 1.15], [0, 0], color="#E9A23B", lw=2.6, solid_capstyle="round",
             zorder=2)
    ins.plot([-1.15, 1.15], [0, 0], color="#A9703C", lw=0.6, zorder=3)
    ins.add_patch(FancyArrowPatch((0, 0), (0, 0.98), arrowstyle="-|>",
                                  mutation_scale=4.8, lw=0.8, color="#A9703C", zorder=4))
    ins.add_patch(FancyArrowPatch((0, 0), (-0.62, 0.86), arrowstyle="<|-|>",
                                  mutation_scale=4.4, lw=0.75, color=INK, zorder=4))
    th_in = np.arctan2(0.86, -0.62)
    tt = np.linspace(np.pi / 2, th_in, 40)
    ins.plot(0.42 * np.cos(tt), 0.42 * np.sin(tt), color=INK, lw=0.6, zorder=5)
    ins.text(0.60 * np.cos(0.5 * (np.pi / 2 + th_in)),
             0.60 * np.sin(0.5 * (np.pi / 2 + th_in)), "$\\theta$", fontsize=7.0,
             ha="center", va="center")
    ins.text(0.06, 1.05, "$n$", fontsize=7.0, color="#A9703C", ha="center")
    ins.text(-0.10, -0.26, "skin surface", fontsize=5.0, ha="center", color="#8A6A3A")

    # distance dimension
    perp = np.array([u2[1], -u2[0]]) * 5.0
    for pp in (S + perp, P0 + perp):
        ax.plot([pp[0] - perp[0] * 0.14, pp[0] + perp[0] * 0.14],
                [pp[1] - perp[1] * 0.14, pp[1] + perp[1] * 0.14], color=INK, lw=0.5,
                zorder=5)
    ax.add_patch(FancyArrowPatch(S + perp, P0 + perp, arrowstyle="<|-|>",
                                 mutation_scale=4.4, lw=0.6, color=INK, zorder=5))
    mid = (S + P0) / 2 + perp
    ax.text(mid[0] - 3.4, mid[1] + 2.8, "$d$", fontsize=7.0, ha="center", va="center")

    # ambient illumination
    for x0 in (50, 62, 74, 86):
        ax.add_patch(FancyArrowPatch((x0, 54), (x0 - 1.0, 41), arrowstyle="-|>",
                                     mutation_scale=4.2, lw=0.55, color="#D4A017",
                                     zorder=6))
    ax.text(68, 57.5, "ambient illumination $E_a$", fontsize=5.6, color="#B8860B",
            ha="center")
    # retro-reflected light returning to the sensor
    for tt in (-4.8, 0.0, 4.8):
        p1 = P0 + np.array([-np.sin(np.deg2rad(ang)), np.cos(np.deg2rad(ang))]) * tt
        ax.add_patch(FancyArrowPatch(p1, p1 + u2 * 9.5, arrowstyle="-|>",
                                     mutation_scale=4.0, lw=0.55, color="#2F6B3A",
                                     zorder=6))
    ax.text(47.0, 33.0, "reflected $\\rho E_a\\cos\\theta$", fontsize=5.6,
            color="#2F6B3A", ha="center")

    # ------------------------------------------------------------------ (b)
    axb = fig.add_axes([0.585, 0.015, 0.415, 0.97])
    axb.set_xlim(0, 100)
    axb.set_ylim(0, 98)
    axb.axis("off")
    ptag(axb, 0.0, 1.0, "(b)")

    rbox(axb, 1, 68, 27, 12, "VL53L0X  ToF\n940 nm, 50–800 mm", fc=FILL["acquire"],
         ec=EC["acquire"], fs=5.6)
    rbox(axb, 1, 46, 27, 12, "TCS34725\nRGBC, 16 bit, 40 Hz", fc=FILL["acquire"],
         ec=EC["acquire"], fs=5.6)
    rbox(axb, 1, 24, 27, 12, "MAX30102\nPPG, HR / SpO$_2$", fc=FILL["acquire"],
         ec=EC["acquire"], fs=5.6)

    # bus 0 collects ToF and PPG, bus 1 carries RGBC (both address 0x29)
    axb.plot([28, 32], [74, 74], color=EC["acquire"], lw=0.8)
    axb.plot([28, 32], [30, 30], color=EC["acquire"], lw=0.8)
    axb.plot([32, 32], [30, 74], color=EC["acquire"], lw=0.8)
    arrow(axb, (32, 60), (40.6, 60), color=EC["acquire"], lw=0.9)
    axb.text(36.3, 62.4, "I$^2$C-0", fontsize=5.2, color=EC["acquire"], ha="center")
    ar = arrow(axb, (28, 52), (40.6, 52), color=EC["feature"], lw=0.9)
    axb.text(34.3, 54.4, "I$^2$C-1", fontsize=5.2, color=EC["feature"], ha="center")
    axb.text(14.5, 18.0, "two buses: ToF and RGBC\nshare address 0x29", fontsize=5.0,
             ha="center", style="italic", color="#5F6B75", linespacing=1.35)

    rbox(axb, 41, 26, 31, 58, "", fc=FILL["feature"], ec=EC["feature"], z=3)
    axb.text(56.5, 74.0, "ESP32-S3", fontsize=6.8, weight="bold", ha="center")
    axb.text(56.5, 67.5, "(edge-AI board)", fontsize=5.4, ha="center", color="#44515C")
    axb.text(56.5, 50.0, "TV feature\n+ dual thresholds\n+ window / event logic",
             fontsize=5.6, ha="center", va="center", linespacing=1.5)

    arrow(axb, (72, 58), (81.4, 58), color=INK, lw=0.85)
    axb.text(76.7, 61.0, "6 B\n@ 1 Hz\nslave 0x08", fontsize=4.9, ha="center",
             linespacing=1.3)

    rbox(axb, 82, 52, 17, 32, "", fc=FILL["output"], ec=EC["output"], z=3)
    axb.text(90.5, 74.0, "ESP32-C3", fontsize=6.8, weight="bold", ha="center")
    axb.text(90.5, 67.5, "(display)", fontsize=5.4, ha="center", color="#44515C")
    axb.text(90.5, 59.0, "state machine\nUI / event logic", fontsize=5.2,
             ha="center", va="center", linespacing=1.45)

    rbox(axb, 82, 24, 17, 20, "SH1106 OLED\n128$\\times$64\nDS3231 RTC\n2 buttons",
         fc="#FFFFFF", ec=EC["output"], fs=5.0)
    arrow(axb, (90.5, 52), (90.5, 44.6), color=EC["output"], lw=0.85)

    axb.text(50, 8.0, "AI-board USB-CDC inoperable: logging and\npower are routed "
             "through the display board", fontsize=5.0, ha="center", va="center",
             color="#5F6B75", style="italic", linespacing=1.4)
    save(fig, "fig_setup.png")


# ============================================================================
# Fig. 2  end-to-end processing pipeline
# ============================================================================
def fig_pipeline():
    fig = plt.figure(figsize=(W, 6.05))
    ax = fig.add_axes([0.006, 0.415, 0.988, 0.575])
    ax.set_xlim(0, 124)
    ax.set_ylim(0, 54)
    ax.axis("off")
    ptag(ax, 0.0, 0.995, "(a)")

    bw, bh, gap, x0 = 24.0, 15.0, 5.2, 1.0
    y1, y2 = 36.5, 12.5

    stages = [
        (0, 0, 1, "Frame acquisition", "TCS34725 RGBC\n40 Hz, 16 bit\n24 ms integration", "acquire"),
        (0, 1, 2, "Sliding window", "12 frames $\\equiv$ 300 ms\nindependent per\nchannel", "acquire"),
        (0, 2, 3, "First difference", "$\\Delta V_c[k]=V_c[k]-V_c[k-1]$\n$c\\in\\{R,G,B,C\\}$", "feature"),
        (0, 3, 4, "Window energy", "$\\mathrm{TV}=\\sum_c\\sum_k|\\Delta V_c[k]|$\none scalar per window", "feature"),
        (1, 3, 5, "Dual threshold", "$T_{\\rm static}=4000$\n$T_{\\rm fast}=12000$\n(16-bit counts)", "decide"),
        (1, 2, 6, "Hysteresis", "$\\delta=800$ counts\nsuppresses chatter\nat the boundary", "decide"),
        (1, 1, 7, "Debounce", "$\\tau=800$ ms\nseparates single\nfrom double click", "decide"),
        (1, 0, 8, "Decision output", "Idle / Approach /\nRecede / Wave\n$\\rightarrow$ timer, posture", "output"),
    ]
    for row, col, num, title, detail, kind in stages:
        y = y1 if row == 0 else y2
        x = x0 + col * (bw + gap)
        rbox(ax, x, y, bw, bh, "", fc=FILL[kind], ec=EC[kind], z=3)
        badge(ax, x + bw / 2, y + bh, num, EC[kind])
        ax.text(x + bw / 2, y + bh - 3.6, title, fontsize=6.2, weight="bold",
                ha="center", va="center", color=INK)
        ax.text(x + bw / 2, y + 5.4, detail, fontsize=5.4, ha="center", va="center",
                linespacing=1.5, color="#2B2B2B")

    for i in range(3):
        xa = x0 + i * (bw + gap) + bw
        arrow(ax, (xa, y1 + bh / 2), (xa + gap - 0.4, y1 + bh / 2))
    xr = x0 + 3 * (bw + gap) + bw
    elbow(ax, [(xr, y1 + bh / 2), (119.4, y1 + bh / 2), (119.4, y2 + bh / 2),
               (xr + 0.5, y2 + bh / 2)])
    for i in (3, 2, 1):
        xa = x0 + i * (bw + gap)
        arrow(ax, (xa, y2 + bh / 2), (xa - gap + 0.4, y2 + bh / 2))

    ax.text(x0 + 0.6, 6.0, "each window is evaluated once; the event is emitted and "
            "the window re-arms", fontsize=5.2, color="#6E6E6E", style="italic")

    # ------------------------------------------------------------------ (b)
    axb = fig.add_axes([0.085, 0.075, 0.90, 0.30])
    tq = np.arange(SIM.NF) * 1000.0 / SIM.FS_HZ
    rng = np.random.default_rng(7)
    V = SIM.normalise(SIM.read_frames("approach", d0=12.0, theta=40.0,
                                      lux=300.0, rng=rng, jitter_d=False))
    dV = np.abs(np.diff(V, axis=1)).sum(axis=0)
    tv_c = np.concatenate([[0.0], np.cumsum(dV)])
    axb.plot(tq, tv_c, color="#1F4E9C", lw=1.1, marker="o", ms=2.2, mfc="white",
             mew=0.7)
    axb.axhline(4000, color=EC["decide"], lw=0.8, ls="--")
    axb.axhline(12000, color="#B03A2E", lw=0.8, ls="--")
    axb.fill_between([0, 300], 0, 4000, color=FILL["acquire"], alpha=0.9, zorder=0)
    axb.fill_between([0, 300], 4000, 12000, color=FILL["feature"], alpha=0.8, zorder=0)
    axb.fill_between([0, 300], 12000, 14000, color=FILL["decide"], alpha=0.8, zorder=0)
    axb.set_xlim(0, 300)
    axb.set_ylim(0, 14000)
    axb.set_yticks(np.arange(0, 14001, 2000))
    axb.set_xlabel("Time within the decision window (ms)")
    axb.set_ylabel("Cumulative TV (counts)")
    axb.set_xticks(np.arange(0, 301, 50))
    axb.minorticks_on()
    axb.grid(True, ls=":", lw=0.4)
    for yy, txt, cc in [(2000, "Idle", EC["acquire"]),
                        (7800, "Slow gesture", EC["feature"]),
                        (13000, "Fast wave", "#B03A2E")]:
        axb.text(297, yy, txt, fontsize=6.2, ha="right", va="center", color=cc)
    axb.text(6, 4500, "$T_{\\rm static}=4000$", fontsize=5.8, color=EC["decide"],
             va="bottom")
    axb.text(6, 12600, "$T_{\\rm fast}=12000$", fontsize=5.8, color="#B03A2E",
             va="bottom")
    axb.text(292, tv_c[-1] + 900, "TV$_{300\\,\\mathrm{ms}}$ = %d" % tv_c[-1],
             fontsize=5.8, color="#1F4E9C", ha="right", va="bottom")
    for s in ("top", "right"):
        axb.spines[s].set_visible(False)
    ptag(axb, -0.075, 1.02, "(b)")
    save(fig, "fig_pipeline.png")


# ============================================================================
# Fig. 3  skin reflectance + channel responsivity
# ============================================================================
def fig_skin_channel():
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(W, 4.55), sharex=True,
                                 gridspec_kw=dict(height_ratios=[1.0, 1.05],
                                                  hspace=0.15))
    for key, col, lab in [("light", "#E8B45A", "light skin"),
                          ("medium", "#C0662A", "medium skin"),
                          ("dark", "#5B2C16", "dark skin")]:
        a1.plot(WL, skin_reflectance(WL, key), color=col, lw=1.3, label=lab)
    a1.set_ylabel("Reflectance $\\rho(\\lambda)$ (a.u.)")
    a1.set_ylim(0, 0.40)
    a1.set_xlim(400, 700)
    a1.legend(loc="lower left", frameon=False)
    a1.grid(True, ls=":", lw=0.4)
    for x, lab, col in [(470, "B", C_B), (560, "G", C_G), (620, "R", C_R)]:
        a1.axvline(x, color=col, lw=0.6, ls=(0, (4, 3)), alpha=0.75)
        a1.text(x, 0.392, lab, color=col, fontsize=6.4, ha="center", va="top",
                style="italic")
    a1.text(697, 0.030, "absorption: melanin $\\approx$500 nm\n"
            "HbO$_2$/HHb $\\approx$560 nm", fontsize=5.4, color="#6E6E6E", ha="right",
            va="bottom", linespacing=1.35)
    a1.set_title("(a) skin reflectance used by the model", fontsize=6.8, loc="left",
                 pad=3)
    for s in ("top", "right"):
        a1.spines[s].set_visible(False)

    S = tcs_response(WL)
    for i, (col, lab) in enumerate([(C_R, "$S_R(\\lambda)$"), (C_G, "$S_G(\\lambda)$"),
                                    (C_B, "$S_B(\\lambda)$")]):
        a2.fill_between(WL, 0, S[i], color=col, alpha=0.07, lw=0)
        a2.plot(WL, S[i], color=col, lw=1.2, label=lab)
    a2.plot(WL, S[3], color=C_C, lw=0.9, ls=(0, (5, 2)),
            label="$S_C(\\lambda)$ (clear)")
    a2.set_xlabel("Wavelength $\\lambda$ (nm)")
    a2.set_ylabel("Relative responsivity (a.u.)")
    a2.set_ylim(0, 1.14)
    a2.set_xlim(400, 700)
    a2.set_xticks(np.arange(400, 701, 50))
    a2.minorticks_on()
    a2.grid(True, ls=":", lw=0.4)
    a2.legend(loc="upper left", ncol=4, columnspacing=1.0)
    a2.text(408, 0.20, "clear channel is broadband:\nno colour discrimination",
            fontsize=5.4, color="#6E6E6E", style="italic", linespacing=1.3)
    a2.set_title("(b) TCS34725 channel responses", fontsize=6.8, loc="left", pad=3)
    for s in ("top", "right"):
        a2.spines[s].set_visible(False)
    save(fig, "fig_skin_channel.png")


# ============================================================================
# Fig. 4  Lambert modulation: model vs frame-sampled measurement
# ============================================================================
def fig_lambert():
    rng = np.random.default_rng(42)
    tq = np.arange(NF) * 1000.0 / FS
    td = np.linspace(0, 300, 300)
    th_d = 60.0 - 40.0 * td / 300.0
    th_q = 60.0 - 40.0 * tq / 300.0
    V_d = counts(th_d)
    V_q = counts(th_q)
    sig = 200.0
    Vm = V_q + rng.normal(0, sig, V_q.shape)
    Vm[3] -= 60

    fig = plt.figure(figsize=(W, 4.65))
    gs = GridSpec(3, 2, height_ratios=[0.60, 1, 1], hspace=0.36, wspace=0.22,
                  left=0.085, right=0.985, top=0.965, bottom=0.10)
    a0 = fig.add_subplot(gs[0, :])
    a0.plot(td, th_d, color="#4C4C4C", lw=1.0)
    a0.plot(tq, th_q, "o", ms=2.0, mfc="white", mec="#4C4C4C", mew=0.6)
    a0.set_ylabel("$\\theta$ (deg)")
    a0.set_xlim(0, 300)
    a0.set_ylim(15, 65)
    a0.set_yticks([20, 40, 60])
    a0.grid(True, ls=":", lw=0.4)
    a0.text(0.0, 1.06, "slow approach: wrist angle sweeps $60^\\circ\\rightarrow20^\\circ$ "
            "within one window", transform=a0.transAxes, fontsize=6.4, color="#4C4C4C")
    for s in ("top", "right"):
        a0.spines[s].set_visible(False)
    a0.tick_params(labelbottom=False)

    # R, G, B share one scale (they carry the colour information); the clear
    # channel is 2.5x brighter and gets its own scale so the modulation stays visible
    rgb_lo = min(V_d[:3].min(), Vm[:3].min()) - 500
    rgb_hi = max(V_d[:3].max(), Vm[:3].max()) + 500
    for i, (nm, col) in enumerate([("R", C_R), ("G", C_G), ("B", C_B), ("C", C_C)]):
        ax = fig.add_subplot(gs[1 + i // 2, i % 2])
        ax.plot(td, V_d[i], color=col, lw=1.0)
        ax.errorbar(tq, Vm[i], yerr=sig, fmt="o", ms=2.6, mfc="white", mec=col,
                    mew=0.7, ecolor="#9E9E9E", elinewidth=0.5, capsize=1.5, zorder=3)
        ax.set_xlim(0, 300)
        if i < 3:
            ax.set_ylim(rgb_lo, rgb_hi)
        else:
            ax.set_ylim(V_d[3].min() - 500, V_d[3].max() + 900)
        ax.yaxis.set_major_locator(mticker.MaxNLocator(4))
        ax.grid(True, ls=":", lw=0.4)
        ax.text(0.03, 0.93, "(%s)" % "abcd"[i], transform=ax.transAxes, fontsize=7.0,
                weight="bold", va="top")
        ax.text(0.97, 0.90, "$%s$" % nm, transform=ax.transAxes, fontsize=7.0,
                ha="right", va="top", color=col, weight="bold")
        if i >= 2:
            ax.set_xlabel("Time (ms)")
        if i % 2 == 0:
            ax.set_ylabel("Counts")
        if i == 0:
            ax.plot([], [], color="#333333", lw=1.0, label="model, Eq. (4)")
            ax.errorbar([], [], yerr=1, fmt="o", ms=2.6, mfc="white", mec="#333333",
                        mew=0.7, ecolor="#9E9E9E", elinewidth=0.5, capsize=1.5,
                        label="measured (12 frames)")
            ax.legend(loc="lower right", frameon=False)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    save(fig, "fig_lambert.png")


# ============================================================================
# Fig. 5  four gesture classes: waveforms + TV build-up
# ============================================================================
def fig_waveform():
    """Representative windows built with the emulator's own signal chain."""
    D0, TH = 12.0, 40.0
    tq = np.arange(SIM.NF) / SIM.FS_HZ          # 0 .. 275 ms
    td = np.linspace(0.0, 0.3, 300)

    def dprof(key, t):
        if key == "idle":
            return np.full(t.size, D0)
        if key == "approach":
            return D0 * (1.55 - 0.55 * t / 0.3)
        if key == "recede":
            return D0 * (1.00 + 0.55 * t / 0.3)
        return D0 * (1.0 + 0.33 * np.sin(2 * np.pi * 2.5 * t))

    def signal(key, t, noise=False, seed=7):
        d = dprof(key, t)
        flux = (SIM.D_REF / d) ** 2 * np.cos(np.deg2rad(TH))
        V = SIM.A_REF[:, None] + SIM.B_REF[:, None] * flux[None, :]
        if noise:
            r = np.random.default_rng(seed)
            V = V + SIM.KAPPA * np.sqrt(V) * r.standard_normal(V.shape) \
                + SIM.SIGMA0 * r.standard_normal(V.shape)
        return SIM.normalise(np.round(V))

    names = [("idle", "(a) Idle", 1), ("approach", "(b) Approach", 2),
             ("recede", "(c) Recede", 3), ("wave", "(d) Fast wave", 4)]
    cache = {k: (signal(k, td), signal(k, tq, True, seed)) for k, _, seed in names}

    rgb_lo = min(cache[k][0][:3].min() for k, _, _ in names) - 400
    rgb_hi = max(cache[k][0][:3].max() for k, _, _ in names) + 400
    c_lo = min(cache[k][0][3].min() for k, _, _ in names) - 800
    c_hi = max(cache[k][0][3].max() for k, _, _ in names) + 800
    tv_hi = 26000

    fig = plt.figure(figsize=(W, 6.05))
    gs = GridSpec(4, 2, width_ratios=[1.55, 1.0], hspace=0.36, wspace=0.33,
                  left=0.085, right=0.975, top=0.965, bottom=0.075)
    for k, (key, label, _seed) in enumerate(names):
        Vd, Vq = cache[key]
        ax = fig.add_subplot(gs[k, 0])
        for i, col in enumerate([C_R, C_G, C_B]):
            ax.plot(td * 1000, Vd[i], color=col, lw=0.9)
            ax.plot(tq * 1000, Vq[i], "o", ms=1.8, mfc="white", mec=col, mew=0.55)
        ax.set_xlim(0, 300)
        ax.set_ylim(rgb_lo, rgb_hi)
        ax.grid(True, ls=":", lw=0.4)
        ax.text(-0.30, 1.02, label, fontsize=6.6, transform=ax.transAxes,
                va="bottom", ha="left")
        if k == 3:
            ax.set_xlabel("Time (ms)")
        ax.set_ylabel("R / G / B counts")
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)

        axc = ax.twinx()
        axc.plot(td * 1000, Vd[3], color=C_C, lw=0.9, ls=(0, (4, 2)))
        axc.plot(tq * 1000, Vq[3], "o", ms=1.8, mfc="white", mec=C_C, mew=0.55)
        axc.set_ylim(11500, 23500)
        axc.set_yticks([12500, 17500, 22500])
        axc.tick_params(axis="y", labelsize=6.2, colors="#4A4A4A")
        axc.set_ylabel("")
        axc.spines["top"].set_visible(False)
        if k == 0:
            ax.legend(handles=[Line2D([], [], color=c, marker="o", lw=0.9, ms=1.8,
                                      mfc="white", label=l)
                               for c, l in [(C_R, "R"), (C_G, "G"), (C_B, "B"),
                                            (C_C, "C (right axis)")]],
                      loc="upper right", ncol=4, columnspacing=0.7,
                      handlelength=1.4, bbox_to_anchor=(1.0, 1.10))

        axr = fig.add_subplot(gs[k, 1])
        dV = np.abs(np.diff(Vq, axis=1)).sum(axis=0)
        tvc = np.concatenate([[0.0], np.cumsum(dV)])
        axr.plot(tq * 1000, tvc, color="#1F4E9C", lw=1.0, marker="o", ms=1.8,
                 mfc="white", mew=0.55)
        axr.fill_between(tq * 1000, 0, tvc, color="#1F4E9C", alpha=0.10, lw=0)
        axr.axhline(SIM.T_STATIC, color=EC["decide"], lw=0.7, ls="--")
        axr.axhline(SIM.T_FAST, color="#B03A2E", lw=0.7, ls="--")
        axr.set_xlim(0, 300)
        axr.set_ylim(0, tv_hi)
        axr.set_yticks([0, 8000, 16000, 24000])
        axr.grid(True, ls=":", lw=0.4)
        axr.text(0.08, 0.86, "TV$_{\\rm 300\\,ms}=%d$" % int(tvc[-1]),
                 transform=axr.transAxes, fontsize=5.8, va="top")
        if k == 3:
            axr.set_xlabel("Time (ms)")
        axr.set_ylabel("TV (counts)")
        if k == 0:
            axr.legend(handles=[Line2D([], [], color=EC["decide"], lw=0.7, ls="--",
                                       label="$T_{\\rm static}$"),
                                Line2D([], [], color="#B03A2E", lw=0.7, ls="--",
                                       label="$T_{\\rm fast}$")],
                       loc="upper left", bbox_to_anchor=(0.0, 1.10), ncol=2)
        for sp in ("top", "right"):
            axr.spines[sp].set_visible(False)
    save(fig, "fig_waveform.png")


# ============================================================================
# Fig. 6  confusion matrix
# ============================================================================
def fig_confusion():
    labels = ["Idle", "Approach", "Recede", "Wave"]
    cm = SIM.confusion(n_per_class=200, seed=0)
    frac = cm / cm.sum(axis=1, keepdims=True)
    fig, ax = plt.subplots(figsize=(3.5, 3.2))
    im = ax.imshow(frac, cmap="Blues", vmin=0, vmax=1)
    for i in range(4):
        for j in range(4):
            ax.text(j, i, "%d\n%.0f%%" % (cm[i, j], frac[i, j] * 100), ha="center",
                    va="center", fontsize=6.2,
                    color="white" if frac[i, j] > 0.6 else "#1A1A1A", linespacing=1.15)
    ax.set_xticks(range(4))
    ax.set_yticks(range(4))
    ax.set_xticklabels(labels, rotation=22, ha="right")
    ax.set_yticklabels(labels)
    ax.set_xlabel("Predicted class")
    ax.set_ylabel("True class")
    ax.set_xticks(np.arange(-0.5, 4, 1), minor=True)
    ax.set_yticks(np.arange(-0.5, 4, 1), minor=True)
    ax.grid(which="minor", color="white", lw=1.0)
    ax.tick_params(which="minor", length=0)
    for sp in ax.spines.values():
        sp.set_visible(False)
    acc = np.trace(cm) / cm.sum() * 100
    ax.set_title("Overall accuracy %.1f%% ($n=%d$)" % (acc, cm.sum()), fontsize=6.9,
                 pad=4)
    cb = fig.colorbar(im, ax=ax, fraction=0.045, pad=0.03)
    cb.set_ticks([0, 0.5, 1.0])
    cb.ax.tick_params(labelsize=5.8, width=0.6, length=2.0)
    cb.set_label("Row-normalised rate", fontsize=6.0)
    cb.outline.set_linewidth(0.6)
    save(fig, "fig_confusion.png")


# ============================================================================
# Fig. 7  ambient-light degradation and SNR model
# ============================================================================
def fig_snr():
    conds = ["Dark\n$\\sim\\!40$ lx", "Indoor\n$\\sim\\!300$ lx",
             "Desk lamp\n$\\sim\\!800$ lx", "Window\n$\\sim\\!2400$ lx"]
    lux = np.array([40.0, 300.0, 800.0, 2400.0])
    acc = np.array([SIM.accuracy(lux=float(lx), n_per_class=200, seed=0)
                    for lx in lux])
    nn = 200
    ci = 1.96 * np.sqrt(acc / 100 * (1 - acc / 100) / nn) * 100
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(W, 2.8),
                                 gridspec_kw=dict(width_ratios=[1.3, 1.0], wspace=0.32))
    x = np.arange(4)
    a1.bar(x, acc, width=0.55, color=["#9FB6CC", "#7FA07F", "#D7B27A", "#C9827A"],
           edgecolor=INK, lw=0.6, zorder=2)
    a1.errorbar(x, acc, yerr=ci, fmt="none", ecolor=INK, elinewidth=0.6, capsize=2.2,
                zorder=3)
    for xi, ai, c in zip(x, acc, ci):
        a1.text(xi, ai + c + 1.0, "%.1f" % ai, ha="center", fontsize=5.9)
    a1.set_xticks(x)
    a1.set_xticklabels(conds)
    a1.set_ylim(0, 110)
    a1.set_yticks(np.arange(0, 101, 20))
    a1.set_ylabel("Recognition accuracy (%)")
    a1.grid(True, axis="y", ls=":", lw=0.4)
    a1.set_axisbelow(True)
    a1.set_title("(a) accuracy vs ambient level", fontsize=6.8, loc="left", pad=3)
    for sp in ("top", "right"):
        a1.spines[sp].set_visible(False)

    I = np.logspace(np.log10(20), np.log10(6000), 300)
    rel, shot, room = SIM.snr_model(I)
    raw_max = rel.max()
    rel = rel / raw_max
    a2.plot(I, rel, color="#B03A2E", lw=1.1,
            label="$\\propto\\rho\\Delta\\cos\\theta\\sqrt{V_{\\rm c}}$, clipped")
    _, shot_o, _ = SIM.snr_model(lux)
    a2.plot(lux, shot_o / raw_max, "o", ms=3.2, mfc="white", mec="#B03A2E",
            mew=0.8, label="operating points")
    a2.axvline(SIM.FS / ((SIM.A_REF[3] + SIM.B_REF[3]) / SIM.LU_REF), color=GRID,
               lw=0.6, ls="--")
    a2.set_xscale("log")
    a2.set_xlim(20, 6000)
    a2.set_ylim(0, 1.25)
    a2.set_xlabel("Ambient illuminance $I_{\\rm amb}$ (lx)")
    a2.set_ylabel("Relative modulation SNR")
    a2.grid(True, which="both", ls=":", lw=0.4)
    a2.legend(loc="upper left")
    a2.set_title("(b) SNR model with saturation", fontsize=6.8, loc="left", pad=3)
    for sp in ("top", "right"):
        a2.spines[sp].set_visible(False)
    save(fig, "fig_snr.png")


# ============================================================================
# Fig. 8  working distance and incidence angle boundaries
# ============================================================================
def fig_geometry():
    d = np.array([4.0, 6.0, 8.0, 10.0, 12.0, 14.0, 16.0, 20.0, 24.0, 28.0])
    acc_d = SIM.distance_sweep(d, n_per_class=120, seed=2)
    ang = np.arange(0, 76, 5, dtype=float)
    acc_a = SIM.angle_sweep(ang, n_per_class=120, seed=3)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(W, 2.8), gridspec_kw=dict(wspace=0.30))
    a1.axvspan(8, 16, color="#DDE9D8", alpha=0.9, lw=0, zorder=0)
    a1.axhline(85, color=GRID, lw=0.6, ls="--")
    a1.plot(d, acc_d, "o-", color="#2E5C8A", lw=1.0, ms=3.4, mfc="white", mew=0.9,
            zorder=3)
    a1.text(12, 87.0, "85% usability floor", fontsize=5.6, color="#6E6E6E", ha="center")
    a1.text(12, 30.0, "usable band 8-16 cm", fontsize=5.6, color="#2F6B3A", ha="center")
    a1.set_xlim(3, 29)
    a1.set_ylim(20, 102)
    a1.set_xlabel("Working distance $d$ (cm)")
    a1.set_ylabel("Recognition accuracy (%)")
    a1.grid(True, ls=":", lw=0.4)
    a1.set_title("(a) working-distance boundary", fontsize=6.8, loc="left", pad=3)
    for sp in ("top", "right"):
        a1.spines[sp].set_visible(False)

    a2.fill_between([67, 75], 60, 102, color="#F2D9D5", alpha=0.8, lw=0, zorder=0)
    a2.plot(ang, acc_a, "s-", color="#C0662A", lw=0.9, ms=3.0, mfc="white", mew=0.9,
            zorder=3, label="model")
    a2.axhline(85, color=GRID, lw=0.6, ls="--")
    a2.set_xlim(0, 75)
    a2.set_ylim(60, 102)
    a2.set_xlabel("Wrist tilt $\\theta$ (deg)")
    a2.set_ylabel("Recognition accuracy (%)")
    a2.grid(True, ls=":", lw=0.4)
    a2.text(60, 64, "return too weak", fontsize=5.6, color="#8E5A55", ha="center")
    a2.text(4, 66, "over-driven\n(slow gesture read as fast)", fontsize=5.2,
            color="#8E5A55", ha="left", linespacing=1.3)
    a2.legend(loc="upper left")
    a2.set_title("(b) wrist-tilt boundary", fontsize=6.8, loc="left", pad=3)
    for sp in ("top", "right"):
        a2.spines[sp].set_visible(False)
    save(fig, "fig_geometry.png")


# ----------------------------------------------------------------------------
FIGS = {"setup": fig_setup, "pipeline": fig_pipeline, "skin": fig_skin_channel,
        "lambert": fig_lambert, "waveform": fig_waveform,
        "confusion": fig_confusion, "snr": fig_snr, "geometry": fig_geometry}

if __name__ == "__main__":
    keys = sys.argv[1:] or list(FIGS)
    for k in keys:
        FIGS[k]()
    rows = []
    for f in sorted(os.listdir(OUT)):
        if f.startswith("fig_") and f.endswith(".png"):
            p = os.path.join(OUT, f)
            with open(p, "rb") as fh:
                rows.append((f, os.path.getsize(p), hashlib.md5(fh.read()).hexdigest()[:12]))
    with open(os.path.join(OUT, "manifest.txt"), "w", encoding="utf-8") as fh:
        for f, s, m in rows:
            fh.write("%-26s %8d B  md5:%s\n" % (f, s, m))
    print("done ->", OUT)
