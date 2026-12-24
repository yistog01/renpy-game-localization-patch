#!/usr/bin/env python3
"""对齐校验器：确保多版本译文没有错位、漏译、markup 丢失。

检查（任何一项失败都应停下去修对齐，不要继续回填/打包）：
  1. 各版本 source 是否与原始 entries 逐条一致（源锚定铁律）。
  2. 覆盖率：应译条目里有多少条已有非空译文；列出缺失。
  3. markup 保护：原文里的 {i}{b}{size=N} 和 [var] 是否原样出现在译文。
  4. 繁体残留（可选）：译文里出现繁体字提示未转简体。
  5. 生成对照表 序号|英文|译A|译B|译C。

用法：
  python verify_alignment.py --entries entries.jsonl \
      --trans trans_7b.jsonl --trans trans_gemma.jsonl --trans trans_30q4.jsonl \
      --out-dir results
"""
from __future__ import annotations
import argparse, json, os, re, sys
from collections import defaultdict

MARKUP = re.compile(r'\{[a-zA-Z][^}]*\}|\[[a-zA-Z_]\w*\]')
TRAD = set("體愛國學電子書風雲夢裡為與這個們來時後說話打開關間問題實現在學習開始還是對嗎麼樣謝謝親愛")


def load_entries(path):
    d = {}
    for line in open(path, encoding="utf-8"):
        r = json.loads(line)
        d[(r["file"], int(r["idx"]))] = r["source"]
    return d


def load_trans(path):
    name = os.path.basename(path).replace("trans_", "").replace(".jsonl", "")
    d = {}
    for line in open(path, encoding="utf-8"):
        r = json.loads(line)
        d[(r["file"], int(r["idx"]))] = r
    return name, d


def main(argv=None):
    ap = argparse.ArgumentParser(description="对齐/覆盖/markup 校验")
    ap.add_argument("--entries", required=True)
    ap.add_argument("--trans", action="append", required=True)
    ap.add_argument("--out-dir", required=True)
    a = ap.parse_args(argv)
    entries = load_entries(a.entries)
    versions = [load_trans(p) for p in a.trans]
    failed = False

    # 1+2 source 一致 + 覆盖
    for name, d in versions:
        mismatch = [k for k, r in d.items() if r["source"] != entries.get(k)]
        missing = [k for k in entries if k not in d or not str(d[k].get("trans", "")).strip()]
        if mismatch:
            failed = True
            print("[%s] SOURCE MISMATCH %d: %s" % (name, len(mismatch), mismatch[:5]))
        if missing:
            failed = True
            print("[%s] MISSING %d/%d: %s" % (name, len(missing), len(entries), missing[:5]))
        # 3 markup
        lost = []
        for k, r in d.items():
            need = set(MARKUP.findall(r["source"]))
            have = set(MARKUP.findall(str(r.get("trans", ""))))
            miss = need - have
            if miss:
                lost.append((k, sorted(miss)))
        if lost:
            failed = True
            print("[%s] MARKUP LOST %d: %s" % (name, len(lost), lost[:5]))
        # 4 繁体
        trad = [k for k, r in d.items() if any(c in str(r.get("trans", "")) for c in TRAD)]
        if trad:
            print("[%s] TRADITIONAL maybe %d: %s" % (name, len(trad), trad[:5]))

    # 5 对照表
    os.makedirs(a.out_dir, exist_ok=True)
    names = [n for n, _ in versions]
    byfile = defaultdict(list)
    for k in sorted(entries):
        src = entries[k]
        row = [k[0], str(k[1]), src] + [str(versions[i][1].get(k, {}).get("trans", "")) for i in range(len(versions))]
        byfile[k[0]].append(row)
    md = ["# 译文对照表（序号 | 英文 | " + " | ".join(names) + "）", ""]
    for f, rows in byfile.items():
        md += ["## %s（%d 条）" % (f, len(rows)), "",
               "| 序号 | 英文 | " + " | ".join(names) + " |",
               "|---|---|" + "---|" * len(names)]
        for r in rows:
            md.append("| " + " | ".join(c.replace("|", "\\|").replace("\n", " ") for c in r) + " |")
        md.append("")
    out = os.path.join(a.out_dir, "MASTER_TABLE.md")
    open(out, "w", encoding="utf-8").write("\n".join(md))
    print("对照表:", out)
    print("RESULT:", "FAIL - 先修对齐再回填/打包" if failed else "PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
