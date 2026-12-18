# -*- coding: utf-8 -*-
"""按《大学物理实验》体裁生成一篇演示装置类文章（双栏 A4）。

版式参考《大学物理实验》2010 年样例与 2025 年现行页面：首页通栏报头、
文章编号、题名/作者/单位/摘要/关键词/中图分类号，正文两栏，文末英文摘要。
"""
import os
import re

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING, WD_BREAK
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_TAB_ALIGNMENT

ROOT = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(ROOT, "figs")
OUT = os.path.join(ROOT, "作品正文-大学物理实验（演示装置版）.docx")

SONG, HEI, KAI, TIMES = "宋体", "黑体", "楷体", "Times New Roman"


def _put_before(parent, el, successors):
    """按 OOXML schema 顺序把 el 插到第一个后继元素之前，没有后继就追加。"""
    for child in parent:
        tag = child.tag.split("}")[1]
        if tag in successors:
            child.addprevious(el)
            return
    parent.append(el)


P_SUCCESSORS = ("shd", "tabs", "suppressAutoHyphens", "kinsoku", "wordWrap",
                "overflowPunct", "topLinePunct", "autoSpaceDE", "autoSpaceDN",
                "bidi", "adjustRightInd", "snapToGrid", "spacing", "ind",
                "contextualSpacing", "mirrorIndents", "suppressOverlap", "jc",
                "textDirection", "textAlignment", "textboxTightWrap", "outlineLvl",
                "divId", "cnfStyle", "rPr", "sectPr", "pPrChange")


def _p_border(p, edge, sz="4"):
    pPr = p._p.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    b = OxmlElement(f"w:{edge}")
    b.set(qn("w:val"), "single")
    b.set(qn("w:sz"), sz)
    b.set(qn("w:space"), "1")
    b.set(qn("w:color"), "000000")
    pbdr.append(b)
    _put_before(pPr, pbdr, P_SUCCESSORS)


def fix(s):
    """把全角数字/拉丁字母转半角（中文标点、句号“．”保持全角）。"""
    out = []
    for ch in s:
        o = ord(ch)
        if 0xFF10 <= o <= 0xFF19 or 0xFF21 <= o <= 0xFF3A or 0xFF41 <= o <= 0xFF5A:
            out.append(chr(o - 0xFEE0))
        elif ch == "\u3000":
            out.append(" ")
        else:
            out.append(ch)
    # 数字内部的小数点用半角“.”，避免全角“．”造成“0. 59”空隙或把数字拆行
    return re.sub(r"(?<=\d)．(?=\d)", ".", "".join(out))


def font(run, cn=SONG, en=TIMES, size=10.5, bold=False):
    run.font.name = en
    run.font.size = Pt(size)
    run.font.bold = bold
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    for k in ("w:ascii", "w:hAnsi", "w:cs"):
        rFonts.set(qn(k), en)
    rFonts.set(qn("w:eastAsia"), cn)


def para(doc, text="", cn=SONG, en=TIMES, size=10.5, bold=False,
         align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=2, before=0, after=0,
         spacing=1.45, keep=False):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = align
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = spacing
    if indent:
        pf.first_line_indent = Pt(size * indent)
    if keep:
        pf.keep_with_next = True
    if text:
        r = p.add_run(fix(text))
        font(r, cn, en, size, bold)
    return p


def runs(doc, parts, size=10.5, align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=2,
         before=0, after=0, spacing=1.35):
    """parts = [(文本, 字体, 加粗), ...]，同一段里混排。"""
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = align
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = spacing
    if indent:
        pf.first_line_indent = Pt(size * indent)
    for text, cn, bold in parts:
        r = p.add_run(fix(text))
        font(r, cn, TIMES, size, bold)
    return p


def h1(doc, text):
    return para(doc, text, cn=HEI, size=11, bold=True,
                align=WD_ALIGN_PARAGRAPH.LEFT, indent=0, before=8, after=3,
                spacing=1.15, keep=True)


def h2(doc, text):
    return para(doc, text, cn=HEI, size=10.5, bold=True,
                align=WD_ALIGN_PARAGRAPH.LEFT, indent=0, before=5, after=2,
                spacing=1.15, keep=True)


def caption(doc, text, before=3, after=6):
    return para(doc, text, size=9, align=WD_ALIGN_PARAGRAPH.CENTER,
                indent=0, before=before, after=after, spacing=1.0)


def picture(doc, name, width_cm, cap=None):
    p = doc.add_paragraph()
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(os.path.join(FIG, name), width=Cm(width_cm))
    if cap:
        caption(doc, cap)


def set_cell(cell, text, cn=SONG, size=9, bold=False,
             align=WD_ALIGN_PARAGRAPH.CENTER):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = align
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.first_line_indent = Pt(0)
    r = p.add_run(fix(text))
    font(r, cn, TIMES, size, bold)


