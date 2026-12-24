#!/usr/bin/env python3
"""把 trans_<model>.jsonl 的译文精确写回 game/tl/<lang>/*.rpy 的指定行。

只改 (file, idx) 命中的那一行的引号内文本；保留行首缩进、角色名前缀、
尾部的 `with xxx` 后缀和 `new ` 前缀。绝不改注释、label、原文、代码。
引号与反斜杠按 Ren'Py 规则转义。

用法：
  python apply_translations.py --tl <game/tl/<lang>> --out <输出目录> \
      --trans trans_7b.jsonl --idx-file entries.jsonl
  # 先 --dry 预览改了多少行、哪些 idx 没命中
  python apply_translations.py ... --dry
"""
from __future__ import annotations
import argparse, json, os, re, sys
from collections import defaultdict

DIALOG = re.compile(r'^(\s*(?:[A-Za-z_]\w*\s+)?)"((?:[^"\\]|\\.)*)"(\s*(?:with\s+\w+\s*)?)$')
NEWLINE = re.compile(r'^(\s*new\s+)"((?:[^"\\]|\\.)*)"(\s*)$')


def esc(s):
    return s.replace('\\', '\\\\').replace('"', '\\"')


def load_trans(path):
    d = {}
    for line in open(path, encoding="utf-8"):
        r = json.loads(line)
        d[(r["file"], int(r["idx"]))] = r["trans"]
    return d


def main(argv=None):
    ap = argparse.ArgumentParser(description="把译文写回 tl 文件指定行")
    ap.add_argument("--tl", required=True, help="game/tl/<lang> 源目录")
    ap.add_argument("--out", required=True, help="输出目录（保持相对结构）")
    ap.add_argument("--trans", required=True, help="trans_*.jsonl")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args(argv)
    trans = load_trans(a.trans)
    # 找到每个 file 的真实相对路径（tl 下可能有子目录）
    realpath = {}
    for root, _, fs in os.walk(a.tl):
        for f in fs:
            if f in set(k[0] for k in trans):
                realpath[f] = os.path.relpath(os.path.join(root, f), a.tl)
    byfile = defaultdict(dict)
    for (f, idx), t in trans.items():
        byfile[f][idx] = t
    stats = {}
    unmatched = []
    for f, mapping in byfile.items():
        rel = realpath.get(f)
        if rel is None:
            print("WARN 找不到文件: " + f, file=sys.stderr); continue
        src = os.path.join(a.tl, rel)
        lines = open(src, encoding="utf-8-sig").read().split("\n")
        changed = 0
        for idx, newtext in mapping.items():
            if idx >= len(lines):
                unmatched.append((f, idx)); continue
            line = lines[idx]
            m = DIALOG.match(line) or NEWLINE.match(line)
            if not m:
                unmatched.append((f, idx)); continue
            lines[idx] = m.group(1) + '"' + esc(newtext) + '"' + m.group(3)
            changed += 1
        stats[f] = changed
        if not a.dry:
            dst = os.path.join(a.out, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            open(dst, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
    # 复制未被翻译改动的其它文件（字体、zz_*.rpy 等）
    if not a.dry:
        for root, _, fs in os.walk(a.tl):
            for fn in fs:
                if fn in byfile:
                    continue
                sp = os.path.join(root, fn)
                dp = os.path.join(a.out, os.path.relpath(sp, a.tl))
                os.makedirs(os.path.dirname(dp), exist_ok=True)
                if not os.path.exists(dp):
                    import shutil; shutil.copy2(sp, dp)
    print("changed lines:", stats)
    print("unmatched:", len(unmatched), unmatched[:10])
    return 0 if not unmatched else 1


if __name__ == "__main__":
    raise SystemExit(main())
