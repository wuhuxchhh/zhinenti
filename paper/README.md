# 论文目录（2026-12-18 整理）

本目录只保留两篇论文的终稿、生成脚本、图和原始数据；旧 LaTeX 稿、教学版、旧英文排版、
专利、挑战杯材料以及《物理实验》的其余草稿已移出仓库，保存在本机
`C:\zhinenti\archive\paper_2026-12-18\`（不在 git 中，确认无用后可整目录删除）。

## 1. 中文《大学物理实验》终稿

- 目录：[`paper_cn/大学物理实验/`](paper_cn/大学物理实验/)
- 题目：基于四通道颜色传感器的桌面手势计时演示装置
- 作者：唐浩龙，张洁（通信作者），李金哲，谭韬；成都理工大学物理学院
- 状态：2026-12-18 已投《大学物理实验》（5 页）；稿内卷期、文章编号、DOI、收稿日期为投稿系统占位。
- 文件：终稿 DOCX/PDF、6 张图、`build_dxwl.py`、`make_figs_pub.py`、原始数据、审查报告。

## 2. 英文 RSI 稿

- 目录：[`paper_rsi/`](paper_rsi/)
- 题目：A Tabletop Gesture Timer Demonstration Device Based on a Four-Channel Color Sensor
- 状态：2026-11-25 已投 Review of Scientific Instruments（RSI）。
- 重要：`submission_2026-11-25/` 是已投出旧版（旧数据）；`manuscript/` 是 2026-12-16 按中文终稿同步数据的本地更新版。
  两版数据不一致，处理方式（更正说明/返修替换/重投）尚未决定，详见 `paper_rsi/README.md`。

## 3. 备选稿《物理实验》

《物理实验》版不再作为主稿上传；只保留一份终稿在本地归档：
`C:\zhinenti\archive\paper_2026-12-18\物理实验-备选稿\作品正文-物理实验（演示装置版）.docx` 与同名 PDF。

## 4. 复现

- 中文：`cd paper_cn/大学物理实验 && python build_dxwl.py`（生成 DOCX；PDF 由 Word 或 LibreOffice 转换）。
- 英文：`cd paper_rsi/manuscript && python build_rsi.py`，再按 `BUILD.md` 用 `pdflatex + bibtex` 编译。
- 依赖：中文需 `python-docx`、`matplotlib`、`numpy`；英文需 TeX Live（REVTeX 4.2 / AIP substyle）。
