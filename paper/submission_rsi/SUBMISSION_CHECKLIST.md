# RSI 投稿包 · 明天要交的五件东西

目录：`C:\zhinenti\paper\submission_rsi\`

| 老师要的 | 文件 | 状态 |
|---|---|---|
| 手稿 | `Manuscript_RSI.pdf`（16 页，双栏，AIP 版式） | ✅ 可直接交 |
| 手稿（审稿用） | `Manuscript_RSI_preprint.pdf`（29 页，单栏双倍行距） | ✅ 备选，投稿系统两个都收 |
| cover letter | `cover_letter_rsi.pdf`（2 页） | ⚠️ 只剩邮箱一处待填 |
| highlines | `highlights.pdf`（1 页，5 条） | ✅ 可直接交 |
| 源代码 | `Source_RSI.zip`（10.2 MB，含 10 张图、.bbl、README） | ✅ 已验证可从零编译 |
| 邮箱 | —— | ⏳ 你自己填 |

## 你明天只需要做三件事

1. **填邮箱**，两处：
   - `cover_letter_rsi.tex` 第 21 行 `[email to be inserted]`
   - 正文 `main.tex` 里 `first@example.edu` / `second@` / `third@`（三处），改完重跑 `build_rsi.py` 再编译
2. **确认日期**：RSI 版用 `\date{\today}`，会显示编译当天。若老师希望固定日期，把 `build_rsi.py` 里那行改成 `\date{}`。
3. **投稿系统**（`rsi.peerx-press.org`）注册账号，按下面顺序上传。

## 投稿系统里对应的槽位

| 系统槽位 | 传什么 |
|---|---|
| Manuscript | `Manuscript_RSI.pdf` |
| LaTeX source / supplementary files | `Source_RSI.zip` |
| Cover letter | `cover_letter_rsi.pdf` |
| Highlights（若系统有该栏） | `highlights.pdf` |
| Authors / Affiliations | Jie Zhang（通讯）、Haolong Tang、Jinzhe Li；College of Physics, Chengdu University of Technology, Chengdu, Sichuan, 610059, China |

## 三句可能要回答的问题

- **“Is this a human-subject study?”** —— 不是。视场里唯一的手是作者本人的，且由同一人操作设备，无第三方数据，无需伦理审批。这句话 cover letter 和正文 §V F 各写了一遍。
- **“Suggested reviewers?”** —— 可留空。若要填，从参考文献里选：Woodstock & Karlicek（`10.1109/JSEN.2020.3000170`，最相关前作）、Kallimani 等（TinyML 综述）、任一 AIP 低功耗仪器作者。建议先问老师要不要填。
- **“Why not IEEE Sensors Journal?”** —— 不必主动说；若被问：这是仪器表征而非器件新原理，RSI 的读者正是造仪器的人。

## 交付包结构

```
submission_rsi/
  Manuscript_RSI.pdf          16 页，AIP 双栏
  Manuscript_RSI_preprint.pdf 29 页，单栏审稿版
  cover_letter_rsi.tex/.pdf
  highlights.tex/.pdf
  source/
    main_rsi.tex   references.bib   main_rsi.bbl   README_SOURCE.txt
    figs/  （10 个文件，600 dpi）
  Source_RSI.zip
```

## 一个提醒

`main.tex` 仍是唯一源文件；`main_rsi.tex` 是 `build_rsi.py` 生成的。明天若只改邮箱，改 `main.tex` 后重跑 `python build_rsi.py && pdflatex main_rsi` 即可，别直接编辑 `main_rsi.tex`——会被覆盖。