def three_line(tbl, total_cm, widths):
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tblPr = tbl._tbl.tblPr
    for el in tblPr.findall(qn("w:tblW")):
        tblPr.remove(el)
    tw = OxmlElement("w:tblW")
    tw.set(qn("w:type"), "dxa")
    tw.set(qn("w:w"), str(int(total_cm * 567)))
    _put_before(tblPr, tw, ("jc", "tblCellSpacing", "tblInd", "tblBorders", "shd",
                            "tblLayout", "tblCellMar", "tblLook", "tblCaption",
                            "tblDescription", "tblPrChange"))
    ssum = sum(widths)
    norm = [w * total_cm / ssum for w in widths]
    for i, w in enumerate(norm):
        if i < len(tbl.columns):
            tbl.columns[i].width = Cm(w)
        for row in tbl.rows:
            if i < len(row.cells):
                row.cells[i].width = Cm(w)
    # 三线表：只有上下框线和表头下框线
    for el in tblPr.findall(qn("w:tblBorders")):
        tblPr.remove(el)
    borders = OxmlElement("w:tblBorders")
    for edge, sz in (("top", "12"), ("bottom", "12")):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), sz)
        el.set(qn("w:color"), "000000")
        borders.append(el)
    for edge in ("left", "right", "insideV", "insideH"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "none")
        borders.append(el)
    _put_before(tblPr, borders, ("shd", "tblLayout", "tblCellMar", "tblLook",
                                 "tblCaption", "tblDescription", "tblPrChange"))
    for cell in tbl.rows[0].cells:
        tcPr = cell._tc.get_or_add_tcPr()
        for el in tcPr.findall(qn("w:tcBorders")):
            tcPr.remove(el)
        tcb = OxmlElement("w:tcBorders")
        b = OxmlElement("w:bottom")
        b.set(qn("w:val"), "single")
        b.set(qn("w:sz"), "6")
        b.set(qn("w:color"), "000000")
        tcb.append(b)
        _put_before(tcPr, tcb, ("shd", "noWrap", "tcMar", "textDirection",
                                "tcFitText", "vAlign", "hideMark", "headers",
                                "cellIns", "cellDel", "cellMerge", "tcPrChange"))


def table(doc, head, rows, widths, total_cm, cap=None, size=9):
    if cap:
        caption(doc, cap, before=6, after=2)
        doc.paragraphs[-1].paragraph_format.keep_with_next = True
    tbl = doc.add_table(rows=1, cols=len(head))
    for i, h in enumerate(head):
        set_cell(tbl.rows[0].cells[i], h, cn=HEI, size=size, bold=False)
    for row in rows:
        cells = tbl.add_row().cells
        for i, v in enumerate(row):
            set_cell(cells[i], v, size=size)
    three_line(tbl, total_cm, widths)
    for ri, row in enumerate(tbl.rows):
        trPr = row._tr.get_or_add_trPr()
        if trPr.find(qn("w:cantSplit")) is None:
            trPr.insert(0, OxmlElement("w:cantSplit"))
        if ri == 0:
            if trPr.find(qn("w:tblHeader")) is None:
                trPr.append(OxmlElement("w:tblHeader"))
        if ri < len(tbl.rows) - 1:
            for cell in row.cells:
                for p in cell.paragraphs:
                    p.paragraph_format.keep_with_next = True
    return tbl


def hr(doc, width_cm=17.0, before=4, after=2):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.first_line_indent = Pt(0)
    _p_border(p, "top", "4")
    return p


def two_col(section, space_cm=0.75, num=2):
    sectPr = section._sectPr
    for el in sectPr.findall(qn("w:cols")):
        sectPr.remove(el)
    cols = OxmlElement("w:cols")
    if num > 1:
        cols.set(qn("w:num"), str(num))
        cols.set(qn("w:space"), str(int(space_cm * 567)))
        cols.set(qn("w:equalWidth"), "1")
    else:
        cols.set(qn("w:space"), "720")
    _put_before(sectPr, cols, ("formProt", "vAlign", "noEndnote", "titlePg",
                               "textDirection", "bidi", "rtlGutter", "docGrid",
                               "printerSettings", "sectPrChange"))
    for el in sectPr.findall(qn("w:type")):
        sectPr.remove(el)
    typ = OxmlElement("w:type")
    typ.set(qn("w:val"), "continuous")
    _put_before(sectPr, typ, ("pgSz", "pgMar", "paperSrc", "pgBorders", "lnNumType",
                              "pgNumType", "cols", "formProt", "vAlign", "noEndnote",
                              "titlePg", "textDirection", "bidi", "rtlGutter",
                              "docGrid", "printerSettings", "sectPrChange"))


doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
sec.top_margin, sec.bottom_margin = Cm(2.2), Cm(2.2)
sec.left_margin, sec.right_margin = Cm(1.8), Cm(1.8)
sec.header_distance, sec.footer_distance = Cm(1.0), Cm(0.9)

