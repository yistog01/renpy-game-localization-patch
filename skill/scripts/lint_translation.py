#!/usr/bin/env python3
"""校验 Ren'Py 翻译文件（game/tl/<lang>/*.rpy）。

检查项：
  1. Tab 缩进（Ren'Py 第一原则：只能用空格）
  2. 行内双引号不配对
  3. { } 样式标签未闭合
  4. translate 指令的语言名与 --lang 不一致
  5. old / new 不配对，重复 old
  6. 空译文（new 后为空串）

用法:
    python lint_translation.py <game/tl/chinese> [--lang chinese] [--json report.json] [--quiet]

退出码：0 无问题；1 有问题；2 参数/路径错误。
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

TRANSLATE_RE = re.compile(r'^\s*translate\s+(\w+)\b')
OLD_RE = re.compile(r'^\s*old\s+(["\'])(.*)\1\s*$')
NEW_RE = re.compile(r'^\s*new\s+(["\'])(.*)\1\s*$')


def count_quotes(line: str) -> int:
    """统计未转义的双引号数量（忽略 # 后的注释）。"""
    out, quote, escaped = 0, None, False
    for ch in line:
        if escaped:
            escaped = False
            continue
        if ch == "\\":
            escaped = True
            continue
        if ch == '"':
            out += 1
        if ch == "#" and quote is None:
            break
    return out


def brace_balance(line: str) -> int:
    """统计 {} 平衡；忽略 {{ }} 转义写法。"""
    line = line.replace("{{", "").replace("}}", "")
    return line.count("{") - line.count("}")


def lint(path: str, want_lang: str | None):
    issues = []
    old_seen: dict[str, int] = {}
    pending_old = None  # (行号, 文本)

    with open(path, encoding="utf-8-sig", errors="replace") as fh:
        for lineno, raw in enumerate(fh, 1):
            line = raw.rstrip("\n")

            if "\t" in line:
                issues.append({
                    "line": lineno, "level": "error", "rule": "tab-indent",
                    "detail": "包含 Tab 字符，Ren'Py 无法启动",
                    "code": line.strip()[:120],
                })

            if count_quotes(line) % 2 != 0:
                issues.append({
                    "line": lineno, "level": "error", "rule": "quote-pair",
                    "detail": "双引号数量为奇数", "code": line.strip()[:120],
                })

            bal = brace_balance(line)
            if bal != 0:
                issues.append({
                    "line": lineno, "level": "error", "rule": "brace-balance",
                    "detail": f"花括号不平衡（差 {bal}）", "code": line.strip()[:120],
                })

            m = TRANSLATE_RE.match(line)
            if m and want_lang and m.group(1) != want_lang:
                issues.append({
                    "line": lineno, "level": "warn", "rule": "lang-mismatch",
                    "detail": f"语言名为 {m.group(1)}，期望 {want_lang}",
                    "code": line.strip()[:120],
                })

            mo = OLD_RE.match(line)
            if mo:
                if pending_old is not None:
                    issues.append({
                        "line": pending_old[0], "level": "error", "rule": "old-without-new",
                        "detail": f"old 缺少对应的 new（old: {pending_old[1][:60]}）",
                        "code": "",
                    })
                text = mo.group(2)
                if text in old_seen:
                    issues.append({
                        "line": lineno, "level": "error", "rule": "duplicate-old",
                        "detail": f"old 重复（首次出现在第 {old_seen[text]} 行），会导致游戏无法启动",
                        "code": line.strip()[:120],
                    })
                else:
                    old_seen[text] = lineno
                pending_old = (lineno, text)
                continue

            mn = NEW_RE.match(line)
            if mn:
                if pending_old is None:
                    issues.append({
                        "line": lineno, "level": "error", "rule": "new-without-old",
                        "detail": "new 前没有 old", "code": line.strip()[:120],
                    })
                else:
                    if mn.group(2).strip() == "":
                        issues.append({
                            "line": lineno, "level": "warn", "rule": "empty-new",
                            "detail": f"空译文（old: {pending_old[1][:60]}）",
                            "code": line.strip()[:120],
                        })
                    pending_old = None
                continue

    if pending_old is not None:
        issues.append({
            "line": pending_old[0], "level": "error", "rule": "old-without-new",
            "detail": f"文件末尾 old 缺少 new（old: {pending_old[1][:60]}）", "code": "",
        })
    return issues


def main(argv=None):
    ap = argparse.ArgumentParser(description="校验 Ren'Py 翻译文件")
    ap.add_argument("target", help="game/tl/<lang> 目录")
    ap.add_argument("--lang", help="期望的语言名，如 chinese")
    ap.add_argument("--json", dest="json_path", help="输出 JSON 报告")
    ap.add_argument("--quiet", action="store_true", help="只输出汇总")
    args = ap.parse_args(argv)

    if not os.path.isdir(args.target):
        print(f"目录不存在: {args.target}", file=sys.stderr)
        return 2

    files = []
    for name in sorted(os.listdir(args.target)):
        if name.lower().endswith(".rpy"):
            files.append(os.path.join(args.target, name))
    if not files:
        print(f"{args.target} 下没有 .rpy 文件", file=sys.stderr)
        return 2

    report, total = {}, 0
    for path in files:
        issues = lint(path, args.lang)
        if issues:
            report[os.path.basename(path)] = issues
            total += len(issues)

    errors = sum(1 for v in report.values() for i in v if i["level"] == "error")
    warns = total - errors

    print(f"检查 {len(files)} 个文件：error {errors} 条，warn {warns} 条")

    if not args.quiet:
        for fname, issues in report.items():
            print(f"\n{fname}")
            for i in issues[:30]:
                print(f"  [{i['level']}] 第 {i['line']} 行  {i['rule']}: {i['detail']}")
                if i["code"]:
                    print(f"        {i['code']}")
            if len(issues) > 30:
                print(f"  ... 另有 {len(issues) - 30} 条")

    if args.json_path:
        with open(args.json_path, "w", encoding="utf-8") as fh:
            json.dump({"files": report, "errors": errors, "warnings": warns},
                      fh, ensure_ascii=False, indent=2)
        print(f"\nJSON 报告已写入 {args.json_path}")

    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
