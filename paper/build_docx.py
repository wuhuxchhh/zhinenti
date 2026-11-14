"""
从 paper_teaching.tex 生成 Word 文档（pandoc + XML 后处理）。

为什么不用 PDF→DOCX：PDF 里没有语义结构，转换器只能靠 OCR 和启发式猜，
公式会变成位图、图的坐标轴标签会被 OCR 成乱码、分页也会塌。
从 .tex 直接生成则得到：可编辑的 Word 公式对象、原图逐字节嵌入、正确分页。

pandoc 不做的事，这里补上：
  1. \\eqref / \\ref  -> 真实编号（pandoc 不解析 \\eqref）
  2. 公式编号 (1)-(6)  -> 居中公式 + 右对齐编号（Word 原生 tab 布局）
  3. 章节号 1 / 2.1
  4. 图题 "图 N: "
  5. "Abstract" -> "摘要"，补 "参考文献" 标题
  6. A4 页面 + 页眉页脚 + 中文字体

用法：python build_docx.py
产物：paper_teaching_word.docx
"""
import os
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

ROOT = Path(__file__).resolve().parent
TEX = ROOT / 'paper_teaching.tex'
OUT = ROOT / 'paper_teaching_word.docx'
WORK = ROOT / '_build'

PANDOC_DIR = Path(r'C:\Users\ASUS\AppData\Local\Pandoc')
PANDOC = PANDOC_DIR / 'pandoc.exe'

# 版面参数：A4，与 LaTeX 版的文字块宽度对齐
PG_W, PG_H = 11906, 16838          # twips
MARGIN_LR, MARGIN_TB = 1556, 1440
TEXT_W = PG_W - 2 * MARGIN_LR       # 8794
CENTER_TAB = TEXT_W // 2

HEADER_L = 'RGBC 时序反射率·本科光学实验'
HEADER_R = '教学路线版'


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        print(r.stdout[-3000:])
        print(r.stderr[-3000:], file=sys.stderr)
        raise SystemExit(f'命令失败: {" ".join(map(str, cmd))}')
    return r


# ---------------------------------------------------------------- 1. 预处理 tex
def build_label_maps(tex):
    eqs = re.findall(r'\\begin\{equation\}.*?\\label\{([^}]+)\}', tex, re.S)
    figs = re.findall(r'\\begin\{figure\}.*?\\label\{([^}]+)\}', tex, re.S)
    return ({k: i + 1 for i, k in enumerate(eqs)},
            {k: i + 1 for i, k in enumerate(figs)})


def preprocess_tex():
    tex = TEX.read_text(encoding='utf-8')
    eq_map, fig_map = build_label_maps(tex)

    def eqref(m):
        lab = m.group(1)
        if lab not in eq_map:
            raise SystemExit(f'未知的 eqref 标签: {lab}')
        return f'({eq_map[lab]})'

    def ref(m):
        lab = m.group(1)
        if lab not in fig_map:
            raise SystemExit(f'未知的 ref 标签: {lab}')
        return str(fig_map[lab])

    out = re.sub(r'\\eqref\{([^}]+)\}', eqref, tex)
    out = re.sub(r'\\ref\{([^}]+)\}', ref, out)
    return out, eq_map, fig_map


# ---------------------------------------------------------------- 2. pandoc
def run_pandoc(pp_tex):
    WORK.mkdir(exist_ok=True)
    dst = WORK / 'pandoc_raw.docx'
    env = dict(os.environ)
    env['PATH'] = str(PANDOC_DIR) + os.pathsep + env.get('PATH', '')
    run([str(PANDOC), str(pp_tex), '-o', str(dst),
         f'--resource-path={ROOT}', '--citeproc',
         f'--bibliography={ROOT / "references.bib"}'], env=env)
    return dst


# ---------------------------------------------------------------- 3. 后处理
W_NS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
R_NS = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'


def fix_equations(doc, n_eq):
    """把每个 oMathPara 段落改成：居中公式 + 右对齐编号 (N)。"""
    out, idx, cnt = [], 0, 0
    pos = 0
    for m in re.finditer(r'<w:p\b[^>]*>.*?</w:p>', doc, re.S):
        p = m.group(0)
        if '<m:oMathPara>' not in p:
            continue
        cnt += 1
        if cnt > n_eq:
            break
        mm = re.search(r'<m:oMath>.*?</m:oMath>', p, re.S)
        if not mm:
            continue
        math = mm.group(0)

        # 保留原 pPr，追加 tab stop
        if '<w:pPr>' in p:
            tabs = (f'<w:tabs><w:tab w:val="center" w:pos="{CENTER_TAB}"/>'
                    f'<w:tab w:val="right" w:pos="{TEXT_W}"/></w:tabs>')
            newp = p.replace('</w:pPr>', tabs + '</w:pPr>', 1)
            # 去掉 oMathPara 外壳，只留行内 oMath
            newp = newp.replace(re.search(r'<m:oMathPara>.*?</m:oMathPara>', newp, re.S).group(0),
                                math, 1)
        else:
            newp = (f'<w:p><w:pPr><w:tabs><w:tab w:val="center" w:pos="{CENTER_TAB}"/>'
                    f'<w:tab w:val="right" w:pos="{TEXT_W}"/></w:tabs></w:pPr>{math}</w:p>')

        # 公式前跳到居中制表位，后跳到右制表位写编号
        newp = newp.replace(math,
                            '<w:r><w:tab/></w:r>' + math +
                            f'<w:r><w:tab/><w:t>({cnt})</w:t></w:r>', 1)

        out.append(doc[pos:m.start()])
        out.append(newp)
        pos = m.end()
        idx = cnt
    out.append(doc[pos:])
    return ''.join(out), idx


