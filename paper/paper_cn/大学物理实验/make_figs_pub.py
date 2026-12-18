# -*- coding: utf-8 -*-
"""《物理实验》投稿版插图（单栏 3.15 in / 8.0 cm，正文 7 pt）。

图 1 距离特性（双对数拟合）  图 2 帧间隔
图 3 数据通路               图 4 阈值图
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

INK, MUT = "#1F2328", "#5B6470"
BLUE, GREEN, PURP, RED, NAVY = "#3A6EA5", "#3E7A57", "#6B4E8C", "#A03B2A", "#274C77"
FILL = {"b": "#EDF3FA", "g": "#EDF6EF", "p": "#F4EFF8"}

plt.rcParams.update({
    "font.family": ["Times New Roman", "SimSun"],
    "axes.unicode_minus": False,
    "font.size": 7,
    "xtick.labelsize": 7,
    "ytick.labelsize": 7,
    "axes.labelsize": 7.4,
    "axes.linewidth": 0.7,
    "xtick.major.width": 0.7,
    "ytick.major.width": 0.7,
    "xtick.direction": "in",
    "ytick.direction": "in",
})


def save(fig, name):
    fig.savefig(f"figs/{name}", dpi=600, bbox_inches="tight",
                facecolor="white", pad_inches=0.02)
    plt.close(fig)


# ------------------------------------------------------------- 图 1 距离特性
def fig_distance():
    d_a4 = np.array([27.8, 22.4, 17.2, 12.1, 10.0])
    y_a4 = np.array([4080.0, 4731.0, 5649.0, 6733.0, 7491.0])
    d_c3 = np.array([12.2, 8.7, 5.9])
    y_c3 = np.array([211.0, 316.0, 838.0])

    fig, ax = plt.subplots(figsize=(3.15, 2.35))
    ax.set_xscale("log")
    ax.set_yscale("log")

    for d, y, col, mk, lab, pos in ((d_a4, y_a4, BLUE, "o", "A4 纸（满视场）", (15.0, 7600)),
                                     (d_c3, y_c3, RED, "s", "3 cm 卡片（点目标）", (10.1, 430))):
        k, b = np.polyfit(np.log10(d), np.log10(y), 1)
        slope = -k
        # 拟合线只画在实测区间附近，不外推到没有数据的距离。
        xs = np.linspace(d.min() * 0.95, d.max() * 1.05, 200)
        ax.plot(xs, 10 ** (k * np.log10(xs) + b), "-", color=col, lw=0.9,
                zorder=2, label=lab)
        ax.plot(d, y, mk, ms=4.0, mfc="white", mec=col, mew=1.1, zorder=4)
        ax.text(pos[0], pos[1], f"$d^{{-{slope:.2f}}}$", color=col, fontsize=7,
                ha="center", va="center",
                bbox=dict(fc="white", ec="none", pad=0.4))

    ax.set_xlim(5.2, 34)
    ax.set_ylim(1.5e2, 1.0e4)
    ax.set_xlabel("距离 d / cm")
    ax.set_ylabel("C 通道净计数（已减暗场）")
    ax.set_xticks([6, 8, 10, 12, 17, 22, 28])
    ax.set_xticklabels(["6", "8", "10", "12", "17", "22", "28"])
    ax.set_yticks([200, 500, 1000, 2000, 4000, 8000])
    ax.set_yticklabels(["200", "500", "1000", "2000", "4000", "8000"])
    ax.minorticks_off()
    ax.grid(True, which="major", ls=(0, (2, 3)), lw=0.35, color="#DDE2E8", zorder=0)
    ax.legend(loc="center left", bbox_to_anchor=(0.02, 0.53), frameon=False,
              fontsize=5.8, handlelength=1.5, borderaxespad=0.2)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    save(fig, "pub_distance.png")


# ------------------------------------------------------------- 图 2 帧间隔
def fig_timing():
    x = np.arange(64)
    phi = np.array([29.0 if i % 8 == 4 else 27.0 for i in range(64)])
    fig, ax = plt.subplots(figsize=(3.15, 2.05))
    ax.vlines(x, 26.4, phi, color="#C8D2DD", lw=0.55, zorder=1)
    d27, d29 = phi == 27.0, phi == 29.0
    ax.plot(x[d27], phi[d27], "o", ms=2.6, color=BLUE, zorder=3)
    ax.plot(x[d29], phi[d29], "o", ms=3.4, color=RED, zorder=4)
    ax.axhline(25.0, color="#7A828C", lw=0.7, ls=(0, (4, 2.5)), zorder=0)
    ax.text(63.5, 25.12, "标称 25 ms", ha="right", va="bottom", fontsize=6.4, color=MUT)
    ax.annotate("ToF 测距帧（每 8 帧）", xy=(4.2, 29.0), xytext=(10.5, 29.28),
                fontsize=6.6, color=RED, va="center",
                arrowprops=dict(arrowstyle="-", color=RED, lw=0.55,
                                shrinkA=1, shrinkB=1))
    ax.annotate("", xy=(7.6, 27.0), xytext=(7.6, 28.62),
                arrowprops=dict(arrowstyle="<->", color=GREEN, lw=0.55,
                                mutation_scale=5))
    ax.text(8.3, 27.8, "8 帧", fontsize=6.3, color=GREEN, va="center")
    ax.set_xlim(-2, 64)
    ax.set_ylim(24.6, 29.9)
    ax.set_yticks([25, 27, 29])
    ax.set_ylabel("帧间隔 / ms")
    ax.set_xlabel("帧序号")
    ax.set_xticks([0, 20, 40, 60])
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    save(fig, "pub_timing.png")


# ------------------------------------------------------------- 图 3 系统框图
def box(ax, x, y, w, h, title, sub, col, fill, ts=7.2, ss=6.3, tp=0.67, sp=0.26):
    ax.add_patch(FancyBboxPatch((x, y), w, h,
                                boxstyle="round,pad=0.015,rounding_size=0.10",
                                fc=fill, ec=col, lw=0.8, zorder=3))
    if sub:
        ax.text(x + w / 2, y + h * tp, title, ha="center", va="center",
                fontsize=ts, fontweight="bold", color=INK, zorder=4)
        ax.text(x + w / 2, y + h * sp, sub, ha="center", va="center",
                fontsize=ss, color=MUT, zorder=4)
    else:
        ax.text(x + w / 2, y + h * 0.5, title, ha="center", va="center",
                fontsize=ts, fontweight="bold", color=INK, zorder=4)


def arrow(ax, p1, p2, col, ls="-"):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle="-|>", mutation_scale=5,
                                 lw=0.7, color=col, linestyle=ls,
                                 shrinkA=1, shrinkB=1, zorder=5))


def fig_system():
    fig, ax = plt.subplots(figsize=(3.15, 2.25))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7.32)
    ax.axis("off")

    ax.text(0.10, 7.02, "传感器（两条 I²C 总线）", fontsize=6.5, color=MUT, ha="left")
    for name, sub, y in (("TCS34725", "RGBC，0x29", 5.78),
                         ("VL53L0X", "ToF，0x29", 4.725),
                         ("MAX30102", "PPG 心率上下文", 3.67)):
        box(ax, 0.10, y, 3.30, 0.95, name, sub, BLUE, FILL["b"])
        arrow(ax, (3.42, y + 0.475), (4.35, y + 0.475), BLUE)
    ax.text(3.88, 6.575, "I²C-1", fontsize=6.0, color=BLUE, ha="center")
    ax.text(3.88, 5.520, "I²C-0", fontsize=6.0, color=BLUE, ha="center")
    ax.text(3.88, 4.465, "I²C-0", fontsize=6.0, color=BLUE, ha="center")

    ax.add_patch(FancyBboxPatch((4.35, 3.78), 5.45, 2.95,
                                boxstyle="round,pad=0.015,rounding_size=0.14",
                                fc=FILL["g"], ec=GREEN, lw=0.9, zorder=3))
    ax.text(7.07, 6.37, "ESP32-S3", ha="center", va="center", fontsize=8.0,
            fontweight="bold", color=INK, zorder=4)
    ax.text(7.07, 5.98, "采集与判决", ha="center", va="center", fontsize=6.6,
            color=MUT, zorder=4)
    for i, t in enumerate(("12 帧滑窗", "窗口能量 TV → 三档判决")):
        ax.text(7.07, 5.56 - i * 0.40, t, ha="center", va="center",
                fontsize=6.8, color=INK, zorder=4)
    ax.text(7.07, 4.74, "Ts=300，Tf=1200", ha="center", va="center",
            fontsize=6.4, color=RED, zorder=4)
    ax.text(7.07, 4.31, "方向：C 通道首末差", ha="center", va="center",
            fontsize=6.2, color=MUT, zorder=4)

    # S3 → C3：两板之间只有一条 6 字节、1 Hz 的串口链路（与正文一致）
    ax.plot([6.50, 6.50], [3.78, 3.26], color=MUT, lw=0.7, ls=(0, (3, 2)), zorder=5)
    ax.plot([6.50, 2.78], [3.26, 3.26], color=MUT, lw=0.7, ls=(0, (3, 2)), zorder=5)
    arrow(ax, (2.78, 3.26), (2.78, 2.96), MUT, ls=(0, (3, 2)))
    ax.text(4.90, 3.53, "6 字节串口，1 Hz", ha="center", va="center",
            fontsize=5.8, color=INK, zorder=6)

    box(ax, 0.10, 1.96, 3.30, 1.00, "ESP32-C3", "显示、计时、交互", PURP, FILL["p"])
    box(ax, 4.35, 1.96, 5.45, 1.00, "SH1106 OLED", "128×64", PURP, FILL["p"])
    # DS3231 只负责断电走时（I²C 接 C3，不接按键）；OLED 由 C3 单独驱动。
    box(ax, 0.10, 0.56, 3.30, 1.00, "DS3231 RTC", "断电走时", PURP, FILL["p"])
    arrow(ax, (3.42, 2.46), (4.35, 2.46), PURP)
    arrow(ax, (1.75, 1.96), (1.75, 1.56), PURP)
    ax.text(2.00, 1.76, "I²C", fontsize=5.7, color=PURP, ha="left", va="center")
    ax.text(7.07, 1.06, "整机对外只有一个 USB-CDC 端口", ha="center",
            va="center", fontsize=6.0, color=MUT)
    save(fig, "pub_system.png")




# ------------------------------------------------------------- 图 5 装置示意
def fig_device():
    from matplotlib.patches import Rectangle, Circle
    fig, ax = plt.subplots(figsize=(3.15, 2.35))
    ax.set_xlim(-2.6, 11.0)
    ax.set_ylim(0, 6.7)
    ax.axis("off")

    body = FancyBboxPatch((2.15, 1.15), 4.65, 4.85, boxstyle="round,pad=0,rounding_size=0.32",
                          fc="#F7F8FA", ec=BLUE, lw=1.0, zorder=1)
    ax.add_patch(body)
    ax.text(4.48, 5.72, "双层主板（S3 + C3）", ha="center", va="center",
            fontsize=5.0, color=MUT, zorder=3)

    # OLED screen
    ax.add_patch(Rectangle((2.60, 3.10), 2.05, 1.50, fc="#1F2328", ec="#101418", lw=0.8, zorder=2))
    ax.text(3.62, 4.12, "24:00", ha="center", va="center", fontsize=9.2, color="#7FE5E8",
            fontweight="bold", zorder=3)
    ax.add_patch(Rectangle((2.85, 3.33), 1.55, 0.11, fc="#3C8F95", ec="none", zorder=3))
    ax.add_patch(Rectangle((2.85, 3.52), 0.80, 0.11, fc="#2C6E73", ec="none", zorder=3))
    ax.annotate("OLED 128×64", xy=(2.60, 3.90), xytext=(-2.15, 4.55), fontsize=6.4, color=INK,
                ha="left", va="center", arrowprops=dict(arrowstyle="-", lw=0.45, color=MUT))

    # colour sensor and ToF
    ax.add_patch(FancyBboxPatch((4.72, 4.62), 0.62, 0.62, boxstyle="round,pad=0,rounding_size=0.08",
                                fc="#DCEBFA", ec=BLUE, lw=0.8, zorder=3))
    ax.add_patch(Circle((5.03, 4.93), 0.16, fc="white", ec=BLUE, lw=0.7, zorder=4))
    ax.add_patch(Circle((5.03, 4.93), 0.055, fc=BLUE, ec="none", zorder=5))
    ax.annotate("TCS34725\n颜色传感器", xy=(5.36, 4.93), xytext=(7.35, 5.05), fontsize=6.3, color=INK,
                ha="left", va="center", arrowprops=dict(arrowstyle="-", lw=0.45, color=MUT))

    ax.add_patch(Circle((3.50, 4.93), 0.28, fc="white", ec=GREEN, lw=0.8, zorder=3))
    ax.add_patch(Circle((3.50, 4.93), 0.15, fc="#DFEFE4", ec=GREEN, lw=0.6, zorder=4))
    ax.add_patch(Circle((3.50, 4.93), 0.065, fc=GREEN, ec="none", zorder=5))
    ax.annotate("VL53L0X\n测距窗口", xy=(3.22, 4.93), xytext=(-2.15, 5.55), fontsize=6.3, color=INK,
                ha="left", va="center", arrowprops=dict(arrowstyle="-", lw=0.45, color=MUT))

    # buttons
    for bx in (5.62, 6.12):
        ax.add_patch(Circle((bx, 3.45), 0.18, fc="#E9EDF2", ec="#5B6470", lw=0.7, zorder=4))
    ax.annotate("按键 ×2", xy=(6.30, 3.45), xytext=(7.35, 3.45), fontsize=6.3, color=INK,
                ha="left", va="center", arrowprops=dict(arrowstyle="-", lw=0.45, color=MUT))

    # buzzer
    ax.add_patch(Circle((5.85, 2.28), 0.30, fc="#E8F0E7", ec=GREEN, lw=0.8, zorder=3))
    ax.add_patch(Circle((5.85, 2.28), 0.065, fc=GREEN, ec="none", zorder=4))
    ax.annotate("蜂鸣器", xy=(6.15, 2.28), xytext=(7.35, 2.28), fontsize=6.3, color=INK,
                ha="left", va="center", arrowprops=dict(arrowstyle="-", lw=0.45, color=MUT))

    # USB-CDC
    ax.add_patch(FancyBboxPatch((3.88, 0.82), 1.20, 0.33, boxstyle="round,pad=0,rounding_size=0.08",
                                fc="#ECEFF3", ec=MUT, lw=0.7, zorder=3))
    ax.text(4.48, 0.36, "USB-CDC（供电 / 日志）", ha="center", va="center", fontsize=6.0, color=INK)

    save(fig, "pub_device.png")


# ------------------------------------------------------------- 图 4 阈值图
def fig_threshold():
    from matplotlib.lines import Line2D
    fig, ax = plt.subplots(figsize=(3.15, 2.16))
    ax.set_yscale("log")
    ax.set_ylim(55, 3.2e4)
    ax.set_xlim(-0.55, 3.55)
    # 阈值以下区域不再标注为“空闲”，因缓慢靠近/离开（68）也落在 300 以下
    ax.set_xticks([0, 1, 2, 3])
    ax.set_xticklabels(["空闲\n（手离开）", "缓慢\n靠近/离开", "快挥 6 cm\n（灯下）",
                        "快挥 6 cm\n（暗室）"], linespacing=1.05)
    ax.set_ylabel("窗口能量 TV / counts")
    ax.tick_params(axis="x", length=0, pad=3)
    # 红色虚线：原固件阈值；绿色实线：按实测分布重推的阈值（表 4 的两处空隙）
    for y, txt in ((12000, "原固件 12000"), (4000, "原固件 4000")):
        ax.axhline(y, color=RED, lw=0.8, ls=(0, (3.5, 2.5)), zorder=2)
        ax.text(3.50, y * 1.10, txt, ha="right", va="bottom", fontsize=6.2, color=RED)
    for y, txt in ((1200, "重推 1200"), (300, "重推 300")):
        ax.axhline(y, color=GREEN, lw=0.9, zorder=3)
        ax.text(-0.52, y * 1.10, txt, ha="left", va="bottom", fontsize=6.2, color=GREEN)
    # 表 4 的四组录制：圆点＝中位数，竖线只画到该组最大值（不是 min–max，也不是 p90）
    data = ((0, 85, 108), (1, 68, 163), (2, 415, 1312), (3, 337, 1055))
    for x, med, hi in data:
        ax.plot([x, x], [med, hi], color=NAVY, lw=1.3, solid_capstyle="round", zorder=5)
        ax.plot([x - 0.06, x + 0.06], [hi, hi], color=NAVY, lw=1.0,
                solid_capstyle="butt", zorder=5)
        ax.plot([x], [med], marker="o", ms=3.6, mfc="white", mec=NAVY, mew=1.1,
                ls="none", zorder=6)
        ax.text(x + 0.10, med, str(med), fontsize=6.4, color=INK,
                ha="left", va="center", zorder=7)
        ax.text(x, hi * 1.035, str(hi), fontsize=6.4, color=INK,
                ha="center", va="bottom", zorder=7)
    # 图内小图例说明圆点与竖线的含义（图注不改时也能读懂）
    handles = (Line2D([], [], marker="o", ls="none", ms=3.6, mfc="white",
                      mec=NAVY, mew=1.1, label="中位数"),
               Line2D([], [], marker="|", ls="none", ms=7.5, mew=1.2,
                      color=NAVY, label="竖线至最大值"))
    ax.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.0, 1.0),
              frameon=False, fontsize=5.9, handlelength=1.5,
              handletextpad=0.45, labelspacing=0.28, borderpad=0.1,
              borderaxespad=0.15)
    ax.grid(True, axis="y", ls=(0, (2, 3)), lw=0.35, color="#DDE2E8", zorder=1)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color("#5A6068")
    save(fig, "pub_threshold.png")


# ------------------------------------------------------------- 图 5 装置演示示意
def fig_demo():
    from matplotlib.patches import Circle, Arc

    fig, ax = plt.subplots(figsize=(3.15, 3.05))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 96)
    ax.axis("off")

    def device(cx, cy, text, on=True):
        w, h = 25, 19
        x, y = cx - w / 2, cy - h / 2
        ax.add_patch(FancyBboxPatch((x + 0.7, y - 0.8), w, h,
                                    boxstyle="round,pad=0,rounding_size=2.4",
                                    fc="#000000", ec="none", alpha=0.10, zorder=1))
        ax.add_patch(FancyBboxPatch((x, y), w, h,
                                    boxstyle="round,pad=0,rounding_size=2.4",
                                    fc="#F6F7F8", ec="#8B95A3", lw=0.8, zorder=2))
        ax.add_patch(FancyBboxPatch((x + w * 0.18, y + h * 0.40), w * 0.64, h * 0.44,
                                    boxstyle="round,pad=0,rounding_size=0.8",
                                    fc="#14181D", ec="#333B45", lw=0.4, zorder=3))
        if on:
            ax.text(cx, y + h * 0.62, text, ha="center", va="center",
                    fontsize=6.0, color="#8FE9E1", family="DejaVu Sans Mono",
                    fontweight="bold", zorder=4)
        else:
            ax.text(cx, y + h * 0.62, "—", ha="center", va="center",
                    fontsize=6.0, color="#555555", zorder=4)
        ax.add_patch(Circle((x + 3.2, y + 2.6), 0.85,
                            fc=("#F2C14E" if on else "#C9CED5"), ec="none", zorder=4))
        for bx in (x + w - 4.2, x + w - 1.8):
            ax.add_patch(FancyBboxPatch((bx, y + 1.8), 1.3, 1.5,
                                        boxstyle="round,pad=0,rounding_size=0.5",
                                        fc="#DDE2E8", ec="#AEB6C0", lw=0.3, zorder=4))

    def hand(cx, cy, s=1.0, alpha=1.0):
        fc, ec = "#F3CFAF", "#A97443"
        for dx, h in ((-5.6, 8.3), (-2.9, 9.6), (-0.2, 8.9), (2.5, 7.2)):
            ax.add_patch(FancyBboxPatch((cx + dx * s, cy + 3.0 * s), 2.4 * s, h * s,
                                        boxstyle="round,pad=0,rounding_size=1.1",
                                        fc=fc, ec=ec, lw=0.7, alpha=alpha, zorder=3))
        ax.add_patch(FancyBboxPatch((cx - 6.6 * s, cy - 6.6 * s), 12.4 * s, 11.0 * s,
                                    boxstyle="round,pad=0,rounding_size=3.2",
                                    fc=fc, ec=ec, lw=0.8, alpha=alpha, zorder=4))
        ax.add_patch(FancyBboxPatch((cx + 4.4 * s, cy - 5.2 * s), 2.3 * s, 6.2 * s,
                                    boxstyle="round,pad=0,rounding_size=1.1",
                                    fc=fc, ec=ec, lw=0.7, alpha=alpha, zorder=5))

    rows = ((74, "25:00", True, 51, "① 靠近", "唤醒亮屏"),
            (46, "24:58", True, 45, "② 挥手", "开始 / 暂停"),
            (18, "", False, 59, "③ 离开", "30 s 后暂停息屏"))
    for i, (cy, scr, on, hx, t1, t2) in enumerate(rows):
        device(17, cy, scr, on)
        hand(hx, cy + 4, s=0.9, alpha=(0.30 if i == 2 else 1.0))
        ax.text(70, cy + 4.0, t1, ha="left", va="center", fontsize=7.0,
                fontweight="bold", color=INK)
        ax.text(70, cy - 3.2, t2, ha="left", va="center", fontsize=6.2, color=MUT)

    cy = 74
    ax.annotate("", xy=(44.5, cy + 9.0), xytext=(30.0, cy + 9.0),
                arrowprops=dict(arrowstyle="<->", color=BLUE, lw=0.8,
                                mutation_scale=5, shrinkA=0, shrinkB=0))
    ax.text(37.2, cy + 12.6, "≤15 cm", ha="center", va="center",
            fontsize=5.8, color=BLUE)

    cy = 46
    for r in (9.0, 12.0):
        ax.add_patch(Arc((51.0, cy + 5.0), r * 2.0, r * 2.4, angle=0,
                         theta1=-38, theta2=42, color=GREEN, lw=0.7,
                         ls=(0, (3, 2))))

    cy = 18
    ax.annotate("", xy=(57.0, cy + 2.0), xytext=(47.0, cy + 2.0),
                arrowprops=dict(arrowstyle="-|>", color=MUT, lw=0.7,
                                linestyle=(0, (3, 2)), mutation_scale=5,
                                shrinkA=0, shrinkB=0))
    ax.text(52.0, cy + 5.6, "30 s", ha="center", va="center", fontsize=5.8, color=MUT)

    for y in (60, 32):
        ax.plot([2, 98], [y, y], color="#E3E7EC", lw=0.5, zorder=0)
    save(fig, "pub_demo.png")


if __name__ == "__main__":
    fig_distance()
    fig_timing()
    fig_system()
    fig_threshold()
    fig_device()
    fig_demo()
    print("done")
