# RSI 投稿包 · 明天要交的四件东西

目录：`C:\zhinenti\paper\submission_rsi\`

| 老师要的 | 文件 | 状态 |
|---|---|---|
| 手稿 | `Manuscript_RSI.pdf`（16 页，双栏，AIP 版式） | ✅ 可直接交 |
| 手稿（审稿用） | `Manuscript_RSI_preprint.pdf`（30 页，单栏双倍行距） | ✅ 备选，系统两个都收 |
| cover letter | `cover_letter_rsi.pdf`（2 页） | ✅ 已含真实邮箱与落款 |
| highlines | `highlights.pdf`（1 页，5 条） | ✅ 可直接交 |
| 源代码 | `Source_RSI.zip`（3.7 MB，10 图 + 8 份原始 CSV + .bbl + README） | ✅ 已验证可从零编译 |
| 邮箱 | `jiezhang@cdut.edu.cn` | ✅ 已写入四处 |

## 作者与署名（已核对）

Jie Zhang（通讯 + 一作）、Haolong Tang（二作）、Jinzhe Li（三作），
College of Physics, Chengdu University of Technology, Chengdu, Sichuan, 610059, China。

RSI 版页脚 `a) Electronic mail: jiezhang@cdut.edu.cn`；AIP 无独立通讯作者字段，
`\email{}` 挂在谁名下谁即通讯作者，因此一作兼通讯不需要额外标记。

## 明天只剩一件事：投稿系统

`rsi.peerx-press.org` 注册账号（用通讯作者邮箱），按下面顺序上传。

## 投稿系统里对应的槽位

| 系统槽位 | 传什么 |
|---|---|
| Article Type | Regular Article |
| Manuscript | `Manuscript_RSI.pdf`（若要单栏排版则传 `Manuscript_RSI_preprint.pdf`） |
| Source Files / Supplementary | `Source_RSI.zip` |
| Cover Letter | `cover_letter_rsi.pdf` |
| Highlights（若系统给槽位） | `highlights.pdf` |
| Title | 从 PDF 第 1 页复制 |
| Abstract | 从 PDF 第 1 页复制（纯文本，不要带 LaTeX） |
| Keywords | colour sensor; temporal reflectance; gesture recognition; camera-free sensing; radiometry; edge inference |
| Authors | 按上面三人顺序填，Zhang 勾 Corresponding |

## 可能被问到的三个问题

- **“Is this a human-subject study?”** —— 不是。视场里唯一的手是作者本人的，且由同一人操作设备，无第三方数据，无需伦理审批。这句话 cover letter 和正文 §V F 各写了一遍。
- **“Why not IEEE Sensors Journal / Measurement?”** —— 那两家要的是传感器指标或多被试统计；本文是仪器表征加负面结果，RSI 的读者正是造仪器的人。cover letter 第二段已经正面回答。
- **“The accuracy is only simulated?”** —— 是，正文摘要、§V A、§VII 第 1 条三处都写明了；实测部分只用来检验绝对标定和阈值，不主张准确率。

## 源码维护约定

`main.tex` 仍是唯一源文件；`main_rsi.tex` / `main_mdpi.tex` 由 `build_rsi.py` / `build_mdpi.py` 生成。
以后改邮箱或措辞，改 `main.tex` 后重跑对应脚本再编译，别直接编辑生成物——会被覆盖。

编译需要至少两遍（`pdflatex` 跑一次只解决页面，交叉引用与文献编号在第二遍才定）。
`README_SOURCE.txt` 里已写明完整四步链。