def add_heading_numbers(doc):
    """Heading1 -> '1 ', Heading2 -> '2.1 '。"""
    state = {'h1': 0, 'h2': 0}
    cnt = {'n': 0}

    def repl(m):
        p = m.group(0)
        m2 = re.search(r'<w:pStyle w:val="Heading(\d)"\s*/>', p)
        if not m2:
            return p
        lvl = int(m2.group(1))
        if lvl == 1:
            state['h1'] += 1
            state['h2'] = 0
            label = f'{state["h1"]} '
        elif lvl == 2:
            state['h2'] += 1
            label = f'{state["h1"]}.{state["h2"]} '
        else:
            return p
        # 在第一个 <w:t> 前插入编号
        tm = re.search(r'(<w:t(?: [^>]*)?>)(.*?)(</w:t>)', p, re.S)
        if not tm:
            return p
        return p[:tm.start(2)] + label + tm.group(2) + p[tm.end(2):]

    return re.sub(r'<w:p\b[^>]*>.*?</w:p>', repl, doc, flags=re.S)


def add_figure_numbers(doc, n_fig):
    """ImageCaption 段落加 '图 N: ' 前缀。"""
    cnt = {'i': 0}

    def repl(m):
        p = m.group(0)
        if 'ImageCaption' not in p:
            return p
        cnt['i'] += 1
        if cnt['i'] > n_fig:
            return p
        tm = re.search(r'(<w:t(?: [^>]*)?>)(.*?)(</w:t>)', p, re.S)
        if not tm:
            return p
        return p[:tm.start(2)] + f'图 {cnt["i"]}: ' + tm.group(2) + p[tm.end(2):]

    return re.sub(r'<w:p\b[^>]*>.*?</w:p>', repl, doc, flags=re.S)


def fix_abstract_and_refs(doc):
    doc = doc.replace('<w:t xml:space="preserve">Abstract</w:t>',
                      '<w:t xml:space="preserve">摘要</w:t>')

    # 参考文献标题：插在 Bibliography 段落之前（章节编号已跑完，不会被编号）
    m = re.search(r'<w:p\b[^>]*>(?:(?!</w:p>).)*?Bibliography(?:(?!</w:p>).)*?</w:p>', doc, re.S)
    if m:
        head = ('<w:p><w:pPr><w:pStyle w:val="Heading1"/></w:pPr>'
                '<w:r><w:t>参考文献</w:t></w:r></w:p>')
        doc = doc[:m.start()] + head + doc[m.start():]
    return doc


def set_page_and_refs(doc, hdr_id, ftr_id):
    sect = ('<w:sectPr>'
            f'<w:headerReference w:type="default" r:id="{hdr_id}"/>'
            f'<w:footerReference w:type="default" r:id="{ftr_id}"/>'
            f'<w:pgSz w:w="{PG_W}" w:h="{PG_H}"/>'
            f'<w:pgMar w:top="{MARGIN_TB}" w:right="{MARGIN_LR}" w:bottom="{MARGIN_TB}"'
            f' w:left="{MARGIN_LR}" w:header="851" w:footer="992" w:gutter="0"/>'
            '<w:cols w:space="425"/>'
            '<w:docGrid w:type="lines" w:linePitch="312"/>'
            '</w:sectPr>')
    doc = re.sub(r'<w:sectPr>.*?</w:sectPr>', sect, doc, count=1, flags=re.S)
    return doc


def set_fonts(styles):
    """把主题字体换成显式中英文字体。"""
    subs = [
        ('w:asciiTheme="majorHAnsi"', 'w:ascii="Times New Roman"'),
        ('w:hAnsiTheme="majorHAnsi"', 'w:hAnsi="Times New Roman"'),
        ('w:eastAsiaTheme="majorEastAsia"', 'w:eastAsia="黑体"'),
        ('w:asciiTheme="minorHAnsi"', 'w:ascii="Times New Roman"'),
        ('w:hAnsiTheme="minorHAnsi"', 'w:hAnsi="Times New Roman"'),
        ('w:eastAsiaTheme="minorEastAsia"', 'w:eastAsia="宋体"'),
    ]
    for a, b in subs:
        styles = styles.replace(a, b)
    return styles


