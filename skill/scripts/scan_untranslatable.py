#!/usr/bin/env python3
"""扫描 Ren'Py 游戏脚本，找出引擎大概率不会自动提取的可翻译文本。

用法:
    python scan_untranslatable.py <游戏根目录 | game目录> [-o report.md] [--csv out.csv]

只读，不改任何文件。默认跳过 game/tl/ 下的翻译文件。
"""
from __future__ import annotations

import argparse
import csv
import os
import re
import sys

SKIP_DIRS = {"tl", "cache", "saves", "__pycache__"}

# (kind, 正则, 说明)
PATTERNS = [
    ("Character", re.compile(r'\bCharacter\s*\(\s*(["\'])(.+?)\1'),
     "角色名，不会自动提取"),
    ("text", re.compile(r'(?<![\w."\'])\btext\s+(["\'])(.+?)\1'),
     "文本框外的文字"),
    ("textbutton", re.compile(r'\btextbutton\s+(["\'])(.+?)\1'),
     "文字按钮"),
    ("tooltip", re.compile(r'\btooltip\s+(["\'])(.+?)\1'),
     "悬停提示"),
    ("renpy.input", re.compile(r'\brenpy\.input\s*\(\s*(["\'])(.+?)\1'),
     "输入提示语"),
    ("renpy.notify", re.compile(r'\brenpy\.notify\s*\(\s*(["\'])(.+?)\1'),
     "操作提示"),
    ("var-default", re.compile(r'^\s*default\s+\w+\s*=\s*(["\'])(.+?)\1'),
     "文本变量默认值"),
    ("var-define", re.compile(r'^\s*define\s+\w+\s*=\s*(["\'])(.+?)\1'),
     "文本变量定义"),
    ("var-assign", re.compile(r'^\s*\$\s*\w+\s*=\s*(["\'])(.+?)\1'),
     "运行时赋值的文本变量"),
]

WRAPPED = re.compile(r'(_\(|__\()\s*["\']')
TRANSLATE_LINE = re.compile(r'^\s*translate\s+\w+')


def iter_rpy(root: str):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d.lower() not in SKIP_DIRS]
        for name in filenames:
            if name.lower().endswith(".rpy"):
                yield os.path.join(dirpath, name)


def strip_comment(line: str) -> str:
    """粗粒度去注释：只处理行首 # 与不在引号内的 #。"""
    out, quote = [], None
    for ch in line:
        if quote:
            out.append(ch)
            if ch == quote:
                quote = None
            continue
        if ch in "\"'":
            quote = ch
            out.append(ch)
            continue
        if ch == "#":
            break
        out.append(ch)
    return "".join(out)


def scan(root: str):
    findings = []
    for path in iter_rpy(root):
        rel = os.path.relpath(path, root)
        with open(path, encoding="utf-8-sig", errors="replace") as fh:
            for lineno, raw in enumerate(fh, 1):
                code = strip_comment(raw)
                if not code.strip():
                    continue
                if TRANSLATE_LINE.match(code):
                    continue
                if WRAPPED.search(code):
                    continue  # 已用 _() / __() 包裹
                for kind, pattern, note in PATTERNS:
                    m = pattern.search(code)
                    if not m:
                        continue
                    text = m.group(2).strip()
                    if not text:
                        continue
                    findings.append({
                        "file": rel,
                        "line": lineno,
                        "kind": kind,
                        "text": text,
                        "note": note,
                        "code": code.strip()[:160],
                    })
                    break
    return findings


def write_markdown(findings, out_path: str, root: str):
    lines = [
        "# 可能未被自动提取的文本清单",
        "",
        f"- 扫描根目录：`{root}`",
        f"- 命中条数：{len(findings)}",
        "",
        "修复方式：在源文件里给字符串包上 `_( )` 后重新生成翻译文件；"
        "或手工写入 `translate <lang> strings:` 的 `old`/`new`。",
        "",
    ]
    if not findings:
        lines.append("没有命中。")
    else:
        lines += ["| 文件 | 行 | 类型 | 文本 | 说明 |", "|---|---:|---|---|---|"]
        for f in findings:
            text = f["text"].replace("|", "\\|")[:80]
            lines.append(
                f"| `{f['file']}` | {f['line']} | {f['kind']} | {text} | {f['note']} |"
            )
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")


def main(argv=None):
    ap = argparse.ArgumentParser(description="扫描 Ren'Py 脚本中未被自动提取的可翻译文本")
    ap.add_argument("root", help="游戏根目录或 game 目录")
    ap.add_argument("-o", "--output", help="输出 Markdown 报告路径")
    ap.add_argument("--csv", dest="csv_path", help="输出 CSV 路径")
    args = ap.parse_args(argv)

    root = args.root
    if not os.path.isdir(root):
        print(f"目录不存在: {root}", file=sys.stderr)
        return 2

    # 自动下沉到 game/ 目录
    inner = os.path.join(root, "game")
    if os.path.isdir(inner) and not os.path.basename(os.path.normpath(root)) == "game":
        root = inner

    findings = scan(root)
    print(f"扫描 {root}: 命中 {len(findings)} 条")

    for f in findings[:20]:
        print(f"  {f['file']}:{f['line']}  [{f['kind']}]  {f['text'][:60]}")
    if len(findings) > 20:
        print(f"  ... 另有 {len(findings) - 20} 条")

    if args.output:
        write_markdown(findings, args.output, root)
        print(f"报告已写入 {args.output}")
    if args.csv_path:
        with open(args.csv_path, "w", encoding="utf-8-sig", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=["file", "line", "kind", "text", "note", "code"])
            w.writeheader()
            w.writerows(findings)
        print(f"CSV 已写入 {args.csv_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
