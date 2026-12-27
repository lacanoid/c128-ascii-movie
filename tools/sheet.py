#!/usr/bin/env python3
"""Contact sheet of movie frames as PNG: sheet.py movie.txt chargen.bin out.png frame [frame ...]"""
import re, struct, sys, zlib
ROWS, COLS = 24, 3
def main():
    L = open(sys.argv[1]).read().split("\n"); rom = open(sys.argv[2], "rb").read()[0x800:0x1000]
    src = open(__file__.replace("tools/sheet.py", "src/player.asm")).read().split("\nglyphs")[1].split("\nvdcrestore")[0]
    sp = [bytes(int(v, 16) for v in re.findall(r"\$([0-9a-f]{2})", l)) for l in src.split("\n")[:8]]
    own = dict(zip("\\^_`{|}~", sp))
    def glyph(ch):
        if ch in own: return own[ch]
        c = ord(ch); c = c - 96 if c > 96 else c & 31 if c == 64 or c in (91, 93) else c
        return rom[c*8:c*8+8]
    idx = list(map(int, sys.argv[4:])); W, H = 648, ROWS * 16 + 8
    rows = -(-len(idx) // COLS); img = [bytearray(b"\x50" * (W * COLS)) for _ in range(H * rows)]
    for k, i in enumerate(idx):
        fr = L[i*(ROWS+1)+1:(i+1)*(ROWS+1)]; ox, oy = k % COLS * W, k // COLS * H
        for y in range(ROWS):
            gs = [glyph(ch) for ch in fr[y].ljust(80)]
            for r in range(8):
                line = b"".join(bytes(255 if g[r] >> b & 1 else 0 for b in range(7, -1, -1)) for g in gs)
                for d in (0, 1): img[oy + y*16 + r*2 + d][ox:ox+640] = line
    def ch(t, d): return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    open(sys.argv[3], "wb").write(b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", W * COLS, len(img), 8, 0, 0, 0, 0))
        + ch(b"IDAT", zlib.compress(b"".join(b"\0" + r for r in img))) + ch(b"IEND", b""))
main()