# 页眉：首页双语报头；后续页用书眉
sec.different_first_page_header_footer = True
hp = sec.first_page_header.paragraphs[0]
hp.alignment = WD_ALIGN_PARAGRAPH.LEFT
hpf = hp.paragraph_format
hpf.space_after = Pt(2)
hpf.line_spacing = 1.0
hpf.tab_stops.add_tab_stop(Cm(8.7), WD_TAB_ALIGNMENT.CENTER)
hpf.tab_stops.add_tab_stop(Cm(17.4), WD_TAB_ALIGNMENT.RIGHT)
_f = lambda t, cn=SONG, en=TIMES, sz=9, b=False: font(hp.add_run(t), cn, en, sz, b)
_f("第 39 卷　第＿＿期")
_f("\t")
_f("大　学　物　理　实　验", SONG, TIMES, 10, True)
_f("\t")
_f("Vol. 39　No. ＿＿", TIMES, TIMES, 8.5)
r = hp.add_run(); r.add_break()
_f("2026 年＿＿月")
_f("\t")
_f("PHYSICAL EXPERIMENT OF COLLEGE", TIMES, TIMES, 8.5)
_f("\t")
_f("＿＿, 2026", TIMES, TIMES, 8.5)
_p_border(hp, "bottom", "6")
# 后续页书眉（section0 默认页眉，供第 2 页起沿用）
_h2p = sec.header.paragraphs[0]
_h2p.alignment = WD_ALIGN_PARAGRAPH.LEFT
_h2pf = _h2p.paragraph_format
_h2pf.space_after = Pt(2); _h2pf.line_spacing = 1.0
_h2pf.tab_stops.add_tab_stop(Cm(8.7), WD_TAB_ALIGNMENT.CENTER)
_h2pf.tab_stops.add_tab_stop(Cm(17.4), WD_TAB_ALIGNMENT.RIGHT)
_h2f = lambda t, sz=9, b=False: font(_h2p.add_run(t), SONG, TIMES, sz, b)
_h2f("第 39 卷　第＿＿期"); _h2f("\t"); _h2f("唐浩龙，等：基于四通道颜色传感器的桌面手势计时演示装置", 8.5); _h2f("\t")
_fldr = _h2p.add_run(); _fldr.font.size = Pt(9)
_b = OxmlElement("w:fldChar"); _b.set(qn("w:fldCharType"), "begin"); _fldr._r.append(_b)
_it = OxmlElement("w:instrText"); _it.set(qn("xml:space"), "preserve"); _it.text = " PAGE "; _fldr._r.append(_it)
_sep = OxmlElement("w:fldChar"); _sep.set(qn("w:fldCharType"), "separate"); _fldr._r.append(_sep)
_tt = OxmlElement("w:t"); _tt.text = "2"; _fldr._r.append(_tt)
_en = OxmlElement("w:fldChar"); _en.set(qn("w:fldCharType"), "end"); _fldr._r.append(_en)
_p_border(_h2p, "bottom", "6")

# ---------- 通栏头部 ----------
para(doc, "", size=4, indent=0, spacing=1.0)
para(doc, "文章编号：1007-2934（2026）＿＿-＿＿＿＿-＿＿", size=9, align=WD_ALIGN_PARAGRAPH.LEFT,
     indent=0, after=8, spacing=1.0)
pt = runs(doc, [("基于四通道颜色传感器的桌面手势计时演示装置", HEI, True)],
          size=18, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, after=8, spacing=1.2)
runs(doc, [("唐浩龙，张　洁，李金哲，谭　韬", SONG, False)],
     size=11.5, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, after=5, spacing=1.2)
runs(doc, [("（成都理工大学 物理学院，四川 成都 ６１００５９）", SONG, False)],
     size=9, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, after=8, spacing=1.2)

runs(doc, [("摘　要：", HEI, True),
           ("以四通道 ＲＧＢＣ 颜色传感器 ＴＣＳ３４７２５ 为例，测量其暗场、距离、角度、噪声和帧率特性，"
             "并据此设计一台免接触桌面计时演示装置．装置由两块 ＥＳＰ３２ 开发板组成，"
             "以 １２ 帧窗口内四通道差分绝对值之和作为判决量．"
             "测得 Ｃ 通道暗场读数 ８０３ ｃｏｕｎｔｓ；Ａ４ 纸净读数按距离的 ０．５９ 次幂衰减（Ｒ²＝０．９９５），"
             "３ ｃｍ 卡片按 １．９１ 次幂衰减（Ｒ²＝０．９６３）；固定 ３ ｃｍ 卡片、转动装置使光轴与卡片法线夹角 θ 为 "
             "０°、１５°、３０° 时，Ｃ 通道原始读数依次为 ２００４、１９７４、１９４０ ｃｏｕｎｔｓ；"
             "实测帧率 ３６．７ Ｈｚ，１２ 帧窗口 ３２７ ｍｓ，单帧噪声 ３．２ ｃｏｕｎｔｓ；"
             "快挥与空闲中位数相差 ４～５ 倍，据此取动作阈值 ３００ ｃｏｕｎｔｓ、快挥确认阈值 １２００ ｃｏｕｎｔｓ．", SONG, False)],
     size=9, indent=0, after=4, spacing=1.15)

runs(doc, [("关 键 词：", HEI, True),
           ("颜色传感器；窗口能量；免接触交互；传感器实验；演示装置", SONG, False)],
     size=9, align=WD_ALIGN_PARAGRAPH.LEFT, indent=0, after=2, spacing=1.15)
_p_clc = runs(doc, [("中图分类号：", HEI, True), ("TP212.9　　", SONG, False),
           ("文献标志码：", HEI, True), ("A　　", SONG, False),
           ("DOI：", HEI, True), ("10.14139/j.cnki.cn22-1228.2026.00.000", SONG, False)],
     size=9, align=WD_ALIGN_PARAGRAPH.LEFT, indent=0, after=2, spacing=1.15)
