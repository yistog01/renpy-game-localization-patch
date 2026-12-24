#!/usr/bin/env python3
r"""从 game/tl/<lang>/*.rpy 精确抽取待译条目，输出 batch_translate.py 需要的 entries.jsonl。

只识别两类目标（不会碰注释、原文注释行、label、代码）：
  (A) translate <lang> <label>: 块内的对话译文行   ^(\s+)(name\s+)?"..."(with x)?
  (B) translate <lang> strings: 块内的 new "..." 行
每条输出 {"file": 文件名(不含路径), "idx": 行号, "source": 原文}。
对话块的原文取自上一行注释 "# name \"...\""；strings 块取自配对的 old "..."。
行号 idx 是回填时的唯一键，必须与 apply_translations.py 一致。

用法：
  python extract_entries.py <game/tl/<lang> 目录> --lang chinese -o entries.jsonl
  python extract_entries.py <目录> --lang chinese --include common.rpy -o entries.jsonl
"""
from __future__ import annotations
import argparse, json, os, re, sys


def build_res(lang):
    return {
        "block": re.compile(r'^\s*translate\s+%s\b' % re.escape(lang)),
        "dialog": re.compile(r'^(\s+)(?:[A-Za-z_]\w*\s+)?"((?:[^"\\]|\\.)*)"(\s+with\s+\w+)?\s*$'),
        "old": re.compile(r'^\s+old\s+"((?:[^"\\]|\\.)*)"\s*$'),
        "new": re.compile(r'^(\s+)new\s+"((?:[^"\\]|\\.)*)"\s*$'),
        "srcline": re.compile(r'^\s*#\s*(?:[A-Za-z_]\w*\s+)?"((?:[^"\\]|\\.)*)"\s*$'),
    }


def unescape(s):
    return s.replace('\\"', '"').replace('\\\\', '\\')


def extract(path, lang, res):
    entries = []
    lines = open(path, encoding="utf-8-sig").read().split("\n")
    in_block = False
    in_strings = False
    last_source = None
    last_old = None
    for idx, line in enumerate(lines):
        if res["block"].match(line):
            in_block = True
            in_strings = line.rstrip().endswith("strings:")
            last_source = None
            last_old = None
            continue
        if not in_block:
            continue
        # 记录原文来源
        msrc = res["srcline"].match(line)
        if msrc:
            last_source = unescape(msrc.group(1))
            continue
        mold = res["old"].match(line)
        if mold:
            last_old = unescape(mold.group(1))
            continue
        # 对话译文行
        md = res["dialog"].match(line)
        if md and not in_strings:
            src = last_source if last_source is not None else unescape(md.group(2))
            entries.append({"file": os.path.basename(path), "idx": idx, "source": src})
            last_source = None
            continue
        # strings 块的 new 行
        mn = res["new"].match(line)
        if mn and in_strings:
            src = last_old if last_old is not None else unescape(mn.group(2))
            entries.append({"file": os.path.basename(path), "idx": idx, "source": src})
            last_old = None
    return entries


def main(argv=None):
    ap = argparse.ArgumentParser(description="从 tl/<lang> 抽取待译条目")
    ap.add_argument("tl_dir", help="game/tl/<lang> 目录")
    ap.add_argument("--lang", default="chinese")
    ap.add_argument("-o", "--output", required=True)
    ap.add_argument("--include", action="append", default=[],
                    help="只处理指定文件名（可重复），如 --include common.rpy")
    ap.add_argument("--exclude", action="append", default=[], help="排除文件名（可重复）")
    a = ap.parse_args(argv)
    if not os.path.isdir(a.tl_dir):
        print("目录不存在: " + a.tl_dir, file=sys.stderr); return 2
    res = build_res(a.lang)
    names = sorted(n for n in os.listdir(a.tl_dir) if n.lower().endswith(".rpy"))
    if a.include:
        names = [n for n in names if n in a.include]
    names = [n for n in names if n not in a.exclude]
    out = []
    for n in names:
        out += extract(os.path.join(a.tl_dir, n), a.lang, res)
    os.makedirs(os.path.dirname(os.path.abspath(a.output)), exist_ok=True)
    with open(a.output, "w", encoding="utf-8") as fh:
        for e in out:
            fh.write(json.dumps(e, ensure_ascii=False) + "\n")
    print("extracted %d entries from %d files -> %s" % (len(out), len(names), a.output))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
