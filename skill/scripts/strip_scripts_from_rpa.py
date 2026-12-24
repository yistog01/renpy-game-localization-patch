#!/usr/bin/env python3
"""Strip .rpyc script entries out of an RPA archive, keeping all other assets.

Why: Ren'Py assigns translation identifiers (label_md5digest) per loaded
script. If a working copy has BOTH game/foo.rpy and archive.rpa!foo.rpyc,
both get loaded, the identifier set gets allocated twice, and the second
copy gets a "_1" suffix. The real game (rpa only) uses the un-suffixed ids,
so a translation file built against the working copy would MISS on a real
install.

Fix: build an asset-only rpa (no .rpyc), so the working copy loads exactly
one copy of every script and the identifiers match the real game.

Only writes to WORK; the original archive is never modified.
"""
import os
import sys
import zlib
import pickle

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rpa import read_header, load_toc, decode_blocks  # noqa: E402


def strip(src, dst, exts=(".rpyc", ".rpy")):
    with open(src, "rb") as f:
        offset, key = read_header(f)
        toc = load_toc(f, offset)
        keep = {}
        drop = []
        for name in toc:
            ext = os.path.splitext(name)[1].lower()
            if ext in exts:
                drop.append(name)
            else:
                keep[name] = decode_blocks(toc[name], key)

        print("total=%d keep=%d drop=%d" % (len(toc), len(keep), len(drop)), flush=True)

        # Write a fresh archive, streaming block data from the source.
        with open(dst, "wb") as out:
            out.write(b" " * 64)
            new_toc = {}
            for i, (name, blocks) in enumerate(sorted(keep.items())):
                for pos, length, prefix in blocks:
                    f.seek(pos)
                    data = f.read(length)
                    if prefix:
                        pb = prefix if isinstance(prefix, bytes) else str(prefix).encode("latin1")
                        data = bytes(b ^ pb[j % len(pb)] for j, b in enumerate(data))
                    newpos = out.tell()
                    out.write(data)
                    new_toc.setdefault(name, []).append((newpos ^ key, len(data) ^ key, b""))

            toc_offset = out.tell()
            out.write(zlib.compress(pickle.dumps(new_toc, protocol=2), 6))
            header = ("RPA-3.0 %016x %08x\n" % (toc_offset, key)).encode("ascii")
            out.seek(0)
            out.write(header)

    print("wrote %s (%d bytes)" % (dst, os.path.getsize(dst)), flush=True)
    for d in drop:
        print("  dropped:", d)


if __name__ == "__main__":
    strip(sys.argv[1], sys.argv[2])