# 首页脚注（绝对定位文本框，只出现在第 1 页）
def meta_box(anchor_p):
    meta_lines = [
        "收稿日期：＿＿＿＿-＿＿-＿＿；修改日期：＿＿＿＿-＿＿-＿＿",
        "基金项目：成都理工大学科研启动基金（No. 10912-KYQD2023-10155）",
        "作者简介：唐浩龙（2007—），男，四川遂宁人，成都理工大学本科在校学生．E-mail：2676360886@qq.com",
        "通信作者：张洁　E-mail：jiezhang@cdut.edu.cn　联系电话：18398169652",
    ]
    ps = []
    for i, txt in enumerate(meta_lines):
        top = ('<w:pBdr><w:top w:val="single" w:sz="4" w:space="1" w:color="000000"/></w:pBdr>' if i == 0 else '')
        ps.append('<w:p><w:pPr>' + top + '<w:spacing w:before="0" w:after="0" w:line="240" w:lineRule="auto"/><w:jc w:val="left"/></w:pPr><w:r><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="宋体"/><w:sz w:val="15"/><w:szCs w:val="15"/></w:rPr><w:t xml:space="preserve">' + fix(txt) + '</w:t></w:r></w:p>')
    xml = ('<w:r ' + nsdecls("w") + ' xmlns:v="urn:schemas-microsoft-com:vml"><w:pict>'
           '<v:shape id="metaBox" type="#_x0000_t202" style="position:absolute;margin-left:51pt;margin-top:781pt;width:493pt;height:58pt;z-index:-1;mso-position-horizontal-relative:page;mso-position-vertical-relative:page" filled="f" stroked="f">'
           '<v:textbox inset="0,0,0,0"><w:txbxContent>' + ''.join(ps) + '</w:txbxContent></v:textbox></v:shape></w:pict></w:r>')
    anchor_p._p.append(parse_xml(xml))

# ---------- 两栏正文 ----------
meta_box(_p_clc)

# ---------- 两栏正文 ----------
sec2 = doc.add_section(WD_SECTION.CONTINUOUS)
two_col(sec2)
sec2.page_width, sec2.page_height = Cm(21.0), Cm(29.7)
sec2.top_margin, sec2.bottom_margin = Cm(2.2), Cm(2.2)
sec2.left_margin, sec2.right_margin = Cm(1.8), Cm(1.8)
sec2.header.is_linked_to_previous = False
sec2.footer.is_linked_to_previous = False
_rp = sec2.header.paragraphs[0]
_rp.alignment = WD_ALIGN_PARAGRAPH.LEFT
_rpf = _rp.paragraph_format
_rpf.space_after = Pt(2); _rpf.line_spacing = 1.0
_rpf.tab_stops.add_tab_stop(Cm(8.7), WD_TAB_ALIGNMENT.CENTER)
_rpf.tab_stops.add_tab_stop(Cm(17.4), WD_TAB_ALIGNMENT.RIGHT)
_rf = lambda t, sz=9, b=False: font(_rp.add_run(t), SONG, TIMES, sz, b)
_rf("第 39 卷　第＿＿期"); _rf("\t"); _rf("唐浩龙，等：基于四通道颜色传感器的桌面手势计时演示装置", 8.5); _rf("\t")
_rr = _rp.add_run(); _rr.font.size = Pt(9)
_fld = OxmlElement("w:fldSimple"); _fld.set(qn("w:instr"), " PAGE "); _rr._r.addnext(_fld)
_p_border(_rp, "bottom", "6")
# page numbering starting at 1 in this section
_pgnum = OxmlElement("w:pgNumType"); _pgnum.set(qn("w:start"), "1")
_put_before(sec2._sectPr, _pgnum, ("cols", "formProt", "vAlign", "noEndnote", "titlePg",
                                   "textDirection", "bidi", "rtlGutter", "docGrid",
                                   "printerSettings", "sectPrChange"))

para(doc, "“典型传感器输出特性研究”是大学物理实验中的常见题目．过去多选用热敏电阻、光敏电阻或霍尔元件等[1-4]，"
          "让学生测一条单变量曲线，再和厂家给出的曲线对照．实际将传感器装到装置上以后，读数还会受光源位置、"
          "测量距离、安装角度和壳体内杂散光的影响．")
para(doc, "四通道颜色传感器可以同时读出红、绿、蓝和 Ｃｌｅａｒ 四个通道，输出为 １６ 位计数，适合用来观察上述几种因素[5]．"
          "本文选用 ＴＣＳ３４７２５，先测量暗场、距离、角度、噪声和帧率等特性，并结合器件手册讨论强光饱和对本测量范围的限制，"
          "再根据测量结果做一台桌面计时装置，"
          "用手势控制计时．实验只需电脑、万用表和照度计，学生两天左右可以完成．装置类实验的组织方式可参考[6]．")

h1(doc, "１　器件与测量电路")
h2(doc, "１．１　器件")
para(doc, "ＴＣＳ３４７２５ 内含 ４ 组滤色光电二极管和 １６ 位 ＡＤＣ[7]，通过 Ｉ２Ｃ 输出 Ｒ、Ｇ、Ｂ、Ｃ 四个计数值，"
          "积分时间 ２．４～６１４ ｍｓ 可调．本实验取积分时间 ２４ ｍｓ、增益 １６ 倍，标称采样率 ４０ Ｈｚ．"
          "峰值波长约 ４７０、５６０、６２０ ｎｍ，Ｃ 通道无滤色片，响应范围 ４００～７００ ｎｍ，读数主要反映总光强．"
          "所用器件见表 １；ＶＬ５３Ｌ０Ｘ[8] 用于测距，ＭＡＸ３０１０２[9] 只提供心率上下文、不参与手势判决，ＤＳ３２３１ 负责断电走时．")
table(doc, ["器件", "型号", "用途"], [
    ["颜色传感器", "ＴＣＳ３４７２５", "四通道读数"],
    ["测距传感器", "ＶＬ５３Ｌ０Ｘ", "手到装置的距离"],
    ["心率血氧", "ＭＡＸ３０１０２", "心率上下文（不参与判决）"],
    ["实时时钟", "ＤＳ３２３１", "断电保持计时"],
    ["主控", "ＥＳＰ３２-Ｓ３", "采集与判决"],
    ["显示控制", "ＥＳＰ３２-Ｃ３", "ＯＬＥＤ、按键、蜂鸣器、计时"],
], widths=[3.0, 3.6, 5.2], total_cm=7.9, cap="表 １　实验装置主要器件", size=8.5)