HEADER_XML = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:hdr xmlns:w="{w}" xmlns:r="{r}">
  <w:p>
    <w:pPr>
      <w:tabs><w:tab w:val="right" w:pos="{tab}"/></w:tabs>
      <w:pBdr><w:bottom w:val="single" w:sz="4" w:space="1" w:color="auto"/></w:pBdr>
      <w:rPr><w:sz w:val="18"/><w:szCs w:val="18"/></w:rPr>
    </w:pPr>
    <w:r><w:rPr><w:sz w:val="18"/><w:szCs w:val="18"/></w:rPr><w:t>{hl}</w:t></w:r>
    <w:r><w:rPr><w:sz w:val="18"/></w:rPr><w:tab/></w:r>
    <w:r><w:rPr><w:sz w:val="18"/><w:szCs w:val="18"/></w:rPr><w:t>{hr}</w:t></w:r>
  </w:p>
</w:hdr>'''

FOOTER_XML = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:ftr xmlns:w="{w}" xmlns:r="{r}">
  <w:p>
    <w:pPr><w:jc w:val="center"/><w:rPr><w:sz w:val="18"/></w:rPr></w:pPr>
    <w:r><w:rPr><w:sz w:val="18"/></w:rPr><w:fldChar w:fldCharType="begin"/></w:r>
    <w:r><w:rPr><w:sz w:val="18"/></w:rPr><w:instrText xml:space="preserve"> PAGE </w:instrText></w:r>
    <w:r><w:rPr><w:sz w:val="18"/></w:rPr><w:fldChar w:fldCharType="separate"/></w:r>
    <w:r><w:rPr><w:sz w:val="18"/></w:rPr><w:t>1</w:t></w:r>
    <w:r><w:rPr><w:sz w:val="18"/></w:rPr><w:fldChar w:fldCharType="end"/></w:r>
  </w:p>
</w:ftr>'''


def next_rid(rels):
    n = max([int(x) for x in re.findall(r'Id="rId(\d+)"', rels)] or [0])
    return n + 1


def postprocess(raw_docx, out_docx, n_eq, n_fig):
    WORK.mkdir(exist_ok=True)
    ext = WORK / 'x'
    if ext.exists():
        shutil.rmtree(ext)
    ext.mkdir()
    with zipfile.ZipFile(raw_docx) as z:
        z.extractall(ext)

    dpath = ext / 'word' / 'document.xml'
    doc = dpath.read_text(encoding='utf-8')

    doc, n_done = fix_equations(doc, n_eq)
    doc = add_heading_numbers(doc)
    doc = add_figure_numbers(doc, n_fig)
    doc = fix_abstract_and_refs(doc)

    rels_path = ext / 'word' / '_rels' / 'document.xml.rels'
    rels = rels_path.read_text(encoding='utf-8')
    hid, fid = f'rId{next_rid(rels)}', f'rId{next_rid(rels) + 1}'
    rels = rels.replace('</Relationships>',
                        f'<Relationship Id="{hid}" Type="{R_NS}/header" Target="header1.xml"/>'
                        f'<Relationship Id="{fid}" Type="{R_NS}/footer" Target="footer1.xml"/>'
                        '</Relationships>')
    rels_path.write_text(rels, encoding='utf-8')

    doc = set_page_and_refs(doc, hid, fid)
    dpath.write_text(doc, encoding='utf-8')

    spath = ext / 'word' / 'styles.xml'
    spath.write_text(set_fonts(spath.read_text(encoding='utf-8')), encoding='utf-8')

    (ext / 'word' / 'header1.xml').write_text(
        HEADER_XML.format(w=W_NS, r=R_NS, tab=TEXT_W, hl=HEADER_L, hr=HEADER_R),
        encoding='utf-8')
    (ext / 'word' / 'footer1.xml').write_text(
        FOOTER_XML.format(w=W_NS, r=R_NS), encoding='utf-8')

    ct_path = ext / '[Content_Types].xml'
    ct = ct_path.read_text(encoding='utf-8')
    ct = ct.replace('</Types>',
                    '<Override PartName="/word/header1.xml" ContentType="application/vnd.'
                    'openxmlformats-officedocument.wordprocessingml.header+xml"/>'
                    '<Override PartName="/word/footer1.xml" ContentType="application/vnd.'
                    'openxmlformats-officedocument.wordprocessingml.footer+xml"/>'
                    '</Types>')
    ct_path.write_text(ct, encoding='utf-8')

    if out_docx.exists():
        out_docx.unlink()
    with zipfile.ZipFile(out_docx, 'w', zipfile.ZIP_DEFLATED) as z:
        for f in sorted(ext.rglob('*')):
            if f.is_file():
                z.write(f, f.relative_to(ext).as_posix())
    return n_done


def main():
    pp, eq_map, fig_map = preprocess_tex()
    WORK.mkdir(exist_ok=True)
    pp_tex = WORK / 'paper_teaching_pp.tex'
    pp_tex.write_text(pp, encoding='utf-8')
    print(f'标签解析: 公式 {len(eq_map)} 个, 图 {len(fig_map)} 个')

    raw = run_pandoc(pp_tex)
    n = postprocess(raw, OUT, len(eq_map), len(fig_map))
    print(f'公式编号: {n}/{len(eq_map)}')
    print(f'产物: {OUT}  ({OUT.stat().st_size:,} bytes)')


if __name__ == '__main__':
    main()
