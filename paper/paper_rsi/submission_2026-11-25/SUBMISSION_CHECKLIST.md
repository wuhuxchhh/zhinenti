# RSI 投稿包 · 退改后重传清单

目录：`C:\zhinenti\paper\submission_rsi\`
最近核对：2026-11-25（`python audit_submission.py` → **44/44 PASS**）

## 一、这次退改只改了一件事：标题

编辑说 cover letter 的题目与手稿不一致。现在**所有外发文件的标题逐字相同**：

```
Colour-channel temporal reflectance and operating envelope of a four-band RGBC radiometer
```

已核对的落点：手稿 PDF 首页与 PDF 元数据、preprint PDF、cover letter docx/pdf、
highlights docx/pdf、Graphical Abstract 图内标题、源码包 `main_rsi.tex`、
`README_SOURCE.txt`。全仓扫描旧题（带冒号版）**0 处**。

## 二、重传哪几个文件

| 系统槽位 | 传什么 | 说明 |
|---|---|---|
| Manuscript | `Manuscript_RSI.pdf`（16 页，US Letter） | 若系统要单栏，用 `Manuscript_RSI_preprint.pdf`（29 页） |
| Source Files | `Source_RSI.zip`（3.77 MB，32 个文件） | 已验证解压后两遍 pdflatex → 16 页，**文本与随包 PDF 逐字相同**（49,527 字符） |
| Cover Letter | `cover_letter_rsi.docx`（1 页） | 主交付；`cover_letter_rsi.pdf` 由它导出，内容一致 |
| Highlights | `highlights.docx`（1 页，5 条，均 ≤85 字符） | 同上，pdf 由 docx 导出 |
| Graphical Abstract | `Graphical_Abstract.png`（3600×1572 px，600 dpi） | 系统只收 jpg 就用同名 `.jpg` |
| Title（表单） | 上面那行原文复制 | **这是这次被退的直接原因，务必粘贴，不要手打** |
| Abstract（表单） | PDF 第 1 页纯文本 | 249 词 |
| Authors | Jie Zhang（勾 Corresponding）、Haolong Tang、Jinzhe Li | 单位：College of Physics, Chengdu University of Technology, Chengdu, Sichuan, 610059, China |

## 三、审计做了什么（44 项，全部 PASS）

读的是**将要发出去的成品文件**，不是 LaTeX 源码，所以旧构建藏不住：

- **标题一致性**：手稿首页 / PDF 元数据 / preprint / cover letter（docx 与 pdf）/ highlights / 源码包 tex 与 README / 图形摘要，全部逐字相同；旧题 0 处。
- **排版**：16 页、US Letter 612×792 pt、`??` 0 个、图表编号 1–10 与 I–V 齐全、公式 (1)–(8) 齐全、27 条参考文献全部被引用。
- **内容声明**：摘要 249 词（≤250）、摘要内展开 RGBC、AUTHOR CONTRIBUTIONS / FUNDING / DATA AVAILABILITY / CONFLICTS OF INTEREST / ETHICS APPROVAL 五项齐全、通讯邮箱与单位在册。
- **图件**：10 张嵌入图 **389–481 ppi**（AIP 要求 ≥300）；PDF 内字体全部嵌入（`pdffonts` 无未嵌入项）、无缺字符（U+FFFD 与 □ 均 0）。
- **附件**：cover letter 1 页、highlights 1 页且每条 ≤85 字符、图形摘要两张格式均 ≥300 dpi。
- **源码包**：含 main_rsi.tex、references.bib、main_rsi.bbl、10 张图、9 份原始 CSV、6 个脚本、firmware/stream.ino；**两遍编译复现与手稿逐字相同的文本**。

## 四、源码维护约定

`main.tex` 是唯一源文件；`main_rsi.tex` / `main_mdpi.tex` 由 `build_rsi.py` / `build_mdpi.py` 生成，别直接改生成物。

标题或措辞要改：改 `main.tex` → 重跑 `python build_rsi.py`（要 preprint 加 `--preprint`）→ `pdflatex` 两遍 → 重新打包 → 重跑 `python audit_submission.py` 确认 44/44。

`\date{}` 已冻结为 `25 November 2026`（原先用 `\today`，会让随包源码每次编译出的日期与随包 PDF 不一致，审计会报差异）。换投稿日就改 `build_rsi.py` 里那一行再重建。

## 五、可能被追问的问题

- **是否人体研究？** 不是。视场里唯一的手是作者本人，同一人操作设备，无第三方数据，无需伦理审批（cover letter 与正文 §V F 各写一次）。
- **准确率是仿真的？** 是。摘要、§V A、§VII 第 1 条三处写明；实测只用于检验绝对标定与阈值。
- **为什么投 RSI 而不是 IEEE Sensors Journal？** 那两家要传感器指标或多被试统计；本文是仪器表征加负面结果，RSI 读者正是造仪器的人（cover letter 第二段已正面回答）。
