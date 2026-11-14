"""把 Claude Code 会话 jsonl 转成可读 markdown 交接文档。

用法：python jsonl_to_md.py <in.jsonl> <out.md>
提取：用户消息、助手文本回复、工具调用名、文件读写记录。
丢弃：工具返回的大 blob（stdout 全量），只留长度摘要。
"""
import json
import pathlib
import sys

sys.stdout.reconfigure(encoding='utf-8')


def text_of(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for c in content:
            if not isinstance(c, dict):
                continue
            if c.get('type') == 'text':
                parts.append(c.get('text', ''))
        return '\n'.join(parts)
    return ''


def main():
    src = pathlib.Path(sys.argv[1])
    dst = pathlib.Path(sys.argv[2])
    out = []
    out.append('# Claude Code 会话记录（自动导出）\n')
    out.append(f'- 源文件：`{src}`\n')
    out.append('- 格式：jsonl → markdown，仅保留对话正文与工具调用概要\n\n---\n')

    n_user = n_asst = n_tool = 0
    for line in src.read_text(encoding='utf-8', errors='replace').splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            rec = json.loads(line)
        except Exception:
            continue
        t = rec.get('type')
        msg = rec.get('message') or {}
        role = msg.get('role')

        if t == 'user' and role == 'user':
            body = text_of(msg.get('content'))
            if body.strip().startswith('<'):
                continue          # 工具结果 / system-reminder
            if not body.strip():
                continue
            n_user += 1
            out.append(f'\n## 👤 用户 [{n_user}]\n\n{body.strip()}\n')

        elif t == 'assistant' and role == 'assistant':
            body = text_of(msg.get('content'))
            if body.strip():
                n_asst += 1
                out.append(f'\n## 🤖 助手 [{n_asst}]\n\n{body.strip()}\n')
            for c in (msg.get('content') or []):
                if isinstance(c, dict) and c.get('type') == 'tool_use':
                    n_tool += 1
                    name = c.get('name', '?')
                    inp = c.get('input', {}) or {}
                    hint = ''
                    if name in ('Bash',):
                        hint = ' '.join(str(inp.get('command', '')).split())[:300]
                    elif name in ('Read', 'Write', 'Edit', 'NotebookEdit'):
                        hint = str(inp.get('file_path', ''))
                    elif name in ('Grep', 'Glob'):
                        hint = f"{inp.get('pattern', '')} @ {inp.get('path', '')}"
                    elif name == 'Agent':
                        hint = str(inp.get('description', ''))
                    else:
                        hint = ' '.join(str(inp.get(k, '')) for k in list(inp)[:2])[:200]
                    out.append(f'<details><summary>🔧 <code>{name}</code></summary>\n\n'
                               f'`{hint}`\n\n</details>\n')

    out.append(f'\n---\n\n*共 {n_user} 条用户消息、{n_asst} 条助手回复、{n_tool} 次工具调用*\n')
    dst.write_text('\n'.join(out), encoding='utf-8')
    print(f'{dst}  ({dst.stat().st_size:,} bytes)  user={n_user} asst={n_asst} tools={n_tool}')


if __name__ == '__main__':
    main()