h2(doc, "１．２　测量电路")
para(doc, "传感器与主控之间只有 ＳＤＡ、ＳＣＬ 两根信号线，另接 ３．３ Ｖ 电源和地．ＴＣＳ３４７２５ 与 ＶＬ５３Ｌ０Ｘ 的 ７ 位地址均为 ０ｘ２９，"
          "常用分线板又没有引出 ＸＳＨＵＴ，无法单独拉低改址．两者接在同一条总线上时，任何一次读取都会有两颗芯片同时应答．"
          "若先断电改址再接回，由于两块板共用一块分线板，另一颗也会复位，结果不变．最后将两条总线分开：ＶＬ５３Ｌ０Ｘ 与 ＭＡＸ３０１０２ 接 Ｗｉｒｅ，ＴＣＳ３４７２５ 单独接 Ｗｉｒｅ１，"
          "两路分别初始化、分别读取．这样多占用两个 ＧＰＩＯ，但读取时不会互相干扰．")

h1(doc, "２　特性测量")
para(doc, "四组测量均在室温、无风、遮窗的房间进行，除角度组固定卡片外，目标物均由同一个人手持，同一组数据一次连续采集，测量期间不移动灯具．")
h2(doc, "２．１　暗场读数与本底")
para(doc, "把装置放进纸箱并合上盖子，连续读取 ３１ 帧取中位数，Ｃ 通道为 ８０３ ｃｏｕｎｔｓ，Ｒ、Ｇ、Ｂ 分别为 ２０４、３２７、２３８ ｃｏｕｎｔｓ．"
 "该读数高于理想暗场的零值，来源于环境残余光和电路本底；后续距离测量以它作为暗场扣除，角度组另行采集、未扣暗场．")

h2(doc, "２．２　距离特性")
para(doc, "选择两种目标：Ａ４ 白纸（边长大于传感器孔径，视场内基本铺满）和 ３ ｃｍ 卡片（点目标）．每档保持距离不变连续采集一段，"
          "取稳定段全部帧的 Ｃ 通道中位数，已减暗场（净计数＝原始读数−８０３），结果如图 １ 和表 ２．")
picture(doc, "pub_distance.png", 7.2, "图 １　两种目标的距离特性（双对数坐标，净计数＝原始计数−８０３）")
para(doc, "在图 １ 的双对数坐标下，Ａ４ 纸在 ２７．８～１０．０ ｃｍ 区间取 ２７．８、２２．４、１７．２、１２．１、１０．０ ｃｍ 五档（净计数＝原始读数−暗场 ８０３）拟合，净计数与距离的 ０．５９ 次幂成反比，双对数空间 Ｒ²＝０．９９５；３ ｃｍ 卡片在 １２．２～５．９ ｃｍ 区间取 １２．２、８．７、５．９ ｃｍ 三档，与 １．９１ 次幂成反比，双对数空间 Ｒ²＝０．９６３，仍低于平方反比．拟合只在该区间内有效，不向整个工作距离外推．大目标铺满视场时，传感器接收到的辐照度主要取决于目标亮度和照明条件，距离变化的影响较小；小目标近似点源，立体角随距离平方减小，可以解释其指数大于 １，但 １．９１ 距平方反比仍有差距，只能视为经验近似．")
para(doc, "因此，本装置由 ＶＬ５３Ｌ０Ｘ 测量距离，颜色通道用于判断手势，不用颜色通道直接测距；上述幂律仅在所测目标与区间内成立．")
table(doc, ["距离／ｃｍ", "Ａ４ 纸／ｃｏｕｎｔｓ", "３ ｃｍ 卡片／ｃｏｕｎｔｓ"], [
    ["２７．８", "４０８０", "—"],
    ["２２．４", "４７３１", "—"],
    ["１７．２", "５６４９", "—"],
    ["１２．１", "６７３３", "—"],
    ["１０．０", "７４９１", "—"],
    ["１２．２", "—", "２１１"],
    ["８．７", "—", "３１６"],
    ["５．９", "—", "８３８"],
], widths=[2.8, 3.0, 3.2], total_cm=7.9, cap="表 ２　两种目标的距离特性（Ｃ 通道，已减暗场；净计数＝读数−８０３）", size=8.5)

h2(doc, "２．３　角度特性")
para(doc, "把 3 cm 卡片置于传感器前方约 15 cm 处，转动装置使光轴与卡片法线的夹角 θ 依次为 0°、15°、30°，每个角度各连续采集约 12 s（441～442 帧）．"
          "三组 VL53L0X 测距读数分别为 16.2、15.8、14.4 cm．该组在比表 2 更亮的照明下另行采集（拟合本底 α 约为暗场 803 counts 的 1.9 倍），故只比较同组内的相对变化；以下为未扣暗场的原始 C 通道读数：0°、15°、30° 依次为 2004、1974、1940 counts，逐角标准差为 1.8、5.6、4.5 counts，15° 的下降约为 5σ．"
          "两参数拟合 Ｃ＝α＋βｃｏｓθ 得 α＝１５５１ ｃｏｕｎｔｓ、β＝４４７ ｃｏｕｎｔｓ，Ｒ²＝０．９４，"
          "三点残差为 ＋６．３、－８．５、＋２．２ ｃｏｕｎｔｓ；改用 ｃｏｓ²θ 拟合 Ｒ²＝０．９５，三点不足以区分两种指数，仍取 ｃｏｓθ 形式．")
