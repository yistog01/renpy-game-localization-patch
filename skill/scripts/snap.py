#!/usr/bin/env python3
"""全屏 BitBlt 截图（Windows，用于 GUI 验收；能抓 OpenGL 画面）。

用法:
    python snap.py [out.bmp]          # 默认在当前目录生成 gui_verify.bmp
    # 同时生成 0.55 倍缩略图 <out>_small.bmp 便于查看
"""
import ctypes
import struct
import sys

try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass
from ctypes import wintypes as w  # noqa: E402

u = ctypes.windll.user32
g = ctypes.windll.gdi32
W, H = u.GetSystemMetrics(0), u.GetSystemMetrics(1)
hdc = u.GetDC(0)
mdc = g.CreateCompatibleDC(hdc)
bmp = g.CreateCompatibleBitmap(hdc, W, H)
g.SelectObject(mdc, bmp)
g.BitBlt(mdc, 0, 0, W, H, hdc, 0, 0, 0x00CC0020)


class BIH(ctypes.Structure):
    _fields_ = [
        ("biSize", w.DWORD), ("biWidth", w.LONG), ("biHeight", w.LONG),
        ("biPlanes", w.WORD), ("biBitCount", w.WORD), ("biCompression", w.DWORD),
        ("biSizeImage", w.DWORD), ("biXPelsPerMeter", w.LONG), ("biYPelsPerMeter", w.LONG),
        ("biClrUsed", w.DWORD), ("biClrImportant", w.DWORD),
    ]


def make_bih(width, height):
    bi = BIH()
    bi.biSize = ctypes.sizeof(bi)
    bi.biWidth = width
    bi.biHeight = -height
    bi.biPlanes = 1
    bi.biBitCount = 24
    return bi


def read_bgra(width, height):
    bi = make_bih(width, height)
    stride = ((width * 3 + 3) // 4) * 4
    size = stride * height
    buf = ctypes.create_string_buffer(size)
    g.GetDIBits(mdc, bmp, 0, height, buf, ctypes.byref(bi), 0)
    hdr = b"BM" + struct.pack("<IHHI", 54 + size, 0, 0, 54) + struct.pack(
        "<IiiHHIIiiII", 40, width, -height, 1, 24, 0, size, 0, 0, 0, 0)
    return hdr + buf.raw


def save_bmp(data, path):
    with open(path, "wb") as f:
        f.write(data)


path = sys.argv[1] if len(sys.argv) > 1 else "gui_verify.bmp"
save_bmp(read_bgra(W, H), path)

# 缩小 0.55 倍另存缩略图，便于直接查看
sw, sh = int(W * 0.55), int(H * 0.55)
sdc = g.CreateCompatibleDC(hdc)
sb = g.CreateCompatibleBitmap(hdc, sw, sh)
g.SelectObject(sdc, sb)
g.SetStretchBltMode(sdc, 4)
g.StretchBlt(sdc, 0, 0, sw, sh, mdc, 0, 0, W, H, 0x00CC0020)

sbi = make_bih(sw, sh)
sstride = ((sw * 3 + 3) // 4) * 4
ssize = sstride * sh
sbuf = ctypes.create_string_buffer(ssize)
g.GetDIBits(sdc, sb, 0, sh, sbuf, ctypes.byref(sbi), 0)
shdr = b"BM" + struct.pack("<IHHI", 54 + ssize, 0, 0, 54) + struct.pack(
    "<IiiHHIIiiII", 40, sw, -sh, 1, 24, 0, ssize, 0, 0, 0, 0)
sp = path.rsplit(".", 1)[0] + "_small.bmp"
save_bmp(shdr + sbuf.raw, sp)
print("small", sp, sw, sh)

g.DeleteObject(sb)
g.DeleteDC(sdc)
g.DeleteObject(bmp)
g.DeleteDC(mdc)
u.ReleaseDC(0, hdc)
print("saved", path)
