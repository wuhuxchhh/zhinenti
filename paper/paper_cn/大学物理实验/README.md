# 《大学物理实验》终稿

**题目：** 基于四通道颜色传感器的桌面手势计时演示装置

**作者：** 唐浩龙，张洁（通信作者），李金哲，谭韬  
**单位：** 成都理工大学物理学院，四川 成都 610059  
**基金：** 成都理工大学科研启动基金（No. 10912-KYQD2023-10155）

**状态：** 2026-12-18 投《大学物理实验》终稿，正文 5 页。稿内卷期、文章编号、DOI、收稿日期为投稿系统占位；投稿系统里已填正式题名、英文题名、中英文摘要/关键词、作者顺序、栏目“仪器制作与改进”与留言。

## 文件

- `作品正文-大学物理实验（演示装置版）.docx` / `.pdf`：最终 5 页稿（2026-12-18 16:46 版本）。
- `figs/`：正文用 6 张图（`pub_distance.png`、`pub_timing.png`、`pub_system.png`、`pub_threshold.png`、`pub_device.png`、`fig_device.jpg`）及公式图 `eq_tv.png`。
- `build_dxwl.py`：Word 版式生成脚本（python-docx；输出 DOCX）。
- `make_figs_pub.py`：图 1–5 生成脚本（matplotlib；从 `figs/` 相对路径输出）。
- `data/raw/`：原始串口采集 CSV/JSON 与 `manifest.csv`（来自 `hw/data/raw`，共 1.6 MB；`figs/` 和图 4/表 4 的数值由这些数据复核）。
- `review/审查报告-最终版-2026-12-18.md`：终审记录与逐项核对。
- `review/数据核对报告.md`：原始数据复核报告（2026-12-16，原为《物理实验》版所写，数据与本文一致）。

## 重建

```bash
cd paper_cn/大学物理实验
python make_figs_pub.py      # 可选：重画 figs/pub_*.png
python build_dxwl.py         # 生成 作品正文-大学物理实验（演示装置版）.docx
```

PDF 由 Word/LibreOffice 从 DOCX 导出；本次交付的 PDF 为 5 页。依赖：`python-docx`、`matplotlib`、`numpy`。

## 仍需本人确认/后续

- 投稿系统内基金名称只填了“科研启动金”；完整名称与编号见上。
- 卷期、文章编号、DOI、收稿日期为占位，见刊前由编辑部/系统补全。
- 论文中关于 ToF 距离–角度未完全解耦、无 20 次独立试次、交互为硬件方案、强光饱和未单独标定等限制已在正文/审查报告中注明，返修时不要删改。