para(doc, "用各角度的全部帧估算不确定度：Ａ 类分量 ｕ_A＝ｓ／√ｎ 依次为 ０．０９、０．２７、０．２１ ｃｏｕｎｔｓ；"
          "读数分辨力为 １ ｃｏｕｎｔ，取半宽 ０．５ ｃｏｕｎｔ 按均匀分布得到 Ｂ 类分量 ｕ_B＝０．５／√３≈０．２９ ｃｏｕｎｔｓ；"
          "合成不确定度 ｕ_c＝√（ｕ_A²＋ｕ_B²）依次为 ０．３０、０．３９、０．３６ ｃｏｕｎｔｓ，均不超过 ０．４ ｃｏｕｎｔｓ，约为读数的 ０．０２％，"
          "远小于 ０° 到 ３０° 的 ６４ ｃｏｕｎｔｓ 下降，读数下降主要来自转角变化，而不是测量噪声．")
para(doc, "本底 α 约为调制 β 的 ３．５ 倍，卡片只贡献约 ２２％ 的读数（约 ６４ ｃｏｕｎｔｓ），测试较弱．"
          "手持卡片会使距离、角度同时变化；改为固定卡片、绕装置转轴旋转后，三组 ＴｏＦ 读数仍随转角由 １６．２ 降至 １４．４ ｃｍ，距离与角度未完全解耦．"
          "结果只说明角度响应与余弦一致，α、β 仅作半定量，尚不足作为完整标定．")

h2(doc, "２．４　噪声、饱和与帧率")
para(doc, "噪声：静止场景连续采 ３１ 帧，单帧标准差为 ３．２ ｃｏｕｎｔｓ．光强从约 ８００ ｃｏｕｎｔｓ 增加到约 ３２００ ｃｏｕｎｔｓ 时，"
          "时序标准差变化不大，更可能来自 ＡＤＣ 和读出电路，而不是散粒噪声．１２ 帧平均后标准差降到 ０．９ ｃｏｕｎｔｓ，因此判决使用 １２ 帧窗口．")
para(doc, "饱和：按器件手册，ＴＣＳ３４７２５ 四路输出均为 １６ 位计数[7]；强光下不加滤色片的 Ｃ 通道先达到满量程，Ｒ、Ｇ、Ｂ 随后饱和，窗口能量会失真．"
          "本文未对饱和区单独标定，只用中等照度数据，阈值仅适用于该照度范围．")
para(doc, "帧率：串口记录了 ７３５ 个帧间隔，其中 ６４３ 个为 ２７ ｍｓ，９２ 个为 ２９ ｍｓ，每 ８ 帧出现一次 ２９ ｍｓ（图 ２）．"
          "这与每 ８ 帧插入一次测距（约 ２０ ｍｓ）以及 Ｉ２Ｃ 读取的耗时相符．平均间隔为 ２７．２５ ｍｓ，对应 ３６．７ Ｈｚ，"
          "１２ 帧窗口实际为 ３２７ ｍｓ，比标称的 ３００ ｍｓ 长约 ９％，后文涉及窗口长度的地方均按 ３２７ ｍｓ 计算．")
picture(doc, "pub_timing.png", 7.2, "图 ２　实测帧间隔：每 ８ 帧出现一次 ２９ ｍｓ")
para(doc, "四组结果汇总于表 ３，可作为后面选择判决参数时的参考．")
table(doc, ["量", "结果/依据", "适用范围"], [
    ["暗场读数", "803", "后续测量本底"],
    ["距离指数", "0.59／1.91", "大／小目标"],
    ["角度响应", "余弦（三点定性）", "0°～30°"],
    ["噪声／12 帧", "3.2／0.9", "未见明显增大"],
    ["饱和", "手册：Ｃ 先满量程", "避免强光"],
    ["帧率／窗口", "36.7 Hz／327 ms", "每 8 帧插测距"],
], widths=[2.4, 3.4, 3.4], total_cm=7.9, cap="表 ３　特性测量汇总", size=8.5)

h1(doc, "３　演示装置的设计")
h2(doc, "３．１　总体结构")
para(doc, "两块开发板叠放：ESP32-S3 负责采集与判决，ESP32-C3 驱动 128×64 OLED、按键和蜂鸣器，并负责计时（图 ３）．"
          "两板之间只有一条 6 字节、1 Hz 的串口链路；装置由 USB 供电，接口设计为单个 USB-CDC 端口，所用器件均为常见分线板．装置外形与接口如图 5 所示．")
picture(doc, "pub_system.png", 6.2, "图 ３　装置的数据通路")

h2(doc, "３．２　判决量")
para(doc, "将 １２ 帧窗口内四路计数的一阶差分取绝对值后求和，记作窗口能量")
p = doc.add_paragraph()
p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(2)
p.paragraph_format.space_after = Pt(2)
p.paragraph_format.first_line_indent = Pt(0)
p.add_run().add_picture(os.path.join(FIG, "eq_tv.png"), width=Cm(7.4))
para(doc, "静止时四路读数只有几个 ｃｏｕｎｔｓ 的波动，动作时四路同时变化，因此窗口能量对绝对照度不敏感，对动作快慢比较敏感．"
          "表 ４ 是四组录制的统计结果：空场中位数为 ８５ ｃｏｕｎｔｓ，缓慢靠近或离开为 ６８ ｃｏｕｎｔｓ，"
          "６ ｃｍ 快挥在灯下和暗室中分别为 ４１５、３３７ ｃｏｕｎｔｓ，最大值分别为 １３１２、１０５５ ｃｏｕｎｔｓ．"
          "早期固件沿用 ４０００/１２０００ ｃｏｕｎｔｓ 的阈值，远高于实测窗口能量，实际从未触发；"
          "取缓慢组窗口能量最大值 １６３ 与快挥组中位数 ３３７～４１５ 之间的空隙，把 Ｔｓ＝３００ ｃｏｕｎｔｓ 作为事件级动作阈值："
          "连续出现 ＴＶ≥３００ 的窗口记为一段动作；并采用 1∶4 双阈值（无动作、候选、强快挥），取 Ｔｆ＝１２００ ｃｏｕｎｔｓ 作为强快挥确认阈值（图 ４）．")
