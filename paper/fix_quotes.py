"""把 .tex 里成对的直引号 "..." 改成中文弯引号 “...”。

XeLaTeX/ctex 在中文语境下会把直引号两边都渲染成 ”，是引号错误的根因。
用法：python fix_quotes.py <file.tex>
"""
import pathlib
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')

p = pathlib.Path(sys.argv[1])
t = p.read_text(encoding='utf-8')
n = len(re.findall(r'"([^"]*)"', t))
new = re.sub(r'"([^"]*)"', lambda m: '“' + m.group(1) + '”', t)
p.write_text(new, encoding='utf-8')
print(f'{p.name}: {n} pairs -> curly; remaining straight = {new.count(chr(34))}')
