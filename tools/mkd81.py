#!/usr/bin/env python3
"""Build an auto-booting 1581 image: mkd81.py out.d81 player.prg movie.amv [title]

The entries CHAPTER nn point into the middle of MOVIE, so the drive's fast loader can start there.
They share its blocks: do not scratch or validate files on this disk."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asciipack

CODE, LIST = 0x1C01, 0x3800                     # as in player.asm
def intro(title, chapters):
    """text of the start screen, in the form the player expects at its end"""
    wide = " ".join(title) if len(title) < 36 else title
    rule = "-" * max(len(wide) + 4, 44)
    keys = [("SPACE", "pause, and go on"), ("T", "show or hide the time"), ("STOP", "quit")]
    if chapters > 1:
        keys[1:1] = [("0 - 9", f"go to a chapter, 0 to {chapters - 1}"), ("CRSR < >", "previous or next chapter")]
    rows = [(4, None, rule), (6, None, wide), (8, None, rule), (11, None, "The film starts in a moment.")]
    rows += [(14 + i, 22, f"{k:<12}{v}") for i, (k, v) in enumerate(keys)] + [(21, None, "Press SPACE to start sooner.")]
    out = b""
    for y, x, text in rows:
        a = y * 80 + ((80 - len(text)) // 2 if x is None else x); out += bytes([a >> 8, a & 255]) + text.encode("ascii") + b"\0"
    return out + b"\xff"

def main():
    out, player, movie = sys.argv[1:4]
    film = (sys.argv[4] if len(sys.argv) > 4 and sys.argv[4] else "ASCII MOVIE").upper()[:76]
    title = (film if len(film) <= 16 else film.removeprefix("THE ")).encode("ascii")[:16]
    program = open(player, "rb").read() + intro(film, len(asciipack.chapters(open(movie, "rb").read())))
    if CODE + len(program) - 2 > LIST: sys.exit("player and start screen are too long")
    img = bytearray(80 * 40 * 256)
    free = [set(range(40)) for _ in range(81)]
    def sec(t, s): o = ((t - 1) * 40 + s) * 256; return slice(o, o + 256)
    # boot sector: the C128 loads the file named here, then runs the code after it
    boot = b"CBM\0\0\0\0" + title + b"\0PLAYER\0\x4c\x0d\x1c"
    img[sec(1, 0)] = boot.ljust(256, b"\0"); free[1].discard(0)
    for s in range(4): free[40].discard(s)
    order = [(t, s) for t in [*range(1, 40), *range(41, 81)] for s in range(40) if s in free[t]]
    entries = []
    for name, path, data in ((b"PLAYER", player, program), (b"MOVIE", movie, open(movie, "rb").read())):
        n = (len(data) + 253) // 254
        if n > len(order):
            sys.exit(f"{path} needs {n} blocks but only {len(order)} are free: does not fit on a 1581 disk")
        chain, order = order[:n], order[n:]
        for i, (t, s) in enumerate(chain):
            part = data[i*254:i*254+254]
            link = bytes(chain[i+1]) if i + 1 < n else bytes([0, len(part) + 1])
            img[sec(t, s)] = (link + part).ljust(256, b"\0"); free[t].discard(s)
        entries.append(bytes([0x82, *chain[0]]) + name.ljust(16, b"\xa0") + bytes(9) + n.to_bytes(2, "little"))
        if name == b"MOVIE":
            for c in asciipack.chapters(data):
                entries.append(bytes([0x82, *chain[c[8]]]) + b"CHAPTER %02d" % c[0] + b"\xa0" * 6 + bytes(9) + (n - c[8]).to_bytes(2, "little"))
    dirs = [entries[i:i+8] for i in range(0, len(entries), 8)]
    for k in range(1, len(dirs)): free[40].discard(3 + k)
    img[sec(40, 0)] = (bytes([40, 3, 0x44, 0]) + title.ljust(16, b"\xa0") + b"\xa0\xa0AM\xa03D\xa0\xa0").ljust(256, b"\0")
    for k in (0, 1):
        bam = bytes([40, 2] if k == 0 else [0, 255]) + bytes([0x44, 0xBB]) + b"AM" + b"\xc0\0" + bytes(8)
        for t in range(1 + 40 * k, 41 + 40 * k):
            bam += bytes([len(free[t])]) + sum(1 << s for s in free[t]).to_bytes(5, "little")
        img[sec(40, 1 + k)] = bam
    for k, part in enumerate(dirs):
        d = bytearray(256); d[:2] = bytes([40, 4 + k] if k + 1 < len(dirs) else [0, 255])
        for i, e in enumerate(part): d[i*32+2:i*32+32] = e
        img[sec(40, 3 + k)] = d
    open(out, "wb").write(img)
    print(f"{out}: {len(order)} blocks free of 3160")
main()