table(doc, ["条件", "中位", "ｐ９０", "最大"], [
    ["空闲（手离开）", "８５", "９８", "１０８"],
    ["缓慢靠近／离开", "６８", "１０３", "１６３"],
    ["快挥 ６ ｃｍ（灯下）", "４１５", "７２８", "１３１２"],
    ["快挥 ６ ｃｍ（暗室）", "３３７", "６２８", "１０５５"],
], widths=[4.0, 1.5, 1.2, 1.2], total_cm=7.9, cap="表 ４　四组录制的窗口能量（ｃｏｕｎｔｓ）", size=8.5)
para(doc, "缓慢组无窗口达到 Ｔｓ，快挥组中位数为 ３３７～４１５ ｃｏｕｎｔｓ，且事件峰值窗口均超过 ３００ ｃｏｕｎｔｓ，故以 Ｔｓ 作事件级有无动作判据．"
          "快挥组中位数仍低于 Ｔｆ；只有灯下快挥的少数峰值窗口（最大 １３１２ ｃｏｕｎｔｓ）超过 Ｔｆ，可直判为强快挥，暗室最大 １０５５ ｃｏｕｎｔｓ 未达 Ｔｆ；"
          "其余窗口结合方向与峰值时序判定：比较 Ｃ 通道首帧与末帧的差值，首末差为正且读数整体上升时判为靠近，先升后降时判为挥手，先降后升时判为离开．")
picture(doc, "pub_threshold.png", 5.8, "图 ４　原固件阈值与重推阈值的比较（圆点为中位数，竖线至最大值）")

h2(doc, "３．３　交互与显示")
para(doc, "显示板（ESP32-C3）用于 128×64 OLED 倒计时显示、按键与蜂鸣器提示，DS3231 提供断电走时；"
          "主控（ESP32-S3）逐帧更新 12 帧滑窗判决，并按 1 Hz 将最近一次已确认事件的动作类别经 6 字节串口帧送至显示板，由显示板更新计时状态并给出开灯/遮光提示．"
          "上述交互与显示为硬件方案，本文实验只验证传感与判决部分；装置外形与接口见图 5，实物连接见图 6．")
picture(doc, "pub_device.png", 7.2, "图 ５　装置外形与接口示意")
picture(doc, "fig_device.jpg", 6.0, "图 ６　装置实物：主控板、传感器分线板与显示板")

h1(doc, "４　实验教学安排")
para(doc, "本实验目标是：掌握照度—计数标定和幂律拟合，了解暗场、饱和、帧率等因素的影响，并注意强光饱和对测量范围的限制；"
          "用实测参数完成小型手势演示装置．建议 ６ 学时：第一次特性测量（３ 学时），第二次安装演示（３ 学时）．"
          "器材列于表 ５，除万用表和电脑外均可复用．")
table(doc, ["器材", "数量", "用途"], [
    ["颜色传感器分线板", "１", "ＴＣＳ３４７２５"],
    ["测距分线板", "１", "ＶＬ５３Ｌ０Ｘ"],
    ["心率/时钟模块", "各 １", "ＭＡＸ３０１０２／ＤＳ３２３１"],
    ["主控板／显示板", "各 １", "ＥＳＰ３２-Ｓ３／Ｃ３"],
    ["ＯＬＥＤ 屏", "１", "１２８×６４，Ｉ２Ｃ"],
    ["电脑/照度计/万用表", "各 １", "实验室现有"],
], widths=[3.4, 1.4, 4.2], total_cm=7.9, cap="表 ５　实验器材清单", size=8.5)
para(doc, "步骤如下：测量暗场并判断读数来源；用大、小目标测距离特性并比较拟合指数；"
          "转动装置测角度特性并记录 ＴｏＦ；参考中位数与空隙设定参数，课堂测试目标为 ２０ 次独立试次判对 １８ 次以上．")
para(doc, "思考题：（１）为什么大目标的距离指数明显小于 ２？（２）挡住窗口后读数反而升高说明什么？（３）实际帧率比标称低 ９％，"
          "对 １２ 帧窗口和实验数据有何影响？（４）若把 Ｃ 通道换成 Ｒ 通道，阈值如何重选？")

h1(doc, "５　结　论")
_p5 = para(doc, "本文用 ＴＣＳ３４７２５ 测量了颜色传感器在暗场、距离和倾角下的读数，以及噪声和帧率等特性，"
               "据此确定手势判决阈值，做成桌面计时演示装置．")
_p5.add_run().add_break(WD_BREAK.COLUMN)
para(doc, "实验中有两个现象值得注意：暗场读数 ８０３ ｃｏｕｎｔｓ 高于理想零值，需作本底扣除；"
          "手持卡片时距离、角度同时变化，改为固定卡片、转动装置后，ＴｏＦ 仍随转角变化，两者未完全分开．"
          "")
