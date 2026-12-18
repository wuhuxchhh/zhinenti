# RSI 英文稿

**Title:** A Tabletop Gesture Timer Demonstration Device Based on a Four-Channel Color Sensor

**Status:** submitted to *Review of Scientific Instruments* on 2026-11-25.

## 两个版本（重要，请勿混用）

| 目录 | 日期 | 数据 | 用途 |
|---|---|---|---|
| `submission_2026-11-25/` | 2026-11-25 | **旧数据**：α=972 counts、距离指数 0.61/1.85、1.2 klx、3 cm 卡片 16 倍等 | 已投出的原稿与投稿包，不能更改 |
| `manuscript/` | 2026-12-16 | **新数据**：α=803 counts、0.59/1.91、803 本底、3 cm 卡片 3.97 倍等，与中文《大学物理实验》终稿一致 | 本地更新版；仅在返修/重投/更正时使用 |

已投旧版与本地更新版的数据冲突尚未处理；不要在未作说明的情况下把 `manuscript/` 当作已投稿件。

## `manuscript/` 文件

- `main_rsi.pdf`：RSI 双栏排版（更新版，16 页）。
- `main_rsi.tex`：由 `main.tex` 经 `build_rsi.py` 生成的 RSI 版源码。
- `main.tex`：唯一正文源（generic article 版）；`references.bib`：参考文献。
- `figs/`：10 张图；`data/`：8 个原始 CSV + 说明。
- `BUILD.md`：构建说明（注意其中 MDPI 一节对应的 `build_mdpi.py` 未随本目录保留；RSI 与 article 构建不受影响）。
- `COVER_LETTER.md`：投稿信草稿。

重建（需 TeX Live + REVTeX 4.2）：

```bash
cd manuscript
python build_rsi.py          # 生成 main_rsi.tex
pdflatex main_rsi && bibtex main_rsi && pdflatex main_rsi && pdflatex main_rsi
```

## `submission_2026-11-25/` 文件

- `Manuscript_RSI.pdf`、`Manuscript_RSI_preprint.pdf`：已投双栏版与单栏预印版。
- `Source_RSI.zip`：投稿时的源文件包（含 tex、图、数据、固件、分析脚本）。
- `cover_letter_rsi.pdf`、`highlights.pdf`、`Graphical_Abstract.png`、`SUBMISSION_CHECKLIST.md`：投稿附件与检查清单。
