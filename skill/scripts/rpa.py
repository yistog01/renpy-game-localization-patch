#!/usr/bin/env python3
"""Minimal RPA-3.0 unpacker/packer, no third-party deps.

TOC convention (matches Ren'Py 8.x):
  header:  RPA-3.0 <toc_offset:016x> <key:08x>\n
  TOC:     zlib-compressed pickle, NOT obfuscated
  entries: name -> [(pos ^ key, length ^ key, prefix), ...]
           prefix b"" means no per-file XOR; non-empty means XOR key stream.

Usage:
  python rpa.py unpack <file.rpa> <outdir> [--filter .rpy .rpyc ...]
  python rpa.py pack   <srcdir> <out.rpa> [--key 0x42424242]
  python rpa.py list   <file.rpa>
"""
import os
import sys
import zlib
import pickle


def read_header(f):
    head = f.readline()
    parts = head.split()
    if len(parts) < 3 or parts[0] != b"RPA-3.0":
        raise ValueError("Not RPA-3.0: %r" % head[:40])
    return int(parts[1], 16), int(parts[2], 16)


def load_toc(f, offset):
    f.seek(offset)
    return pickle.loads(zlib.decompress(f.read()), encoding="latin1")


def normalize_blocks(blocks):
    """TOC entries are either (pos, length) or (pos, length, prefix)."""
    result = []
    for b in blocks:
        if len(b) == 2:
            result.append((b[0], b[1], b""))
        else:
            result.append((b[0], b[1], b[2]))
    return result


def decode_blocks(blocks, key):
    out = []
    for pos, length, prefix in normalize_blocks(blocks):
        out.append((pos ^ key, length ^ key, prefix))
    return out


def unpack(path, outdir, filters=None):
    with open(path, "rb") as f:
        offset, key = read_header(f)
        toc = load_toc(f, offset)
        entries = []
        for name, blocks in toc.items():
            if filters:
                ext = os.path.splitext(name)[1].lower()
                if ext not in filters:
                    continue
            entries.append((name, decode_blocks(blocks, key)))
        print("TOC: %d entries, selected: %d (key=%s)" % (len(toc), len(entries), hex(key)), flush=True)
        for idx, (name, blocks) in enumerate(entries):
            safe = name.replace("\\", "/")
            if safe.startswith("/") or ".." in safe.split("/"):
                continue
            dest = os.path.join(outdir, safe)
            os.makedirs(os.path.dirname(dest) or outdir, exist_ok=True)
            with open(dest, "wb") as out:
                for pos, length, prefix in blocks:
                    f.seek(pos)
                    data = f.read(length)
                    if prefix:
                        pb = prefix if isinstance(prefix, bytes) else str(prefix).encode("latin1")
                        data = bytes(b ^ pb[i % len(pb)] for i, b in enumerate(data))
                    out.write(data)
            if (idx + 1) % 100 == 0:
                print("  extracted %d/%d" % (idx + 1, len(entries)), flush=True)
        print("Done. %d files -> %s" % (len(entries), outdir), flush=True)


def pack(srcdir, outpath, key=0x42424242):
    files = []
    for root, dirs, names in os.walk(srcdir):
        dirs.sort()
        for n in sorted(names):
            full = os.path.join(root, n)
            rel = os.path.relpath(full, srcdir).replace("\\", "/")
            files.append((rel, full))
    files.sort()
    toc = {}
    with open(outpath, "wb") as f:
        f.write(b" " * 64)  # placeholder header
        for rel, full in files:
            with open(full, "rb") as src:
                data = src.read()
            pos = f.tell()
            f.write(data)
            toc[rel] = [(pos ^ key, len(data) ^ key, b"")]
        toc_offset = f.tell()
        f.write(zlib.compress(pickle.dumps(toc, protocol=2), 6))
        header = ("RPA-3.0 %016x %08x\n" % (toc_offset, key)).encode("ascii")
        f.seek(0)
        f.write(header)
    print("Packed %d files -> %s (%d bytes)" % (len(files), outpath, os.path.getsize(outpath)), flush=True)


def list_toc(path):
    with open(path, "rb") as f:
        offset, key = read_header(f)
        toc = load_toc(f, offset)
        print("key=%s entries=%d" % (hex(key), len(toc)))
        for name in sorted(toc):
            print("  ", name)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    cmd = sys.argv[1]
    if cmd == "unpack":
        filters = None
        if "--filter" in sys.argv:
            i = sys.argv.index("--filter")
            filters = [x.lower() if x.startswith(".") else "." + x.lower() for x in sys.argv[i + 1:]]
        unpack(sys.argv[2], sys.argv[3], filters)
    elif cmd == "pack":
        key = 0x42424242
        if "--key" in sys.argv:
            key = int(sys.argv[sys.argv.index("--key") + 1], 0)
        pack(sys.argv[2], sys.argv[3], key)
    elif cmd == "list":
        with open(sys.argv[2], "rb") as f:
            offset, key = read_header(f)
            toc = load_toc(f, offset)
        print("entries: %d" % len(toc))
        for n in sorted(toc):
            print(" ", n)
    else:
        print(__doc__)
        sys.exit(1)