para(doc, "阈值来自单个操作者、单场景的录制，换人、换场景或改变光照后可能发生漂移；后续需要增加测试人数和不同光照条件，"
          "并比较用不同颜色通道判决时的稳定性．本文完成了测量、标定与判决验证，显示与交互为硬件方案；装置所用器件均为常见分线板，"
          "适合作为基础实验向电子设计过渡的综合性题目．")

h1(doc, "参考文献：")
refs = [
    "代如成, 张宪峰, 邱正明, 等. 传感器系列实验的设计[J]. 物理实验, 2017, 37(1): 23-28.",
    "李昂, 王天会, 汪亮, 等. 工科物理实验教学中传感器应用实验综述[J]. 实验室研究与探索, 2017, 36(3): 217-220.",
    "罗志高. 传感器原理与应用实验设计与实现[J]. 大学物理实验, 2020, 33(6): 39-42.",
    "唐自豪, 李鹏, 钱耀, 等. 两级式太阳跟踪数字光电传感器设计[J]. 仪表技术与传感器, 2017(10): 1-6.",
    "WOODSTOCK T K, KARLICEK R F. RGB color sensors for occupant detection: an alternative to PIR sensors[J]. IEEE Sensors Journal, 2020, 20(20): 12364-12373.",
    "李加定, 万若楠, 曾庆瑞. 基于光敏电阻的太阳能板光源自动跟踪演示装置[J]. 物理实验, 2022, 42(11): 37-41.",
    "ams AG. TCS3472 color light-to-digital converter with IR filter: Datasheet[Z]. 2016.",
    "STMicroelectronics. VL53L0X time-of-flight ranging sensor: Datasheet[Z]. 2016.",
    "Maxim Integrated. MAX30102 high-sensitivity pulse oximeter and heart-rate sensor: Datasheet[Z]. 2018.",
]
for i, t in enumerate(refs, 1):
    runs(doc, [("[%d] " % i, SONG, False), (t, SONG, False)],
         size=8, indent=0, after=1, spacing=1.0)


# ---------- 英文摘要：通栏一节 ----------
sec_en = doc.add_section(WD_SECTION.CONTINUOUS)
sec_en.page_width, sec_en.page_height = Cm(21.0), Cm(29.7)
sec_en.top_margin, sec_en.bottom_margin = Cm(1.4), Cm(1.8)
sec_en.left_margin, sec_en.right_margin = Cm(1.8), Cm(1.8)
sec_en.header.is_linked_to_previous = True
two_col(sec_en, num=1)
en = [
    ("A Tabletop Gesture Timer Demonstration Device", 13, True, WD_ALIGN_PARAGRAPH.CENTER),
    ("Based on a Four-Channel Color Sensor", 13, True, WD_ALIGN_PARAGRAPH.CENTER),
    ("TANG Haolong, ZHANG Jie, LI Jinzhe, TAN Tao", 10.5, False, WD_ALIGN_PARAGRAPH.CENTER),
    ("(College of Physics, Chengdu University of Technology, Chengdu 610059, China)", 9, False, WD_ALIGN_PARAGRAPH.CENTER),
]
for t, sz, bold, al in en:
    p = doc.add_paragraph(); p.alignment = al
    if t.startswith("A Tabletop"):
        p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(1); p.paragraph_format.line_spacing = 1.0
    r = p.add_run(t); r.font.size = Pt(sz); r.bold = bold
    r.font.name = "Times New Roman"
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
abs_en = ("Abstract: A four-channel RGBC sensor (TCS34725) is characterized for a tabletop gesture timer. "
          "Two stacked ESP32 boards are used: an ESP32-S3 acquires the data and makes the gesture decision, "
          "while an ESP32-C3 drives a 128×64 OLED display, scans the keys, sounds the buzzer and keeps time. "
          "The boards communicate over a single 6-byte, 1 Hz serial link. The decision variable is the sum of the absolute "
          "first differences of the four channels within a 12-frame window, with thresholds of 300 and 1200 counts. "
          "The C-channel dark reading is 803 counts. For an A4 sheet larger than the aperture, the net reading follows a power "
          "law with exponent −0.59 (27.8–10.0 cm, R²=0.995); for a 3 cm card, −1.91 (12.2–5.9 cm, R²=0.963). "
          "With the card fixed, the device is rotated to θ = 0°, 15° and 30°, where θ is "
          "the angle between the optical axis and the card normal; the raw C-channel readings are 2004, 1974 and 1940 counts, "
          "consistent with a cosine law. The ToF reading falls from 16.2 to 14.4 cm, so distance and "
          "angle are not fully separated and the cosine result is semi-quantitative. At the measured frame rate of 36.7 Hz, a 12-frame window is 327 ms; the single-frame "
          "noise is 3.2 counts. According to the datasheet, under strong light the C channel saturates first, followed by R, G "
          "and B; measurements were made at moderate illuminance.")
kw_en = "Keywords: color sensor; window energy; contact-free interaction; sensor experiment; demonstration device"
for t in (abs_en, kw_en):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(1); p.paragraph_format.line_spacing = 1.0
    r = p.add_run(t); r.font.size = Pt(8.0)
    r.font.name = "Times New Roman"
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")

try:
    doc.save(OUT)
    print("saved", OUT, os.path.getsize(OUT))
except PermissionError:
    out2 = OUT.replace(".docx", "（新版）.docx")
    doc.save(out2)
    print("locked, saved", out2, os.path.getsize(out2))
